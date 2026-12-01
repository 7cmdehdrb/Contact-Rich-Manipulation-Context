# Hard-v0_3_4-IK-v3 구현

현재 계약은 하단 **후속 — 밀기 반대편 손 시작과 외부 전환·새 랜덤 사진20개**까지 적용한다. v3에서 실제 물체 크기에 따른 비활성 주차, 손 전체의 반대편 검사와 내부 실패 시 외부 전환을 사용한다. 이전 사진과 검증 기록은 변경 전 이력으로 보존한다.

2026-12-01 사용자 요청: v2를 상속하는 새 환경을 만든다. 전체 접촉력 비용 유지, 장애물 변위 비용 절반, 외부 IK 범위는 일반 v0_3_4 참조, 물체 scale 상한1.5 확대가 목적이다. 큰 물체를 통해 위에서 잡는 전략을 억제하려는 요청이며 정책의 실제 전략 변화는 아직 검증하지 않았다.

## 기준·등록

작업 시작 workspace HEAD `7ac39435f11e72919db7ef6b0f101ad8c3450eff`, 문서 HEAD `34bbb831a3ae89fa39c4c874f6f7153f8f6da3f7`. 기존 IsaacLab 변경, 미추적 `2026-12-01_prof_revision_ik_reward_balance.md`와 `03_assets/2026-12-01_reward_balance/`를 보존했다. `logs/rsl_rl`은 수정하지 않았다.

