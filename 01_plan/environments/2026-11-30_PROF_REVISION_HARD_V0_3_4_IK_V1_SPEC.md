# Hard-v0_3_4-IK-v1 개발 명세

작성일: 2026-11-30 KST. 상태: **v1 구현 및 GPU 스모크 검증 완료**.2048환경 전체reset최초4.68초/이후약.42초, 실제PPO12회iteration7.63–9.34초. [구현·최종 검증 로그](../../02_implementation/logs/2026-11-30_prof_revision_hard_v0_3_4_ik_v1_implementation.md)를 현재 실행 결과의 기준으로 사용한다. 아래 초기 제안과 실제 API 제약·성능 측정에 따른 조정은 구분한다.

## 목적과 결정 범위

기존 Hard-v0_3_4-IK를 직접 상속하여 실제 호출 거리 5–10cm에 맞추고, 주변 장애물을 1cm 넘게 이동시키는 행동을 억제한다. 거리 제한은 실제 사용 계약이며 난이도 커리큘럼이 아니다. 목표 도달 후 Formation 감쇠, 손 속도·각속도 보상, 안정 유지 성공 및 조기 종료는 이번 범위에서 제외한다.

사용자가 지정한 개발명은 `inspire_sweep_prof_revision_hard_v0_3_4_ik-v1`이다. 구현된 등록·실험명은 다음과 같다. 장기 학습 성능은 단기 스모크와 구분한다.

