# GoalSpawn-v2 — 선분 이동 영역 기반 장애물 배치

2026-12-04. 사용자는 앞선 선분 이동 영역 시각화 조건으로 `Inspire-Sweep-Prof-Final-GoalSpawn-v2`를 만들고, 다른 동작은 유지하며 환경 구성만 변경하도록 요청했다. 지정 부모는 GoalSpawn-v1이다. 기존 환경 수정이 아닌 새 파생 환경 추가다.

## 등록과 상속

| 항목 | v2 | 직접 부모 |
| --- | --- | --- |
| Gym task | `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v2` | `…-GoalSpawn-v1` |
| EnvCfg | `ProfFinalGoalSpawnV2EnvCfg` | `ProfFinalGoalSpawnV1EnvCfg` |
| runtime | `ProfFinalGoalSpawnV2Env` | `ProfFinalGoalSpawnV1Env` |
| PPO | `ProfFinalGoalSpawnV2PPORunnerCfg` | `ProfFinalGoalSpawnV1PPORunnerCfg` |
| 실험명 | `inspire_sweep_prof_final_goal_spawn_v2` | 별도 출력 폴더 |

runtime 자식에는 동작을 추가하지 않는다. 새 Event Cfg는 부모의 reset·perception 함수를 그대로 두고 prestartup geometry 함수만 `initialize_segment_spawn_geometry`로 변경한다. 새 layout은 `SegmentSweptSpawnLayout(GoalConditionedSpawnLayout)`이다. 같은 계열의 기존 역할별 파일 안에 추가했다.

## 변경 전후와 기하 정의

v1의 실제 물체 OBB·타겟 폭·초기 손/팔 점유공간 검사와 두 기존 평행 투영 영역은 유지한다. 여기에 다음 두 영역을 추가한다.

1. H→S 방향에 수직인 **손 폭10cm 선분**을 H에서 S까지 회전 없이 직선 이동한 사각형.
2. S→G 방향에 수직인 **타겟 폭8cm 선분**을 S에서 G까지 회전 없이 직선 이동한 사각형.

각 사각형을 먼저 선반 정면 X=.20m의 내부 반평면으로 자른 뒤, 남은 영역을 +X 방향으로 정면 경계까지 평행 확장한다. 두 확장 영역의 합집합이 추가 장애물 금지 영역이다. 외부 손의 바깥 구간을 역방향으로 사영하지 않는다. 폭은 각각 `goal_spawn_hand_segment_width_m=.10`, `goal_spawn_target_segment_width_m=.08`이며, 앞선 사용자가 승인한 개념 이미지의 설명용 폭을 명시적인 v2 기본값으로 옮겼다. 실제 메시로부터 매 reset 자동 산출하는 폭이 아니다.

장애물을 점이나 선분으로 축소하지 않고 **실제 회전 OBB 전체**와 추가 영역 사이 SAT 분리 간격1cm를 검사한다. 기존 실제 형상 검사가 더 넓은 영역을 보호하면 그 검사도 함께 적용된다. 선분 이동의 탑뷰 면적과 정면 확장 규칙이며, 실제 손 회전 경로·임의 3D 부피·정책 실행 중 모든 충돌의 부재를 보장하는 규칙은 아니다. 손·타겟의 위치나 자세를 새 규칙 때문에 옮기지 않으며 장애물 후보만 변경한다.

기존 후보 예산은 장애물당64개다. 원래 후보에서 새 금지 조건을 통과하지 못한 후보를 무효화한 뒤 기존 Warp 배치 커널의 경계·원래 금지 영역·물체 간격·손/팔 충돌 검사를 그대로 사용한다. CPU Torch에도 같은 필터를 적용한다. 추가 RNG draw는 없다. 첫 후보의 원래 draws와 면적순 슬롯 순서를 유지하며, 큰 물체가 실패해도 나머지는 계속 시도한다. 요청 개수0~5·실제 개수≤요청은 유지하고 부족한 배치를 억지로 채우지 않는다.

## 부모와의 전체 계약 대조

실제 import 후 직렬화된 EnvCfg 전체 차이는 정확히 다음3개 경로였다.

| 경로 | 변경 |
| --- | --- |
| `/events/object_geometry/func` | v2 전용 geometry 초기화 |
| `/goal_spawn_hand_segment_width_m` | 새 값.10 |
| `/goal_spawn_target_segment_width_m` | 새 값.08 |

PPO 전체 차이는 `/experiment_name`뿐이다. Actor와 Critic 관측은108D+OBB176D, OBB encoder16D, hidden256/128/64, 행동12D를 유지한다. Scene·자산/scale.9~1.5·질량/마찰·초기 타겟8종·손 자세/높이·외부20%·목표7~20cm·보상·성공·종료·curriculum·dt.01/decimation2·기존 센서·PPO rollout36/epoch8/minibatch4를 모두 보존한다. v1 및 센서 ablation3종의 설정과 runtime은 유지한다.

기존345개 package Python 파일을 작업 전 snapshot했다.338개는 byte 동일하고7개는 새 선언/등록 또는 확장 지점만 추가했다. 기존 함수·클래스 field의 AST는 부모 layout의 `sample`을 제외하고 모두 동일하다. `sample`에서 새 자식에만 존재하는 필터를 부르는 두 선택 분기를 제거하면 기존 AST와 정확히 같다. v0/v1에는 필터가 없으므로 기존 RNG와 계산은 유지된다. [소스 보존 검사](../../../../outputs/prof_final_goal_spawn_v2_validation/source_preservation.json).

