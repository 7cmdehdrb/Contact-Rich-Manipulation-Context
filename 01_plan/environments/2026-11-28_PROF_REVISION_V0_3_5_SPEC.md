# Prof Revision Hard-v0_3_4-IK 개발 명세 — 넓은 물체·목표 영역과 IK 시작 분포

2026-11-29 최신 후속: 손 시작의 내부/외부 혼합을 **80:20**으로 변경했다. 타겟 전체 실제 bounds에 주황색 시각용 Bounding Box를 추가하며 관측·보상·충돌에는 사용하지 않는다. 초기30상태(내부24/외부6)를 사선·Top View로 촬영했다. [현행 구현·검증·사진](../../02_implementation/logs/2026-11-29_prof_revision_hard_v0_3_4_ik_hand_aware_spawn.md).

2026-11-29 현행 랜덤화: 실제 선택한손·타겟·목표의convex hull에손형상을더해장애물금지구역을설정한다. 내부/고정외부 시작창을혼합하고손전체의베이스앞경계와특이점근접도를검사한다. 인구는유지하며불가능한조합만타겟·목표까지재추첨한다. 아래초기설계중고정앞접근예약/기존EEF창은이후속으로대체됐다. [정확한현행계약·검증](../../02_implementation/logs/2026-11-29_prof_revision_hard_v0_3_4_ik_hand_aware_spawn.md).

2026-11-29 후속: 기본5mm 실패행만2.5mm→1.25mm 인증셀에서각최대256회 재배치한다. 목표·개수·선택ID·크기·yaw·여유를보존하며 소진시재현자료를저장한다. [후속 구현·검증](../../02_implementation/logs/2026-11-29_prof_revision_hard_v0_3_4_ik_adaptive_reset.md).

2026-11-28. 사용자 요청은 IK-v1의 다양한 손 시작 위치, v0_3_4의 보상, 선반의 대부분을 사용하는 물체/목표 랜덤화를 결합하는 것이다. 후속 답변으로 목표 거리는 **최소 6cm, 인위적인 최대 거리 제한 없음, 선반 안전 영역 경계까지**로 확정했다. 후속 구현 요청에서 코드명은 **Hard-v0_3_4-IK**로 확정했다. 구현·검증 결과는 [구현 기록](../../02_implementation/logs/2026-11-28_prof_revision_hard_v0_3_4_ik_implementation.md)을 따른다.

전체 Gym ID는 `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK`, 실험명은 `inspire_sweep_prof_revision_hard_v0_3_4_ik`다. 초기 제안명 v0_3_5를 대체하며 문서 파일명은 기존 링크 보존을 위해 유지한다. 추가 축소 여유 2cm와 IK 좌우 후보 ±45cm를 구현값으로 사용한다.

추가 요청으로 **IK 손 방향과 손가락 굽힘도 랜덤화**한다. 종료 시 손이 roll 방향으로 기울고 손가락 자세가 다양했다는 사용자 관찰을 반영한다. 아래 각도·굽힘 범위는 구현 후 충돌/도달성 검증을 거칠 초기 제안이며, 과거 종료 자세의 통계에서 추정한 값은 아니다.

## 1. 목적과 판단 근거

기존 v0_3_4와 v0_3_3-IK-v1은 목표 물체 root XY를 선반 중앙 반경 2cm에서 뽑는다. 목표는 그 위치에서 6–12cm 떨어져 있으므로 물체가 선반의 다양한 위치에 있을 때의 경험이 제한된다. IK-v1의 손 시작 후보는 shelf X [−.20,+.30]m, Y [−.25,+.25]m다.

앞선 연속 시연은 3개 구성에서 1/3 성공했고, 2개 구성에서도 IK-v1 시작 자세에서 1/2 성공했다. 일반 환경의 손 시작 분포를 적용한 2개 시연 1회는 2/2 성공했다. 이는 위치·시작 자세 분포 차이가 영향을 줄 가능성을 뒷받침하지만, **3개 실패의 원인을 경험 부족 하나로 확정하지 않는다.** 접촉 중 손 자세, 다른 물체의 이동, 목표 전환 후 상태도 영향을 줄 수 있다. [시연 조건과 원시 결과](../../02_implementation/logs/2026-11-28_three_cylinder_sequence.md).

이번 환경은 넓은 위치와 긴 이동을 경험시키는 단일 타겟 학습 환경이다. 연속 타겟 교체 학습을 추가하는 것은 현재 범위에 포함하지 않는다. 위치 일반화와 실제 3단계 성공은 별도 평가한다.

## 2. 상속과 실행 계약

