# GoalSpawn-v2 — 선분 이동 영역 기반 장애물 배치

2026-12-04. 사용자는 앞선 선분 이동 영역 시각화 조건으로 `Inspire-Sweep-Prof-Final-GoalSpawn-v2`를 만들고, 다른 동작은 유지하며 환경 구성만 변경하도록 요청했다. 지정 부모는 GoalSpawn-v1이다. 기존 환경 수정이 아닌 새 파생 환경 추가다.

**현재 목표 거리는 후속 요청에 따라 v2만7~15cm**다. 아래 최초 구현·사진·학습 실측은7~20cm 조건의 기록이고 후속 변경은 마지막 절에 구분한다.

현재 손 초기화는 최신 요청에 따라 **손 전체를 안전 Y띠±43.5cm 안에 두고 S–H XY 거리를10~30cm로 제한**한다. 과거 사진/실측과 최신40장 검증은 아래 후속 절에서 구분한다.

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

## 후속 — v2만 목표 거리7~15cm

사용자가 해당 환경만7~15cm로 변경하도록 요청했다. `ProfFinalGoalSpawnV2EnvCfg.__post_init__`에서 부모 초기화 후 `events.object_spawn.params['max_goal_distance']`를.20→.15m로 override한다. 최소 거리.07m는 유지한다. v1·v0·v1의 센서 ablation3종과 공통 reset 함수 기본값은 변경하지 않는다. v2의 관측·보상·제어·스폰 폭·PPO·나머지 구성도 유지한다.

검사기의 v2 부모 대조에서 최대 목표 거리 경로1개를 허용 차이로 추가하고 v2 최소.07/최대.15 및 부모 최대.20을 명시적으로 검사했다. 실제 설정 import/전체 대조는 passed·exit0이며 Python compile·변경 문서3개 수식/링크 검사도 통과했다. [설정 검증 결과](../../../../outputs/prof_final_goal_spawn_v2_validation/goal_7_15_config/result.json). 이번 수치 변경 후 GPU 재촬영·학습 시간 재측정은 수행하지 않으며 기존 사진·실측은7~20cm 조건의 이력으로 보존한다.

## 후속 — 수정된7~15cm 환경의 Top-Down100장

사용자는 수정된 v2에서 내부 Top-Down 약100장과 규칙/물체 OBB 오버레이를 요청했다. 이번에는7~15cm의 현재 환경을 실제 GPU에서 새로 실행했다. 환경·Manager·학습 코드·기존 사진은 변경하지 않았다. 내부 Top-Down은 카메라 이름이며 외부 손 시작도 환경 원래 확률20%로 추첨했다.

첫 실행은64환경×64reset·seed315에서 사진의 S/G간2.5cm·방향0.5° 중복 제외 조건 때문에94/100장만 확보했다. 이 실행의 물리/기하·seed·부분 reset·16step 검사는 통과했고 마지막 사진 quota assertion만 실패했다. 원본 result의 failed 상태와 이유를 보존한다. seed912·64환경×24reset으로 보충 촬영해 부족한 Push6장을 선택했다. 두 번째 실행은 passed다. 총5,632reset에서 독립 actual cooked-bounds/FK·선분 금지 영역·경계/겹침 검사가 통과했고 새 금지 영역 위반은0건이다.

선별한100장은 Pull/Push/Right/Left 각25장, 실제 손 내부81장·외부19장이다. 100개의 S/G/H 조합은 모두 다르다. 실제 목표 거리는7.001833~14.959748cm이고 장애물 실제 개수는0/1/2/3/4/5개 각각17/18/26/20/9/10장이다. 실제 장애물216개와 정책에 유효하게 관측된 장애물 OBB198개는 구분한다. 시각화 OBB는 정책 입력의 타겟 T 및 장애물 슬롯 Oxx를 복원한 값이며 전체 물체의 정답 상자는 아니다. 가림/인식 노이즈가 포함된다.