## 수행한 검증

- 기하13검사 통과: 폭 때문에 새로 막히는 물체, 외부 사각형의 정면 clipping과 역방향 대칭, 완전히 외부인 영역, 회전된 장애물 전체 외곽,68개 무작위 장면에서 Torch와 필터 후 Warp의 pose/yaw/active/실제 수 일치, 기존 v1 기하/Warp 회귀.
- 기존 손 초기화·관측·모델·wrench 보상27검사 통과. 첫 실행의 pytest 임시 폴더 권한 오류는 workspace 내부의 새 전용 basetemp로 재실행하여 해결했다. 첫 기하 실행에서 stable argsort의 dim을 위치 인자로 전달한 오류를 keyword로 수정한 뒤 재검증했다.
- GPU64환경×8reset=512장면의 실제 메시 bounds/FK를 읽어 독립 polygon clipping·convex hull·SAT 검사 통과. 추가 두 금지 영역에 대한 실제 활성 장애물 OBB 간격 위반0건. 기존 경계·겹침·손 방향/높이·반평면·7~20cm·active/requested 조건도 통과했다.
- seed 재현·부분 reset 비대상 행 보존·16step 유한 관측/보상 검사 통과. 외부92/512=17.969%였고, 추첨 확률은20%를 유지한다.
- 동일 num_envs64·seed137의 저장된 v1 결과와 첫512개 reset을 비교했을 때 S·G·H·요청 장애물 수·외부 flag가 **전부 exact 일치**했다. 차이는 장애물 배치와 일부 배치 개수다. [초기 조건 보존 대조](../../../../outputs/prof_final_goal_spawn_v2_validation/parent_seed_comparison.json).
- 실제 방향별 내부1/외부1, 총8장면을 두 시점으로 촬영했다. 제안 미리보기와 달리 이번에는 새 영역을 실제 스폰 검사에 적용했다. [원본 사진/검증](../../../../outputs/prof_final_goal_spawn_v2_validation/photos/result.json) · [영역 표시 사진](../../../../outputs/prof_final_goal_spawn_v2_validation/overlay/index.html) · [모음 이미지](../../../../outputs/prof_final_goal_spawn_v2_validation/overlay/segment_sweep_sim_contact_sheet.png).

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v2 --num_envs 2048 --headless
```

검증 명령:

```powershell
python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v2 --num_envs 64 --headless --enable_cameras --reset-batches 8 --steps 16 --seed 137 --policy-obbs --photos-per-direction 2 --outside-photos-per-direction 1 --output-dir outputs/prof_final_goal_spawn_v2_validation/photos
```

## 학습 실행과 반복 시간

RTX4070·2048환경·seed137·기존 PPO rollout36/epoch8/minibatch4로8iteration을 완료했다. 프로세스 exit0·`training_status.json` completed·last_iteration7·`model_7.pt` 저장을 확인했다.

| 측정 | 평균 | 최대 | 권장7초 미만 | 마지노선10초 미만 |
| --- | --- | --- | --- | --- |
| 전체8회 collection+learning | 6.920초 | 8.232초(첫 회) | 7/8 | 8/8 |
| 첫 회 이후7회 | 6.732초 | 6.940초 | 7/7 | 7/7 |
| 연속 로그 경계 wall time7개 | 6.819초 | 7.019초 | 6/7 | 7/7 |

초기 회차도 전체 통계에 포함했다. 로깅 wall time 기준에는7초 초과1회가 있으며, 전체는10초 미만이다. 환경 수나 PPO 연산량을 줄이지 않았다. [실측 JSON](../../../../outputs/prof_final_goal_spawn_v2_validation/iteration_timing.json) · [회차별 CSV](../../../../outputs/prof_final_goal_spawn_v2_validation/iteration_timing.csv).

실제512reset 장애물 요청 평균2.539개·실제 평균2.408개·요청 전부 배치90.820%였으며 새 금지 영역 위반은0건이었다. 이 표본에서 가능한 최대 배치 수나 장기 수렴·성공률을 보장하지 않는다. 기존 `logs/rsl_rl`과 사용자 작업·submodule 상태는 변경하지 않았다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v2 --num_envs 2048 --headless --seed 137 --max_iterations 8 --resilient-attempt-dir outputs/prof_final_goal_spawn_v2_validation/train_2048 --resilient-target-iterations 8
```

최종 변경 범위는 새 geometry Event와 두 폭 설정, 별도 실험명/등록뿐이다. 실제 물체 생성·손/목표 초기화·모든 관측/보상/제어/종료·PPO 값은 부모와 같고, 기존 layout에는 자식에만 적용되는 선택 필터 확장 지점2곳만 추가했다. 최종 zero-length 경로의 폭 유지 경계도 CPU 회귀에 포함했다. Python compile·변경 Markdown6개 수식 검사·문서5개 링크 검사(내부589·외부33·오류0)·두 저장소 diff 검사를 통과했다. package README의 기존 과거 누락 링크는 별도이며 이번 추가 링크는 문서 검사 범위에서 검증했다.