| 항목 | v3 |
| --- | --- |
| Gym ID | `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3` |
| EnvCfg | `ProfRevisionHardV0_3_4IKV3EnvCfg` → `ProfRevisionHardV0_3_4IKV2EnvCfg` 직접 상속 |
| runtime | v2와 같은 `ProfRevisionHardV0_3_4IKV1Env` 재사용 |
| PPO | `ProfRevisionHardV0_3_4IKV3PPORunnerCfg` → v2 runner 직접 상속 |
| 실험명 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v3` |

## 변경 근거와 실제 동작

### 전체 접촉력 유지·변위 비용 절반

`obstacle_all_contact_load` callable, weight−.04, 허용5N, `obstacle_load_0`–`15` 센서와 substep 계측은 v2 그대로다. 손뿐 아니라 로봇 전체·다른 물체의 동적 접촉점 normal/friction load와 정적 접촉 normal 잔차를 포함한다. 벡터 합으로 서로 상쇄하는 방식으로 바꾸지 않았다. 정적 메시 마찰·상쇄 관련 GPU 계측 제약도 [v1 기록](2026-11-30_prof_revision_hard_v0_3_4_ik_v1_implementation.md) 그대로다.

`ProfRevisionHardV0_3_4IKV3RewardsCfg`는 v2 RewardsCfg를 상속하고 `obstacle_displacement` weight만−1 →−.5로 바꾼다. 초기 유효 가시 OBB 중심의 에피소드 최대3D변위, 허용0m, 정규화.01m, 전체slot 합산 잠재 비용 cap100, 부분reset 및 환급 없는 증가량 식은 유지한다. 단일 OBB 최대변위1mm/1cm/2cm/3cm에서 누적 보상은−.005/−.5/−2/−4.5, 가중 후 에피소드 전체 하한은−50이다. cap 자체를 줄여 포화 시점을 바꾸지 않았다.

### 일반 v0_3_4의 외부 IK

참조는 `ProfRevisionV0_3_4EnvCfg`가 쓰는 `ProfRevisionEventsCfg.object_spawn.ik_params`와 `sample_initial_eef`의 실제 구현이다. 선반 좌표 X=.20+front_clearance(.08,.10), 즉 .28–.30m, Y는 타겟 root Y에서 밀기 반대쪽으로 lateral_offset .10–.18m다. goalY≤targetY이면+Y, 그 외−Y다. 목표와 무관한 선반 중심 기준±Y 띠로 해석하지 않았다.

v2의 외부 X .25–.50m / .12≤abs(Y)≤.45m 대신 위 target-relative 범위를 사용한다. 기존 후보의 X 1mm 여유로 실제 추첨 X는 .281–.299m다. Z는 부모의 기본 높이와±.02m jitter, 방향·손 굽힘·IK 품질·전체손 base앞5cm·충돌 및 경로 검사를 그대로 유지한다. 내부 X/Y 범위와80:20 안팎 혼합도 유지한다.

`ProfRevisionHardV0_3_4IKV3EventsCfg`만 `outside_reference=True`를 활성화한다. 공유 `hand_start_candidates`의 추가 분기는 기존 random draw를 재사용하여 내부 후보와 RNG 소비를 보존한다. `select_reusable_hand_start`는 현재 타겟과 밀기 방향에 대해 캐시 외부 후보를 재검사한다. 전체 인증scene 복구는 타겟·목표·손을 함께 복구하는 기존 경로다.

### scale .9–1.5와 스폰

v3 EnvCfg는 타겟과 장애물 **전체17개 물리slot**의 `spawn.scale_range`를(.9,1.1) →(.9,1.5)로 바꾼다. 형상 선택·원통 타겟·물체 개수·질량/마찰 분포는 유지한다. 크기는 기존처럼 환경 생성 시 독립 추출하고 PhysX cooking 이후 reset 동안 고정한다. episode마다 shape을 재생성하지 않는다.

공유 `spawn_revision_objects`의 기존(.9,1.1) 전용 거부 조건만 유한한 양수 오름차순 구간 검사로 일반화했다. 기본 `RevisionObjectSpawnerCfg.scale_range`는 여전히(.9,1.1)이다. 실제 root transform과 metadata bounds에 scale을 한 번 적용하며, 기존 관성 scale² 보정 및 이후 질량 보정을 유지한다.

기존 `initialize_geometry`가 이미 스케일 적용된 bounds를 읽고 `spawn_z = 1.05 - bounds_min_z`로 계산한다. 원점이 중심/바닥에서 벗어난 형상도 물체 바닥이 선반 상면 Z=1.05m에 맞는다. 임의의 고정 높이를 더하지 않는다. 타겟 yaw−π/2와 장애물의 기존 yaw 규칙은 Z 바닥 정렬을 보존한다.

확대된 bounds는 배치 반경·선반 경계·초기 타겟 추가inset·목표5–10cm·손/타겟 충돌·장애물 경로 예약·가시OBB에 전달한다. scale1.5 원통은 지름12cm/높이15cm이며 초기root XY는±4/±34cm, 목표XY는±10/±40cm 안에서 생성된다. 장애물 수·여유·검사를 줄이지 않고 기존 배치 재시도 및 인증scene 복구를 유지한다.

## 최종 전체 대조

| 항목 | v2 → v3 |
| --- | --- |
| 등록·EnvCfg·PPO | 신규ID 및 v2 직접 자식, 실험명 추가 |
| runtime·Scene 클래스·센서·물리·질량/마찰 | 동일 |
| Scene spawn | 전체17개slot scale 상한1.1 →1.5 |
| Command·목표거리·성공 | 동일,5–10cm와크기별안전경계, 성공XY≤3cm |
| Event | v1 EventCfg 상속 후 외부IK3개 설정만 추가/변경 |
| reset 순서·geometry callable·복구 예산 | 동일 |
| 외부IK·후보 재사용 | 참조target-relative구간과재검사 활성화 |
| Actor/Critic 관측·Action·제어 | 동일,108/176D 관측·12D 행동 |
| Reward | 14항 callable·params·순서 동일, obstacle_displacement weight만−1 →−.5 |
| Termination·Curriculum·일정·episode | 동일, 빈curriculum·10초 |
| PPO 정책·수치·로그키 | 실험명 외 동일 |

production7개 파일을 HEAD AST와 대조했다. 기존 EnvCfg·EventsCfg·RewardsCfg·RunnerCfg 정의와 Gym 등록은 전부 동일하다. 기존 함수 중 변경은 spawner 구간검증, 손 후보 생성·호출·재사용의 opt-in 분기뿐이다. 센서/보상 함수·runtime·배치/높이 함수는 수정하지 않았다.

실제 신규 Cfg class body를 외부 프레임워크 최소stub 위에서 실행해 자식 차이와 부모 객체 불변성을 검사했다. v2 생성→v3 생성→v2 재생성에서 v2 설정이 같았고, 차이는 weight1개·IK설정3개·17개scale뿐이었다. 이는 Isaac Sim 전체 import 검사가 아니다. 감사 스크립트·JSON은 workspace `outputs/ik_v3_validation/verify_contract.py`, `contract_result.json`이다.

## 실제 검증

CPU Python은 `C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe`다. 기본 Python에는 pytest/warp가 없고, Isaac Lab 환경에서도 standalone pxr import가 불가능하여 Isaac Sim 실행은 수행하지 않았다. 최초pytest의 기본 임시폴더 접근오류는 workspace 고유 `--basetemp`로 해결했다. 새IK 검사 작성 중 누락된fixture파라미터 `max_initial_condition`을 보완한 뒤 재검증했다.

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
$env:CUDA_VISIBLE_DEVICES=''
$taskTemp = 'outputs/ik_v3_pytest_' + [guid]::NewGuid().ToString('N')
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -m pytest src/inspire_sweep_baseline/tests/test_prof_revision_short.py src/inspire_sweep_baseline/tests/test_prof_revision_hard_v0_3_4_ik.py src/inspire_sweep_baseline/tests/test_prof_revision_precision.py --basetemp $taskTemp -q -p no:cacheprovider --tb=short
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' outputs/ik_v3_validation/verify_contract.py
```