100개1280×800PNG에 손/타겟 선분·H→S/S→G 이동 면적·정면 확장 금지 영역·S/G/H·정책 OBB/슬롯 라벨을 표시했다. S/G/H의 저장 카메라 투영값과 재계산값이100장 모두1e−3pixel 이내임을 검사했다. 원본 렌더를 별도 보존하며 선별 복사본의 SHA256이 원본과 일치한다. `scene.json`에는 원래 촬영 경로·seed·장면 ID를 기록하여 Push 보충분의 이름 변경을 추적할 수 있다.

100장 모음과20장씩5개 모음, 방향/손 시작 필터가 있는 갤러리, PNG100장 ZIP을 만들었다. PNG 수/해상도100개·ZIP CRC 및 PNG 수100개·갤러리 로컬 링크207개 검사를 통과했고 개별 사진과20장 모음을 열어 글꼴·OBB·오버레이·배치를 확인했다. 조립 중 사진별 scene.json에 photos 키가 없는 점을 확인하여 디렉터리 PNG 목록으로 링크를 구성하도록 수정하고100장 전체를 다시 검증했다. 환경·학습 속도/수렴에는 추가 변경이나 재측정이 없다.

[100장 갤러리](../../../../outputs/prof_final_goal_spawn_v2_goal_7_15_topdown_100/gallery/index.html) · [100장 모음 PNG](../../../../outputs/prof_final_goal_spawn_v2_goal_7_15_topdown_100/gallery/segment_sweep_sim_contact_sheet.png) · [PNG100장 ZIP](../../../../outputs/prof_final_goal_spawn_v2_goal_7_15_topdown_100/topdown_100_overlay_png.zip) · [선별/실제 개수/검증 요약](../../../../outputs/prof_final_goal_spawn_v2_goal_7_15_topdown_100/selection_summary.json) · [최종 산출물 검사](../../../../outputs/prof_final_goal_spawn_v2_goal_7_15_topdown_100/delivery_validation.json).

촬영은 기존 `check_prof_final_goal_spawn.py`에 `--task …-GoalSpawn-v2 --num_envs 64 --headless --enable_cameras --reset-batches 64 --steps 16 --seed 315 --policy-obbs --photos-per-direction 25 --outside-photos-per-direction 5`를 사용했다. 보충은 reset24/seed912/photos6/outside0이다. `outputs/visualizations/assemble-v2-topdown-100.py`, `annotate-segment-sweep-sim.py --top-down-only --expected-scenes 100`, `finalize-v2-topdown-100.py`가 선별·오버레이·패키징을 담당한다.

## 후속 — 손 안전 띠와 타겟 거리10~30cm·40장 재촬영

사용자는 손이 선반의 좌우 밖으로 너무 멀리 나가거나 타겟과 지나치게 가깝거나 먼 초기화를 방지하고 방향별10장, 총40장을 요청했다. 새 버전을 추가하지 않고 **현재 v2만 직접 수정**했다.

### 정확한 변경

- `goal_spawn_hand_within_shelf_strip=True`: 선반 안전 영역을±X로 무한 확장한 띠에 손 전체를 넣는다. 안전 Y 반폭은 기존 기둥 안쪽.455m에서 기존 여유.02m를 뺀.435m다. EEF 점만 검사하지 않고 현재 IK/FK의 손가락·손/센서 충돌 형상 전체 Y 최솟값/최댓값을 검사한다. 팔 전체를 이 띠에 넣으라는 조건은 아니다. 이 조건 자체는 X를 제한하지 않으며 기존 내부/외부 X 창과 충돌 조건은 유지한다.
- `goal_spawn_hand_target_distance_m=(.10,.30)`: 실제 타겟 cooked-bounds 중심 S와 실제 FK EEF 기준점 H의 **XY 거리**를 최소10cm·최대30cm로 제한한다. 표면 간 최단 거리나 목표 G까지의 거리가 아니다. 경계 오차를 피하려고 후보 선택에0.1mm 안쪽 여유를 둔다.
- `goal_spawn_exterior_either_side=True`: 기존 외부의 목표 Y 반대쪽 한쪽 고정 조건을 양쪽 후보로 바꾼다. 타겟으로부터 좌우 간격의 절댓값10~18cm는 유지한다. 가장자리에서 바깥쪽 후보가 안전 띠를 벗어나면 선반 폭 안으로 들어오는 쪽만 남는다. Pull 이외 목표의 반대 반평면, 기존 IK·충돌·손 자세/높이·외부20% 추첨은 유지한다. 내부/외부 구분은 재시도 중 바꾸지 않고 유효 손이 없는 S/G를 다시 추첨한다.

