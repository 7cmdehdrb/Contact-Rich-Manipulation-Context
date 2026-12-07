# GoalSpawn-v6 개발 명세 — 구현 전 계획

[현재 인계](00_HANDOFF_BRIEF.md) · [개발 기록](../02_implementation/logs/2026-12-07_goal_spawn_v6_plan.md) · [HTML 미리보기](../../../outputs/visualizations/spawn-v6-plan/index.html) · [계수 그래프 PNG](../../../outputs/visualizations/spawn-v6-plan/sweeping-angle-coefficients.png)

작성일: 2026-12-07. 후속 상태: v6 구현·등록과 GPU reset/rollout·공식 학습 검증을 수행했다. 최종2,048환경12회 평균7.742초/최대8.19초로 필수10초 미만을 충족했고 권장7초 미만은 미달했다. 성능을 위해 v6 전용 GPU 버퍼 예약만4M으로 줄였고 같은seed의 최종 Actor/Critic tensor가 원래 버퍼와 exact 동일했다. 이 문서의 예정 항목은 설계 근거이며 실제 계약/최종 범위는 [환경 계약](../02_implementation/environments/PROF_FINAL_GOAL_SPAWN_V6_ENVIRONMENT.md)과 [구현 기록](../02_implementation/logs/2026-12-07_goal_spawn_v6_implementation.md)을 따른다. 부모는 현재 실제 코드의 GoalSpawn-v5다.

## 요청과 설계 결정

| 항목 | 현재 v5 코드 | v6 계획 | 결정 상태 |
| --- | --- | --- | --- |
| 시작 S/목표 G의 X 경계 | 회전 OBB 반폭 + edge 2cm + inset 2cm | 별도 여유 0, 물체 외접원이 선반 내부 | 사용자 요청 |
| Y 좌우 경계 | 회전 OBB 반폭 + 총 4cm, 물체마다 가변 | 시작 S 중심만 ±35cm 고정, 목표 G는 기존 범위 유지 | 사용자 후속 확정 |
| 방향 영향 완화 | 남은 거리 6→3cm | 3→1cm, 기존 smoothstep 유지 | 사용자 후속 정정 |
| 각도 곡선 | clipped cosine, 지수 1 | clipped cosine의 8제곱 | **검토용 제안값** |
| 나머지 계약 | v5 | v5 그대로 직접 상속 | 사용자 변경 범위 보존 |

‘6→3’, ‘3→1’은 힘의 크기 N이 아니라 **목표까지 남은 XY 거리 cm**다. v5의 `sweep_force_fade_outer_m=.06`, `sweep_force_fade_inner_m=.03`을 실제 코드에서 확인했다. 접촉 인식의 하중 임계값은 이번 변경 대상이 아니다.

## 1. 기준 코드와 좌표

- 등록: `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v5`.
- EnvCfg: `envs/prof_final_envs.py::ProfFinalGoalSpawnV5EnvCfg`, v4 직접 상속.
- runtime: `runtime/prof_final.py::ProfFinalGoalSpawnV5Env`, v4 직접 상속.
- PPO: `agent/prof_final_ppo_cfg.py::ProfFinalGoalSpawnV5PPORunnerCfg`.
- 배치: `mdp/common/prof_final_revision_spawn.py::RevisionRandomYawSpawnLayout.workspace_bounds`.
- 배치 초기화: `mdp/event_functions/prof_final.py::initialize_revision_spawn_geometry`.
- 힘 방향/거리 상태: `mdp/common/prof_revision_state.py::ProfRevisionContactAlignedState`, `ProfRevisionPrecisionState.finish`.
- 상태 생성: `runtime/prof_final.py::ProfFinalEnv._create_state`.
- 실제 보상 반환: `mdp/reward_functions/prof_revision.py::precision_sweep_progress`.

모든 위치 경계는 선반 local XY 기준이다. X가 선반↔베이스 축이고 Y가 좌우다. 선반 반크기는 X=0.20m, Y=0.50m다. 미리보기는 +X를 아래쪽(베이스), +Y를 왼쪽으로 표시한다.