| 구성 | 설계 |
| --- | --- |
| EnvCfg | `ProfRevisionHardV0_3_4IKEnvCfg(ProfRevisionV0_3_4EnvCfg)` |
| Runtime | `ProfRevisionHardV0_3_4IKEnv(ProfRevisionV0_3_4Env)`; 부모 보상 상태/step을 유지하고 reset 후 손 제어 상태 동기화만 추가 |
| Reward | `ProfRevisionV0_3_4RewardsCfg` 그대로 상속 |
| Event | 새 자식 Event에서 IK-v1 reset 설정과 확장 layout을 연결 |
| Layout | `ProfRevisionWideLayout(CircleResetLayout)`; 넓은 목표 생성·경로/시작 접근 공간 예약·같은 장면의 제한된 배치 재시도 |
| PPO | `ProfRevisionHardV0_3_4IKPPORunnerCfg(ProfRevisionV0_3_4PPORunnerCfg)`; 실험명만 변경 |
| Gym ID | `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK` |

**Reward Cfg만 가져오는 것으로는 부족하다.** v0_3_4 runtime의 `ProfRevisionContactAlignedState`가 힘 방향 판정에서 별도 1N 조건을 제거한다. 기존 IK-v1 runtime을 그대로 등록하면 이 동작이 누락된다. 또한 v0_3_4 EnvCfg의 `__post_init__`까지 거쳐야 접촉 5N·손목 변화 5N/0.3Nm가 최종 설정에 남는다.

| 항목 | 유지되는 계약 |
| --- | --- |
| 물체 | 원통 타겟 1개, 기존 scale/물성/고정 yaw, 17-body pool |
| 장애물 | 기존 요청 수 0–6개, 기존 종류·배치·관측 규칙 |
| 관측 | policy 108D + obstacles 176D; actor/critic 동일 그룹, 기존 term 순서·frame·noise |
| 시각 정보 | reset 때의 관측 OBB를 유지; 매 step 실제 물체 위치를 actor에 새로 제공하지 않음 |
| 행동 | 12D, 기존 팔 OSC 및 손 정규화 관절 제어 |
| 주기 | physics dt .01s, policy dt .02s |
| 성공 | timeout에서 XY 오차 ≤3cm, 부모의 물리 실패 배제 규칙 |
| 종료 | 10초 timeout, 물체 낙하/전도·선반 실패·TCP 속도 4m/s 조건 |
| Curriculum | 부모와 같이 비활성; 임의의 축소 영역 warmup 추가 없음 |
| 학습 | `scripts/train.py`, PPO 하이퍼파라미터/모델 구조 동일 |

## 3. 좌표와 물체 시작 영역

선반 local XY 기준: X는 앞뒤, +X가 로봇 쪽, −X가 선반 안쪽이다. 로봇에서 보았을 때 왼쪽은 −Y, 오른쪽은 +Y다. 그림은 가로축 Y, 세로축 X이며 위쪽이 −X, 아래쪽이 +X다. 선반 물리 작업 영역은 X±.20m, Y±.50m다. EEF 위치와 물체 root/OBB 중심을 혼동하지 않는다.

물체의 실제 cooked bounds를 초기 yaw −π/2로 회전해 root 기준 XY 최소/최대 footprint `b_min`, `b_max`를 계산한다. 선반 반폭을 `S=(.20,.50)`, 기존 가장자리 여유를 `e=.02m`, 추가 축소 여유를 `m=.02m`로 둔다.

```math
L_{safe}=-S+e-b_{min},\qquad U_{safe}=S-e-b_{max}
```

```math
L=L_{safe}+m,\qquad U=U_{safe}-m,\qquad D=[L_x,U_x]\times[L_y,U_y]
```

2026-11-28 후속 수정: 선반 끝의 물체를 밀기 위해 손이 바깥으로 나가야 하는 초기 배치를 줄인다. 목표 영역 D는 유지하고, 초기 물체에만 각 변 6cm의 여유를 추가한다.

```math
L_{spawn}=L+0.06,\qquad U_{spawn}=U-0.06,\qquad D_{spawn}=[L_{spawn,x},U_{spawn,x}]\times[L_{spawn,y},U_{spawn,y}]
```

물체 root 시작점은 `p ~ Uniform(D_spawn)`로 면적 균등 표본화한다. 원형/격자 중심 선택 또는 경계로 clamp하는 방식으로 대체하지 않는다. 물체 크기는 유지하고 초기 중심 영역만 줄인다. 축소 후 영역이 비면 설정 오류로 중단한다.

| 기준 원통 반지름 4cm | X 범위 | Y 범위 |
| --- | --- | --- |
| 선반 | −20~+20cm | −50~+50cm |
| footprint + 기존 2cm 여유 반영 | −14~+14cm | −44~+44cm |
| 추가 2cm 축소한 목표 영역 D (유지) | −12~+12cm | −42~+42cm |
| 초기 물체 전용 6cm 추가 축소 D_spawn | **−6~+6cm** | **−36~+36cm** |