두 공통 pose 함수에 v2 설정이 있을 때만 활성화되는 선택 분기를 추가하고 `hand_shelf_strip_mask` 보조 함수를 추가했다. 이전 환경에는 새 필드가 없으므로 기존 한쪽 외부 규칙과 손 선택 동작이 유지된다. EnvCfg 소스에서 새3개 필드만 제거하면 작업 전 AST와 정확히 같고, pose의 기존 함수 중 이 두 함수 외에는 모두 동일하다. [범위 보존 대조](../../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/scope_validation.json). v1/v0/센서 ablation·목표7~15cm·물체 스폰·선분 폭·장애물 검사·관측·보상·제어·PPO는 변경하지 않았다. 새 손 조건 때문에 수락되는 손 및 S/G의 조건부 분포는 달라진다.

### 실행과 실제 검증

- CPU 기하/pose25검사와 관측/모델/보상17검사, 총42검사 통과. 손 기준점은 안쪽이나 실제 손 끝이 띠를 벗어나는 사례, X 양/음 방향과 무관한 Y띠 판정, 타겟 왼쪽 끝에서 기존 바깥쪽 외부 후보 제외·안쪽 후보 허용, 거리 미달/초과, v2 필드가 없을 때 원래 외부 한쪽 규칙 보존을 포함한다.
- GPU64환경×32reset·seed421, 총2,048초기 상태를 실제 FK·cooked-bounds로 독립 검사했다. 거리10.035001~29.988982cm, 손 전체 Y 최솟값−.434760m·최댓값+.433626m였다. 안전 띠/거리 위반0건, 기존 선분 금지 영역·물체 경계·겹침·손 자세/높이 검사도 통과했다. 외부385/2048=18.799%이며 추첨 확률20%는 유지한다.
- 동일 seed 재현·부분 reset 비대상 보존·16step 유한 관측/보상 검사를 통과했다. 실제 설정 전체 대조에서 v1 대비 기존4개 경로와 새3개 필드만 차이가 있었고 PPO는 실험명만 다르다.
- 방향별 내부8/외부2, 각10장·총40장을 두 시점 원본으로 촬영했다. 전달용 내부 Top-Down40장에는 정책 OBB·선분 이동/정면 확장과 안전 띠(보라 파선), S–H10/30cm 원(흰 점선), 실제 거리를 표시했다. 선별 사진의 목표 거리는7.002591~14.739868cm다. 원본 렌더·JSON·정책 관측값을 보존했다.
- PNG40개1280×800, ZIP PNG 수/CRC, 갤러리 로컬 링크84개 검사를 통과했다. 실제 외부 시작 사진과 모음 이미지에서 손이 안전 띠 안에 놓인 것과 범례/정책 OBB를 확인했다.

```powershell
python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v2 --num_envs 64 --headless --enable_cameras --reset-batches 32 --steps 16 --seed 421 --policy-obbs --photos-per-direction 10 --outside-photos-per-direction 2 --output-dir outputs/prof_final_goal_spawn_v2_hand_bounds_40/raw
```

[40장 갤러리](../../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/gallery/index.html) · [모음 이미지](../../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/gallery/segment_sweep_sim_contact_sheet.png) · [PNG40장 ZIP](../../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/topdown_40_overlay_png.zip) · [실제 거리/안전 띠 요약](../../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/selection_summary.json) · [GPU 검사](../../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/raw/result.json).

### 손 제약 추가 후 학습 속도

RTX4070·2048환경·seed421·기존 PPO rollout36/epoch8/minibatch4로4iteration 학습을 완료했다. collection+learning 전체 평균7.889초·최대8.731초(첫 회), 이후3회 평균7.608초·최대7.823초였다. **4회 모두 마지노선10초 미만이지만 권장7초는 모두 초과했다.** 로깅 wall time3개는 평균7.690초·최대7.912초였다. [실측 JSON](../../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/iteration_timing.json). 장기 수렴/성공률·더 긴 속도 안정성은 미검증이며 보상/환경 수/PPO를 축소해 시간을 맞추지 않았다.

