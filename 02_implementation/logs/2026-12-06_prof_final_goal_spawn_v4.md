# GoalSpawn-v4 — 정렬 접근·초기 여백·목표5–15cm

## 요청과 변경 범위

사용자는 `outputs/visualizations/goal-conditioned-spawn-aligned-margin-view.html`에서 검토한 스폰 변경안을 기반으로 목표 거리만5–15cm로 바꾼 GoalSpawn-v4를 요청했다. HTML은 수정하지 않는다. 실제 환경을 돌려 S/G/H와 정책 OBB 및 새 규칙을 오버레이한 배치 사진 약100장을 골고루 촬영한다.

스폰 변경은 앞서 채택한 비-Pull 접근 정렬과 가장자리 추가 여백만 적용한다. Revision 경로 gate 복원은 사용자가 거절했고, Pull 별도 수정은 보류했으므로 넣지 않는다. 새 환경을 v3의 직접 자식으로 추가하고 기존 v0/v1/v2/v3와 ablation을 보존한다.

## 최종 계약과 변경 전후

| 항목 | v3 | v4 |
| --- | --- | --- |
| task | `Inspire-Sweep-Prof-Final-GoalSpawn-v3` | `Inspire-Sweep-Prof-Final-GoalSpawn-v4` |
| 목표 XY 거리 | 7–15cm | 5–15cm |
| 시작 추가 여백 | 0cm | 6cm, 베이스 방향(+X)만 4cm |
| 비-Pull H 위치 | 기존 목표 반대 반평면 | 기존 조건과 접근각≤45도·횡거리≤10cm의 교집합 |
| Pull | 목표 +X 기준±15도, 기존 손 규칙 | 유지 |
| 손–타겟 XY 거리 | 10–30cm | 유지 |
| 배치 탐색 예산 소진 | 기본32회+복구4회 뒤 예외 | 실패 행을 새 후보로 계속 탐색 |
| 장애물 | 요청0–10개, 부분 배치 허용 | 유지 |
| 전체 손 안전 띠·실제 FK/IK/충돌 | 기존 검사 | 유지 |
| 손 회전·굽힘·혼합 높이 | v3 | 유지 |
| 관측/행동/보상/종료/커리큘럼/물성 | v3 | 동일 |
| PPO | v3 | 동일, experiment_name만 v4 |

전체 task ID의 접두사는 `inspire_sweep_baseline/`다. EnvCfg/Runtime/Runner는 각각 `ProfFinalGoalSpawnV4EnvCfg`, `ProfFinalGoalSpawnV4Env`, `ProfFinalGoalSpawnV4PPORunnerCfg`이며 v3의 대응 클래스를 직접 상속한다.

접근각은 목표 방향의 반대 벡터와 S→H 사이의 XY 각도다. 손 자체의 회전각을 변경하는 규칙이 아니다. 횡거리는 S를 지나는 목표 방향 직선에서 H까지의 수직 XY 거리다. Pull은 두 추가 조건에서 제외한다. 기존 최소 거리·목표 반평면·외부 시작·손 형상/IK 검사는 계속 적용한다.

추가 여백은 기존 물체 경계 여유2cm와 workspace inset2cm에 더한다. 최초 구현은 사방6cm였으며 아래 후속 요청으로 베이스 방향(+X)만4cm로 완화했다. 해당 실제 타겟의 cooked bounds/회전/크기를 반영해 초기 중심 영역을 줄이고, 목표 영역은 그대로 둔다. HTML의5×5cm 예시 크기를 실제 환경에 고정하지 않는다. 실제 물체8종과 scale0.9–1.5를 유지한다.

코드는 기존 역할별 파일6개에65줄을 추가했다. 순수 평면 조건은 `mdp/common/prof_final_spawn_layout.py`의 `aligned_hand_domain_mask`, 적용 지점은 `prof_final_spawn_pose.py::_shared_eligible`다. 새 설정 필드가 있을 때만 추가 필터를 적용하며 bank의 실제 FK EEF 위치로 현재 타겟/목표를 검사한다. 일반 및 복구 경로가 같은 선택 함수를 사용하므로 필터 우회가 없다. 환경 디렉토리 구조와 HTML을 바꾸지 않았다.

전체 EnvCfg 대조의 차이는 최소 목표 거리, 추가 여백, 추가 접근각/횡거리 필드4개뿐이다. Action/Observation/Command/Reward/Termination/Curriculum/Sim/Scene 차이는0개다. Runner는 experiment_name만 바뀐다. 기존6개 EnvCfg/Runner 설정은 변경 전 코드와 동일했다.