이 수치는 설명용 기준 크기다. scale .9–1.1에 따른 실제 반지름 3.6–4.4cm이면 목표 D의 X 반폭은 12.4–11.6cm, Y 반폭은 42.4–41.6cm다. 초기 D_spawn은 각각 6.4–5.6cm, 36.4–35.6cm다. 실제 footprint에 따라 계산하며 비대칭 footprint의 경우 root 영역도 비대칭일 수 있다. 초기 물체 표면과 선반 테두리 사이의 최소 간격은 기존 4cm에서 10cm로 증가한다. 기존 시각화는 후속 축소 전의 시작 영역을 나타내므로 최신 초기 영역은 이 절의 수치·식을 따른다.

## 4. 목표점 — 최소 6cm, 경계까지

목표 root XY는 기존 안전 영역 D 안에 유지한다. 초기 영역 D_spawn은 D의 부분집합이다. 여기서 '선반 경계까지'는 물체 크기와 위 여유를 적용한 경계까지라는 뜻이다. 물체 일부가 선반 밖에 걸치도록 목표를 설정하지 않는다. 시작/목표가 같은 볼록 사각형 D 안에 있으므로 초기 yaw 기준 직선 이동 구간의 footprint도 선반 안에 있다. 실제 정책이 회전·이탈하는 경우까지 보장하는 조건은 아니다.

시작점 p를 먼저 고정하고, 최소 거리 `d_min=.06m`를 만족하는 방향만 모은다.

```math
u(\theta)=(\cos\theta,\sin\theta),\qquad
\Theta(p)=\{\theta\in[0,2\pi):p+d_{min}u(\theta)\in D\}
```

```math
\theta\sim Uniform(\Theta(p)),\qquad
d_{max}(p,\theta)=\sup\{d\geq0:p+du(\theta)\in D\}
```

```math
d\sim Uniform([.06,d_{max}]),\qquad g=p+du(\theta)
```

`max_goal_distance=None`; 기존 .12m 상한 제거. 기준 원통에서 축소한 시작 영역과 기존 목표 영역 사이의 최대 거리는 약 .8005m이며, 각 시작점·방향에 따라 ray 경계 거리가 달라진다. 인위적인 거리 상한은 추가하지 않는다. 목표점 g의 면적 분포는 균등하지 않으며, **허용 방향 균등 + 해당 ray의 거리 균등**이다. 기본 초기 영역은 목표 경계에서 최소 6cm 떨어져 있으므로 모든 방향을 허용한다. 좌/우·앞/뒤 고정 비율이나 제외 각도는 추가하지 않는다.

구현은 6cm 원과 D의 네 변이 만나는 각도로 허용 구간을 분할한다. 경계각은 최대 8개이며, 정렬한 각 구간의 중점을 검사하여 유효 구간을 찾고 구간 길이에 비례해 하나를 선택한다. 그 안에서 각도를 뽑는다. 분모 0인 ray 성분은 무한대로 처리하고 양의 경계 거리 중 최소를 쓴다. `d_max<.06`인 각도를 뽑은 후 거리 음수화나 목표 clamp로 보정하지 않는다. 유효 각도 집합이 빈 경우 설정 오류로 중단한다. 목표를 뽑기 위해 물체 위치를 다시 뽑지 않는다.

샘플러는 신규 layout의 `sample_commands`에서 구현한다. 부모의 `sample_commands`는 원형 영역과 유한 상한을 가정하므로 변경 없이 호출할 수 없다. 기존 `spawn_radius=.02`는 새 환경에서 의미 없는 활성 설정으로 남기지 않도록 자식 reset의 설정 계약을 명시하고 직사각형 모드만 사용한다. 추가 여유는 새 EnvCfg의 `target_workspace_inset_m=.02`에서 layout으로 전달한다. 기존 Event 호출 형식과 다른 환경의 기본 인자는 보존한다.

## 5. 손 시작 위치·방향·굽힘 — IK-v1 확장

초기 물체 전용 여유는 `target_spawn_extra_inset_m=.06`으로 별도 전달한다. `target_workspace_inset_m=.02`는 기존 목표 영역을 유지한다. 두 설정을 합쳐 목표까지 축소하지 않는다.

| 항목 | IK-v1 현재 | 신규 제안 |
| --- | --- | --- |
| 모드 | shelf_area_v1 | 동일 |
| EEF 후보 X | −20~+30cm | 동일 |
| EEF 후보 Y | −25~+25cm | **−45~+45cm** |
| 높이 | 부모 reset 기준 +기존 offset/jitter | 동일: height_offset .01, height_jitter .02m |
| 손 방향 | 부모 default | 기본 방향 기준 roll/pitch/yaw 변화, 5.1절 |
| 손가락 초기 자세 | 부모 default | 6개 구동 관절에서 굽힘 표본화, 5.2절 |