물체 cooked local bounds의 중점 $o$와 XY 반크기 $(a,b)$를 사용한다. yaw 회전 $R$ 후 중점 offset은 $q=Ro$, root 위치가 $P$이면 실제 OBB 중심은 $C=P+q$다. 목표 command도 같은 offset을 사용한다. **root와 OBB 중심을 혼용하지 않는다.** 목표 yaw는 시작 yaw와 같게 유지하며 새 회전 목표는 도입하지 않는다.

## 2. X 확대와 외접원 경계

외접원은 실제 cooked XY bounds 직사각형을 감싸는 원으로 정의한다. 중심은 회전된 OBB 중심, 반경은 yaw에 독립인 반대각선이다.

```math
r=\sqrt{a^2+b^2},\quad
h_x=|\cos\psi|a+|\sin\psi|b,\quad
h_y=|\sin\psi|a+|\cos\psi|b
```

이 반경은 **회전 후 AABB 반대각선이 아니다.** 정확한 mesh 최소 외접원 대신 cooked bounds의 보수적인 외접원을 사용한다. 타겟이 8종이므로 원통 특례로 덮어쓴 기존 `layout.radius[:,0] = max(a,b)`도 그대로 재사용하면 안 된다. 이번 경계용 반경은 별도로 계산하여 장애물 간격·보호영역에 쓰는 기존 radius/expanded를 바꾸지 않는다.

v5의 OBB 중심 기준 시작·목표 공통 영역:

```math
|C_x|\le 0.20-h_x-0.04,\qquad
|C_y|\le 0.50-h_y-0.04
```

v6의 OBB 중심 기준 **시작 S 영역**. Y 한도는 손 진입 공간을 확보하는 고정 수치이며 물체별 반폭·외접원 반경을 빼서 매번 바꾸지 않는다. 사용자가 후속 답변으로 **S만 ±35cm, G는 기존 범위 유지**를 확정했다. $Y_{fixed}=0.35$m다.

```math
|C_x|\le 0.20-r,\qquad
|C_y|\le Y_{fixed}=0.35
```

목표 G의 기존 v6 영역은 유지한다. X는 시작과 동일한 외접원 조건, Y는 이전 계획의 회전 반폭+4cm와 외접원 내부 조건의 교집합이다.

```math
|G_x|\le0.20-r,\qquad |G_y|\le Y_G=\min(0.50-h_y-0.04,0.50-r)
```

root 기준 sampler의 **시작** lower/upper 반환값:

```math
L=(-0.20+r,\ -Y_{fixed})-q_{xy}
```

```math
U=(0.20-r,\ Y_{fixed})-q_{xy}
```

목표 lower/upper는 위 식의 $Y_{fixed}$를 $Y_G$로 교체한다. 따라서 `sample_commands`는 시작 경계로 S를 뽑고 **목표 경계**로 G를 검사하도록 분리해야 한다. 기존처럼 S의 lower/upper를 `sample_wide_goals`에 그대로 전달하면 목표까지 ±35cm로 제한되므로 수정 대상이다.

- X의 edge clearance 2cm와 workspace inset 2cm를 모두 제거한다. 시작 Y는 별도 고정 중심 한도로 제어한다.
- 시작과 목표의 Y 영역을 분리한다. 목표 거리 5–15cm, 전 방향, yaw 제안 분포 및 v5의 유효성 기반 재추첨 방식은 유지한다.
- 물체가 좌우 끝에 붙으면 반대쪽에서 진입하는 손이 프레임과 충돌할 수 있다. 예를 들어 오른쪽으로 밀어야 하는데 물체가 왼쪽 프레임에 붙어 있으면 손이 왼쪽에서 접근할 공간이 부족하다. 이를 막는 것이 Y 고정 제한의 목적이다.
- 시작 ±35cm는 선반 끝 ±50cm에서 물체 **중심 기준** 15cm를 남긴다. 실제 표면부터 남는 공간은 15cm에서 해당 방향 물체 반폭을 뺀 값이며, 이를 손 전체가 반드시 들어가는 보장으로 해석하지 않는다. 실제 손 OBB/프레임 clearance·IK·접근 방향 검사를 유지하고 경계 자세로 검증한다. 목표 G에는 이 고정 제한을 적용하지 않는다.
- 외접원 선반 내부 검사는 별도로 유지한다. 모든 허용 종류/최대 scale에서 $Y_{fixed}+r\le0.50$을 사전 검증한다. 양립하지 않으면 설정 오류로 처리하고, 물체에 따라 Y 경계를 축소하는 `min` 분기로 돌아가지 않는다.
- 고정값은 선반 local OBB **시작 중심**의 Y 경계다. root 경계는 회전된 원점 offset을 보정하므로 수치가 달라질 수 있으나 실제 시작 중심 경계는 항상 동일하다. 손 후보 영역이나 장애물 배치 영역을 이 값으로 일괄 제한하지 않는다.
- 경계 접선은 허용한다. 기하 비교의 수치 허용오차는 기존 1e-6m 수준으로 검토하되 추가 물리 여유를 새로 넣지 않는다. 실제 float32/world↔local 기록 후 경계 재검사와 실패 행 재추첨을 유지한다.
- 직사각형 선반은 convex이므로 두 중심의 외접원이 내부이면 S→G 직선 구간의 동일 원도 내부다. 실제 정책 경로·회전·동역학의 선반 안전을 보장하는 결론은 아니다.
- 영역 폭이 0 이하이거나 거리 조건을 만족하는 쌍이 불가능한 입력은 설정 오류로 처리하고 무한 재시도를 방지한다. 유효 장면 탐색 실패는 v5의 실패 행 재추첨 정책을 유지한다.