## 최초 실제 실행과 사진 선별 — 베이스 방향 완화 전

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_goal_spawn_v4_validation/check.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v4 --num_envs 64 --reset-batches 32 --steps 16 --photos-per-direction 25 --outside-photos-per-direction 5 --policy-obbs --seed 137 --headless --output-dir outputs/prof_final_goal_spawn_v4_validation/raw
```

실제64환경×32배치=2,048reset을 검사하고 승인된 장면100개를 촬영했다. 추가 사전 검증은64환경×4배치=256reset이다. 촬영을 위해 손/물체/목표를 옮기지 않았다. 방향별25장, 손 내부80장/외부20장을 선별했다. 후보 간 S/G/H 좌표를 정규화한 거리로 다양성을 우선하고, S와 G는 기존 선택과 각각1.25cm 이상 떨어진 장면을 골랐다. 방향 각도 중복도 제한했다. 방향/내외부 할당은 검토용 사진 구성이지 학습 스폰의 발생 빈도 추정이 아니다.

100장의 목표 거리는5.380–14.935cm, 비-Pull 접근각 최대44.072도, 횡거리 최대9.9982cm다. 시작점 X는−7.461~7.473cm/Y는−29.826~30.407cm, 목표점 X는−12.958~13.937cm/Y는−32.827~35.368cm, H는 X−16.411~32.737cm/Y−34.917~37.523cm에 분포한다. 1mm 단위 고유 S/G는 각각100개, H는84개이며 실제 손 bank 후보를 재사용한 일부 H가 있다. 물리적으로 가능한 범위 내 분포이며 직사각형 전체의 통계적 균등분포를 주장하지 않는다. 타겟8종이 모두 포함됐다.

사진에는 실제 S/G/H, actor 관측에서 복원한 T/Oxx OBB, 기존 이동/정면 확장 금지 영역, 새 평면 손 접근 범위 및 실제 타겟 크기에 따른 초기 중심 사각형을 표시했다. 파랑은 추가 평면 조건이며 전체 IK 가능 영역이 아니다. 분홍 테두리는 초기 타겟 중심의 추가 여백 영역이다. noisy OBB는 물체 전체의 정답 상자가 아니다.

- [100장 갤러리](../../../../outputs/prof_final_goal_spawn_v4_validation/gallery/index.html)
- [100장 모음](../../../../outputs/prof_final_goal_spawn_v4_validation/gallery/segment_sweep_sim_contact_sheet.png)
- [S/G/H 위치 분포](../../../../outputs/prof_final_goal_spawn_v4_validation/gallery/distribution.png)
- [PNG100장 ZIP](../../../../outputs/prof_final_goal_spawn_v4_validation/topdown_100_overlay_png.zip)

원본 사진과 scene.json은 `outputs/prof_final_goal_spawn_v4_validation/raw/<scene_id>/`, 결과는 `raw/result.json`, 최종 검사는 `delivery_validation.json`에 저장한다. 각 scene의 사선 원본도 보존했다. 기존 HTML 및 기존 영상·학습 로그는 수정하지 않았다.

## 최초 검증과 부모 보존 — 베이스 방향 완화 전

- CPU28검사 통과: 신규3검사와 기존 손/배치 회귀. 45도·횡10cm 경계, 바로 밖, Pull±15도/바깥, zero-goal, broadcasting, 시작 여백과 목표 영역 분리 및5–15cm 샘플을 검사했다.
- 실제2,048reset의 목표 거리·접근각/횡거리·실제 형상 여백·손 띠·반평면·물체 겹침·금지 영역·선분 금지 영역·초기 손 방향/높이를 독립 검증했다. 위반0개다.
- 같은 seed 재초기화의 물체·관절·H·목표·활성 mask·외부 추첨·요청 수가 exact 일치했다. 부분 reset 시 비대상 물리와 frozen 관측을 보존했다.16step의 모든 관측/보상이 finite였다.
- 기존 정의1,472개의 AST가 동일하다. 유일하게 확장한 기존 `_shared_eligible`은 v4 필드가 없는 경우 추가 계산을 하지 않는다. v3/seed421/64환경을 변경 전 함수와 직접 비교해 물체·관절·목표·active mask·policy/obstacles 관측을 모두 bitwise 동일하게 확인했다. `parent_preservation.json`에 저장했다.
- 100개 오버레이 PNG의1280×800 해상도와 decode, 각 방향/내외부 수, 모든 규칙을 다시 확인했다. 실제 외부 Push/내부 Right 사진을 직접 시각 점검했다.
- ZIP의 PNG100개와 CRC 검사를 통과했다(38.72MiB). 위치 분포 그림도 직접 확인했다. 문서 수식4개 파일 검사, 전체 문서 링크 검사(오류0개), 양쪽 저장소 diff 공백 검사를 통과했다. 변경 전 core345개 중6개만 수정됐고 나머지339개는 hash가 동일하다. 신규 회귀 검사 파일은 별도로 추가했다.

학습 실행은 다음과 같다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v4 --num_envs 2048 --headless
```