- 최종 CPU 회귀70개 통과(7.45초). 기존v1/v2 변위·유한상한·부분reset·기하/IK 검사 포함.
- 높이15cm/지름12cm 타겟에 실제손FK·Warp IK CPU64행 실행. 내부/참조외부 모두 안전후보를 찾고 채택후보 위치오차<.5mm/회전오차<.003rad/condition≤80 확인.
- scale.9/1.1/1.5와 원점이 다른bounds를 production metadata→spawn_z 함수에 넣어 바닥정렬 확인. 1.5배 타겟10,000개 시작/목표가 크기별 경계와5–10cm 만족.
- 외부후보1024행의 방향·target-relative오프셋, 내부후보동일성, 방향변경 시 실제캐시 재사용거부 확인.
- 기존sampler8seed×2048행에서 HEAD와 출력·RNG state bitwise일치.
- production7개 compile·AST 대조 및 신규Cfg 최소stub 검사 통과.

문서 검증은 변경한5개 Markdown의 수식 검사와 양 저장소 `git diff --check`가 통과했다. `check_document_links.py --check-external`은 신규링크 오류 없이, 패키지 README에 HEAD부터 존재하는 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락1개를 보고했다. 이번 범위와 무관하여 보존했다. 실제 Markdown 렌더링은 수행하지 않았다.

학습 명령:

```bash
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3 --num_envs 2048 --headless
```

GPU tensor배치·Isaac Sim 전체Cfg import/Gym생성·실제USD/PhysX1.5배cooking·물리reset/step·PPO/장기학습·위에서잡는전략억제효과는 미검증이다. Warp가 장치목록을 출력했지만 새IK 검사 계산장치는 CPU였다. CPU회귀와bounds검사를 물리/학습 성공으로 해석하지 않는다.

## 후속 — 실제 초기화 사진20개와 큰 물체 주차 복구

같은 날 사용자가 최신 환경의 초기화 사진 약20장을 요청했다. 기존 촬영기 `outputs/hand_aware_initial_photos_20pct_top/capture.py`를 새 산출물 폴더에 복사하고 task/seed/개수만 v3에 맞게 연결했다. 촬영용으로 clone64개·간격4m·Fabric 비활성·EEF축 숨김·카메라만 설정했다. 초기 상태 분포·보상·제어·성공 판정은 사진을 위해 변경하지 않았다.

### 실제 실행에서 발견한 초기화 실패

최초 제한된 실행에서는 렌더러 cache 쓰기 거부와 기본 ground USD 다운로드 실패가 발생했다. 실패 기록을 보존하고 캐시/네트워크 접근이 가능한 실행 권한으로 재실행했다. 이어서 실제 v3 Gym 생성은 성공했지만 `env.reset()`이 `test_inactive_positions`의 `radius below 22.4cm` 예외로 중단됐다.

`diagnosing-bugs` 절차로 실제 주차 함수를 호출하는 CPU 회귀를 먼저 작성했다. 단일 큰 bounds/17개slot과 scene 상태만으로 같은 예외가 재현됐다. 후보는 (1)기존45cm 고정 격자와 확대 형상 불일치, (2)scale 중복 적용, (3)물체 수 불일치 순이었다. 물체 수는17개이며 스케일 적용metadata→bounds는 기존 경로 그대로다. 실제 bounds의 보수적 구 반경이 기존 안전한계보다 커지는 (1)이 원인이다.