최종 Python compile, 변경 문서4개 수식/링크(내부534·외부54·오류0)와 두 저장소 diff 검사를 통과했다. 이전100장·최초 v2 사진·학습 로그·사용자 submodule 변경은 보존했다.

## 후속 2026-12-05 — 학습 중 외부 핸드 탐색 예산 소진 수정

사용자가 약600iteration에서 `Goal-conditioned hand IK budget exhausted: count=1, first_env_ids=[129]`로 학습이 중단된 오류를 보고했다. 기존 GoalSpawn-v2 자체를 수정하며 새 task는 만들지 않는다. 작업 기준은 workspace commit `3a7a9ece9c96641291be142c319591b903639a0c`이며 시작 시 코드와 문서 작업트리는 깨끗했고 IsaacLab 사용자 변경은 보존했다. 원본 학습 `logs/rsl_rl/inspire_sweep_prof_final_goal_spawn_v2/2026-12-04_22-25-11`에는628iteration까지 TensorBoard scalar와 `model_600.pt`가 남아 있다.

### 재현과 원인

실제64환경·seed42의 coupled sampler를 반복하는 GPU harness에서690배치가 통과하고 다음 배치의 환경44가 동일 예외로 중단됐다. 실제 로봇/선반/FK/IK/물체 형상을 초기화한 뒤 production sampler를 반복하여 실패 경로를 분리했다. 원본 로그와 실패 당시 후보 저장소·입력·형상을 보존했다. 원래 환경129의 전체 RNG 상태는 저장되지 않아 그 학습 상태를 비트 단위로 재생한 것은 아니다.

실패 행은 외부 시작이었다. 마지막 타겟 root X=-.105269m에 비해 외부 EEF 후보 X=.3202~.3433m이므로10~30cm 거리 조건을 만족할 수 없다. 내부/외부 추첨을 고정한 채 타겟/목표만 다시 뽑는 기존32회 rejection loop는 유효 조합이 있어도 연속 실패하면 학습 전체를 종료한다. 동일한 frozen 후보에 독립8,192개 명령을 넣어2,058개(25.12%)가 eligibility를 통과했다. 따라서 영구적인 IK 고장이나 전 후보 충돌과 구분된다. 거리 조건만 진단 목적으로 제거한 경우5,646개, 안전 띠 조건만 제거한 경우2,195개였다. 실제 환경 조건은 제거하지 않았다. 외부 bank256개 중 안전 띠 유효 후보는131개여서 용량 일부가 영구 부적격 자세로 채워지는 문제도 있었다.

### 변경 전후와 유지 계약

| 항목 | 변경 전 | 변경 후 |
| --- | --- | --- |
| v2 핸드 저장소 | IK·shelf clear 확인 후256개 유지 | 실제 손 전체의 안전 Y띠도 확인한 뒤256개 유지 |
| 일반 탐색 | 최대32회 명령/손 검사 | 기존32회 경로 유지 |
| v2 탐색 소진 | 즉시 예외 | 남은 행만64개 새 명령을 묶어 최대4회 검사, 각 행의 첫 승인 조합 선택 |
| 복구 후보 고갈 | 해당 없음 | 첫 복구가 실패한 뒤부터 robot-only bank를4096후보로 보충하고 현재 조건 재검사 |
| 복구 메모리 | 해당 없음 | 원본 행16개씩 처리하여16×64행으로 eligibility 텐서 상한 유지 |
| 최종 복구 실패 | count/ID만 출력 | bounded 실패 유지, 외부 ID·총 회수·복구 명령 수 추가 |
| 진단 키 | 기존 키 | v2에만 `Reset/hand_recovery_rows`, `Reset/hand_recovery_commands` 추가 |