이번에는 장기학습·PPO 속도·성공률 개선·2048환경 동시 학습은 수행하지 않았다. 생성 환경과 실제 배치 검증 및 사진 촬영의 완료를 학습 성능 개선으로 해석하지 않는다.

## 후속 — 베이스 방향 시작 여백 완화·외부 시작 검증

사용자는 분홍/빨간 초기 타겟 중심 사각형을 베이스 방향으로 조금 완화하고, 외부 시작20% 유지 여부와 좌우로 과도하게 치우친 외부 시작의 차단 여부를 확인하도록 요청했다. 소폭 완화를2cm로 정해 v4의 `target_spawn_front_relaxation_m=.02`를 추가했다. 시작 추가 여백은 +X만6→4cm, −X와 ±Y는6cm다. `SegmentSweptSpawnLayout.spawn_bounds`의 상한 X만2cm 늘린다. 목표점 영역·거리5–15cm와 손 규칙은 유지한다. 생성자에서 완화량이 유한하고0 이상 추가 inset 이하인지 검사한다.

공유 이벤트는 새 필드가 없는 환경에0을 전달한다. 기존 버전의 시작/목표 영역을 유지하며 v4 직접 수정으로 처리했다. 수정 파일은 cfg·segment layout·geometry 이벤트3개와 기존 회귀 검사 파일이며 폴더 구조를 변경하지 않았다. HTML과 기존100장 이미지·ZIP은 수정하지 않았고 사방6cm였던 완화 전 자료로 표시했다.