| 구분 | 계획 |
| --- | --- |
| 부모 Gym ID | `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK` |
| 신규 Gym ID | `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v1` |
| 신규 실험명 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v1` |
| EnvCfg | `ProfRevisionHardV0_3_4IKV1EnvCfg(ProfRevisionHardV0_3_4IKEnvCfg)` |
| Runtime | `ProfRevisionHardV0_3_4IKV1Env(ProfRevisionHardV0_3_4IKEnv)` |
| PPO | 부모 RunnerCfg 상속, 실험명만 변경 |

Gym은 기존 unversioned ID `...-IK`와 같은 이름의 versioned ID `...-IK-v1`을 같은 namespace에 등록할 수 없다. 기존 ID 보존을 위해 신규 ID에 패키지 namespace를 사용한다. 명령에도 위 전체 ID를 사용한다.

## 근거와 변경 표

[2,048회 실제 Play 분석](../../02_implementation/experiments/2026-11-30_prof_revision_hard_v0_3_4_ik_policy_analysis.md)은 model11250, seed1001–1008의 native reset 평가다. 장애물이 있는 1,748회 중 67회에서 최대 XY 변위가 1cm 이상, 32회에서 3cm 이상이었다. seed1003/env34/episode0은 팔측 normal load 약48N, 손 접촉0, 장애물 변위114.1mm, 접촉 비용0, 변위 비용−29.44였다. 기존 변위 cap은 1,001,206개 유효 step에서 한 번도 도달하지 않았다.

따라서 큰 간섭이 cap에 가려졌다는 근거는 없다. 손 전용 접촉 측정 범위를 바꾸고, 피해를 만든 시점에 변위 비용을 배정한다. 기존 비용의 시간 분산이 학습 실패의 원인이라는 주장은 가설이며 재학습으로 검증한다. 기존 평가에는 5–6cm 구간이 없었다.

| 항목 | 부모 | v1 |
| --- | --- | --- |
| 초기 목표 거리 | 최소6cm, 선반 경계까지 | XY 5–10cm와 선반 내부 유효 영역을 동시에 만족 |
| 장애물 접촉 비용 | 손에 가해진 non-target 접촉 합력 | 장애물이 받은 전체 접촉 하중의 정상 지지 초과량 |
| 장애물 변위 비용 | 초기 root 대비 3D 변위 제곱합을 매 step 과금 | 초기 관측 가능한 OBB 중심을 추적한 최대 3D 변위의 비용 증가량 |
| 변위 항 수 | `obstacle_displacement` 1개 | 같은 이름으로 교체, 1개 유지 |
| 목표 도달 후 보상·종료 | 기존 구성 | 보존 |

## 목표 생성

초기 타겟 추적 OBB 중심과 목표점의 XY 거리 `d0`에 대해 `0.05 <= d0 <= 0.10`m를 만족한다. 초기 물체의 넓은 스폰 영역과 추가 inset, 목표의 선반 내부 유효 영역, 물체 크기 기반 여유, IK 내부80%/외부20% 혼합, 손 자세·손가락 reset, 장애물0–6개 및 자산 분포를 보존한다.

**거리 상한10cm는 선반 경계를 넘어도 된다는 뜻이 아니다.** 후보 목표는 시작점 중심의5–10cm 고리와 부모의 선반 내부 목표 유효 영역의 교집합에서만 수락한다. 목표 중심뿐 아니라 물체 크기·형상에 필요한 경계 여유도 유지한다. 예를 들어 특정 방향10cm 지점이 선반 밖이면 해당 후보를 폐기하고, 같은 방향의 유효한5–10cm 거리 또는 다른 방향을 다시 표집한다. 그 방향의 유효 거리가5cm 미만이면 그 방향은 사용할 수 없다. 후보를 경계로 clip하여5cm 미만 목표를 만들거나 선반 밖 목표를 허용하지 않는다. 교집합이 비면 부모의 제한된 배치 재표집·진단 실패 경로를 사용한다.

구현은 부모가 허용하는 최소5cm 이동 가능한 방향을 균일 표집하고, 해당ray의 안전 경계까지 거리와10cm 중 작은 값을 상한으로 사용하여5cm부터 균일 표집한다. 경계 밖 목표를 먼저 만든 뒤 좌표를clip하는 방식이 아니다. 접근·밀기 공간 조건도 함께 검사하며 실제 수락 분포를 기록한다. 넓은 시작점 범위나 장애물 수를 임의로 줄여 성공시키지 않는다. 무한 재시도 대신 제한된 후보·복구 체계를 사용하고, 불가능한 배치는 동일 계약 안에서 재표집하거나 진단 실패로 처리한다.

검사는 root 위치만으로 끝내지 않고 실제 초기 추적점과 command를 사용한다. 관측 노이즈로 인해 실제 목표 거리가 계약 밖으로 생성되는 경로가 있는지도 확인한다. 노이즈 자체는 부모와 동일하게 유지한다.

## 장애물 접촉 비용

### 측정 계약

활성 non-target 물체마다 모든 접촉 상대를 집계한다. 손·팔·손목·타겟·다른 장애물·선반을 포함한다. 타겟 및 주차된 비활성 슬롯은 비용의 수신 물체에서 제외한다. 장애물끼리 충돌하면 양쪽 물체가 받은 하중을 각각 계산한다. 이는 보호 대상별 과금이며 같은 물체의 동일 접촉을 중복 수집하는 것과 구분한다.

한 물리 substep에서 장애물 `i`의 접촉 집합을 `C_i`라 하면 다음과 같다.

```math
L_{i,t,s}=\sum_{c\in C_i}\|\mathbf{F}_{i,c,t,s}\|_2,
\qquad
E_{i,t,s}=\max(0,L_{i,t,s}-L_{i,\mathrm{rest}}-F_{\mathrm{free}}).
```

접촉별 힘의 크기를 합산한 후 장애물별 비용을 구한다. 모든 벡터를 먼저 합친 `net_forces_w`의 norm으로 대체하면 밀기·마찰 또는 양쪽 접촉이 상쇄될 수 있으므로 동등 구현으로 인정하지 않는다. body-pair 합력만 제공하는 API도 동일 pair 내부의 상쇄 가능성을 검증해야 한다.

원칙상 접촉력은 normal과 friction을 포함한 해당 접촉의 힘이다. **현재 확보한 과거 trace는 주로 필터된 normal load이며, 모든 접촉의 완전한 힘을 이미 확보한 것이 아니다.** 구현 첫 단계에서 현재 Isaac Sim/PhysX API의 contact point/pair별 normal·friction 제공 여부, GPU batch와 접촉 버퍼 용량을 확인한다. normal만 가능한 경우 full force라고 표기하지 않는다. 정확한 집계가 불가능하면 제한과 측정 정의 변경을 명세에 기록하고, 상쇄되는 합력으로 조용히 대체하지 않는다. 이 측정 검증은 구현 완료의 선행 조건이다.

**구현 시 확인한 GPU 측정 조정:** Isaac Sim5.1 GPU contact filter는 현재 선반·바닥의 삼각형 메시 collider를 지원하지 않는다. 물리 형상을 바꾸거나CPU solver로 전환하지 않고 다음 측정으로 대체한다. 로봇의 모든 접촉 body와17개 물체는 명시적 filter로 접촉점 normal 크기합과 friction anchor 크기합을 계산한다. normal point와 friction anchor의 일대일 대응은 API가 제공하지 않으므로 두 크기합을 더한 보수적 load를 사용한다. 선반·바닥 등 나머지 normal은 `전체 normal 벡터−필터된 normal 벡터합`의 norm으로 포함한다. 이 잔차에는 같은 물체의 여러 정적 접촉 간 상쇄 가능성이 남으며 정적 메시 마찰력은 개별 취득하지 못한다. 따라서 완전한 전체 접촉점 힘의 합이라고 주장하지 않는다. 손 전용으로 제한하던 범위는 제거되며 팔·타겟·다른 장애물 충돌을 접촉점별로 측정한다.

```math
L_i=\sum_{\mathrm{dynamic\ normal}}\|\mathbf{F}_n\|
+\sum_{\mathrm{dynamic\ friction}}\|\mathbf{F}_f\|
+\left\|\mathbf{F}_{\mathrm{all\ normal}}-\sum_{\mathrm{dynamic\ normal}}\mathbf{F}_n\right\|.
```

### 정상 지지 하중

수평 선반 위의 정지 물체에도 지지 하중이 있다. `L_rest`는 로봇·타겟·다른 장애물의 외력이 없는 정상 지지 상태의 접촉 하중이며, 에피소드 내에서 고정한다. 초기 구현 후보는 실제 적용 질량과 중력 크기의 곱 `m_i |g|`이다. 물체별 독립 정지 실험으로 이 값과 집계 하중을 대조한다. 질량 랜덤화가 있다면 실제 질량을 사용한다.

단순 `mg`와 차이가 나는 자산은 외력 없는 별도 정지 교정으로 기준값을 정한다. 충돌 중인 첫 관측값을 baseline으로 저장하거나, 실행 중 EMA로 갱신하여 지속적인 밀침을 정상 하중으로 흡수하지 않는다. 초기 접촉 settling·센서 stale 문제를 확인하고 정상 샘플의 잡음으로 free margin을 교정한다. 보상을 0으로 만들기 위한 임의의 긴 초기 면제 구간은 추가하지 않는다.

### 초기 실험용 비용 함수

측정 범위 변경 효과를 우선 분리하기 위해 부모의 bounded exponential 형태와 총 raw cap100을 초기 후보로 유지한다. 확정 학습 계수는 센서 검증과 실제 하중 재계산 후 기록한다.

```math
q(E)=\min\left(100,\frac{\exp(2E/F_0)-1}{2}\right),
\qquad F_0=1\,\mathrm{N},
```

```math
r_{\mathrm{contact},t}
=-k_F\Delta t\,\frac{1}{S}\sum_{s=1}^{S}
\min\left(100,\sum_{i\in\mathcal O}q(E_{i,t,s})\right).
```

초기 후보는 `k_F=0.04`, `F_free=5N`이며 사용자 확정 수치나 검증된 최적값이 아니다. 지수는 평가 전에 cap에 해당하는 입력으로 제한하여 overflow를 방지한다. `S`는 실제 수집한 정책 step 내 물리 substep 수다. substep별 크기·비용을 먼저 구한 뒤 평균하여 벡터 평균 상쇄를 피한다. `obstacle_contact` 함수는 비음수 비용률을 반환하고 RewardManager weight `-k_F`와 dt를 한 번 적용한다.

cap 도달률, 장애물별 초과 하중과 짧은 충격의 비용을 함께 기록한다. 이 항은 충돌의 크기를, 아래 변위 항은 이동 결과를 다룬다. 힘 항을 별도 순간 변위 항으로 중복 구현하지 않는다.

## 장애물 변위 비용

### 최대 변위의 비용 증가량

**2026-11-30 사용자 후속에 따라 root 기준안을 폐기하고 관측 가능한 OBB 중심 기준으로 변경한다.** `p_i,0`은 reset 시 얻은 유효한 초기 가시 OBB 중심이며, `p_i,t`는 그 동일한 OBB 중심을 물체의 현재 pose로 추적한 세계 좌표다. 실제 관측으로 정의된 중심을 쓰되 새 live 시각 관측을 Actor에 추가하지 않는다. 매 step 가시점 집합을 새로 계산하여 가림 변화나 관측 노이즈가 변위로 오인되도록 하지 않는다.

초기 source slot 대응(`_obb_sources`)과 validity를 이용하여 OBB마다 실제 물체를 연결하고, 초기 중심의 물체 link-local 좌표를 저장한다. root/질량 중심을 대신 사용하지 않는다. 부모 target의 `_obb_target_local_pos`→`_obb_live_pos_w` 추적과 같은 원리로 장애물에도 적용한다.

```math
\mathbf{c}_{i,\mathrm{local}}=R_{i,0}^{T}
(\mathbf{p}_{i,0}-\mathbf{x}_{i,0}),\qquad
\mathbf{p}_{i,t}=\mathbf{x}_{i,t}+R_{i,t}\mathbf{c}_{i,\mathrm{local}}.
```

`x,R`은 source 물체 link pose다. 중심이 link 원점과 다르면 회전만으로도 OBB 중심이 움직일 수 있으며, 이는 새 기준에 따른 비용이다. 동일 환경 env_origin은 상쇄한다. 초기 유효 OBB가 없는 장애물에는 root를 몰래 대입하지 않는다. 변위 비용 집합은 활성 non-target 중 초기 유효 가시 OBB에 대응하는 물체이며, OBB 미관측 물체 수·비율을 별도 기록한다. 접촉 비용은 여전히 모든 활성 장애물에 적용한다. 모든 활성 물체의 root 변위는 진단용으로 함께 보존하여 보상 측정 범위 밖의 간섭도 보고한다. source mapping은 노이즈·순서 변경 이후에도 실제 물체와 일치하는지 검증한다.

실제 합산 인덱스는 초기 관측의 유효 OBB slot이다. 부모 observer가 한 물체의 가시 부분을 여러 OBB로 나누면 각 중심을 따로 추적하고 비용을 합산한다. 따라서 같은 물체가 여러 가시 OBB에 대응할 때는 단일 OBB보다 비용이 커질 수 있다. 아래 비용 표는 단일 유효 OBB 기준이며 물체root 기준으로 중복 과금하지 않는다. 가림 변화에 따라 OBB slot을 실행 중 다시 분할하지 않는다.

```math
\delta_{i,t}=\|\mathbf{p}_{i,t}-\mathbf{p}_{i,0}\|_2,
\qquad D_{i,t}=\max(D_{i,t-1},\delta_{i,t}),
\qquad D_{i,0}=0.
```

물리 substep 위치를 수집할 수 있으면 `delta`는 해당 정책 step 내 최대값을 사용하여 step 사이의 왕복 이동을 보존한다. 채택한 표본 주기를 로그·평가에 명시하고, 같은 주기로 기준 정책과 비교한다.

```math
\phi(D)=\left(\frac{\max(D-\epsilon,0)}{s_D}\right)^2,
\qquad \epsilon=0.01\,\mathrm{m},\quad s_D=0.01\,\mathrm{m},
```

```math
\boxed{r_{\mathrm{disp},t}=-\lambda_D
\sum_{i\in\mathcal O}[\phi(D_{i,t})-\phi(D_{i,t-1})]}
```

### 학습 로그 기반 weight 선정

사용자의25% 언급은 계수의 규모를 정하는 참고값이다. 매 episode 보상의25%로 비용을 제한하거나, 획득 보상에 비용을 연동하거나, 실제 발생 빈도에 따라 음의 예산25%를 강제하지 않는다. 고정 weight를 선택하며 큰 피해는25%를 넘을 수 있다.

확인한 학습 실행은 `logs/TEMP/2026-11-30/inspire_sweep_prof_revision_hard_v0_3_4_ik/2026-11-29_16-32-58`이다. TensorBoard `Train/mean_reward` 최근100점(iteration11187–11286)의 평균은 **7.192147**, 마지막 값은6.752458이다. 최근 평균의25%는 **1.798037**이다. `Episode_Reward/obstacle_displacement` 최근100점 평균−0.0237636은 별도 정규화 지표이므로 episode 총비용과 직접 나누어 사용하지 않는다.

동일 checkpoint의 [Play episode 기록](../../../../outputs/hard_ik_policy_analysis_20261130/episodes.csv)을 보조 대조하면 전체2048회 평균 순보상14.155769, 양의 보상17.320753이며, 실제 호출 범위와 겹치는6–10cm의937회는 순보상11.466163, 양의 보상14.024436이다. 학습 탐색 정책·집계와 deterministic Play의 수치를 혼동하지 않는다. 새5–6cm 구간 및 새 OBB 변위 비용은 아직 재평가하지 않았다.

**초기 weight 후보를 `-1`에서 `-8`로 상향한다(`lambda_D=8`).** 계수 선정의 대표 변위는 개발상 가정으로 **1.5cm**를 사용한다. 기존1cm 허용 경계를0.5cm 초과했을 때 `phi=0.25`이므로,25% 규모에 맞춘 계산값은 `1.798037/0.25=7.192147`이며 초기 후보를8로 반올림한다. 이때−2는 학습 평균의27.8%,6–10cm Play 순보상 평균의17.4%다. 대표 변위1.5cm는 사용자가 지정한 추가 임계값이 아니며 재계산·학습 전 검증으로 타당성을 확인한다.

1cm 이하는 이전 합의대로0이며, 정확히1cm에서 불연속 사건 비용을 넣지 않는다. 1cm를 미세하게 넘는 모든 경우에 즉시25%가 부과되는 구조도 아니다. 예를 들어1.1cm는−0.08이다. 아래는 장애물 하나의 **추적 OBB 중심 최대 변위**에 대한 할인 전 총비용이다.

| 최대 변위 | 총변위 비용 |
| --- | --- |
| 1cm 이하 | 0 |
| 1.1cm | −0.08 |
| 1.5cm | −2 |
| 2cm | −8 |
| 3cm | −32 |
| 5cm | −128 |
| 10cm | −648 |

2cm에서3cm로 증가한 step에서는−24, 최초 step에3cm까지 이동했다면−32다. 천천히 이동해도 최대 변위가 같으면 할인 전 총비용은 같다. 원래 위치로 돌아와도 환급하지 않으며 기존 최대값 안에서 반복 이동해도 추가 변위 비용은 없다. 이 한계는 접촉 비용과 반복 이동 평가로 감시한다. 1cm 허용은 변위 비용 면제이며, 강한 접촉·전도·기존 물리 실패의 허용을 뜻하지 않는다.

weight8과 제곱 초과량의 조합은 큰 비산에서 매우 큰 비용을 만든다. 실제 OBB 추적 궤적에 재계산하여 최대·P95/P99 사건 비용, 보상 대비 비중, 예상 PPO return/advantage 범위를 확인한 후 학습한다. 초기 후보를 검증 없이 최종값으로 확정하지 않는다. 과거 root 기반 변위 통계를 그대로 OBB 통계라고 표기하지 않는다.25% cap이나 새 중복 비용은 추가하지 않는다.

### dt·cap·상태 수명

`obstacle_displacement`의 기존 함수와 weight−300을 교체한다. 새 함수는 `sum(delta_phi)/step_dt`를 반환하고 weight는 `-lambda_D`다. RewardManager가 dt를 한 번 곱하면 위 사건 비용이 된다. 기존 지속 변위 비용이나 추가 damage term을 병행하지 않는다. 이전 raw cap0.04는 새 단위와 호환되지 않으므로 계승하지 않는다.

정상적인 유한 물리 상태의 새 비용에는 초기안에서 임의 cap을 추가하지 않는다. 극단적 비산이 PPO를 불안정하게 만드는지 최대 step 비용·return·advantage·value loss를 측정한다. NaN/Inf를 무비용으로 취급하지 않고 기존 진단·실패 처리와 정합성을 맞춘다. 추후 clip 도입 시 총비용 수식이 바뀌므로 별도로 명시한다.

최대 변위와 이전 potential은 환경×물체 slot GPU buffer로 관리하고, 물리 step 정보 확정 후·자동 reset 전에 한 번만 갱신한다. reward 재평가나 로그 조회가 이중 소비를 일으키지 않도록 해당 step 차분을 cache한다. 부분 reset은 지정 env만 초기화하며 terminal step 비용을 reset으로 지우지 않는다. 비활성 slot과 target은 갱신·집계에서 제외한다. 에피소드 중 target이 바뀌지 않는 native task를 대상으로 하며, 연속 시퀀스의 상태 이월 규칙은 이번에 추가하지 않는다.

## 유지하는 계약

- Sweep 정밀 거리 차분, 접촉 인식, 방향 감쇠, progress +100/retreat −100을 유지한다.
- Reaching9.8, Formation0.1715, action_rate/joint_velocity 각−0.03, 다른 보상·물리 실패를 유지한다.
- 기존 XY 거리 `<=3cm`와 timeout을 사용하는 native 성공 판정 및 10초 horizon을 유지한다. 평가에는 엄격한 `<3cm`도 병기한다.
- Actor/Critic term·차원·순서·초기 시각 계약, 제어, 물성, PPO 설정을 유지한다. 새 접촉·변위 정보는 보상과 진단용이며 Actor 관측에 추가하지 않는다.
- 새로운 자세 고정, yaw 목표, 각속도 보상, Formation 감쇠, 안정2초 판정, 장애물1cm에 의한 강제 종료는 추가하지 않는다.

## 구현 위치와 순서

기존 역할별 디렉토리와 동일 계열 파일을 사용한다. 부모 및 다른 계열 공통 함수의 기본 동작을 변경하지 않는다.

| 위치 | 예정 변경 |
| --- | --- |
| `envs/prof_revision_envs.py` | 새 EnvCfg, 자식 전용 Reward/Event/Scene 조합 |
| `runtime/prof_revision.py` | 자식 runtime, substep 집계, reset/cache 관리·진단 |
| `mdp/events/prof_revision.py` 및 대응 event 함수 | 목표5–10cm 제약 |
| `assets/scenes/` 해당 계열 | 필요한 자식 전용 접촉 reporter |
| `mdp/rewards/prof_revision.py` | 같은 이름의 2개 term 교체 |
| `mdp/reward_functions/prof_revision.py` / `mdp/common/` | 비용 함수·공유 상태를 기존 책임에 맞춰 배치 |
| `agent/prof_revision_ppo_cfg.py` / `__init__.py` | Runner 실험명·새 ID 등록 |

1. 부모 전체 Manager·등록·runtime/PPO 계약을 snapshot하고 실제 접촉 집계 능력과 계산 부하를 검증한다.
2. 자식 환경 거리 제약 및 접촉·변위 계측을 구현하고, 보상을 바꾸지 않은 계측 대조로 물리 동작 동등성을 확인한다.
3. 기존 장애물2개 term을 교체하고 dt·부분 reset·terminal·cap·상태 수명을 검증한다.
4. 신구 보상을 동일5–10cm 궤적으로 재계산하고 접촉 계수 및 변위 weight8 후보를 검증한다. 학습 보상 규모와 대표 변위1.5cm의 선택, OBB 기준 비용 분포·큰 비용의 학습 안정성을 대조하고 값·이유·실측 예산을 개발 로그에 기록한다.
5. 동일 조건 실제 Play, PPO smoke 및 부모 불변성 전체 계약 대조 후 학습·평가한다.

### reset 성능·실패 복구 추가 요구

2048환경·headless에서 권장 reset/iteration5초 미만, 최소 목표10초 미만을 각각 측정한다. USD scene 생성과 최초 kernel compile을 포함한 프로세스 시작 시간은 별도로 기록한다. 전체2048동시reset, 부분reset, 자동reset이 포함된 실제PPO iteration을 구분한다.

v1은 기존5mm GPU 인증 격자와 최대8회 rank 재시도는 유지하지만, 실패 행마다2.5/1.25mm 격자로 내려가 수백 번 찾는 부모의 느린 경로는 사용하지 않는다. 다른 손 후보·command를 batch로 시도한다. 각env에 reset 시 검증된 전체 장면(배치·goal·hand pose·posture·예약 공간)을 저장하고 다음 reset에서**2round**를 소진한 행만 마지막 인증 장면으로 복구한다. 이 예외에서는 이전 장면의 물체 수·ID·안팎 손 범주도 함께 복원하므로 새로 요청했던 무작위 배치와 다를 수 있다. 물체를 삭제하거나 안전 여유를 축소하지 않는다. 재사용 비율을 `Reset/certified_scene_reuse_fraction`으로 기록한다. 최초 생성에는 cache가 없으므로 부모의 최대128round 탐색과 실패 dump를 유지하며 설정·자산 오류까지 무조건 숨기지는 않는다. 부모 환경의 경로는 바꾸지 않는다.

실제PPO에서 소수env의 잦은reset이10초 초과iteration을 만든 것을 확인하여 손 후보 재사용을 추가했다. 안팎 두 범주별2개씩, 총4개의 검증된 hand pose·3D collision boxes를 첫reset batch에서 준비하고, 새target의충돌·lane 및 새접근/밀기 hull의 shelf-transit 검사를 다시 통과한 경우에만 재사용한다. 한 후보는 최대8회 사용하고 매호출10% 확률로 신규IK를 강제해 갱신한다. 인증된 전체scene이 있는 env의 신규IK는8후보1batch로 제한하고, 미완료 시 위2round 복구를 적용한다. 최초생성은 기존8batch 탐색한도를 사용한다. 장애물 packing이 실패한 후보는 무효화해 다음round에 같은손을 반복하지 않는다. 외부20% 범주선택과 신규target/goal/장애물표집은 유지하지만 손 표본 간 시간상 상관은 추가된다. `Reset/hand_pose_reuse_fraction`을 기록한다. 새target과충돌하는 과거후보를 거부하는 회귀검사를 포함한다.

## 검증·평가 계약

### 구현 인수 검사

- 거리5cm/10cm 내외 경계, 모든 방향·가장자리 영역, 부모의6cm 이상 선반 경계까지 거리 조건 보존.
- 10cm 후보가 선반 밖인 경우 거부, 같은 방향 최대 유효 거리5cm 미만인 경우 거부, 타겟 형상·경계 여유 및 거리 조건 동시 충족. 목표 중심만 내부이고 물체 footprint가 밖인 경우도 거부.
- 초기 가시 OBB의 link-local 추적, 비영점 중심 offset과 회전, source slot 재배열, 가림·미관측 mask, 부분reset을 검증. root와 OBB 중심이 다른 사례에서 새 비용이 OBB를 따르는지 확인.
- 정지 장애물, 손·팔·target·다른 장애물·선반 접촉, 반대 방향 동시 접촉, 제외 slot, 접촉 buffer overflow/stale.
- 최대 변위 경계0/1/1.5/2/3/5cm, 복귀, 재도달, 이전 최대값 초과, 다중 장애물, 부분 reset, terminal 직전 충돌.
- 총비용이 `-lambda_D sum(phi(D_final))`와 일치하고 dt 변경·동일 path 분할 수에 대해 할인 전 비용 불변.
- reward 재조회로 비용이 사라지지 않고 terminal state와 보상이 다음 reset에서 유래하지 않음.
- 부모·자식 전체 term, 관측/action/PPO, scene/물성, 성공/실패/timeout, reset 차분을 요구 표에 일대일 대응.
- 실제 소규모 GPU reset/step/PPO 실행의 finite·센서 유효성 및2048환경 추가 메모리·step 시간 측정. CPU 검사만으로 물리 실행 성공을 보고하지 않음.

### 효과 평가

기준 정책model11250과 새 정책 모두 같은5–10cm 초기 상태 bank에서 평가한다. 같은 seed만으로 초기 상태 동등성을 가정하지 않고 배치·질량·손 자세·goal을 저장해 대조한다. 계수 조정 seed와 최종 평가 seed를 분리한다. 기존2048회 native 평가는 근거로 보존하되 거리 분포가 달라 직접 개선율의 분모로 사용하지 않는다.

주요 평가는 안전 목표 성공률, 성공 시 최종 거리, 장애물 최대 변위 `>1cm/>3cm/>5cm` 발생률·분위점·최대값, 목표 성공 및 전체 장애물 `<=1cm`인 clean success다. 이전 보고서의 `>=1cm`와 새 허용 경계의 차이를 명시한다. 장애물 간섭 발생률 분모는 장애물이 있는 episode이며 무장애물 episode는 별기한다.

추적 OBB 중심의3D 변위를 보상과 일치시키고 OBB XY 변위 및 과거 비교용root XY/3D 변위도 구분하여 저장한다. 위 주요 변위·clean success는 OBB 유효 집합 기준임을 명시하고, 모든 활성 장애물의root 기준 간섭도 별도 보고한다. 전체 접촉 load·초과량, 포화율, 무효 sample, 접촉/변위 최대 step 비용·누적 비용·음의 예산 비중, 다른 reward 전체 term, 회피·물리 실패, 반복 이동·간섭 시작 phase를 기록한다. 목표 도달 후 yaw 개선은 이 버전의 달성 조건에 포함하지 않는다.

초기 비교안은 거리만 변경한 기준, 접촉만 교체, 변위만 교체, 둘 다 교체다. 강한 비용에 의한 완전 정지를 성공으로 보지 않는다. 고정 수치 개선율을 현 단계에서 보장하지 않는다. held-out seed에서 큰 변위율과 clean success가 개선되고 목표 성공률·오차·물리 실패가 악화되지 않는지 불확실성을 포함해 판단한다.

## 미검증·다음 작업

완전한 정적 메시 접촉점 힘 취득은 현재GPU API 제약으로 미충족이며 위 대체 측정 한계를 유지한다. 장기 학습 안정성·성능 개선 효과는 단기 스모크로 입증하지 않는다. 초기 접촉 계수0.04/허용5N과 변위 계수8을 실제 구현에 사용한다. OBB 추적·계측·성능·PPO의 실제 검사 범위는 [구현 로그](../../02_implementation/logs/2026-11-30_prof_revision_hard_v0_3_4_ik_v1_implementation.md)에 남긴다. 기존 학습 로그·checkpoint는 보존한다.

근거 코드는 [EnvCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_revision_envs.py), [RewardCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/rewards/prof_revision.py), [기존 장애물 비용](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/contact_sweep_clutter_fusion.py), [Runtime](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/prof_revision.py)이다. [이번 개발 로그](../../02_implementation/logs/2026-11-30_prof_revision_hard_v0_3_4_ik_v1_spec.md).