후속 축소 후 기준 타겟 시작 영역은 Y±36cm, 목표 영역은 Y±42cm다. 손 후보 Y±45cm는 유지한다. X +20~+30cm는 선반 앞 바깥쪽, X −20~+20cm는 선반 안쪽 후보다. 위치·방향·손가락 상태를 하나의 후보로 검사하고, 선택한 조합 그대로 초기화한다.

후보와 실제 선택 자세를 구분한다. XY 사각형은 **EEF 후보 영역**이지 로봇 전체의 무충돌·도달 가능 영역이 아니다. 기존 1mm 내부 여유, IK 위치/자세 오차·관절 제한·품질 검사, 전체 링크 충돌 검사, 손/팔과 목표 이동 구간의 겹침 제외를 유지한다. 선택된 실제 위치 분포는 이러한 조건 때문에 면적 균등일 수 없다.

IK-v1 방식의 24개 XY 후보 중 허용 후보 4개 + 기존 후보 2개를 검사한다. 실패 행에 8개 recovery 후보, 이후 동일 창의 9×9×3 격자(최대 3×81개 batch)를 사용한다. 기존 후보를 창 안으로 옮기는 fallback 동작도 부모와 동일하게 기록한다. 최대 후보 예산은 행당 257개이고, 무제한 재시도나 GPU 실패 행의 CPU IK 우회는 도입하지 않는다. 경계 clamp와 recovery가 실제 선택 분포에 만드는 집중은 별도 측정한다.

길어진 목표 이동 구간은 기존 lane exclusion도 길게 만든다. 목표 시작점·끝점, 활성 장애물 전체를 고정한 상태로 IK를 평가한다. 후보 소진 시 목표를 짧게 바꾸거나 장애물을 지워서 통과시키지 않고 재현 자료를 저장한다.

### 5.1. 손 방향과 tilt 제한

roll이라는 이름을 EEF의 임의 축이나 팔 관절 하나의 각도에 바로 대응시키지 않는다. 기본 열린 손의 FK에서 손목→중지 방향을 손 기준 X, 손바닥 법선을 Z, 오른손 좌표계를 이루는 방향을 Y로 정의한다. 이 기준과 IK EEF 사이의 고정 회전 C를 자산에서 확인하여 캐시한다. 손가락을 접을 때마다 기준축을 다시 만들지 않는다.

| 변화 | 초기 제안 범위 | 정의 |
| --- | ---: | --- |
| roll | −10°~+10° | 손의 길이 방향 X축 주위 비틀림 |
| pitch | −5°~+5° | 손 기준 Y축 주위, 손끝을 들거나 내리는 변화 |
| yaw | −15°~+15° | 선반 법선 Z축 주위 방향 변화 |
| 합성 tilt | 최대 10° | yaw를 제외한 손바닥 법선의 기본 자세 대비 변화 |

선반 좌표에서 기본 EEF 회전을 $R_{SE,0}$, 손 기준에서 EEF 기준으로의 고정 회전을 C라 하면, 후보 방향은 다음과 같다. 행렬/쿼터니언 곱의 순서와 frame 변환을 구현 테스트에서 고정한다.

```math
R_{SE}=R_{Z,shelf}(\psi)R_{SE,0}C R_Y(\theta)R_X(\phi)C^T
```

roll을 먼저, pitch를 다음, 선반 yaw를 마지막에 적용한다. 기본 방향을 무시하고 절대 Euler 각을 위 범위로 설정하지 않는다. roll/pitch 직사각형에서 균등 제안한 뒤 합성 tilt 조건을 만족하는 후보만 사용한다. tilt는 $\arccos(\cos\theta\cos\phi)$로 검산할 수 있으며 두 회전의 합성을 검사한다. 범위를 벗어난 각을 clamp하지 않는다. 제한은 기본 자세 대비 변화량이고, 선반에 대한 절대 안전 각도를 보장하지 않는다.

**roll도 손가락 일부를 선반 쪽으로 내릴 수 있다.** 각도 제한만으로 승인하지 않는다. 후보의 실제 굽힘을 포함한 모든 로봇 링크의 FK/충돌 형상으로 선반 상판·측벽·물체와의 간격을 검사한다. 기존 외부 충돌 여유 3mm와 이동 구간 제외를 유지한다. 원래의 높이 후보를 사용하고, 충돌을 통과시키려고 손을 임의로 들어 올리거나 형상을 축소하지 않는다. 기존 IK 자세 오차 허용값은 유지하되 비교 대상 쿼터니언은 후보 방향으로 바꾼다. 기본 방향과의 오차를 검사하면 랜덤 후보를 잘못 탈락시키게 된다.

### 5.2. 손가락 굽힘과 엄지 대립

