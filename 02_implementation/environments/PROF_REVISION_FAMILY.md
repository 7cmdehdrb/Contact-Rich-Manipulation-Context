# Prof Revision 환경 계통과 학습 기록

구성 기준일: **2026-11-30**. 현재 등록된 **Prof Revision 학습 환경 17개**를 정리한다. 상세 구현 계약은 [Prof Revision v0와 파생 환경](PROF_REVISION_V0.md)을 따른다.

- **학습 서버·마지막 보고 상태:** [5절 통합표](#5-학습-위치와-진행-현황-메모)에서만 관리한다. 최신 사용자 보고일은 **2026-11-30(KST)**이며, 행별 보고 시점을 구분한다. 원격 프로세스를 독립 확인한 결과는 아니다.
- **환경 구성:** 1절 상속·등록, 3절 버전별 차이, 4절 실험명·실행 명령을 따른다. 새 `Hard-v0_3_4-IK-v1`과 `-v2`를 포함한다.
- **성과 근거:** 사용자 보고 성공률과 별도 checkpoint 평가·구현 검증을 6절에서 구분한다. 2026-11-30 Hard-IK 평가 80.2%는 특정 checkpoint 결과다.

일반 `v0_3_3-IK-v1`과 `Hard-v0_3_4-IK-v1`은 다른 환경이다. Hard-IK-v2는 후자를 상속하며, 현재 변위 비용은 **허용 거리0·weight −1·전체 OBB 합산 에피소드 상한100**이다. [이번 정리 기록](../logs/2026-11-30_prof_revision_family_consolidation.md).

## 1. 직접 상속 관계

```mermaid
flowchart TD
    M[ManagerBasedRLEnvCfg] --> B[Prof Revision v0]
    B --> R[Reach5cm-v0: Reach 반경 5cm]
    B --> A[v0_1: 관절 종료 사건 비용]
    B --> C[v0_2: 면 선호 제거 + 관절 속도 위험 비용 + 사건 비용]
    B --> D[v0_3: 면 선호 제거 + TCP 속도 종료]
    D --> F[v0_3_1: 손가락 거리와 각도 합산만 추가]
    F --> P[v0_3_2: 거리 정밀도와 힘 영향 완화 + 보상 비율 변경]
    P --> Q[v0_3_3: 이탈 비용 -120]
    Q --> HQ[Hard-v0_3_3: 8종 타겟과 장애물 0-10]
    Q --> IK[v0_3_3-IK: 전면 연속 시작 영역]
    Q --> IK1[v0_3_3-IK-v1: 선반 안팎 EEF 시작창]
    Q --> N[v0_3_4: 비용 통합과 접촉 방향 조건 변경]
    N --> W[Hard-v0_3_4-IK: 넓은 작업영역과 손 결합 reset]
    W --> W1[Hard-v0_3_4-IK-v1: 목표 5-10cm와 장애물 보호]
    W1 --> W2[Hard-v0_3_4-IK-v2: 변위 허용 0과 weight -1, 상한 100]
    D --> H[Hard-v0_3: 긴 목표 + 장애물 0-10 + 8종 타겟]
    B --> E[v1: 손가락 거리와 각도 결합 + 관절 종료 사건 비용]
```

**Reach5cm-v0, v0_1, v0_2, v0_3, v1은 모두 v0의 직접 자식**이다. 버전 번호가 순서대로 이어져도 v0_3이 v0_2를 상속하거나 v1이 v0_1을 상속하는 구조가 아니다. 예를 들어 v0_3에는 v0_2의 margin 비용과 종료 사건 비용이 들어가지 않는다.

베이스 `ProfRevisionEnvCfg`는 Isaac Lab의 `ManagerBasedRLEnvCfg`를 직접 상속한다. Single Contact를 기능 기준으로 삼았지만 해당 EnvCfg를 Python 부모로 두지 않는다. **EnvCfg 상속과 등록된 runtime 클래스는 별개**이며 실행 클래스 대응은 아래 표를 따른다.

| 환경 | 전체 Gym task ID | EnvCfg 클래스 | 직접 부모 |
| --- | --- | --- | --- |
| v0 | `Inspire-Sweep-Prof-Revision-v0` | `ProfRevisionEnvCfg` | `ManagerBasedRLEnvCfg` |
| Reach5cm-v0 | `Inspire-Sweep-Prof-Revision-Reach5cm-v0` | `ProfRevisionReach5cmEnvCfg` | `ProfRevisionEnvCfg` |
| v0_1 | `Inspire-Sweep-Prof-Revision-v0_1` | `ProfRevisionV0_1EnvCfg` | `ProfRevisionEnvCfg` |
| v0_2 | `Inspire-Sweep-Prof-Revision-v0_2` | `ProfRevisionV0_2EnvCfg` | `ProfRevisionEnvCfg` |
| v0_3 | `Inspire-Sweep-Prof-Revision-v0_3` | `ProfRevisionV0_3EnvCfg` | `ProfRevisionEnvCfg` |
| v0_3_1 | `Inspire-Sweep-Prof-Revision-v0_3_1` | `ProfRevisionV0_3_1EnvCfg` | `ProfRevisionV0_3EnvCfg` |
| v0_3_2 | `Inspire-Sweep-Prof-Revision-v0_3_2` | `ProfRevisionV0_3_2EnvCfg` | `ProfRevisionV0_3_1EnvCfg` |
| v0_3_3 | `Inspire-Sweep-Prof-Revision-v0_3_3` | `ProfRevisionV0_3_3EnvCfg` | `ProfRevisionV0_3_2EnvCfg` |
| Hard-v0_3_3 | `Inspire-Sweep-Prof-Revision-Hard-v0_3_3` | `ProfRevisionHardV0_3_3EnvCfg` | `ProfRevisionV0_3_3EnvCfg` |
| v0_3_3-IK | `Inspire-Sweep-Prof-Revision-v0_3_3-IK` | `ProfRevisionV0_3_3IKEnvCfg` | `ProfRevisionV0_3_3EnvCfg` |
| v0_3_3-IK-v1 | `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-v0_3_3-IK-v1` | `ProfRevisionV0_3_3IKV1EnvCfg` | `ProfRevisionV0_3_3EnvCfg` |
| v0_3_4 | `Inspire-Sweep-Prof-Revision-v0_3_4` | `ProfRevisionV0_3_4EnvCfg` | `ProfRevisionV0_3_3EnvCfg` |
| Hard-v0_3_4-IK | `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK` | `ProfRevisionHardV0_3_4IKEnvCfg` | `ProfRevisionV0_3_4EnvCfg` |
| Hard-v0_3_4-IK-v1 | `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v1` | `ProfRevisionHardV0_3_4IKV1EnvCfg` | `ProfRevisionHardV0_3_4IKEnvCfg` |
| Hard-v0_3_4-IK-v2 | `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v2` | `ProfRevisionHardV0_3_4IKV2EnvCfg` | `ProfRevisionHardV0_3_4IKV1EnvCfg` |
| Hard-v0_3 | `Inspire-Sweep-Prof-Revision-Hard-v0_3` | `ProfRevisionHardV0_3EnvCfg` | `ProfRevisionV0_3EnvCfg` |
| v1 | `Inspire-Sweep-Prof-Revision-v1` | `ProfRevisionV1EnvCfg` | `ProfRevisionEnvCfg` |

`v0_3_3-IK-v1`, `Hard-v0_3_4-IK-v1`, `Hard-v0_3_4-IK-v2`는 **`inspire_sweep_baseline/` 네임스페이스를 포함한 전체 ID**로 실행한다. 일반 IK와 IK-v1은 모두 일반 v0_3_3의 직접 자식이며 서로를 상속하지 않는다. Hard-v0_3_3도 Hard-v0_3의 EnvCfg를 상속하지 않고 Hard Scene/Event를 재사용한다. `v0_3_5` 또는 `Hard-v0_3_4`라는 별도 등록은 없다.

| 대상 환경 | 등록 runtime (`inspire_sweep_baseline.runtime.prof_revision:` 뒤 클래스) | 직접 runtime 부모·역할 |
| --- | --- | --- |
| v0, Reach5cm-v0, v1, v0_1, v0_2, v0_3, Hard-v0_3, v0_3_1 | `ProfRevisionEnv` | `ManagerBasedRLEnv`; 공통 관측·접촉·종료 수명주기 |
| v0_3_2, v0_3_3, Hard-v0_3_3, v0_3_3-IK, v0_3_3-IK-v1 | `ProfRevisionV0_3_2Env` | `ProfRevisionEnv`; 정밀도 상태·추가 지표 |
| v0_3_4 | `ProfRevisionV0_3_4Env` | `ProfRevisionV0_3_2Env`; 접촉 기반 방향 판정 상태 |
| Hard-v0_3_4-IK | `ProfRevisionHardV0_3_4IKEnv` | `ProfRevisionV0_3_4Env`; reset 뒤 손 hold·현재/이전 action을 초기 손 자세와 동기화 |
| Hard-v0_3_4-IK-v1, Hard-v0_3_4-IK-v2 | `ProfRevisionHardV0_3_4IKV1Env` | `ProfRevisionHardV0_3_4IKEnv`; substep 장애물 하중·최대변위 수집, reset 및 step 비용 관리. v2도 같은 runtime 재사용 |

별도 연속 원통 시연의 `ProfRevisionSequenceEnv`는 위 17개 학습 task의 등록 runtime이 아니다. 시연 실행기의 목표·단계 전환 조건을 학습 환경의 성공·종료 조건으로 옮기지 않는다.

`Hard-v0_3`는2026-11-25 추가한 v0_3의 직접 자식이다. 목표 최소5cm·선반 경계까지, 장애물0–10개,8종 타겟을 사용하며 나머지 v0_3 구성을 상속한다. [상세 계약·실행](PROF_REVISION_V0.md#prof-revision-hard-v0_3) · [검증](../logs/2026-11-25_prof_revision_hard_v0_3_implementation.md).

`v0_3_1`는 v0_3에 손가락 거리×양방향 cos² 합산 mode만 추가한다. weight0.245 유지, 추가 관절 사건 비용 없음. Hard 과업 분포를 상속하지 않는다. [상세 계약](PROF_REVISION_V0.md#prof-revision-v0_3_1) · [검증](../logs/2026-11-25_prof_revision_v0_3_1_implementation.md).

## 2. 베이스 v0의 구성

### 과업·Scene·제어

선반 위 타겟을 목표 XY 위치까지 미는 과업이다. UR5e 팔과 Inspire 손을 사용하고, 타겟은 원통이며 활성 장애물은 최대6개다. 초기 타겟 **중심의 스폰 반경2cm**(`spawn_radius`, 물체 자체 반지름과 다름)·목표 거리6–12cm·전 방향 목표 배치와 Warp IK reset을 사용한다. 물리 객체 풀은 타겟1개+장애물 후보16개이며, 활성 장애물 수·관측16슬롯은 서로 다른 개념이다. 자산·물성·배치의 상세값은 [베이스 계약](PROF_REVISION_V0.md)에 연결한다.

| 항목 | v0 기준 |
| --- | --- |
| 기본 병렬 환경 수 | 2048 |
| 물리 주기 | 0.01초 |
| 정책 주기 | 0.02초, decimation2 |
| Episode | 10초, 최대500 policy step |
| 행동 | 팔 OSC6D + 손 normalized 위치6D, 총12D |
| 손 행동 | 0은 펼침, 1은 굽힘의 정규화 비율 |
| 목표 성공 | timeout 때 추적 가시 OBB 중심의 목표 XY 거리 <=3cm, 동시 실패 제외 |
| Curriculum | 비어 있음 |

목표 반경에 먼저 들어가도 즉시 성공 종료하지 않는다. 10초 시점의 성공 조건을 만족해야 한다.

### 관측과 네트워크

reset 때 관측 가능한 타겟·장애물 OBB를 만들고, Actor와 Critic은 그 **초기 world snapshot을 현재 EEF 좌표계로 변환한 값**을 받는다. 보상·성공 판정은 초기 가시 타겟 조각을 물체에 부착해 실시간 추적한 중심을 사용한다.

가시성은 선반 +X에서 −X를 보는 기하 규칙이다. 독립된 가시 폭이 `max(2cm, 전체 투영 폭의20%)` 이상인 조각을 채택한다. 타겟은 가장 넓은 조각1개, 장애물은 조각별 최대16슬롯이다. 물체 하나가 여러 장애물 슬롯을 차지할 수 있다.

| policy 관측 순서 | 차원 |
| --- | --- |
| 팔 관절 위치 / 속도 | 6 / 6 |
| EEF Pose | 7 |
| 손 구동 관절 위치 | 6 |
| 손가락5개 Pose | 35 |
| 초기 타겟 OBB | 10 |
| 목표 위치 | 3 |
| 이전 행동 | 12 |
| 촉각 | 17 |
| 손목 F/T | 6 |
| **합계** | **108** |

별도 obstacles 관측은 `(mask + 위치3 + 크기3 + quaternion4) ×16 =176D`다. 타겟·장애물 OBB와 손가락 Pose의 quaternion은 xyzw다. EEF Pose의 기존 wxyz 표현과 구분한다.

장애물 encoder는176→128→64→32→16이고, policy108D와 embedding16D를 합쳐 본체124D에 입력한다. Actor/Critic은 각자 독립 encoder와256→128→64 MLP를 가진다. F/T는 보상된 물리 wrench에 관측 noise를 적용하고 힘±150N·모멘트±8Nm로 clip한 뒤 정규화한다.

### 베이스 보상과 종료

아래 weight는 RewardManager 설정값이다. 일반 rate는 `weight × raw × dt`로 지급되지만, 거리 증분과 사건 함수는 `/dt`를 반환하여 실제 transition 기여에서 dt가 상쇄된다.

| 보상 term | weight | 역할 |
| --- | --- | --- |
| sweep_progress | 100 | 목표 거리 감소 × 접촉 인정 × 힘 정렬 × 면 계수 |
| sweep_retreat | −20 | 목표 거리 증가 비용 |
| reaching | 4.9 | EEF–추적 중심 거리의10cm 초과분 감소/증가 |
| contact_formation | 0.245 | 손끝5개와 OBB 간 거리 합에 따른 자세 점수 |
| arm_action_rate / hand_action_rate | 각각−0.03 | 행동 변화 비용, raw cap100 |
| arm_joint_velocity / hand_joint_velocity | 각각−0.03 | 관절 속도 L2 비용, raw cap100 |
| arm_action_limit / hand_action_limit | 각각−3 | 행동 범위 초과 비용, raw cap10 |
| shelf_collision | −0.5 | 선반 충돌 비용 |
| shelf_failure | −3 | 선반 실패 사건 비용 |
| obstacle_contact | −0.04 | free force50N 이후 장애물 접촉 비용 |
| wrench_change | −0.1 | free force change30N / moment change3Nm 이후 변화 비용 |
| object_tilt | −30 | 활성 물체 기울기 비용 |
| obstacle_displacement | −150 | 장애물 변위 비용 |

총16개다. `arm_joint_velocity`라는 이름의 **보상**과 같은 이름의 **종료 조건**은 서로 다른 Manager 항이다. v0에도 연속 관절 속도 비용은 있지만, 팔 속도 **종료 사건 비용 `arm_joint_failure`는 없다**.

접촉 인정은 최근3 policy step 중2회 이상의 유효 접촉이다. 힘 정렬은 목표 방향과 현재 접촉 힘의 정렬을 평가한다. 면 선호는 에피소드의 의도된 sweep 방향 구역을 기준으로 구역1/2 손등·구역3/4 손바닥을 선호하며, 선호1.5·반대0.7·미분류 중립1.0을 실제 접촉 하중에 따라 적용한다.

거리 단위는 m이다. 손끝–OBB 외부 거리 d_i를 사용하며 내부/표면의 거리는0이다. 베이스 Formation의 실제 step 기여는 다음과 같다.

```math
r_{\mathrm{formation}}=0.245\frac{0.05}{0.05+\sum_{i=1}^{5}d_i}\Delta t
```

베이스 실패 종료는 활성 물체 낙하/전도, 선반 실패, **팔 관절 하나라도 절대 속도 >1.0 rad/s**다. 정확히1.0은 속도 종료가 아니다. 성공과 timeout은 `time_out=True`이고, 물리 실패는 실패 종료다.

PPO는 rollout36step, gamma0.98, lambda0.95,8epochs/4mini-batches, 학습률0.001/adaptive, clip0.2, entropy0.005, 최대90000iterations,50iterations마다 저장이다. 파생 환경은 PPO 수치를 그대로 쓰고 실험명만 분리한다.

## 3. 부모 대비 버전별 변경

| 환경 | Reach 반경 | 면 선호 | Formation | 속도 실패 종료 | 새 연속 margin | 새 종료 사건 비용 | 보상 수 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v0 | 10cm | 1.5/0.7 | 거리 합,0.245 | 팔 >1rad/s | 없음 | 없음 | 16 |
| Reach5cm-v0 | **5cm** | 부모 | 부모 | 부모 | 없음 | 없음 | 16 |
| v0_1 | 부모 | 부모 | 부모 | 부모 | 없음 | **팔 종료−3** | 17 |
| v0_2 | 부모 | **모든 면1** | 부모 | 부모 | **0.8–1rad/s 제곱** | **팔 종료−3** | 18 |
| v0_3 | 부모 | **모든 면1** | 부모 | **TCP >=4m/s로 교체** | 없음 | 없음 | 16 |
| Hard-v0_3 | v0_3 | v0_3 | v0_3 | v0_3 | 없음 | 없음 | 16 |
| v0_3_1 | v0_3 | v0_3 | **손가락별 거리×각도 합,0.245** | v0_3 | 없음 | 없음 | 16 |
| v0_3_2 | v0_3_1 | v0_3_1 | **같은 식,0.1715** | v0_3_1 | 없음 | 없음 | 16 |
| v0_3_3 | 10cm | 모든 면1 | 거리×각도 합,0.1715 | TCP >=4m/s | 없음 | 없음 | 16 |
| Hard-v0_3_3 | v0_3_3 | v0_3_3 | v0_3_3 | v0_3_3 | 없음 | 없음 | 16 |
| v0_3_3-IK | v0_3_3 | v0_3_3 | v0_3_3 | v0_3_3 | 없음 | 없음 | 16 |
| v0_3_3-IK-v1 | v0_3_3 | v0_3_3 | v0_3_3 | v0_3_3 | 없음 | 없음 | 16 |
| v0_3_4 | 10cm | 모든 면1 | 거리×각도 합,0.1715 | TCP >=4m/s | 없음 | 없음 | **14** |
| Hard-v0_3_4-IK | v0_3_4 | v0_3_4 | v0_3_4 | v0_3_4 | 없음 | 없음 | **14** |
| Hard-v0_3_4-IK-v1 | v0_3_4 | v0_3_4 | v0_3_4 | v0_3_4 | 없음 | 없음 | **14** |
| Hard-v0_3_4-IK-v2 | v0_3_4 | v0_3_4 | v0_3_4 | v0_3_4 | 없음 | 없음 | **14** |
| v1 | 부모 | 부모 | **손가락별 거리×각도 합,0.3675** | 부모 | 없음 | **팔 종료−3** | 17 |

표의 “새 비용 없음”은 기존 관절 속도 L2·다른 비용까지 없다는 의미가 아니다. 초기5개 파생 환경은 표의 차이 외 관측·자산·물리·행동·reset·성공 반경·episode 길이·PPO 수치를 v0에서 상속한다. Hard-v0_3·v0_3_1의 부모는 v0_3이며, Hard만 목표 거리·활성 장애물 수·타겟 종류·배치 기하를 확장한다. v0_3_2는v0_3_1 직접 자식으로Sweep를거리 기반 힘 완화·가중 거리H로 바꾸고,weight는진행100·이탈−40·Reach9.8·Formation0.1715·장애물변위−300으로 조정한다. 장애물cap0.04는 유지한다.

### Reach5cm-v0 — 접근 허용 반경만 축소

`reach_near_radius`를0.10→0.05m로 바꾼다. Reaching 식과 weight4.9는 같다. 성공 반경3cm와 혼동하지 않는다.

### v0_1 — 팔 관절 속도 종료 사건 비용만 추가

기존 종료 flag를 읽어 실제 terminal transition에−3을 한 번 부과한다. 다른 보상과 종료 threshold는 부모와 같다.

### v0_2 — 면 중립 + 관절 속도 사전 비용 + 종료 사건 비용

Sweep의 면 계수를 모두1로 바꾸고 weight100은 유지한다. 최대 절대 팔 관절 속도 v에 대해 새 비용을 추가한다.

```math
x=\min\left(1,\max\left(0,\frac{v-0.8}{0.2}\right)\right),
\qquad r_{\mathrm{margin}}=-3x^2\Delta t
```

0.8 이하에서는 새 margin 비용0,0.9에서는−0.015/step,1.0 이상에서는−0.06/step이다(dt0.02). 팔 속도 종료 사건−3도 추가되어 종료 step에서 새 두 항 합은−3.06이다. 종료 판정은 부모대로 >1.0이며 정확히1.0에서는 종료하지 않는다.

### v0_3 — 면 중립 + TCP 선속도 종료

면 계수를1로 통일한다. 팔 관절 속도 종료를 삭제하고 **UR5e 마지막 링크 `wrist_3_link` 원점의 월드3D 선속도 크기 >=4.0m/s**로 교체한다. 손 쪽 EEF offset이나 F/T 센서 링크의 속도가 아니다. 링크 원점 속도는 COM 속도에서 위치 차이를 보정한 값이다.

성공 판정에서도 같은 step의 TCP 속도 실패를 제외한다. 별도의 TCP 종료 사건 페널티나 v0_2 margin은 없다. 기존 팔 관절 속도 L2 보상 비용과 actuator 제한은 유지한다.

### v1 — 손가락별 거리와 양방향 각도 결합

팔 속도 종료 사건−3을 추가하고 Formation만 다음으로 교체한다. n_i는 EEF 기준 지문 Normal, u_i는 같은 좌표계에서 해당 손가락 pad 원점→추적 OBB 중심 방향이다.

```math
r_{\mathrm{formation}}=0.3675\sum_{i=1}^{5}
\left[\frac{0.05}{0.05+d_i}\cos^2\theta_i\right]\Delta t,
\qquad \cos\theta_i=\frac{n_i\cdot u_i}{\|n_i\|\|u_i\|}
```

각도0°/180°에서 최대,±90°에서 최소이며 손등 방향도 허용한다. 퇴화 벡터의 각도 점수는0이다. 손가락별 곱을 **합산하며 평균화하지 않는다**. weight는 기존의1.5배지만 raw 최대가1→5이므로 최대 Formation 기여는 부모의7.5배다. 부모의 Sweep 면 선호는 그대로 남는다.

### v0_3_2 → v0_3_3 → v0_3_4 — 정밀도·비용 계승

v0_3_2는 v0_3_1의 직접 자식이다. 힘 정렬의 영향은 목표 거리3–6cm에서 smoothstep으로 전환하며, 3cm 이내에서는 힘 정렬의 영향을 없앤다. 접촉 인정은 계속 필요하다. 가중 거리 H의 민감도는 반경6cm 안에서 중심 최대2배다. 성공 반경은3cm, Reach 반경은10cm로 서로 다르다.

| 항목 | v0_3_2 | v0_3_3 및 Hard/IK/IK-v1 자식 | v0_3_4 및 Hard-v0_3_4-IK |
| --- | --- | --- | --- |
| sweep_progress / sweep_retreat weight | 100 / −40 | 100 / **−120** | 100 / **−100** |
| reaching / contact_formation weight | 9.8 / 0.1715 | 동일 | 동일 |
| obstacle_displacement weight / raw cap | −300 / 0.04 | 동일 | 동일 |
| 방향 정렬 유효 조건 | 현재 접촉·유효 관측·수평 합력 >=1N | 동일 | 현재 접촉·유효 관측 유지, **별도1N 조건 제거** |
| 행동 변화·관절 속도 비용 | 팔/손 별도4항, 각각−0.03 | 동일 | `action_rate`, `joint_velocity` **2항**, 각각−0.03 |
| 비용 cap | 팔/손 각각100 | 동일 | **그룹별100을 각각 적용 후 합산** |
| obstacle_contact 허용 힘 / weight | 50N / −0.04 | 동일 | **5N** / −0.04 |
| wrench_change 허용 변화 / weight | 30N·3Nm / −0.1 | 동일 | **5N·0.3Nm** / −0.1 |

v0_3_3의 보상 변경은 이탈 weight 하나다. v0_3_4는 통합 비용2항으로 보상 수가16→14가 되며, 팔/손 `action_limit`은 각각 유지한다. 방향은 여전히 **접촉 힘과 목표 방향의 정렬**이고 물체 이동 방향으로 교체한 것이 아니다. EnvCfg의 부모 후처리가 허용 힘을 다시 지정하므로 v0_3_4는 `super().__post_init__()` 뒤에5N·5N·0.3Nm를 재적용한다.

### Scene·목표·초기 자세 분기

아래 좌표는 선반 기준 XY이며, 최종 배치는 실제 형상·충돌·IK 유효성 검사에 제한된다. 시작창은 전체 영역에서 균일한 최종 분포를 보장한다는 뜻이 아니다.

| 환경 | 타겟 / 활성 장애물 상한 | 타겟 시작·목표 | 초기 자세·배치 차이 |
| --- | --- | --- | --- |
| 일반 v0_3_3, v0_3_4 | 원통 / 6개 | 중심 스폰 반경2cm, 목표6–12cm | 기본 Circle 배치·Warp IK, 셀5mm |
| Hard-v0_3, Hard-v0_3_3 | 8종 / 10개 | 중심 스폰 반경2cm, 목표 최소5cm~선반 내 유효 경계 | `ProfRevisionHardSceneCfg` + `ProfRevisionHardEventsCfg`, 셀1cm |
| v0_3_3-IK | 원통 / 6개 | 일반 v0_3_3 유지 | `front_area`, Y±50cm의 전면 연속 시작 영역, 실제 충돌 형상 검사 |
| v0_3_3-IK-v1 | 원통 / 6개 | 일반 v0_3_3 유지 | `shelf_area_v1`, EEF X−20~+30cm / Y±25cm |
| Hard-v0_3_4-IK | **원통 / 6개** | 실제 크기 기반 넓은 시작 영역, 목표 최소6cm~안전 경계, 고정12cm 상한 없음 | 일반 Scene 유지, `ProfRevisionWideLayout`·손/타겟/목표 결합 reset, 기본 셀5mm |
| Hard-v0_3_4-IK-v1, -v2 | 원통 / 6개 | Hard-IK 초기 영역 유지, 목표5–10cm와 선반 안전 영역의 교집합 | `ProfRevisionShortLayout`, 손 후보 재검사·재사용, 인증 장면 복구, 장애물 접촉 센서16개 |

기존 Hard의8종은 환경 생성 시 타겟 형상으로 선택하며 매 reset 타겟 종류 재추첨을 뜻하지 않는다. Hard-v0_3_3은 보상 전체를 일반 v0_3_3에서 받고 Hard의 과업 분포만 재사용한다. 두 v0_3_3 IK 분기는 Event/초기 자세만 변경하며 보상·목표·Scene·관측·제어·종료·PPO 수치를 부모에서 유지한다.

### Hard-v0_3_4-IK — 현재 코드의 넓은 작업영역 reset

- 타겟/목표 영역은 실제 타겟 bounds에 `edge_clearance=0.02m`와 `target_workspace_inset_m=0.02m`를 적용한다. 초기 타겟에만 `target_spawn_extra_inset_m=0.06m`를 추가한다. 반지름4cm 원통 예에서는 시작 X±6/Y±36cm, 목표 X±12/Y±42cm다. 실제 크기에 따라 달라지는 값이며 고정 중심 좌표 제한이 아니다.
- Event의 `initial_x_bounds`는 X−20~+30cm지만, **현재 결합 스폰의 `hand_start_candidates`는 내부 X 상한을+20cm로 제한**한다. 1mm 경계 여유 적용 뒤 내부 후보는 X−19.9~+19.9cm / Y±44.9cm, 외부 후보는 X+25.1~+49.9cm / 12≤abs(Y)≤44.9cm다. base 앞5cm 조건도 X 상한을 제한한다. `outside_fraction=0.2`로 **내부80%·외부20%를 추첨**하며, 실제 최종 손 자세는 추가 충돌·IK 검사에 제한된다.
- 기준 자세 대비 roll±10° / pitch±5° / yaw±15°, 합성 tilt≤10°다. 손 drive 범위는 코드 순서로 `((0,0.30),(0,0.55),(0,0.55),(0,0.55),(0,0.50),(0,0.15))`이며 손 자체 여유2mm를 검사한다.
- `coupled_hand_spawn=True`: 실제 손 형상·FK/IK를 먼저 확인하고 손과 밀기 경로, 초기 팔 점유공간을 장애물 금지구역에 포함한다. 손 전체의 base 앞 여유5cm, 초기 condition≤80, 관절 한계 여유0.05rad 및 선반 충돌을 검사한다. 배치 불가능 행의 타겟·목표는 같은 허용 영역에서 재추첨할 수 있으므로 최종 목표 분포에는 조건부 편향이 생길 수 있다.
- Circle 배치의 기본5mm 경로가 실패한 행은2.5mm→1.25mm 셀에서 복구한다. 기본 세분화 예산은 단계별256회지만 **결합 스폰은 처음127라운드에서8회, 마지막128번째 라운드에서256회**로 설정한다. 세분화 자체는 start/goal/count/선택ID/크기/yaw를 보존한다. 결합 스폰은 실패 행의 손을 다시 시도하고, 4라운드마다 타겟·목표를 같은 허용 영역에서 재추첨한다(최대31회). 전체 예산 소진 시 진단 dump와 오류로 종료한다.
- `target_box_debug_vis=True`는 현재 타겟 전체 bounds를 추적하는 주황색 시각 테두리다. debug 표시와 GUI/렌더링이 활성화될 때 생성하며, 충돌 형상이나 Actor의 초기 OBB 관측을 바꾸지 않는다. reset 뒤 손 hold와 이전/현재 action을 추첨된 손 자세에 맞춘다.

이 분기의 `Hard`는 넓은 작업영역을 뜻한다. 보상14항·성공3cm·TCP4m/s 종료·관측108D+176D·행동12D·10초 episode·PPO 수치는 일반 v0_3_4를 계승한다. 위 내용은 코드 확인이며 새 물리 실행·학습 성능 검증을 뜻하지 않는다.

### Hard-v0_3_4-IK-v1 → v2 — 짧은 목표와 장애물 보호

| 항목 | Hard-IK | Hard-IK-v1 | Hard-IK-v2 |
| --- | --- | --- | --- |
| 직접 EnvCfg 부모 | v0_3_4 | Hard-IK | Hard-IK-v1 |
| 목표 거리 | 최소6cm~선반 안전 경계 | 5–10cm와 안전 영역 교집합 | v1 유지 |
| 장애물 접촉 | 손–장애물 합력 | 로봇 전체·타겟·다른 장애물 접촉 하중과 정적 normal 잔차 | v1 유지 |
| 변위 대상 | 모든 활성 장애물의 물체 위치 | 초기 유효 가시 OBB 중심의 최대3D변위 | v1 유지 |
| 변위 비용 지급 | 현재 변위 제곱합에 지속 부과 | 최대변위 potential 증가분에만 부과 | v1과 같은 차액 방식 |
| 허용 거리 / 정규화 기준 | 없음 / 없음 | 1cm / 1cm | **0 / 1cm** |
| 변위 weight / 상한 | −300 / raw 거리제곱합0.04 | −8 / 없음 | **−1 / 에피소드 전체 변위비용100** |
| 단일 OBB 최대변위3cm | 유지 시간에 따라 달라짐 | 누적−32 | **누적−9** |

v1은 접촉 비용의 weight−0.04·허용5N·raw cap100을 유지하되 자중을 뺀 장애물별 하중으로 계산한다. 정적 메시 마찰 미취득·다중 정적 접촉의 상쇄 한계가 있다. 변위 비용은 초기 가시 OBB만 추적하고, 같은 물체에 여러 OBB가 있으면 각 중심 비용을 합산한다. Actor에 live 장애물 관측을 추가하지 않는다.

v1/v2는 내부·외부 각2개 손 후보를 새 장면에서 재검사해 재사용한다. 인증 장면이 있으면 신규 IK1batch·scene2round 소진 시 해당 장면으로 복구한다. 최초 생성에는 기존8batch·128round 예산을 유지한다. 후보 재사용은 최대8회·10% 신규 갱신이며 표본 간 상관이 생길 수 있다.

v2에서 $M_{j,t}$는 초기 위치로부터 OBB j의 에피소드 최대변위(m)다. 현재 수식은 다음과 같다.

```math
P_t=\min\left(\sum_j(M_{j,t}/0.01)^2,100\right),\qquad r_t=-(P_t-P_{t-1})
```

원위치 복귀 환급은 없고 상한 도달 후 추가 변위 비용은 없다. 상한은 모든 OBB 합산이며 객체마다100이 아니다. 나머지 보상·성공3cm·10초 episode·관측·제어·종료·PPO 수치는 부모에서 유지한다. [v1 구현·GPU 검증](../logs/2026-11-30_prof_revision_hard_v0_3_4_ik_v1_implementation.md) · [v2 계수·상한·검증](../logs/2026-11-30_prof_revision_hard_v0_3_4_ik_v2_implementation.md).

## 개발 의도 관계와 당시 우선순위 — 2026-11-25 이력

아래 화살표는 **문제 인식 → 실험 → 관찰 → 후속 결정**의 관계다. 코드 상속은1절을 따른다. v0_1의 관찰이 v0_2/v0_3 설계로 이어졌고,2026-11-25에는 Joint Velocity 강제 종료에서 EEF/TCP 선속도 종료로 방향을 확정했다. 초기5개 파생 환경은 v0의 직접 자식이고, Hard-v0_3·v0_3_1은 v0_3의 직접 자식이다.

```mermaid
flowchart TD
    V0["v0: Joint Termination 100% 관찰"]
    V0 --> H["초기 가설: 접근 또는 학습 자체의 문제"]
    H --> R["Reach5cm: 접근 반경 축소 테스트"]
    R --> RX["같은 우회 종료 문제 확인: 향후 사용 중단"]
    V0 --> D["원인 판단: 원하는 시점의 우회 종료 학습"]
    D --> V01["v0_1: 종료 비용으로 우회 종료 억제와 부드러운 정지 유도"]
    V01 --> C["최초 접촉 reaction → 관절 속도 증가 → 종료와 강한 비용 → 접촉 회피"]
    C --> V02["v0_2: Joint 종료 유지 + 임계값 전 연속 비용"]
    C --> V03["v0_3: 비현실적 움직임 억제 목적에 맞춰 TCP 속도로 교체"]
    C --> S["의도에 없던 손등·손바닥 선호 발견"]
    S --> V02
    S --> V03
    S --> OLD["기존 결과에서 선호를 따르지 않았다고 판단: 이전 환경 재학습 안 함"]
    V0 --> F["별도 문제: 거리 식이 의도한 손가락 자세와 불일치"]
    F --> V1["v1: 손가락별 거리 × 각도 + 누락된 종료 사건 비용"]
    V01 --> STOP01["당기는 동작이 나오지 않음: 원하는 수준 미달로 의도적 중단"]
    V02 --> STOP02["접촉 시 Joint 급증 회피: 옆 접근 → 정지 → 순간 급이동 반복, 의도적 중단"]
    STOP01 --> DECIDE["Joint Velocity 강제 종료 대신 EEF/TCP 선속도 종료로 전환 확정"]
    STOP02 --> DECIDE
    DECIDE --> KEEP["v0_3 학습 지속 및 후속 계승 기준"]
    V03 --> KEEP
    V1 --> HOLD["학습은 예상보다 양호했으나 사용자 직접 종료 / Joint 해결 우선"]
    KEEP --> HARD["Hard-v0_3: 과업 난도 상승, 기본 구성의 고난도 유효성 검증"]
    KEEP --> FINGER["v0_3_1: 손가락 자세 개선, 거리와 각도 합산만 도입"]
    HOLD -.-> FINGER
```

실선은 개발 경위·사용자 결정이며, 점선은 v1의 손가락 보상식을 재사용하는 관계다. 종료 방식의 채택은 확정된 연구 방침이다. v0_3이나 두 자식의 장기 성능·개선 정도까지 확정됐다는 의미는 아니다.

| 환경·결정 | 출발한 문제 또는 가설 | 의도와 선택 | 연결된 후속 판단 |
| --- | --- | --- | --- |
| v0 원인 조사 | Joint Termination100%, 처음에는 시작 직후 종료 문제를 의심 | 약6000iter에 직접 중단하고 원인 확인 | 시작 직후 문제가 아니라 정책이 원하는 시점에 종료를 유발한다고 판단 |
| Reach5cm-v0 | Joint 종료율이 내려가지 않는 것이 학습 실패라고 생각 | 접근 허용 반경10→5cm로 테스트 | 같은 우회 종료 문제이므로 의미 없는 조건으로 판단, 사용 중단 |
| v0_1 | 종료를 이용해 원하는 시점에 episode를 끊음 | 종료 사건 비용을 추가해 우회 종료 억제·부드러운 정지 유도 | 기존 접촉 회피·정지 관찰에 더해 당기는 동작이 나오지 않음. 원하는 수준 미달로 의도적 중단 |
| 면 선호 삭제 | 원래 없어야 할 손등·손바닥 선호 신호 발견 | 새 분기 v0_2/v0_3에서 제거 | 기존 정책이 선호를 실질적으로 따르지 않았다고 보아 이전 환경 재학습은 안 함 |
| v0_2 | v0_1의 갑작스러운 종료 비용과 접촉 회피 | 기존 Joint Termination을 유지하면서0.8rad/s부터 연속 비용 제공 | 접촉 시 Joint 급증을 피하는 옆 접근·정지·순간 급이동 반복. 원하는 수준 미달로 의도적 중단 |
| v0_3 | Joint 속도는 접촉 reaction에 민감하다는 판단 | 비현실적 움직임 방지 목적을 유지하면서 TCP 속도>=4m/s로 교체 | 이 종료 방식으로 전환 확정, 학습 지속 및 두 후속 실험의 기준으로 채택 |
| v1 | v0 거리 식이 원하는 손가락 자세를 만들지 못함 | 손가락별 거리×각도 합과 종료 사건 비용 추가 | 기존 run은 중단 유지. 손가락 보상식만 v0_3_1에서 재사용 |
| Hard-v0_3 | 쉬운 목표·적은 장애물·원통 타겟 조건에 기본 구성이 의존하는지 확인 필요 | 보상과 종료는 v0_3를 보존하고 과업 난도 확장 | 고난도 조건에서도 기본 구성이 유효한지 검증할 분기 |
| v0_3_1 | v0_3의 손가락 자세가 만족스럽지 않음 | v1의 손가락 거리·각도 합산만 도입, weight0.245 유지 | v1의 관절 사건 비용 없이 손가락 자세 변화와 과업 성능을 확인할 분기 |

v1에서 추가한 것은 누락된 **종료 사건 페널티**다. v0에도 Joint Termination 조건 자체는 이미 있었다. v0_1의 “부드러운 종료”는 우회 실패 종료 대신 감속·정지를 유도하려는 의도이며, 성공 종료 조건이나 감속 제어를 새로 추가했다는 뜻은 아니다.

**2026-11-25 당시 방침은 v0_3 학습을 지속하면서, 동일한 속도 종료 방식을 유지하는 두 자식으로 난도와 손가락 자세를 각각 검증하는 것이었다.** 기존 v1 전체를 재개하는 대신 손가락 보상식만 v0_3_1에 이식했다. v0_1·v0_2의 의도적 중단은 실패한 프로세스나 자동 종료가 아니라 사용자 판단에 따른 학습 중단이다.

사용자가 표현한 “EEF 속도 터미네이션”은 현재 계열 코드의 `tcp_linear_velocity`로 연결한다. 실제 측정점은 **`wrist_3_link` 원점의 월드3D 선속도**, 임계값은 **>=4m/s**다. 손 쪽 EEF offset 속도와는 구분한다. 이 결정으로 기존 Joint Velocity **종료 조건**을 대체하며, 기존 관절 속도 L2 **보상 비용**이나 actuator 제한을 제거한다는 뜻은 아니다.

### v0_3 계승 실험의 분리 — 당시 계획·결과 상태

아래 결과 상태는 분기 도입 당시 기록이다. Hard-v0_3과 v0_3_1의 후속 학습 성과는5절의2026-11-29 보고를 따른다.

| 분기 | 사용자 목적 | v0_3 대비 독립 변화 | 보존하는 기준 | 결과 상태 |
| --- | --- | --- | --- | --- |
| `Inspire-Sweep-Prof-Revision-Hard-v0_3` | 고난도 환경에도 기본 구성이 유효한지 확인 | 목표 최소5cm·선반 내부까지 상한 해제, 장애물0–10개, 타겟8종과 저비용 무작위 분산 배치 | 손가락 거리 보상·weight0.245를 포함한 기존 보상과 TCP 종료·관측·제어·PPO | 구현·분산 배치 수정 검증 완료, 장기 학습·평가 결과 미보고 |
| `Inspire-Sweep-Prof-Revision-v0_3_1` | 만족스럽지 않은 손가락 자세 개선 | 손가락별 거리×양방향 cos² 합산, weight0.245 유지 | 원통·목표6–12cm·장애물0–6개·TCP 종료·나머지 보상·관측·제어·PPO | 구현 검증 완료, 자세 개선·성공률 미검증 |

두 자식은 서로를 상속하지 않는다. Hard의 “기본 구성”은 기존 v0_3 보상·제어 구성을 뜻한다. 구체적인 장기 학습·평가 결과는 각 분기의 후속 기록에 남긴다.

## 4. 실행 ID와 기본 로그 이름

| 환경 | PPO experiment_name |
| --- | --- |
| v0 | `inspire_sweep_prof_revision_v0` |
| Reach5cm-v0 | `inspire_sweep_prof_revision_reach5cm_v0` |
| v0_1 | `inspire_sweep_prof_revision_v0_1` |
| v0_2 | `inspire_sweep_prof_revision_v0_2` |
| v0_3 | `inspire_sweep_prof_revision_v0_3` |
| Hard-v0_3 | `inspire_sweep_prof_revision_hard_v0_3` |
| v0_3_1 | `inspire_sweep_prof_revision_v0_3_1` |
| v0_3_2 | `inspire_sweep_prof_revision_v0_3_2` |
| v0_3_3 | `inspire_sweep_prof_revision_v0_3_3` |
| Hard-v0_3_3 | `inspire_sweep_prof_revision_hard_v0_3_3` |
| v0_3_3-IK | `inspire_sweep_prof_revision_v0_3_3_ik` |
| v0_3_3-IK-v1 | `inspire_sweep_prof_revision_v0_3_3_ik_v1` |
| v0_3_4 | `inspire_sweep_prof_revision_v0_3_4` |
| Hard-v0_3_4-IK | `inspire_sweep_prof_revision_hard_v0_3_4_ik` |
| Hard-v0_3_4-IK-v1 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v1` |
| Hard-v0_3_4-IK-v2 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v2` |
| v1 | `inspire_sweep_prof_revision_v1` |

등록된 PPO 설정 경로는 `inspire_sweep_baseline.agent.prof_revision_ppo_cfg:<클래스>`다. EnvCfg 표의 클래스 이름에서 `EnvCfg`를 `PPORunnerCfg`로 바꾸면 각 환경의 등록 PPO 클래스가 된다(예: `ProfRevisionHardV0_3_4IKPPORunnerCfg`). 모든 분기는 같은 PPO 수치를 상속하고 위 실험명만 분리한다.

`train.py`는 **실행 작업 디렉터리 기준** `logs/rsl_rl/<experiment_name>/<run>/`를 만든다. 이 이름은 서버·GPU·현재 run의 실제 위치를 뜻하지 않는다. 실제 저장 위치는 실행 옵션·복사/보관 위치에 따라 달라질 수 있으므로 아래 기록에는 사용자가 전달한 실제 경로를 적는다. workspace 루트에서 예를 들어 다음과 같이 실행한다(이번 문서 작업에서 실행하지 않음).

```bash
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Prof-Revision-v0_3 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/play.py --task Inspire-Sweep-Prof-Revision-v0_3 --checkpoint /absolute/path/to/model.pt --num_envs 1 --real-time
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-v0_3_3-IK-v1 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v2 --num_envs 2048 --headless
```

## 5. 학습 위치와 진행 현황 메모

### 서버별 환경 통합표

**최신 사용자 보고: 2026-11-30(KST).** `.30`·`.250`의 학습 전환은11-30 보고를 반영했으며, 나머지 행은11-29까지의 마지막 보고를 유지한다. “진행 중”은 해당 보고 시점의 상태이며 원격 프로세스를 직접 조회한 결과가 아니다. `.180`·`.30`·`.250`은 기존 서버 약칭이다. 실험명은4절, 전체 task ID는1절을 따른다.

| 마지막 보고 서버 | 환경 | 마지막 보고 상태 | 보고 성과·진행 | 주요 메모 |
| --- | --- | --- | --- | --- |
| **.180** | Hard-v0_3 | 가동 여부 미보고 | 약25k에서 성공률50%, 최저 거리3cm | 정확도 개선 필요 |
| .180 | Hard-v0_3_3 | 가동 여부 미보고 | 성공률·iteration 미보고 | Wrist3 급회전·반복 종료. 중요 조사 항목 |
| .180 | Hard-v0_3_4-IK | **환경 개선 후 재학습 중** | 약1k에서40% | 90%는 사용자 기대. 별도11-30 checkpoint 평가는6절 |
| .180 | v0_2 | **사용자 의도적 중단**, 재개 미보고 | 약40% | 접촉 시 관절 급증 회피: 옆 접근→정지→순간 이동 |
| .180 | v1 | **사용자 중단**, 재개 미보고 | 약25% | 예상보다 양호했으나 Joint 문제 해결 우선. 손가락 식은 v0_3_1에 재사용 |
| **.30** | v0 | **사용자 중단**, 재개 미보고 | 약6000iter 중단, 최저 거리2cm | Joint Termination100%·우회 종료 조사 |
| .30 | v0_3 | 11-25 진행 보고, 11-29 가동 여부 미보고 | 성공률 미보고 | 역방향 비용 부족으로 반복 흔들기 보상 획득 관찰 |
| .30 | v0_3_2 | 가동 여부 미보고 | 약80% | 구현 당시 미학습 기록 이후의 성과 보고 |
| .30 | v0_3_3 | 가동 여부 미보고 | 약95% | 동일 조건의 부모 대비 인과 비교 아님 |
| .30 | v0_3_4 | **기존 학습 종료·후속 환경으로 전환** (11-30) | 약96% (11-29 보고) | 충분한 성과 달성 후 추가 개선 정체. Hard-IK-v2로 환경 다양화 |
| .30 | Hard-v0_3_4-IK-v2 | **학습 진행 중** (11-30) | 성공률·iteration 미보고 | v0_3_4 이후 환경 다양화. 변위 weight−1·에피소드 비용 상한100 |
| **.250** | Reach5cm-v0 | **사용자 중단·향후 사용 안 함**, 재개 미보고 | 최저 거리2cm | v0과 같은 우회 종료 문제, 반경 변경 효과 없다고 판단 |
| .250 | v0_1 | **사용자 의도적 중단**, 재개 미보고 | 약40%→20% | 당김 부재·접촉 회피·학습 불안정 |
| .250 | v0_3_1 | 가동 여부 미보고 | 약75% | 추가 향상 가능성은 사용자 기대이며 지속 결정 미보고 |
| .250 | v0_3_3-IK | **중단**, 사유 미확인 | 약50% | 중단 이유를 다른 분기의 문제로 추정하지 않음 |
| .250 | v0_3_3-IK-v1 | **기존 학습 종료·후속 환경으로 전환** (11-30) | 약90% (11-29 보고) | 충분한 성과 달성 후 추가 개선 정체. Hard-IK-v1로 환경 다양화 |
| .250 | Hard-v0_3_4-IK-v1 | **학습 진행 중** (11-30) | 성공률·iteration 미보고 | 일반 v0_3_3-IK-v1 이후 환경 다양화. 별도의 Hard 분기 |

성공률은 사용자 보고 근사값이며 checkpoint·seed·평가 episode 수가 미제공이다. “최저 거리”는 최종 거리나 성공률로 환산하지 않는다. 과거 중단은 재개 보고 전까지 유지한다. 11-30에 진행이 확인된 사용자 보고는 **.30의 Hard-IK-v2, .250의 Hard-IK-v1**이다. `.180`의 Hard-IK는11-29의 재학습 중 보고를 유지하며11-30 상태는 미보고다.

### 원본 로그와 보관 위치

기본 출력 규칙은 `logs/rsl_rl/<experiment_name>/<run>/`다. 아래는 실제 확보한 경로나 기존 검증 기록이며, 원격 가동 상태와 별개다. 경로의 날짜는 run 시작 또는 보관 날짜로 구분한다.

| 환경·용도 | 원본 실행 위치 근거 | 확보·기록된 경로 | 확인 범위 |
| --- | --- | --- | --- |
| Hard-v0_3_4-IK 학습 run2개 | `.180` 학습 배정 보고와 [SSH 문서](../../../../docs/SSH.md)의 다운로드 명령. 각 `params/env.yaml`의 원본 `log_dir` 확인 | 원본: `/home/ssu/Desktop/Contact-Rich-Manipulation/logs/rsl_rl/inspire_sweep_prof_revision_hard_v0_3_4_ik/<run>/` | run은 `2026-11-28_20-34-51`, `2026-11-29_16-32-58`. SSH 원격 조회는 미실시 |
| 위 Hard-IK 로그의 로컬 보관본 | 사용자 지정 경로·로컬 파일 확인 | `logs/TEMP/2026-11-30/inspire_sweep_prof_revision_hard_v0_3_4_ik/<run>/` | 두 run의 TensorBoard·params 존재. `2026-11-30`은 보관 폴더 날짜 |
| Hard-IK-v1 구현 검증 | [구현 로그](../logs/2026-11-30_prof_revision_hard_v0_3_4_ik_v1_implementation.md): Win11/RTX4070 12GB | `outputs/hard_ik_v1_validation/train2048_bounded/model_11.pt` | 검증용12iteration checkpoint 기록. 장기 정책 성과 아님, 이번 파일 실재 재확인 없음 |
| Hard-IK-v1 현재 학습 | 11-30 사용자 보고: `.250` | 실험명 `inspire_sweep_prof_revision_hard_v0_3_4_ik-v1`, 실제 run 경로 미보고 | 학습 진행 중 보고. 위 Win11 구현 검증과 별도 실행 |
| Hard-IK-v2 현재 학습 | 11-30 사용자 보고: `.30` | 실험명 `inspire_sweep_prof_revision_hard_v0_3_4_ik-v2`, 실제 run 경로 미보고 | 학습 진행 중 보고. GPU·PID·checkpoint·성과 미확인 |

다른 환경의 원본 절대 경로·현재 checkpoint·GPU·PID는 미확인이다. 과거 평가에 사용한 `logs/TEMP/2026-11-24/...` 경로는6절의 평가 출처로만 보존한다.

### 갱신 규칙과 보고 이력

새 보고를 받으면 위 통합표의 해당 행을 갱신하고, 날짜·서버·상태 확인 근거와 실제 run 경로를 함께 적는다. 서버가 같아도 새 run과 재개 run을 구분한다. 이전 수치·판단은 개발 로그에 남기며, 같은 환경의 서버 표를 별도로 추가하지 않는다.

- **2026-11-24:** 초기 서버 배정 보고.
- **2026-11-25:** v0_1·v0_2 의도적 중단, 당시 v0_3 학습 지속. Joint 종료에서 TCP 종료로 전환 결정. 행동·개발 경위는6절과 개발 의도 관계에 보존.
- **2026-11-29:** 서버3대별5개, 총15개 환경 보고. [원래 병합 기록](../logs/2026-11-29_prof_revision_family_document_refresh.md).
- **2026-11-30:** Hard-IK 로컬 보관 경로 확인 후 사용자 후속 보고 반영: `.250`은 Hard-IK-v1, `.30`은 Hard-IK-v2 학습 중. 두 서버의 기존 환경은 충분한 성과 이후 개선 정체로 종료하고 환경 다양화로 전환. 원격 프로세스를 조회한 것은 아니다. 정리 전 중복표를 포함한 원문은 [백업](../history/2026-11-30_prof_revision_family/PROF_REVISION_FAMILY.md.txt)에 보존.

## 6. 학습 결과와 행동 메모

### 학습 방향 전환 — 2026-11-30 사용자 보고

`.30`에서 학습한 **일반 v0_3_4**, `.250`에서 학습한 **일반 v0_3_3-IK-v1**은 충분한 성과를 거두었으나 추가 개선이 정체되어 기존 학습을 마무리했다. 기존 설정에서 학습 시간을 더 늘리는 대신 **환경 다양화**로 학습 방향을 변경했다. 이에 따라 `.30`은 **Hard-v0_3_4-IK-v2**, `.250`은 **Hard-v0_3_4-IK-v1** 학습을 진행한다.

기존 약96%·약90%는11-29의 마지막 정량 보고이며 종료 시점의 새 측정값은 아니다. 신규 두 환경의 성공률·iteration·checkpoint는 아직 보고되지 않았다. “충분한 성과·개선 정체”는 사용자 판단으로 기록하며, 다른 초기 환경들의 중단 사유까지 바꾸지 않는다.

### 이전 사용자 관찰·우선사항 — 2026-11-29

성공률·컴퓨터·실행 상태는5절의 최신 표를 기준으로 관리한다. 다음은 기존 기록과 함께 해석할 때 구분해야 할 사항이다.

1. **Hard-v0_3_3 Wrist3 급회전·반복 종료는 반드시 해결해야 하는 중요 사항이다.** 이번 기록은 사용자 관찰이며 기존 [수치 오류·물리 급증 조사](../experiments/2026-11-27_prof_revision_hard_v0_3_3_numerical_failure.md)와 함께 추적한다. 현재 EnvCfg는 TCP 선속도 종료를 사용하므로, Wrist3 급회전 관찰을 삭제된 `arm_joint_velocity` 종료 항의 재도입으로 해석하지 않는다. 이번 run의 실제 종료 term·발생 경로는 로그 대조가 필요하며, 과거 수치 오류와 동일 사건이라고 확정하지 않는다.
2. **v0_3의 반복 흔들기 보상 획득**은 새 행동 관찰이다. 역방향 비용 부족이라는 사용자 해석을 기록하되, 이후 v0_3_2/v0_3_3/v0_3_4의 성공률 상승만으로 해당 행동이 완전히 해결됐거나 특정 weight가 원인임을 확정하지 않는다. 버전별 비용 변화는3절의 코드 비교를 따른다.
3. **Hard-v0_3 정확도와 v0_1 학습 안정성**은 별도 문제다. Hard의 약25k·50%·3cm 기록은 정확도 개선 필요를, v0_1의40%→20%는 성과 하락을 나타낸다. v0/Reach5cm의 최저 거리2cm도 기존 Termination 문제나 낮은 최종 성공률과 양립할 수 있으므로 성공 판정으로 대체하지 않는다.
4. **진행·기대·미확인을 구분한다.** Hard-v0_3_4-IK는 환경 개선 후 재학습 중이고 약1k·40%가 보고값,90%는 기대치다. v0_3_1의 추가 향상도 기대이며, v0_3_3-IK의 중단 이유는 미확인으로 남긴다. 일반 v0_3_4와 일반 IK-v1은 당시 학습 중이었으며, 위11-30 후속 보고에서 성과 정체에 따른 후속 환경 전환으로 갱신됐다.

이번 사용자 성공률과 아래 과거 checkpoint Play 평가(예: v0_3_1/model_15550의65.23%)는 평가 대상·시점·집계 조건이 다를 수 있어 병존시킨다. 새 수치로 과거 평가표를 덮어쓰거나 동일 조건의 개선폭을 계산하지 않는다. 환경 코드 변경·원인 재진단·재학습 실행은 이번 문서 갱신에 포함하지 않았다.

### 과거 사용자 보고에 따른 결과·해석·후속 결정 — 2026-11-25

아래는 **2026-11-25 당시 사용자 보고와 기존 관찰**을 요약한 표다. 수치 미보고와 당시 방침을 보존하며, 후속 성과·현재 상태는5절과 위 최신 관찰을 따른다. 구현 smoke 결과를 학습 성능으로 대체하지 않는다.

| 환경 | 관찰된 학습 결과 | 사용자 원인 해석 | 실험에 대한 판단 | 후속 결정 |
| --- | --- | --- | --- | --- |
| v0 | Joint Termination100%. 시작 직후가 아니라 정책이 원하는 시점에 종료 | 정책이 관절 속도 종료를 유발해 에피소드를 끊는 우회 행동 학습 | 목표 근처에서 계속 손실을 받는 대신 종료할 수 있는 문제가 핵심 | 약6000iter에 중단하고 원인 조사; 종료 우회부터 해결 |
| Reach5cm-v0 | 결과가 v0과 차이 없음 | v0과 같은 우회 종료 문제 | 접근 반경 변경 테스트가 문제 해결에 의미 없다고 판단 | v0과 같은 이유로 직접 중단, 향후 사용 안 함 |
| v0_1 | **당기는 동작이 나오지 않음**. 기존 보고에는 접촉 회피·물체 주변 정지와 느린 성공률 상승도 있었음 | 기존 Joint 종료·사건 비용 접근이 원하는 행동을 만들지 못했다고 판단 | **원하는 수준의 결과 미달** | **의도적 학습 중단**, v0_3 계열로 방향 전환 |
| v0_2 | **물체 접촉 시 Joint 급증**, 물체 옆 접근 → 정지 → 순간적으로 확 움직이는 패턴 반복 | Joint 급증·종료를 피하려는 패턴이라고 사용자 해석 | **원하는 수준의 결과 미달**, Joint Velocity 강제 종료 접근을 계속 사용하지 않기로 결정 | **의도적 학습 중단**, EEF/TCP 선속도 종료로 전환 확정 |
| v0_3 | 학습 지속 중. 손가락 자세는 사용자 기대에 미달 | Joint Velocity 강제 종료를 대신할 계승 기준으로 선택 | **EEF/TCP 선속도 종료 방식 채택 확정**. 장기 성능의 완전한 검증과 구분 | 원래 학습 지속, Hard-v0_3와 v0_3_1을 독립 파생 |
| Hard-v0_3 | 장기 학습 결과 미보고 | 기본 구성이 쉬운 과업에만 유효한지 확인 필요 | 난도 확장 실험 | 목표 거리·장애물·타겟 종류를 어렵게 하고 기존 구성의 유효성 확인 |
| v0_3_1 | 손가락 자세 개선 결과 미보고 | 기존 거리 합 보상만으로 만족스러운 자세가 나오지 않는다는 사용자 판단 | 손가락 보상 실험 | v0_3에 손가락 거리·각도 합산만 도입하여 변화 확인 |
| v1 | 성공률 상승, 예상보다 학습이 잘 됐다는 과거 사용자 평가. 정량 수치는 미보고 | 당시 Joint 문제를 먼저 해결할 필요가 있었음 | 기존 run 중단 상태 보존 | 손가락 식만 v0_3_1에 가져오고 관절 사건 비용은 제외 |

**공통 관찰과 결정:** 기존 결과가 손등·손바닥 선호를 실질적으로 받아들이지 않았다고 사용자 판단. 해당 신호를 제거하기 위해 과거 환경을 다시 학습하지 않고, v0_2/v0_3에서 제거한다.

**2026-11-25 확정 결정:** Joint Velocity 강제 종료 대신 EEF/TCP 선속도 종료를 사용하고 v0_3를 계승한다. v0_1·v0_2의 학습 중단 사유는 각각 당김 부재와 접촉 시 Joint 급증 회피 패턴이다. Hard-v0_3의 난도 검증과 v0_3_1의 손가락 자세 검증은 서로 다른 질문을 다룬다.

정량 결과를 추가할 때는 성공률(10초 종료 시 성공)과 목표 진입률(도중3cm 이내 진입)을 구분하고, checkpoint·평가 방식·seed·episode 수를 함께 기록한다. 기존 정량 평가 결과는 다음 절에 별도로 보존한다.

### 2026-11-30 Hard-IK checkpoint 평가

[Hard-v0_3_4-IK/model11250 평가](../experiments/2026-11-30_prof_revision_hard_v0_3_4_ik_policy_analysis.md)는8seed×64환경×4완료episode, 총2,048회에서 최종 안전 성공80.2%, 성공 시 평균 오차10.8mm를 기록했다. 장애물 존재1,748회 중1cm 이상 이동67회(3.8%)다. 11-29 사용자 보고의1k·40%와 시점·조건이 다른 평가이며, Hard-IK-v1/v2 성능으로 옮겨 적지 않는다.

### 이미 확인된 과거 평가

다음은 [2026-11-24 두 checkpoint 진단](../experiments/2026-11-24_prof_revision_stop_termination_diagnosis.md)의 기록이다. 현재 학습 현황이나 새 버전 성능을 의미하지 않는다.

| 환경·checkpoint | 평가 조건 | 성공 | 목표3cm 진입 | 팔 관절 속도 종료 |
| --- | --- | --- | --- | --- |
| v0·model_6100.pt | deterministic, seed42/43, 각64환경×3episode, 총384 | 0/384 | 330/384(85.94%) | 383/384(99.74%) |
| Reach5cm-v0·model_7950.pt | 동일 조건, 총384 | 0/384 | 347/384(90.36%) | 381/384(99.22%) |

당시 보관 경로:

- v0: `logs/TEMP/2026-11-24/inspire_sweep_prof_revision_v0/2026-11-24_00-27-46/model_6100.pt`
- Reach5cm-v0: `logs/TEMP/2026-11-24/inspire_sweep_prof_revision_reach5cm_v0/2026-11-24_01-06-28/model_7950.pt`

목표 근처 진입 후 빠른 팔 속도 종료가 관측됐다. 기존 정량 진단은 종료 이후 손실을 끊는 유인과의 일치를 확인했으며 정책 의도·학습 인과 자체를 확정하지 않았다. 이후 사용자는 이를 원하는 시점의 우회 종료로 판단했다고 보고했다. 두 기록의 증거 수준을 구분한다.

v0 중단 시점은 사용자 보고의 약6000 iter로 기록하고, 기존 평가 대상 파일명 model_6100.pt도 원래대로 보존한다. 정확한 마지막 iteration과 평가 파일의 대응은 미확인이다.2026-11-24 보고의 **물체 주변 정지·접촉 회피는 v0_1의 과거 관찰**로 보존한다.2026-11-25 추가 보고의 **옆 접근·정지·순간 급이동 반복은 v0_2의 관찰**이며, 두 기록을 혼동하지 않는다. v1 무동작으로 귀속하지 않는다.

v0_3의 별도 checkpoint Play 결과와 센서 검증 한계는 [2026-11-25 정량 보고서](../experiments/2026-11-25_prof_revision_v0_3_play_analysis.md)를 따른다. 특정 checkpoint의 평가와 현재 학습 지속 상태·종료 방식 채택 결정은 별개다.

v0_3_1/model_15550의 [2026-11-26 방향별 Play 보고서](../experiments/2026-11-26_prof_revision_v0_3_1_play_analysis.md)는512episode에서334성공(65.23%)·목표 진입 후 최종 실패157건을 확인했다. Formation 수식은 일치했으나 양의 예산46.2%·비접촉 지급22.3%로 실제 접촉 자세·최종 성공을 대신하지 않는다. 부모의 다른 checkpoint와 학습 iteration이 다르므로 자세 개선의 인과 대조나 장기 최종 평가로 해석하지 않는다.

세 체크포인트 v0_1/13850·v0_2/15200·v0_3/7650의 [장애물 변위 비용 분석](../experiments/2026-11-25_prof_revision_obstacle_displacement_analysis.md)은 학습 로그와 새 headless Play768episode를 대조했다. v0_3의 최대 변위1cm 이상·5cm 미만20건은 평균 비용−0.452/양의 보상+6.070이었고,5cm 이상5건은−10.189/+4.887이었다. 작은·짧은 이동과 큰 지속 이탈을 구분해야 하며, 해당 분석은 환경·weight를 변경하지 않은 관찰과 고정 trajectory 민감도다.

### 구현 검증과 학습 성능의 구분

아래 표는 기존 문서에 남아 있던9개 환경의 구현 당시 검증 이력과 당시 결과 상태다. 이번 문서 갱신에서는 시뮬레이션·PPO를 재실행하지 않았다. 2026-11-29에 사용자 성공률이 추가됐어도 과거 구현 검증 결과가 새 성능 검증으로 바뀌는 것은 아니다. 최신 사용자 보고는5절을 따른다.

| 환경 | 확인된 구현 검증 기록 | 장기 결과 상태 |
| --- | --- | --- |
| v0 | [관측·GPU·collection 검증](../logs/2026-11-23_prof_revision_v0_implementation.md) | 위 과거 checkpoint 평가 참고 |
| Reach5cm-v0 | 같은 기록의 반경 변경 대조, 위 Play 진단 | 위 과거 checkpoint 평가 참고 |
| v0_1 | [GPU4환경·실제 팔 종료 비용 검증](../logs/2026-11-24_prof_revision_v0_1_implementation.md) | 사용자 보고: 당김 부재·원하는 수준 미달로 의도적 중단 |
| v0_2 | [CPU61·GPU4환경·PPO1회](../logs/2026-11-24_prof_revision_v0_2_implementation.md) | 사용자 보고: 접촉 시 Joint 급증 회피 패턴·원하는 수준 미달로 의도적 중단 |
| v0_3 | [CPU62·GPU4환경·PPO1회](../logs/2026-11-24_prof_revision_v0_3_implementation.md), [별도 Play 분석](../experiments/2026-11-25_prof_revision_v0_3_play_analysis.md) | 학습 지속, 후속 계승 기준. checkpoint 평가와 장기 최종 성능을 구분 |
| Hard-v0_3 | [36개 검사·64환경 reset/step·sampler stress·PPO1회](../logs/2026-11-25_prof_revision_hard_v0_3_implementation.md) | 고난도 유효성·장기 학습 결과 미검증 |
| v0_3_1 | [32개 검사·4환경 reset/step·16환경 PPO1회](../logs/2026-11-25_prof_revision_v0_3_1_implementation.md) | 손가락 자세 개선·장기 성공률 미검증 |
| v0_3_2 | [최신 CPU·GPU·PPO 검증](../logs/2026-11-26_prof_revision_v0_3_2_implementation.md) | 정밀 정착·장기 성공률 개선 미검증 |
| v1 | [CPU58·GPU4환경·PPO1회](../logs/2026-11-24_prof_revision_v1_implementation.md) | 사용자 보고: 예상보다 양호한 학습, Joint 문제 우선 해결을 위해 직접 종료 |

새 환경의 검증 상태는 다음과 같다.

| 환경 | 구현 검증 | 정책 성능·현재 가동 여부 |
| --- | --- | --- |
| Hard-v0_3_4-IK-v1 | [CPU61개·2048 reset/복구·PPO12iteration](../logs/2026-11-30_prof_revision_hard_v0_3_4_ik_v1_implementation.md). iteration7.63–9.34초 | 11-30 사용자 보고로 학습 진행 확인(위5절). 새 정책 성과·개선 정도 미보고 |
| Hard-v0_3_4-IK-v2 | [현재weight−1·상한100의 CPU65개 검사](../logs/2026-11-30_prof_revision_hard_v0_3_4_ik_v2_implementation.md) | 구현 당시 GPU/PPO 미검증. 이후11-30 사용자 학습 진행 보고(위5절), 로그 독립 검증·장기 성과 미보고 |

CPU 개수는 해당 구현 당시 수행한 검증 묶음이다. 테스트 수·짧은 PPO 성공은 정책의 과업 성공률이 아니다. v0_3의 TCP4m/s 경계 검증은 sampled velocity 주입이며 실제4m/s 궤적 재현과 구분한다.

### run별 상세 메모 템플릿

아래 블록을 복제해 날짜순으로 누적한다.

```text
기록일(KST) / 작성자:
환경 Task ID / run 별칭:
코드 commit / 미커밋 diff 보관 위치:
서버·GPU / 작업 디렉터리 / 세션·PID:
실행 명령 / seed / num_envs:
학습 시작·종료 / 재개 이력 / 현재 상태 확인 시각:
원본 로그 / 보관 경로 / checkpoint:
평가 방식(deterministic/stochastic) / seed / episode 수:
성공률 / 목표 진입률 / 최종 목표 거리 / episode 길이:
종료 원인별 비율(팔 속도 또는 TCP 속도·선반·낙하/전도·timeout):
Sweep·retreat·Formation·속도 L2·margin·사건 비용:
목표 밖 정체 / 목표 근처 감속·정지 / 손가락 자세 관찰:
비교 대상 / 동일하게 맞춘 조건 / 차이와 한계:
결론 / 다음 실험:
영상·원시 데이터·보고서 링크:
```

## 7. 코드와 관리 위치

현재 구성의 근거는 다음 실제 파일이다. 세부 구현 설명은 [베이스·파생 계약](PROF_REVISION_V0.md)에서 관리하고, 이 문서는 상속 비교와 학습 기록의 진입점으로 사용한다.

- [환경 상속](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_revision_envs.py)
- [Gym 등록·entry point](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/__init__.py)
- [실행 클래스](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/prof_revision.py)
- [Scene 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/scenes/prof_revision.py)
- [Event·reset 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/events/prof_revision.py)
- [reset 실행·OBB snapshot](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/prof_revision.py)
- [배치·작업영역·세분화 복구](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_layout.py)
- [충돌 검사·결합 손 초기화](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_initial_pose.py)
- [정밀도·접촉 방향 상태](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py)
- [타겟 시각 테두리](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/command_functions/revision.py)
- [보상 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/rewards/prof_revision.py)
- [종료 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/terminations/prof_revision.py)
- [PPO 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/prof_revision_ppo_cfg.py)