수정은 `ProfRevisionHardV0_3_4IKV3EnvCfg.adaptive_inactive_parking=True`와 공통 주차함수의 opt-in 분기뿐이다. v3의 격자 간격을 `max(.45, 2*radius+.004)`로 정하고 기존 `2*radius+.002 < spacing` 검사를 유지한다. 주차 시작X3m, 로봇 reach 여유, 각slot의 정확한spawn Z, inter-environment collision filtering·cache·RNG·활성물체 배치는 유지한다. 기존v2 및 다른 환경은 옵션이 없으므로 기존45cm 격자/거부조건 그대로다. 큰물체를 끄거나 scale을 줄여 사진만 통과시키지 않았다.

회귀검사는 처음 동일 예외로 실패했고 수정 후 통과했다. 신규 큰물체 주차 및 기존 주차검사2개가 통과(2.48초)했다. 전체 v3 관련 CPU회귀는71개 통과(7.89초), 기존AST/등록/부모객체불변 감사도 수정된8개production파일 기준으로 통과했다. 최초계약 대비 추가차이는 v3의 위 옵션과 비활성물체 주차간격뿐이다. 활성배치·높이·보상·센서·PPO는 이번 후속에서 변경하지 않았다.

### 최종 촬영 결과

RTX4070·Isaac Sim5.1·D3D12·CUDA0·seed20261201로 **실제64환경의 v3 생성과 reset**이 완료됐다. 초기후보는 내부54/외부10개였다. 영역별 실제손XY의 farthest-point selection으로 내부16/외부4개를 골랐다. 이는 통과한 초기후보에서 위치 커버리지를 고른 층화표본이며 확률분포 전체의 균일표본은 아니다. 80:20은 사진 선정 개수이며 학습reset의 개수를 강제하지 않는다.

- 초기화상태20개, 사선/상단PNG 각20개(각1600×1200), 두시점JPG20개(각3200×1260), 모음2개, 로컬HTML갤러리·manifest·상태tensor·ZIP을 저장했다.
- 선택 타겟scale .91144–1.46304, 선택 장면의 활성물체scale .91144–1.47855, 장애물 개수0–5개다. 전체 환경 설정의scale범위는.9–1.5이고 표본의 최대값을1.5로 강제하지 않았다.
- 초기화 후 정책/물리step0회. 렌더 전후 전체 관절위치와 물체link상태 bitwise동일, 각사진 로봇USD위치와실제body위치오차<.01mm, 주황타겟box12개모서리와실제bounds일치 검사 통과.
- 원본40개SHA256고유성·해상도·manifest일치·사진16:4·ZIP65개파일CRC 검사를 통과했다. 상단전체모음과개별사선/두시점사진을 시각확인했다.
- Top View는 위쪽선반의 visual primitive만 잠시 숨기고 복원한다. 충돌형상은 유지한다. 사선은 일부손/물체가 팔이나기둥에 가려질 수 있어 상단시점을 함께 제공한다.