**추가 사용자 조건(아래 제안 범위보다 우선):** 손가락 랜덤화 여부와 범위는 실제 손 구조·관절 연동·굽힘에 따른 형상을 파악한 뒤 정한다. 열린 상태에서 0~30% 수준의 작은 변화에 그친다면 계산 시간을 늘려가며 추가할 필요가 없으므로 도입하지 않는다. 아래 비율을 확정값으로 구현하지 말고, 의미 있는 접힘 자세의 다양성을 제공하는지와 추가 계산 비용을 고려하여 적절한 범위를 설정한다. 엄지 대립에 따른 손가락 겹침 주의 조건은 유지한다. 이 조건은 손가락 굽힘 랜덤화에 적용하며, 손 방향 랜덤화 요청은 유지한다.

기존 action과 같은 **6개 독립 구동 좌표**에서 표본화한다. $u=0$은 열린 손, $u=1$은 각 구동 관절의 URDF 상한이다. 12개 실제 관절을 독립적으로 뽑지 않고 기존 mimic 매핑/비율을 그대로 적용한다.

| 구동 관절 | 초기 u 범위 | 해당 구동 관절 각도 |
| --- | ---: | ---: |
| 검지·중지·약지 각각 | 0~0.55 | 0~45.32° |
| 소지 | 0~0.50 | 0~41.20° |
| 엄지 굽힘 `thumb_2_joint` | 0~0.30 | 0~10.08° |
| 엄지 대립 `thumb_1_joint` | 0~0.15 | 0~10.00° |

구현 전 실제 USD에서 추출한 관절 frame과 mimic 비율로 FK를 확인했다. 네 손가락 구동 30%에서 열린 자세 대비 말단 센서 원점이 약51–63mm, 50%에서 약80–99mm 이동한다. 작은 자세 잡음에 그치지 않는 변화이므로 위 범위를 채택했다. 70% 이상의 넓은 제안은 보수적인 손 자체 충돌 검사에서 대부분 거부되어 채택하지 않았다. 엄지는 구조와 간격 때문에 좁게 유지한다. 초기 표의 네 손가락50%/엄지 대립10%는 위 구현값으로 대체한다.

후보 생성 시 여섯 값을 각각 균등 표본화한다. 손가락별 굽힘을 허용하여 모두 같은 각도로만 접히지 않게 한다. 엄지 대립은 특히 좁게 시작한다. 표의 값은 구동 관절 기준이며 follower의 각도는 mimic 비율로 달라진다. 자산의 `inspire_left_*` 이름은 현재 사용 중인 손의 기존 이름을 따른다. 이름만 보고 다른 손으로 교체하지 않는다.

기존 `RobotCollisionModel.clear_boxes`는 로봇 대 선반/물체만 검사하고, 로봇 자산은 `enabled_self_collisions=False`다. 새 환경의 reset 후보 검사에 손가락 간 및 손가락-손바닥/손목 겹침 검사를 추가했다. 링크별 충돌 형상을 캐시하고 AABB broad phase 이후 15축 OBB 분리축 검사를 batch로 수행한다. 비인접 링크 여유는 2mm다. 고정 연결된 촉각 링크는 지지 관절의 rigid segment로 묶고, 동일 segment와 직접 관절 연결부를 제외한다. 엄지의 2축 기부는 palm과 `thumb_2`의 장착 부위가 열린 자산에서도 겹치므로 해당 기부 pair만 명시적으로 제외한다. 원위부 `thumb_3/4` 대 palm, 엄지 대 검지/중지 등 다른 손가락 pair는 제외하지 않는다. 열린 기본 자세 통과와 과도한 닫힘의 거부를 검사한다. 충돌 형상 OBB의 보수성으로 인한 거부는 별도로 계수한다.

엄지 대립 상한만 통과했다고 승인하지 않으며, 엄지 굽힘·다른 손가락 굽힘과 결합한 FK 결과를 검사한다. 겹치는 후보는 버리고, 물리 시뮬레이션으로 벌어지기를 기다리는 방식은 사용하지 않는다. 학습 중 PhysX 자체 충돌을 새로 활성화하는 것은 이번 변경에 포함하지 않는다. 따라서 이 검사는 **초기 상태의 겹침 방지**이며, 실행 중 모든 자세의 자체 충돌 방지를 보장하지 않는다.

### 5.3. 후보 예산·재현성·제어 상태

기존 최대 257개 위치 후보 각각에 방향/굽힘 조합 하나를 배정한다. 위치×방향×굽힘의 Cartesian 곱으로 IK 횟수를 늘리지 않는다. 일반 후보와 recovery/격자 모두 같은 랜덤화와 검사를 적용하고, 각도/자체 충돌 탈락 후보도 예산에 포함한다. 가능한 자체 충돌/tilt 검사는 팔 IK 전에 수행한다. 추가 거부 때문에 실제 reset 비용이 증가할 수 있으므로 기존 예산이 곧 기존 실행 시간이라는 주장은 하지 않는다. 무제한 재표본화나 기본 열린 자세로의 무기록 대체는 금지한다.