외부20%는 `sample_goal_spawn_scene`에서 한 번 추첨하고 정상 재시도와 복구 명령 재추첨 전체에 걸쳐 보존된다. 외부를 내부로 대체하는 fallback은 없다. 손 전체 FK bounds의 Y 범위를 선반 기둥 안쪽 반폭45.5cm−경계2cm=±43.5cm 안에 제한하며 내부/외부에 공통 적용한다. bank 사전 검증과 현재 장면별 재검증에 모두 적용되고 수치 여유0.1mm가 있다. EEF만 검사하는 조건이 아니다. 외부 EEF는 X30–40cm, 타겟 중심 기준 |ΔY|10–18cm, 전체 손 X≥20.5cm 조건도 유지한다. 좌우 끝을 막는 별도 수정은 필요하지 않았다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_goal_spawn_v4_validation/check.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v4 --num_envs 64 --reset-batches 16 --steps 16 --skip-photos --policy-obbs --seed 137 --headless --output-dir outputs/prof_final_goal_spawn_v4_validation/front_relaxation/native
```

실제64환경×16배치=1,024reset 통과. 외부212회=20.703%로20% 추첨과 일치하는 표본이며, 사진 할당으로 맞춘 비율이 아니다. 전체 손 Y 띠 위반0개. 외부 손 전체 Y 범위는−43.238~43.366cm, 외부 EEF Y는−35.855~37.882cm였다. 확장 전 +X 상한을 넘는 새 허용 띠 안에서217개 타겟 시작을 확인했다. 목표/시작 경계·접근 제한·형상 겹침·금지 영역 검사를 통과했고 같은 seed 물리/외부 추첨 재현과 부분 reset 보존 및16step 관측/보상 유한값도 통과했다.

CPU29검사 통과: 새 비대칭 경계 검사에서 +X 상한만2cm 이동하고 다른 세 경계·목표 영역 보존, 새 띠에서의 생성, 목표5–15cm, 잘못된 완화량 거부를 확인했다. 기존 전체 손 Y 띠/외부 끝단 거부·복구 검사를 포함한다. pytest cache 쓰기 경고1개는 검사 결과에 영향이 없었다.

v3/seed421/64환경에서 현재 layout과 완화 전 layout으로 reset을 각각 수행해 물체·관절·목표·active mask·policy/obstacles 관측이 모두 bitwise 동일함을 확인했다. 수정 대상3개 정의를 제외한 기존1,474개 정의 AST가 동일했고 전체 코드 대조에서 이번 변경은 프로덕션3개 파일과 기존 테스트1개뿐이었다. 전체 EnvCfg 비교는 v4의 추가 완화량 필드를 포함한5항목만 차이나며 관측/행동/보상/제어·PPO는 이전 계약과 같다. 부모 비교 결과 JSON과 assertion은 통과했으나 PowerShell 래퍼는 exit1을 반환했고 v3의 구버전 경고가 NativeCommandError로 기록됐다. 별도 Python traceback은 없었으며 exit1의 원인은 확정하지 않았다. 부모 비교 프로세스의 정상 exit0을 확인했다고 해석하지 않는다. v4 본 검증 프로세스는 exit0이었다.

실제 원시 결과는 [리셋 검증](../../../../outputs/prof_final_goal_spawn_v4_validation/front_relaxation/native/result.json), [요약](../../../../outputs/prof_final_goal_spawn_v4_validation/front_relaxation/summary.json), [부모 보존](../../../../outputs/prof_final_goal_spawn_v4_validation/front_relaxation/parent_preservation.json), [소스 범위 대조](../../../../outputs/prof_final_goal_spawn_v4_validation/front_relaxation/scope_preservation.json)에 저장했다. 문서 수식4파일·문서 링크755개 파일 및 외부 산출물 링크·양쪽 저장소 공백 검사를 통과했다. 완화 후 새 사진 촬영과 정책 성공률 평가는 수행하지 않았다.

## 후속 — 탐색 예산 소진에 따른 학습 중단 경로 제거

사용자는 적합한 초기 배치를 찾지 못해 Exception으로 학습이 강제 중단되는 경로를 점검하고 제거하도록 요청했다. 대상은 현재 작업 중인 GoalSpawn-v4이며 기존 버전은 보존한다. 수정 전 소스와 재현 산출물은 `outputs/prof_final_goal_spawn_v4_validation/reset_recovery/`에 보관했다.

실제 `sample_goal_spawn_scene`와 손 선택 함수를 호출하는 CPU 재현을 먼저 만들었다. 600번째 명령 배치 이후에만 유효한 외부 손/타겟 조합이 나오게 하면 기존32회+복구4회가 먼저 끝나 `Goal-conditioned hand IK budget exhausted: count=1, ... rounds=36, recovery_commands=256`으로 중단됐다. 손 후보 풀 생성도 처음9개 batch가 비어 있으면8개 batch 이후 `Goal-conditioned hand reservoir found no collision-free IK poses`로 중단됐다. 수정 전 재현은2실패/6통과였다. 가설 중 장면 예산과 후보 풀 예산이 모두 실제 원인이었으며, 단순히 첫 번째 한도만 늘리면 두 번째 경로가 남는다.

v4의 `goal_spawn_retry_until_found=True`만 추가했다. `sample_goal_spawn_scene`은 기존 기본/복구 예산 이후에도 pending 행만 새 명령과 검증된 손 후보로 계속 탐색한다. 매 복구 batch는 기존64명령, 원래 행16개 단위로 나눠 검사하여 한 번의 메모리 사용량을 유지한다. 손 후보 풀도8batch 후 여전히0개이면 새 IK 제안을 계속 생성한다. 안전한 후보가 있으면 기존 유한 탐색 결과를 그대로 반환한다. 최초 초과와 이후 지수 간격으로 진행 로그를 출력하고 `Reset/hand_extended_recovery_rounds`, `Reset/hand_reservoir_empty_retries`를 추가했다.

외부20% 추첨은 한 번만 수행하고 모든 재시도에 유지한다. 요청 장애물 수·물체 종류/크기·시작/목표 영역·목표5–15cm·손 정렬/거리/전체 Y띠·FK/IK/충돌 검사를 완화하거나, 과거 장면을 재생하거나, 실패 행을 유효한 것처럼 반환하지 않는다. 이미 완료한 행은 재탐색하지 않는다. 기존 버전은 새 필드가 없어 종전의 유한 예산 동작을 유지한다. 전체 설정 차이는 새 bool 필드1개이며 관측/행동/보상/종료/Scene/제어/PPO는 변경하지 않았다. 수정한 프로덕션 파일은 `envs/prof_final_envs.py`와 `mdp/common/prof_final_spawn_pose.py`다.

상속된 경로도 확인했다. 현재 스폰 클래스의 물체 배치는 Torch/Warp 모두 best-effort이며 장애물 일부가 못 들어가는 경우 packed=True와 실제 개수를 반환한다. Hard 부모의 `Hard box packing exhausted`는 이 override에서 호출하지 않는다. coupled scene sampler가 손 관절까지 반환하므로 별도 비-coupled `Fast reset IK failed` 분기도 사용하지 않는다. 지지면/복제 로봇 frame 불일치, 잘못된 shape·설정, 시작/목표 영역 자체가 불가능한 경우의 검사와 사용자 중단은 그대로다. 이는 무작위 탐색 예산 소진과 구분한다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -m pytest src/inspire_sweep_baseline/tests/test_prof_final_spawn_pose.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v4.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_layout.py -q -p no:cacheprovider
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_goal_spawn_v4_validation/check.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v4 --num_envs 64 --reset-batches 16 --steps 32 --skip-photos --policy-obbs --seed 137 --headless --output-dir outputs/prof_final_goal_spawn_v4_validation/reset_recovery/native
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_goal_spawn_v4_validation/check_recovery_faults.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v4 --num_envs 64 --reset-batches 2 --steps 520 --skip-photos --policy-obbs --seed 137 --headless --output-dir outputs/prof_final_goal_spawn_v4_validation/reset_recovery/injected
```