`ProfFinalGoalSpawnV2EnvCfg`에 `goal_spawn_recovery_batches=4`, `goal_spawn_recovery_candidates=64`만 추가했다. 기존32회는 바꾸지 않으며 복구 시 최대256개의 추가 명령을 별도로 검사한다. 각 묶음은 동일 명령 제안 함수의 draw 순서대로 첫 승인 조합을 택한다. 복구 중에도 최초 외부 여부, 요청 장애물 수, 장애물 선택/배치 난수는 보존하고 새 S/G/H에 원래 obstacle packing을 실행한다. 과거 전체 장면 재사용, 개수 축소, 거리·안전 띠·충돌·IK 허용치 완화는 하지 않는다. 추가 draw와 bank 구성이 바뀌므로 수정 전후 같은 seed의 좌표가 같다고 주장하지 않는다.

목표7~15cm, S–H XY10~30cm, 실제 손 전체Y±.435m, 외부20%·좌우 간격10~18cm, 손 자세/높이, 물체 실제 외곽·경계·겹침·선분 금지 영역을 유지한다. 등록·상속·runtime·Scene·Command·Event 구성·Actor/Critic·Action·모든 Reward/Termination/Curriculum·PPO·센서도 유지한다.345production Python 파일 해시 대조에서 EnvCfg와 pose 파일2개만 바뀌었다. EnvCfg의 새v2 필드2개를 제거하면 작업 전 AST와 같고, pose는 bank 생성과 scene sampler 함수2개 및 새 recovery helper만 변경됐다. v0/v1/센서 ablation에는 복구와 안전 띠 필드가 없어 새 분기가 활성화되지 않는다.

### 검사와 실행

실패 회귀는 실제 `sample_goal_spawn_scene`과 `select_goal_hand_start`를 통과하며32회 연속 불가능한 외부 명령을 제공한다. 수정 전에는 동일 예외로1실패/1통과였고 수정 후에는 복구 성공, 기존 무복구 예외, 영구 부적격 명령의 bounded 예외·reservation 정리·비대상 행 보존을 확인했다. 실제 손 외곽이 안전 띠 밖인 후보의 bank 유지 전 제거도 회귀에 포함한다. pose·layout·segment·Warp/CPU·관측32검사 통과.

GPU 검증은 RTX4070에서 실행했다. 수정 전64환경×690배치 통과 후691번째에 같은 오류가 발생했고, 수정 후 동일seed42로64환경×2,000회=128,000장면을 모두 통과했다. 이 중3행은 일반32회를 소진해33번째 복구 배치에서 승인됐다. 모든 sampler 출력의 S–H10~30cm·목표7~15cm·손 안전 띠를 검사했다. 별도 강제 검사에서는64행 모두33개 연속 불가능한 명령을 거친 뒤 첫 복구에서 통과했다. 실패 분석의 손 상자 마스크는 실제 GPU 모델의 앞7개Arm/뒤31개Hand 마스크와 정확히 일치함도 확인했다.

강제 복구를 실제 reset event에도 연결하여64행 모두 외부 시작·일반32회 실패 뒤 복구되도록 했다. 실제 FK/메시 외곽/타겟/장애물/금지 영역 전체 검사를 통과했고 S–H21.226452~29.988815cm였다. reset 관측과 이후physics step 관측/보상도 모두 유한했다. 추가 통합 harness의 첫 실행은 검사 전용 메시 경계 초기화를 누락하여 `_verification_geometry_bounds_t` AttributeError로 중단됐으며, checker의 기존 초기화 함수를 연결한 뒤 재실행exit0·status passed를 확인했다. 이는 보조 검증 코드의 초기화 누락이고 환경 코드 추가 변경은 없었다.

실제 환경 검사는64환경×16reset=1,024장면과16physics step이다. S–H10.142031~29.988664cm, 목표7.001079~14.996986cm, 손 전체Y[-.434419,+.431387]m였고 외부203/1024=19.824%였다. 겹침·금지 영역·선분 금지·경계·자세/높이 검사 위반0건, seed 재현·부분reset 비대상 보존·유한 관측/보상 검사도 통과했다. 실제 v1/v2 구성 전체 대조는 기존7경로에 새복구 필드2개만 추가됐고 PPO는 실험명만 다르다.