후보별 위치·EEF 쿼터니언·6구동값·12관절값을 함께 보관한다. recovery가 선택한 위치와 다른 후보의 손 방향/관절값을 조합하지 않는다. 환경별 seed와 부분 reset을 재현 가능하게 처리하며, 원래 환경에서 기능을 끄면 기존 후보/동작을 유지한다.

현재 손 action term의 `reset()`은 목표를 0으로 만들고 부모 runtime도 손 action/previous-action을 0으로 초기화한다. 따라서 물리 관절 위치만 변경하면 첫 제어 적용에서 열린 손으로 움직일 수 있다. 자식 runtime의 부모 reset 완료 후, 선택한 관절값으로 실제 위치·속도(0), actuator 위치 목표, term의 raw/processed/12관절 target, action manager의 손 current/previous action을 동기화한다. raw/current/previous는 정규화 u, processed/관절 목표는 rad 단위를 사용한다. 보상·속도 이력도 선택된 실제 초기 상태 기준인지 대조한다. 이전 episode의 값은 남기지 않는다.

정책을 적용하지 않고 초기 hold 명령을 반복하는 검증에서 손이 자동으로 펴지는 현상이 없어야 한다. 이후 정책이 다른 명령을 낼 때의 action-rate 비용은 부모 수식을 그대로 따른다. reset 동기화는 자식에 한정하며, 기존 연속 시연의 단계 전환에는 reset이나 명령 동기화를 추가하지 않는다.

## 6. 장애물과 reset 순서

0–6개 요청 수, 고정 pool, 기존 원형 외접 영역의 상호/벽 여유를 유지한다. Hard의 0–10개·8종 타겟 변경은 이번 환경에 포함하지 않는다.

**실제 구현 중 드러난 제약과 사용자 결정:** 기존 RED는 목표 구간 전체를 로봇 앞쪽까지 extrude한 넓은 영역이다. 이를 긴 경로에 그대로 적용한 첫 seed42/64환경 reset에서 6개 장애물 배치가 실패했다. 사용자는 실제 밀기 경로와 시작 접근 공간을 유지하면서 과도한 예약 영역을 줄이는 안을 선택했다. 자식 layout에서 예약 영역을 다음 두 선분의 합집합으로 변경한다. p/g는 타겟의 실제 중심 offset을 반영한 좌표다.

```math
\Gamma=[p,g]\cup[p,(0.20,p_y)]
```

각 장애물 원의 중심과 두 선분의 최소 거리를 검사하며, 타겟 반경 + 장애물 외접 반경 + 기존 양쪽 clearance(합계2cm) + 셀 jitter 여유를 확보한다. 목표 경로의 일부를 생략하지 않는다. 이 환경의 타겟은 알려진 수직 원통이므로 타겟 반경은 XY bounds의 최대 반폭을 사용한다. 원통을 둘러싼 사각형의 대각선 반경으로 다시 부풀리지 않는다. 장애물은 기존 사각형 외접 반경과 벽1cm/상호2cm 여유를 유지한다.

기존 circle packing을 재사용하되 실패 행에서만 최대8번 셀 선택 순위를 바꿔 재시도한다. 목표·장애물 수·선택 물체·크기·yaw·셀 jitter를 그대로 유지한다. 끝내 실패하면 seed와 장면 정보를 포함해 중단한다. 부모/기존 Hard 환경의 RED·배치 함수는 변경하지 않는다.

reset 순서는 실제 크기/footprint 확인 → p/g 생성 → 목표 경로를 고려한 장애물 배치 → 위치/방향/굽힘 후보 생성 → tilt·손 자체 충돌 검사 → IK와 전체 외부 충돌 검사 → 선택한 물리 초기 상태 반영 → 초기 OBB 관측/보상 cache 갱신 → 부모 reset 이후 손 제어 상태 동기화다. 기존 함수의 순서와 동등성을 구현 시 대조하고, 이 모든 과정이 첫 관측 반환/physics step 전에 완료되도록 한다. 배치와 IK에서 목표·요청 장애물 수를 몰래 다시 뽑지 않는다.

기존 `_snapshot`에는 관측 실패 시 장애물을 퇴역시키는 fallback이 존재한다. 이를 신규 packing 로직의 성공으로 해석하지 않는다. 요청 수/배치 직후 수/관측 후 실제 수를 구분하고, 넓은 영역에서 fallback이 늘어나면 원인과 분포 편향을 보고한다. 기존 fallback 규칙 자체 변경은 별도 결정한다.

## 7. 보상 — v0_3_4 그대로