검증 결과:

- CPU32검사 통과. 실제 외부 선택을600batch 초과까지 실패시킨 뒤 복구하고 외부flag·안전 검사·reservation 해제를 확인했다. 후보 풀도9batch 실패 뒤 복구하며 안전Y띠 밖 후보는 계속 거부했다. 기존 버전의 유한 예산 검사도 통과했다.
- GPU 일반1,024reset 통과. 외부212회(20.703%), 전체 배치 규칙·seed 재현·부분reset 보존·32step 관측/보상 유한값 검사가 통과했으며 추가 복구는0회였다.
- GPU 실패 주입에서는 최초9batch IK 후보를 불합격, 환경ID0의 최초40회 선택을 불합격으로 만들어 종전 두 한도를 모두 초과시켰다.41회차에 완료하고 추가 복구5회·빈 풀 추가2batch를 기록했다. 다른 행은 먼저 완료하고 pending1행을 재탐색하는 로그를 확인했다. 외부flag도 유지했다.
- 실패 주입 뒤520step을 계속 실행해64episode의 timeout/자동reset을 완료했다. 모든 관측/보상이 finite였고 프로세스exit0이었다. 일반 검사도exit0이었다.
- v4/seed421/64환경의 정상 경로를 수정 전 sampler/손 풀 생성 함수와 비교해 물체·관절·목표·active mask·policy/obstacles 관측이 bitwise 동일함을 확인했다. 전체 EnvCfg 차이는 `goal_spawn_retry_until_found=True` 필드1개였다. 기존 정의1,474개의 AST가 동일했고 이번 소스 변경은 프로덕션2개 파일과 기존 테스트1개뿐이었다. 대조 프로세스도exit0이었다. [정상 경로·설정 보존](../../../../outputs/prof_final_goal_spawn_v4_validation/reset_recovery/normal_preservation.json) · [소스 범위](../../../../outputs/prof_final_goal_spawn_v4_validation/reset_recovery/scope_preservation.json).

원시 결과는 [일반reset](../../../../outputs/prof_final_goal_spawn_v4_validation/reset_recovery/native/result.json), [GPU 실패 주입·자동reset](../../../../outputs/prof_final_goal_spawn_v4_validation/reset_recovery/injected/result.json), [CPU 회귀](../../../../outputs/prof_final_goal_spawn_v4_validation/reset_recovery/tests.log), [수정 전 재현](../../../../outputs/prof_final_goal_spawn_v4_validation/reset_recovery/repro_before.log)에 저장했다.

이번 조치는 유한 탐색 횟수에 도달해서 발생하는 중단을 방지한다. 어려운 행은 reset 대기시간이 길어질 수 있다. 임의의 잘못된 설정에서 유한 시간 내 성공을 보장하지 않으며 장기 학습·PPO 속도·성공률 개선은 미검증이다.