```powershell
python outputs/goal_spawn_v2_ik_exhaustion/stress.py --headless --calls 2000 --output outputs/goal_spawn_v2_ik_exhaustion/after_full.json
python outputs/goal_spawn_v2_ik_exhaustion/stress.py --headless --calls 8 --force-recovery --output outputs/goal_spawn_v2_ik_exhaustion/forced_recovery.json
python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v2 --num_envs 64 --headless --skip-photos --reset-batches 16 --steps 16 --seed 42 --output-dir outputs/goal_spawn_v2_ik_exhaustion/physical
```

[원래 학습 지표](../../../../outputs/goal_spawn_v2_ik_exhaustion/original_training_metrics.json) · [수정 전 GPU 실패](../../../../outputs/goal_spawn_v2_ik_exhaustion/before_full.json) · [실패 상태 분석](../../../../outputs/goal_spawn_v2_ik_exhaustion/failure_analysis.json) · [수정 후128,000장면](../../../../outputs/goal_spawn_v2_ik_exhaustion/after_full.json) · [강제 복구](../../../../outputs/goal_spawn_v2_ik_exhaustion/forced_recovery.json) · [실제 물리 검사](../../../../outputs/goal_spawn_v2_ik_exhaustion/physical/result.json) · [기하 요약](../../../../outputs/goal_spawn_v2_ik_exhaustion/physical_summary.json) · [범위 보존](../../../../outputs/goal_spawn_v2_ik_exhaustion/scope_validation.json).

### 체크포인트 재개 학습

원본 `model_600.pt`에서2048환경·seed42·기존 PPO로600~639 총40iteration 재개 검증을 완료했다. 프로세스exit0, 상태completed·마지막checkpoint `outputs/goal_spawn_v2_ik_exhaustion/resume_600/model_639.pt`다. 원래 로그가 끝난628회를 넘겨도 리셋 예외·수치 오류 없이 진행했다. 원본 체크포인트SHA256은 전후 동일하고 기존 학습 로그를 수정/정리하지 않았다.

collection+learning40회는 평균7.635609초·중앙값7.573485초·최소7.364169초·최대8.873765초였다.40회 모두 마지노선10초 미만이지만 권장7초는 모두 초과했다. 로깅을 포함한 연속39회 wall gap도 평균7.693349초·최대8.780971초였다. 초기 회차를 포함한 결과이며 환경 수·rollout36·epoch8·minibatch4를 줄이지 않았다. 원본 run과 새 run의 직렬화 EnvCfg/PPO 전체 비교에서 EnvCfg는 새복구 옵션2개와 log_dir만, PPO는 검증 길이max_iterations90000→40만 달랐다. 관측/보상/종료/커리큘럼/제어/물성/스폰 조건과 optimizer·학습률 등은 동일했다.

[40회 실측과 전체 설정 대조](../../../../outputs/goal_spawn_v2_ik_exhaustion/iteration_timing.json) · [학습 완료 상태](../../../../outputs/goal_spawn_v2_ik_exhaustion/resume_600/training_status.json). 원래 중단 시점의 전체 시뮬레이터/RNG 상태는 없으므로 해당 순간의 정확한 재생이나 이후 장기 학습 전체의 무오류·수렴·성공률까지 증명한 것은 아니다. 재현된 동일 실패 경로, 반복 샘플러, 실제 물리와 체크포인트 재개 학습의 범위를 구분한다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v2 --num_envs 2048 --headless --seed 42 --max_iterations 40 --resilient-attempt-dir outputs/goal_spawn_v2_ik_exhaustion/resume_600 --resilient-checkpoint logs/rsl_rl/inspire_sweep_prof_final_goal_spawn_v2/2026-12-04_22-25-11/model_600.pt --resilient-target-iterations 640
```

최종 대조에서 production345파일 중2파일의 변경 범위, CPU32검사, Python compile, 원본checkpoint 불변을 재확인했다. 변경 Markdown5개 수식 검사와 두 저장소 diff 검사는 통과했다. 문서 저장소4개 파일의 링크602개(내부537·외부65)는 오류0이다. 패키지README239개 링크 검사에는 기존 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락1개가 있었고, 작업 기준HEAD의 README에도 동일 링크가 있음을 확인했다. 이번에 추가한 링크 오류는0개이며 요청 밖 과거 문서 경로는 수정하지 않았다.