| 활성 term | weight | 유지할 핵심 설정 |
| --- | ---: | --- |
| sweep_progress | +100 | 정밀 H 진행량, 접촉 gate, 거리별 힘 영향 |
| sweep_retreat | −100 | 같은 H 기준 역방향 |
| reaching | +9.8 | near radius .10m |
| contact_formation | +.1715 | 손가락 거리×각도 결합 |
| action_rate | −.03 | 팔/손 합산, 그룹별 cap100 |
| joint_velocity | −.03 | 팔/손 합산, 그룹별 cap100 |
| shelf_collision | −.5 | 부모 callable/params |
| shelf_failure | −3 | 부모 callable/params |
| obstacle_contact | −.04 | free force 5N, raw cap100 |
| wrench_change | −.1 | free change 5N/.3Nm, saturation2.5, sharpness3 |
| object_tilt | −30 | free angle5°, fail angle .9rad |
| obstacle_displacement | −300 | raw cap .04 |
| arm_action_limit | −3 | max_cost10 |
| hand_action_limit | −3 | normalized, max_cost10 |

손/팔 별도 action-rate·joint-velocity 4항은 비활성이다. 힘 영향 전환 .03–.06m, 정밀도 반경 .06m·중심 민감도 최대2배와 현재 유효 접촉에 따른 방향 인식도 유지한다. 새 위치/거리 분포 때문에 누적 보상의 크기 자체는 달라질 수 있으므로 같은 계수라는 이유만으로 보상 비중도 같다고 가정하지 않는다.

## 8. 구현 파일과 보존 범위

| 파일 | 예정 변경 |
| --- | --- |
| `envs/prof_revision_envs.py` | 새 Hard-v0_3_4-IK 자식 EnvCfg, 영역 여유·방향·굽힘 범위 설정 |
| `mdp/events/prof_revision.py` | 자식 Event와 IK 창, 신규 layout 연결 |
| `mdp/common/prof_revision_layout.py` | Wide layout와 허용 각도/거리 생성; 기존 Hard 클래스 보존 |
| `mdp/event_functions/prof_revision.py` | 필요 시 자식 reset 인자 전달 wrapper; 기존 기본 인자/행동 보존 |
| `mdp/common/prof_revision_initial_pose.py` | 선택 기능으로 후보 방향/손 관절 FK, 자체 충돌, recovery의 동일 후보 상태 전달; 기본 동작 보존 |
| `mdp/action_functions/sweep_simple.py` | 필요 시 선택된 손 hold 상태를 동기화하는 메서드; 부모 reset 기본값 유지 |
| `runtime/prof_revision.py` | Hard-v0_3_4-IK 자식 runtime의 reset 완료 후 손 상태 동기화; 부모 step/보상 상태 유지 |
| `agent/prof_revision_ppo_cfg.py` | v0_3_4 상속 runner, 새 실험명 |
| `__init__.py` | 새 ID와 v0_3_4를 상속한 Hard-v0_3_4-IK runtime 연결 |
| 기존 tests/scripts | 계약·범위·실제 reset 검증 확장 |

geometry 초기화에서 새 layout의 추가 margin을 전달할 때 기존 생성자의 기본 경로를 바꾸지 않는다. 구현이 필요하면 선택된 자식 layout에만 인자를 전달하거나 startup 시 구성하는 작은 연결부를 둔다. 모든 기존 환경의 최종 Cfg/PPO와 shared callable 기본 결과를 변경 전 snapshot과 대조한다. 현재 두 원통 시연 실행기와 기존 체크포인트·학습 로그는 변경 대상이 아니다.

## 9. 구현 후 검증 계획