외접원 제약이 OBB 제약보다 보수적이므로 **X가 언제나 확대되는 것은 아니다.** 확대량은 한쪽 기준 $0.04+h_x-r$다. 긴 물체가 X 방향으로 얇게 놓이면 음수가 될 수 있다. 현재 미리보기의 128개 크기 × 360 yaw 분석 중 118/46,080 조합에서 이런 축소가 발생했다. 이는 과거 표본 크기 집합의 기하 검사이며 현재 학습 분포의 발생률 추정이 아니다. 기본안은 사용자가 요청한 ‘외접원 내부’를 우선한다.

## 3. sweeping 방향 계수

목표까지 남은 XY 거리 $d$, XY 목표 단위벡터 $u$, 기존 평균 3D 접촉력 $F$를 사용한다. v5 코드의 분모는 **3D 힘 norm**이다. 평면 힘 norm으로 바꾸지 않는다.

```math
c=\mathrm{clip}\left(\frac{F_{xy}\cdot u}{\max(\|F\|,10^{-12})},0,1\right),\qquad A_5=c,\qquad A_6=c^p
```

방향 사용 불가/합력 0/목표 방향 정의 불가이면 기존과 같이 $c=0$으로 둔다. $\theta$는 3D 힘과 XY 목표벡터 사이 각도다. 수평 힘만 있을 때 평면 각도와 같으며 수직 성분이 커지면 보상 계수가 줄어든다.

```math
t_6=\mathrm{clip}\left(\frac{d-0.01}{0.03-0.01},0,1\right),\quad
\alpha_6=t_6^2(3-2t_6),\quad
K_6=1-\alpha_6+\alpha_6c^8
```

비교용 v5는 inner=.03, outer=.06, 지수 1이다. 경계는 다음과 같다.

| 거리 | v5 방향 영향 | v6 방향 영향 | 의미 |
| --- | --- | --- | --- |
| 1cm 이하 | 0 | 0 | 방향만 무시, 접촉 게이트 유지 |
| 2cm | 0 | 0.5 | v6는 방향 절반 반영 |
| 3cm | 0 | 1 | 성공 반경 경계에서도 v6는 방향 전부 반영 |
| 4cm | 약 0.2593 | 1 | v6는 방향 전부 반영 |
| 6cm 이상 | 1 | 1 | 각도 곡선만 다름 |

기울기를 제어하는 지수 **p=8**을 기본 제안한다. 완전 적용 구간의 값은 다음과 같다.

| 오차각 | v5 $c$ | v6 $c^8$ |
| --- | --- | --- |
| 0° | 1.0000 | 1.0000 |
| 5° | 0.9962 | 0.9700 |
| 10° | 0.9848 | 0.8847 |
| 15° | 0.9659 | 0.7578 |
| 20° | 0.9397 | 0.6080 |
| 30° | 0.8660 | 0.3164 |
| 45° | 0.7071 | 0.0625 |
| 60° | 0.5000 | 0.0039 |
| 90° 이상 | 0 | 0 |