[갤러리](../../../../outputs/hard_ik_v3_initial_photos_20261201/index.html) · [상단20개모음](../../../../outputs/hard_ik_v3_initial_photos_20261201/top_20_contact_sheet.jpg) · [사선20개모음](../../../../outputs/hard_ik_v3_initial_photos_20261201/oblique_20_contact_sheet.jpg) · [전체ZIP](../../../../outputs/hard_ik_v3_initial_photos_20261201/initial_20_photos.zip) · [촬영정보](../../../../outputs/hard_ik_v3_initial_photos_20261201/manifest.json) · [촬영기](../../../../outputs/hard_ik_v3_initial_photos_20261201/capture.py)

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u outputs/hard_ik_v3_initial_photos_20261201/capture.py --headless --device cuda:0
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' outputs/hard_ik_v3_initial_photos_20261201/package_photos.py
```

최초검증의미실행항목중전체Cfg/Gym생성·실제1.5상한설정USD/PhysXcooking·CUDA64환경reset·렌더를이번에수행했다. 이후물리rollout/PPO·장기학습·2048환경성능·전략변화는여전히미검증이다. 기존사진/학습로그는보존했다.

## 후속 — 밀기 반대편 손 시작과 외부 전환·새 랜덤 사진20개

사용자가 이전 사진5·6번에서 목표가 왼쪽인데 손도 왼쪽에서 시작하는 문제를 지적했다. v3 초기화를 직접 수정하고, 반대편 내부 공간이나 안전한 IK를 찾지 못하면 선반 외부를 시도하도록 요청했다. 새 환경이나 task ID를 만들지 않았다.

### 재현과 원인

이전 manifest의 `(handY-targetY)*(goalY-targetY)>0`을 검사하니 3·5·6·11·12·13·14·15번에서 같은 방향 시작이었다. 외부 후보는 이미 반대편 Y를 사용하지만 내부 후보는 선반 전체 Y 창을 추출했고, 실제 FK 검사와 내부 캐시 재사용에 방향 조건이 없었다. 전체 scene 복구도 독립적인 방향 재검사가 없었다.

원인 후보를 내부 추출 범위, 자세 캐시, 전체 scene 복구 순으로 확인했다. 현재 production sampler를 호출하는256행 CPU 회귀를 먼저 추가하여 같은 방향 후보가 나오는 실패를 확인한 후 수정했다. 사용자의 두 예시는 실제 초기 상태 좌표로 재현했으며, 새 사진에서 문제가 없는 장면만 골라 숨기는 방식으로 처리하지 않았다.

### v3에 직접 적용한 규칙

`ProfRevisionHardV0_3_4IKV3EventsCfg`만 `opposite_push_side=True`를 활성화한다. 선반 좌표의 Y를 기준으로 goalY≤targetY이면 손은 +Y, goalY>targetY이면 손은 −Y에서 시작한다. 정확히 deltaY=0이면 기존 외부 시작 규칙과 같은 +Y를 사용한다. 좌우 밀기 방향을 위한 규칙이며, 순수 X 이동에 임의로 X 반공간 조건을 추가하지 않았다.

- 내부 후보 Y도 타겟 반대편 반창에서 추출한다. 기존 X 범위, 높이, 방향·손 굽힘, 타겟·목표 영역, 물체 수·크기, RNG draw 수는 유지한다.
- 손 중심/EEF 점만 검사하지 않는다. FK의 전체 손 collision box를 둘러싼 bounds와 회전된 타겟 physical bounds 사이의 반대편 Y 간격이 **3mm 이상**인 후보만 채택한다. 기존 충돌·선반 이동 경로·베이스·self-collision·IK condition 검사도 유지한다.
- 재사용 자세는 현재 타겟·목표에 대해 같은 전체 손 bounds 검사를 다시 수행한다. 전체 scene cache를 복구할 때도 그 cache의 타겟·목표·손 bounds를 재검사하여 이전 잘못된 방향을 복구하지 않는다.
- 내부 후보/배치가 실패한 행은 **같은 타겟·목표·장애물 수/선택ID/yaw를 유지한 채 다음 라운드에 외부 시작을 우선 시도**한다. 양쪽 모두 실패한 경우에만 기존 일정의 command 재추출 또는 인증 scene 복구로 진행한다. 공간 부족이나 IK 실패를 이유로 같은 방향의 내부 자세를 허용하지 않는다.
- 복구 예산이1라운드인 경우에도 외부 시도 대기 행은 기존의 안전한 scene cache보다 우선한다. `exterior_trial_pending`으로 외부 시도1회를 보장하고, 안전한/잘못된 cache 두 경우를 회귀검사했다. 이 보강은 전체 scene cache가 없는 최초 촬영 reset의 후보·RNG 결과에는 영향을 주지 않는다.
- 기존 외부20%는 최초 제안 확률이다. 내부 실패 시 외부로 전환하므로 최종 외부 비율은 더 커질 수 있다. 신규 로그 `Reset/hand_exterior_fallback_fraction`으로 전환 비율을 기록한다.

수정 production 파일은 `mdp/events/prof_revision.py`와 `mdp/common/prof_revision_initial_pose.py` 두 개다. 이 작업 시작 snapshot `outputs/hard_ik_v3_push_side_photos_20261201/before_source.json`과 AST 대조 결과, 기존 정의 중 변경은 v3 EventCfg 및 후보 생성·새 자세 선택·재사용 선택·scene 조합4개 함수뿐이다. 새 helper는 `opposite_push_side_clearance`다. EnvCfg와 부모 Cfg 정의는 이 작업 전후 동일하다. v2 등에는 옵션이 없어 기존 후보 출력/RNG·복구·로그 키를 유지한다.

최종 전체 대조: 등록/runtime/PPO/Scene/센서/Command/Observation/Action/Reward14항/Termination/Curriculum/일정/주차/크기/높이는 이번 작업에서 동일하다. 차이는 v3의 손 방향 검사, 내부 실패 외부 전환 및 관련 reset 로그뿐이다. HEAD 대비 전체 감사 스크립트도 부모 정의·기존 등록·부모 객체 불변성과 기존 sampler8seed×2048행 bitwise 출력을 재확인했다.

### 회귀와 실제 촬영

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
$env:CUDA_VISIBLE_DEVICES=''
$taskTemp = 'outputs/ik_v3_side_pytest_' + [guid]::NewGuid().ToString('N')
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -m pytest src/inspire_sweep_baseline/tests/test_prof_revision_short.py src/inspire_sweep_baseline/tests/test_prof_revision_hard_v0_3_4_ik.py src/inspire_sweep_baseline/tests/test_prof_revision_precision.py --basetemp $taskTemp -q -p no:cacheprovider --tb=short
```