1. **설정 동등성:** 보상 14항의 이름·callable·params·weight와 runtime 보상 state, 관측·행동·종료·PPO를 v0_3_4와 비교. 의도된 차이는 Event/layout/IK Y 범위/손 방향·굽힘 랜덤화/자식 reset 동기화/신규명으로 한정한다.
2. **수치 경계:** 실제 scale별 rotated footprint, 사각형 모서리, ray 축과 평행, 허용 각도 경계, 거리 6cm 바로 아래/정확히/위, None 상한. p/g/구간 footprint가 D와 선반 여유를 만족하는지 독립 검사.
3. **분포:** 최소 100,000 p/g 표본으로 물체 XY 면적 분포, 위치별 허용 방향과 거리, 목표 끝점, scale별 분포를 확인. 목표 g와 실제 IK 자세는 균등 분포로 판정하지 않는다. 시각화 검사용 표본은 PhysX 결과와 구분한다.
4. **실제 reset:** 중심/측면/앞뒤/모서리·거리 6–12/12–30/30cm 이상·장애물 수별로 배치·IK·관측 실패를 집계. 후보/선택 EEF의 안/밖 비율, recovery·격자 비율, requested/actual 장애물 수, fallback을 저장. 유효 상태와 finite 관측, 부분 reset, timeout을 검사한다. 실패 영역은 재현 가능한 seed/실제 bounds/장면을 보존하고 기준을 임의로 낮추지 않는다.
5. **성능:** 같은 GPU·2048환경·warmup 후 100 reset batch에서 전/후 배치 및 IK p50/p95 시간을 비교. 장면 재탐색·USD recooking·Python 환경별 loop 없이 batch 구현. 길이 확장으로 인한 실패/recovery 증가를 단순 평균으로 숨기지 않는다.
6. **학습 전 연동:** 기존 checkpoint 입력/행동 호환, 1회 PPO update·저장/재로드·finite 검증. 이 검사는 학습 성능 향상 근거가 아니다.
7. **학습 후 일반화:** 동일한 고정 seed 묶음으로 위치×방향×거리별 성공/최종오차/접촉/장애물 변위/보상 비중 비교. 10초 timeout 때 남은 거리·속도와 장거리 실패 비율을 보고하여 시간 제한이 적절한지 판단한다. 10초를 자동 연장하지 않는다.
8. **최종 목적:** 2개 및 3개 연속 시나리오를 단계 사이 물리 reset 없이 평가. 같은 배치와 seed로 단계별 성공과 전 단계 성공률, 이미 민 물체의 재이동을 측정한다. 단일 episode의 좋은 성능을 연속 조작 성공으로 대체하지 않는다. 여러 시작 손 자세/seed에서 검증한다.
9. **방향·손가락:** 단독 ±roll/pitch/yaw와 합성 경계에서 축/쿼터니언 순서/tilt를 검산. 모든 6구동값·12관절값의 한계와 mimic 관계, 엄지-검지/중지 의도적 겹침의 거부, 열린 기본 자세의 통과를 확인. 선반 가장자리·최저 높이·최대 굽힘 조합도 검사한다. 후보/선택 분포와 tilt/자체 충돌/외부 충돌/IK별 거부율 및 최소 간격을 기록한다.
10. **reset 첫 제어:** full/partial reset 후 physical joint·actuator target·raw/processed action·previous action의 단위와 일치를 검증. 선택 hold 명령으로 첫 5 policy step의 관절 편차·속도·F/T·선반 접촉을 기록하여 초기화 충격을 확인한다. 정책의 첫 출력에 의한 변화와 reset 자체의 변화를 구분한다. 부모 환경 회귀 검사와 새 랜덤화 비활성 경로 검사도 수행한다.

## 10. 이번 산출물과 미검증 범위

환경을 구현했으며 실제 검증 범위와 측정값은 [구현 기록](../../02_implementation/logs/2026-11-28_prof_revision_hard_v0_3_4_ik_implementation.md)에 남긴다. 아래 기존 그림은 위치/목표 영역만 표현하며 추가한 회전·굽힘 분포를 시각화한 결과는 아니다. 그림의 표본은 설계 예시이고 실제 IK 성공점·훈련 분포·물리 성공 궤적이 아니다. 10초 내 장거리 완료율과 학습 후 연속 조작 개선은 별도 평가해야 한다. 초기 손 자세/손가락/접촉 상태 분포가 연속 조작의 모든 상태를 포함하지 않는 한계도 남는다.

기존 `outputs/two_cylinder_sequence_validation/base_start_record/trace.npz`에는 1,000 step의 18관절 위치/속도가 있지만 EEF 쿼터니언과 관절 이름 배열이 직접 저장되어 있지 않다. 이번 작업에서는 FK로 종료 방향 통계를 재구성하지 않았다. 따라서 사용자 관찰을 동기로 사용하고, 제안한 각도 범위를 데이터에서 측정한 범위로 보고하지 않는다. 구현 검증 기록에는 joint names, EEF pose, 손 기준 C, 정규화 굽힘, 선택/거부 사유를 함께 저장한다.

[랜덤화 그림 PNG](../../../../outputs/visualizations/prof-revision-v035-randomization.png) · [인터랙티브 설계 그림](../../../../outputs/visualizations/prof-revision-v035-randomization.html) · [기하 검산](../../../../outputs/visualizations/prof-revision-v035-design-check.json) · [작업 기록](../../02_implementation/logs/2026-11-28_prof_revision_v0_3_5_spec.md).

코드 근거: [EnvCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_revision_envs.py), [현재 원형 샘플러](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/wrench_refactor_layout.py), [IK 후보와 충돌 검사](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_initial_pose.py), [reset/관측 fallback](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/prof_revision.py), [v0_3_4 보상](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/rewards/prof_revision.py), [보상 상태](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py).

손 초기화 근거: [6구동/mimic 정의](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/hand_kinematics.py), [손 action/reset](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/action_functions/sweep_simple.py), [로봇 자체 충돌 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/robot.py), [runtime reset](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/prof_revision.py).