‘온전히’의 수치 의미: 정확히 100%는 0°에서만 받는다. p=8에서 90% 이상은 약 9.28° 이내, 95% 이상은 약 6.48° 이내다. 100% plateau나 각도 hard cutoff를 새로 넣지 않는다. 미리보기의 p=4/8/12 조절은 대안 비교용이며 사용자가 지수를 지정한 것으로 간주하지 않는다.

보상 구성은 기존 weighted distance $H$를 그대로 사용한다.

```math
R_{\mathrm{progress}}=100\,\max(H(d_{prev})-H(d),0)\,g\,K_6
```

여기서 $g$는 기존 ‘최근 3회 중 2회 이상 접촉 인식 AND 현재 접촉 AND valid’ 조건이다. 실제 term은 step_dt로 나누어 반환하고 RewardManager가 dt를 적용하는 기존 순서를 보존한다. $H$의 반경 6cm/최대2배 민감도, 후퇴 계산, 접촉 수집·평균·부호·norm, 보상 weight는 바꾸지 않는다.

거리 완화와 각도 강화로 항상 $K_6\le K_5$다(동일 유효 힘·거리). 따라서 다른 항이 같아도 진행 보상 총량과 탐색 난도가 달라질 수 있다. 학습 개선 효과는 아직 검증하지 않았다. 성공 반경은 계속 $d\le0.03$m이며 2cm로 바꾸지 않는다.

## 4. 예정 구현 위치와 부모 보존

같은 역할별 파일 안에 v6 클래스를 추가하고 디렉터리 구조는 유지한다. 별도 환경 폴더나 공통 모듈 재편은 하지 않는다.

| 파일 | 예정 변경 |
| --- | --- |
| `envs/prof_final_envs.py` | `ProfFinalGoalSpawnV6EnvCfg(ProfFinalGoalSpawnV5EnvCfg)`; fade inner=.01/outer=.03, 지수 8, `target_start_center_y_limit_m=.35` 및 v6 events 연결 |
| `mdp/common/prof_final_revision_spawn.py` | v5 layout 파생 클래스에 시작/목표 별도 경계와 `sample_commands` 연결. S는 ±35cm 고정, G는 기존 Y 유지. `pack`·캐시·배치 재시도 정책 재사용 |
| `mdp/event_functions/prof_final.py` | v6 전용 geometry initializer로 새 layout 주입; 기존 initializer의 v5 의미 보존 |
| `mdp/events/prof_final.py` | v5 events 직접 상속, geometry callable만 v6로 교체; scene_sampler/가림 복구 유지 |
| `mdp/common/prof_revision_state.py` | v6 전용 상태 클래스로 각도 변환; `alignment` 원래 의미와 diagnostics 유지, `effective_alignment`에 지수 반영 |
| `runtime/prof_final.py` | `ProfFinalGoalSpawnV6Env(ProfFinalGoalSpawnV5Env)`의 `_create_state`로 v6 상태 선택; reset/step lifecycle 그대로 |
| `agent/prof_final_ppo_cfg.py` | v5 runner 직접 상속, experiment_name만 `inspire_sweep_prof_final_goal_spawn_v6` |
| `__init__.py` | 예정 ID `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6`, v6 runtime/EnvCfg/PPO 연결 |

상태 구현은 지수 반영을 위한 최소 hook 또는 파생 전용 계산을 선택한다. `super().finish()` 이후 `precision_positive`를 다시 계산하면 gate/dt/reset cache가 정확히 일치하는지 확인한다. 원본 `alignment`를 제곱값으로 덮어쓰지 않는다. 공유 경로에 hook을 추가한다면 기본 지수 1의 수치 동등성을 모든 기존 호출자에 검증한다. 이 계획 단계에서는 어느 방식도 구현하지 않았다.

관측/Actor·Critic/OBB, 실제 action **12D(팔6+손6)**와 OSC, scene·물성·센서, 물체 8종/크기, yaw, 시작·목표 거리, 손의 실제 IK/충돌/가림, 20% exterior 최초 추첨 및 fallback, 장애물 0–6개/내부0.5r·선반1.0r, 목표/성공·timeout/종료, 모든 나머지 reward·curriculum 및 PPO 하이퍼파라미터는 보존한다. 초기 계획의8D 표기는 실제 v5 계약 확인으로 정정했으며 제어 변경이 아니다. 부모와 같은 seed라도 영역 변경에 따른 재추첨으로 최종 배치가 달라지는 것은 예상된 차이다. v5 자체의 seeded 결과는 보존한다.