최종 **77개 통과(7.41초)**. 내부 방향 추출, 전체 손이 타겟 쪽으로 걸치는 경우의 거부,3mm 경계, 좌우/zeroY, 내부 실패→외부 전환 시 command/6개 장애물 보존, 방향이 바뀐 내부 자세 캐시의 거부, 잘못된 전체 scene cache의 거부, 안전한 scene cache가 있어도 외부를 먼저 시도하는 조건을 포함한다. 높이15cm 타겟의 실제 손FK·Warp IK CPU64행도 새 방향 조건으로 통과했다.

`secrets.randbelow`로 새 시드 **647199179**를 생성하고 기록했다. 실제 CUDA64환경의 v3를 초기화한 뒤, 확정된 로봇 joint pose로 FK를 다시 계산했다. 타겟은 실제 quaternion으로8개 physical bound 모서리를 회전해 선반 좌표 bounds를 별도로 구성했다. 내부 검사의 helper에만 의존하지 않고 이 실제 bounds의 Y 간격과 EEF 부호를 독립 검사했다.

| 항목 | 실제 결과 |
| --- | --- |
| 초기 후보 |64개 전부 검사, 방향 위반0개 |
| 전체 손–타겟 반대편 최소 간격 |3.45798mm |
| 확정 내부/외부 |48/16개(외부25%) |
| 내부→외부 전환 |9/64개(14.0625%) |
| scene 복구 |0, 손 자세 재사용 비율.046875 |
| 초기 reset 탐색 |8라운드, 후보평균154개, command재추출계수.078125 |
| 사진 선택 |64개 중 균등 비복원 무작위20개, 영역 quota 없음 |
| 선택 결과 |내부16/외부4개가 우연히 선택됨 |
| 선택 타겟scale |.912148–1.467049 |
| 선택 장면의 활성 물체 최대scale |1.491365 |
| 장애물 수 |0–6개 모두 포함 |

동일20개 상태를 사선/상단으로 촬영했다. 원본PNG40개(1600×1200), 비교JPG20개(3200×1260), 모음2개, 갤러리, manifest, 실제 초기 상태 및64개 후보 audit tensor, 검증JSON을 저장했다. 사진 선택 전에 전체64개 방향 검사를 완료했다. 촬영 전후 관절/물체 상태 bitwise 동일, 원본40개SHA256·해상도·manifest·ZIP67개파일CRC 검사 통과. 전체 상단 모음과 개별 두시점 이미지를 직접 확인했다. 초기화 이후 정책·물리step은0회다.

[새 갤러리](../../../../outputs/hard_ik_v3_push_side_photos_20261201/index.html) · [상단20개 모음](../../../../outputs/hard_ik_v3_push_side_photos_20261201/top_20_contact_sheet.jpg) · [사선20개 모음](../../../../outputs/hard_ik_v3_push_side_photos_20261201/oblique_20_contact_sheet.jpg) · [전체ZIP](../../../../outputs/hard_ik_v3_push_side_photos_20261201/initial_20_photos.zip) · [방향 검사 결과](../../../../outputs/hard_ik_v3_push_side_photos_20261201/side_audit.json) · [촬영 정보](../../../../outputs/hard_ik_v3_push_side_photos_20261201/manifest.json) · [수정 범위 대조](../../../../outputs/hard_ik_v3_push_side_photos_20261201/source_change_audit.json)

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u outputs/hard_ik_v3_push_side_photos_20261201/capture.py --headless --device cuda:0
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' outputs/hard_ik_v3_push_side_photos_20261201/package_photos.py
```

학습·장기 성능·2048환경 부하·임의 조작 궤적의 안전성은 미검증이다. 기존 사진과 학습 로그는 보존했다. 변경 문서5개의 수식 및 양 저장소 diff 검사가 통과했다. 링크 검사는 새 링크 오류 없이 이전부터 존재하는 패키지 README의 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락1개만 보고했다.