이번 요청은 기본 v6 계획이다. woFT/woTactile/woFT-Tactile 파생 추가는 범위에 자동 포함하지 않는다. 기존 v5 3종은 변경하지 않는다.

## 5. 실행 순서 및 인수 기준

1. 현재 v5의 Gym/EnvCfg/runtime/PPO 및 전체 Manager term의 이름·callable·params·weight·일정·관측 순서/차원과 파일 hash를 저장한다.
2. v6 경계용 layout과 geometry initializer/event 연결만 구현한다. cooked 비대칭 원점, 8종/크기 양끝/yaw, 양쪽 X/Y 경계 ±epsilon, 시작/목표 개별 영역, 거리 5/15cm를 CPU에서 검사한다. 모든 종류/크기/yaw에서 시작 중심 Y 한도가 ±35cm로 동일하고 root offset 보정 뒤에도 유지되는지 검사한다. G는 기존 Y 범위와 일치하며 ±35cm 밖 목표도 허용하는지 확인한다. 시작 Y 경계에서 안쪽으로 미는 양방향 사례의 손 진입/프레임 간격을 실제 IK로 확인한다.
3. v6 상태 클래스와 fade/p 설정을 연결한다. 각도 0/5/10/15/30/45/90/180°, d=.01/.02/.03 양옆, 합력0·수직 힘·접촉없음·valid=false·부분reset·이력 게이트를 검사한다. 같은 거리/접촉/force로 v5 결과가 그대로인지 비교한다.
4. v6 등록과 PPO experiment 분리를 추가한다. v5·v6 전체 resolved 설정 대조에서 위 표 밖 차이가 없어야 한다. v5/wo3종 및 공유 상태 호출자의 수치 회귀도 확인한다.
5. Isaac Sim 실제 reset(여러 seed/부분 reset/자동 reset)으로 cooked 원 내부/선반 기록 오차/IK/손 clearance/장애물·가림·재시도·cache 재사용을 확인하고 실제 S/G/H 전체 HTML을 새로 촬영한다. 경계 접근으로 reset 수용률·시간이 달라지는지 확인한다.
6. 짧은 rollout 후 공식 `src/inspire_sweep_baseline/scripts/train.py`로 유한 loss/센서·관측/PPO 업데이트를 검증한다. 장기 정책 성능 비교는 같은 평가 조건으로 별도 수행하며 이 계획의 수학 검사로 대체하지 않는다.
7. 구현 계약·활성 환경 안내·개발 로그에 최종 부모 대조와 미검증 범위를 남긴다. `logs/rsl_rl` 정리는 하지 않는다.

## 6. 현재 산출물과 검증 범위

- [HTML](../../../outputs/visualizations/spawn-v6-plan/index.html): 128개 표본, 8종의 과거 캡처 크기, yaw, 외접원/OBB, v5 영역과 v6 시작/목표 개별 영역, S 전용 양 끝15cm 띠, +X 접선/+Y 고정 경계 예시, 각도·거리·지수 조절.
- [PNG](../../../outputs/visualizations/spawn-v6-plan/sweeping-angle-coefficients.png) / [SVG](../../../outputs/visualizations/spawn-v6-plan/sweeping-angle-coefficients.svg): 지수 1/4/8/12, 거리 완화, 결합 계수의 세 그림.
- [CSV](../../../outputs/visualizations/spawn-v6-plan/sweeping-angle-coefficients.csv): 0–180°/0.25° 간격의 계수.
- [검증 JSON](../../../outputs/visualizations/spawn-v6-plan/verification.json): seed, 입력 hash, production 파일 hash, 기하 검사 수와 미실행 범위.
- 재생성: workspace에서 `python outputs/visualizations/build-spawn-v6-plan.py`.

HTML은 요청 변경점의 **기하 미리보기**다. 과거 S/G/H를 옮겨 새 IK 결과인 것처럼 표시하지 않는다. 현재 화면에는 손·장애물을 그리지 않으며 기존 전체 장면 미리보기로 연결한다. 실제 v6 reset에서 촬영한 장면, 현재 물체 분포의 대표 표본, 물리 안정성 또는 정책 성공을 주장하지 않는다.
