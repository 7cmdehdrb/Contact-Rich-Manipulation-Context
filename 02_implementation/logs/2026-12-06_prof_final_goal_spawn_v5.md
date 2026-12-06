# GoalSpawn-v5 — Revision 기반 스폰·랜덤 타겟 yaw·실제 Top-Down 50장

## 요청과 적용 범위

사용자가 Revision 생성 HTML에서 확정한 조건으로 새 GoalSpawn-v5 환경과 내부 Top-Down 오버레이 사진50장을 요청했다. 조건은 S/G 동일 허용 범위, 목표5–15cm, 타겟 yaw 랜덤, 장애물의 내부 보호영역 판정0.5r, 선반 경계 판정1.0r다. 공통 최대 반경9.15cm 여백은 폐기된 조건이다. 기존 작업트리와 로그를 보존했다. 기준 HEAD는 `d937dc32a0c01bcadb999c06d40aa41fb7749976`이며 기존 v4 관련 사용자 변경이 있는 상태였다.

[실제 사진50장 갤러리](../../../../outputs/prof_final_goal_spawn_v5_validation/gallery/index.html) · [전체 미리보기](../../../../outputs/prof_final_goal_spawn_v5_validation/gallery/contact_sheet.jpg).

## 등록·상속·최종 계약

전체 task ID는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v5`다. EnvCfg `ProfFinalGoalSpawnV5EnvCfg`, runtime `ProfFinalGoalSpawnV5Env`, PPO `ProfFinalGoalSpawnV5PPORunnerCfg`는 각각 v4의 대응 클래스를 직접 상속한다. 실험명은 `inspire_sweep_prof_final_goal_spawn_v5`다.

| 항목 | v4 | v5 |
| --- | --- | --- |
| 스폰 방식 | GoalSpawn 정렬 접근 | HTML의 Revision IK-v3-1 기반 손·물체 생성 |
| 목표 거리 | 5–15cm | 동일 |
| 타겟 초기 yaw | −90도 고정 | −180~180도 후보 랜덤 |
| 타겟 S 허용 영역 | G 영역에서 추가6cm, +X만4cm | 회전된 실제 footprint와 경계 여유4cm를 반영한 G와 동일 영역 |
| 장애물 요청 | 0–10개, 부분 배치 가능 | HTML과 동일한0–6개, 요청 전부 배치될 때까지 재탐색 |
| 장애물 경계 | 기존GoalSpawn 경계 | 선반 X±20cm/Y±50cm, 각 물체1.0r 원 전체 포함 |
| 내부 금지영역 | GoalSpawn 선분 외피 | Revision 타겟 통로·손의3원 삼각형 이동 외피·높이가 겹치는 팔 영역; 장애물 판정0.5r |
| 물체 간 분리 | 기존 배치 반경 | 전체 expanded 반경 합+cell margin 유지 |
| 손 위치 | 접근 정렬·거리10–30cm·Y안전띠 | Revision 반대Y 창·전체 손3mm 간격·IK/FK·초기충돌·이동 외피 선반 검사 |
| 외부 손 | GoalSpawn 외부 규칙 | 최초20% 추첨, 내부 실패 시 같은 S/G의 외부 손 재시도 |
| 손 높이 | 낮은/v0 기준50:50 | Revision 기준 EEF 높이±2cm |
| 관측·행동·Scene·보상·종료·커리큘럼·물성 | v4 | 최종 설정 동일 |
| PPO | v4 | 실험명만 변경 |

물체 자산8종·scale0.9–1.5와 고정17개 물체 pool 및16개 관측 슬롯을 유지한다. Actor 직접108D·장애물176D, EEF 기준 중심/크기/quaternion 관측, Arm6+Hand6 행동과50Hz 정책 주기를 유지했다. 관측 OBB의 부분 가시성·노이즈도 기존 Final 계약이다. 보상·성공 반경3cm·10초 episode와 모든 종료 term은 변경하지 않았다.

v4에서 상속한 정렬·거리·혼합 높이 관련 필드는 설정 객체에 남지만 v5 전용 sampler가 읽지 않는다. 스폰의 활성 경로는 `ProfFinalGoalSpawnV5EventsCfg` → `initialize_revision_spawn_geometry` / `sample_revision_spawn_scene`다. 기존 v4 sampler를 조건별로 변형한 것으로 설명하지 않는다.

## 구현과 기존 환경 보존

`mdp/common/prof_final_revision_spawn.py`에 전용 layout/sampler를 추가했다. yaw를 먼저 추출하고 회전된 root-to-center offset 및 XY footprint로 S/G의 허용 영역을 계산한다. 실제 손 선택에도 같은 yaw를 전달하여 물체의 회전된 AABB로 IK/FK 충돌·반대Y 간격을 검사한다. HTML은 고정 S/G/H에 맞는 각도를 수락했지만 실제 환경은 yaw/S/G를 함께 새로 생성한다. 최종 초기화 결과는 손/장애물 배치 가능성에 조건화되므로 각도의 완전 균등 최종 분포를 보장하지 않는다.

외부 EEF는 X28–30cm, 물체 원점 기준 목표 반대Y10–18cm다. 내부 후보는 X약−20~20cm/Y±45cm 중 목표 반대편이다. 최초 외부 추첨20% 뒤 내부 실패→외부 fallback이 있으므로 최종 외부 비율은20% 고정이 아니다. 배치 예산 소진으로 학습을 종료하는 예외 대신 실패 행만 새 후보를 계속 탐색하며32회마다 진행 로그를 남긴다. 물체 수를 임의로 줄이거나 과거 장면을 복제하지 않는다. 드문 불가능 조합의 무한 탐색 여부를 수학적으로 증명한 것은 아니다.

공유 함수 변경은 `select_hand_start(..., target_yaw=None)`과 `reset_goal_spawn_scene(..., scene_sampler=None)`의 선택적 인자 두 개다. 기본값일 때 기존 연산 경로를 유지한다. v5 runtime만 명시적 seed에 layout/외부 손 RNG를 다시 초기화한다.

[소스 보존 대조](../../../../outputs/prof_final_goal_spawn_v5_validation/source_audit.json): 작업 전582개 Python 중575개 byte 동일. 나머지7개는 v5 추가 정의/등록과 위 두 선택적 hook만 제거하면 이전 AST와 정확히 일치한다. 기존 v4 변경 파일·테스트·체크포인트·학습 로그를 보존했다. [전체 설정 차이](../../../../outputs/prof_final_goal_spawn_v5_validation/report.json)는 이벤트 geometry/sampler, Revision 손 파라미터4개, 장애물 수10→6, 추가 inset6→0cm 및 베이스 완화2→0cm만이다. PPO는 experiment_name만 다르다.

## 실제 사진과 관측 오버레이

seed26120615의 실제128환경 reset에서50장면을 선택했다. 타겟8종·위치·목표·yaw가 다양하도록 선택했으며 방향 수는 Right19/Left21/Push5/Pull5, 내부 손32/외부18이다. 타겟 yaw는 선택 사진에서−173.24~167.78도다. 물리 초기화 후 정책 행동을 적용하기 전에 촬영했다.

내부 Top-Down은 상단 선반 아래의 orthographic 카메라,1600×1000이다. 주황 T와 초록 Oxx는 `env.reset()`의 Actor 입력 `policy.target_obs_state`와 `obstacles`를 EEF→world로 복원한 실제 관측용 OBB다. 가려진 물체는 valid OBB가 없거나 여러 가시 조각을 가질 수 있다. 실제 물체 전체 cooked bounds로 대체하지 않았다. 원시 Actor tensor·노이즈 관측 버퍼와 좌표·크기·회전의 일치를 전부 확인했다.

S는 초기 과업 기준점(`goal_command - sweep_dir`), G는 실제 command의 목표점이다. 물리 전체 중심 기준 S/G도 각 사진의 `scene.json`에 별도로 저장했다. H는 손 EEF다. 같은 폴더의 `_clean.png`는 오버레이 없는 원본이며 사선 보조 촬영도 함께 보존했다. 갤러리는 요청한 내부 Top-Down50장만 보여준다.

[갤러리 검증](../../../../outputs/prof_final_goal_spawn_v5_validation/gallery_verification.json): PNG50개 디코드·1600×1000·Actor OBB 복원 일치 통과. 대표 원본 화면과50장 contact sheet를 직접 확인했다.

## 검증 결과와 재현

- CPU27검사 통과: 새 yaw/domain/반경 구분3개와 기존 v4/pose 회귀24개.
- 실제128reset: 요청 장애물 전부 배치, 장애물1.0r 선반 경계 위반0,0.5r 내부 보호영역 위반0, 물체 간 전체 반경 간격 및 회전된 S/G 경계 검사 통과.
- 실제128reset yaw 범위−173.24~179.19도, 최종 외부52/128. 이 값은 해당 seed의 실측이며 최초20%와 구분한다.
- 환경 생성+첫 reset20.47초. 정책16step·유한 관측/보상·8행 부분 reset 통과. 학습 iteration 시간은 측정하지 않았다.
- 별도16환경 [회귀 검사](../../../../outputs/prof_final_goal_spawn_v5_validation/regression/report.json): 같은 seed 재실행 시 물리 상태와 관측 exact 일치, 손 후보40회 연속 실패 강제 주입 후 실제 IK로 복구, 부분 reset의 나머지 물체 상태 exact 보존.
- 처음 smoke의 부분 reset은 Gym wrapper에 지원되지 않는 `env_ids`를 넘겨 검사기에서 실패했다. 검사기를 `raw.reset(env_ids=...)`로 수정했고 이후 본 촬영과 회귀가 통과했다. 초기 CPU1개 실패는 멀리 둔 테스트 손의 EEF-relative offset 설정 오류로 수정했다.

작업 디렉터리는 workspace root다. 실제 실행은 `C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe`로 아래 스크립트를 호출했다.

```powershell
python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn_v5.py --headless --num_envs 128 --photos 50
python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn_v5.py --headless --num_envs 16 --photos 0 --output outputs/prof_final_goal_spawn_v5_validation/regression
python -m pytest src/inspire_sweep_baseline/tests/test_prof_final_spawn_v5.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v4.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_pose.py -q -p no:cacheprovider
```

학습 진입 명령은 아래와 같다. 이번 작업에서 학습은 실행하지 않았다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v5 --num_envs 2048 --headless
```

장기 학습·정책 성공률·2048환경 PPO 처리속도·모든 reset 조합의 유한시간 완료는 미검증이다. 완화한 보호영역은 조작 중 간섭을 배제한다는 보장이 아니다.

## 후속 — v5 센서 관측 ablation 3종

사용자가 동일 조건의 wo 환경3개를 추가 요청하여 기본v5를 직접 상속하는 EnvCfg와 PPO Runner를 추가했다. runtime은 `ProfFinalGoalSpawnV5Env`를 공유한다. 변경 전에는 기본v5만 있었으며 변경 후 아래3종을 독립 등록했다. 각 ID 앞에는 `inspire_sweep_baseline/`을 붙인다.

| Task ID | 제거 관측 | Actor/Critic 직접 입력 | experiment_name |
| --- | --- | --- | --- |
| `Inspire-Sweep-Prof-Final-GoalSpawn-woFT-v5` | wrist_wrench6D | 102D | `inspire_sweep_prof_final_goal_spawn_woft_v5` |
| `Inspire-Sweep-Prof-Final-GoalSpawn-woTactile-v5` | tactile17D | 91D | `inspire_sweep_prof_final_goal_spawn_wotactile_v5` |
| `Inspire-Sweep-Prof-Final-GoalSpawn-woFT-Tactile-v5` | 두 term23D | 85D | `inspire_sweep_prof_final_goal_spawn_woft_tactile_v5` |

기존 `ProfFinalWoFTObservationsCfg` / `ProfFinalWoTactileObservationsCfg` / `ProfFinalWoFTTactileObservationsCfg`를 재사용한다. 실제 센서는 남기고 Actor/Critic 관측 term만 제외한다. 장애물 관측176D와 encoder 출력16D는 공통이다. encoded 입력은118/107/101D, export 입력은278/267/261D다. 스폰의 타겟yaw·목표5–15cm·S/G범위·장애물0–6·내부0.5r/선반1.0r·손/외부fallback과 보상·제어·종료·노이즈는 기본v5 그대로다. 서로 다른 observation 차원이므로 기본v5 체크포인트를 그대로 resume하는 호환성은 제공하지 않는다.

기존 `envs/prof_final_envs.py`, `agent/prof_final_ppo_cfg.py`, 패키지 `__init__.py`에 정의/등록만 추가했다. [소스 대조](../../../../outputs/prof_final_goal_spawn_v5_ablations/source_audit.json)에서 세 파일의 기존 AST가 작업 전과 동일함을 확인했다. 기존 검증기 `scripts/check_prof_final.py`에는 `--goal-spawn-v5`를 추가하여 같은 계약·모델·GPU 검증 절차를 사용한다. config-only 실행은 물리 snapshot 비교에서 제외하도록 분기했다.

[최종 검증 결과](../../../../outputs/prof_final_goal_spawn_v5_ablations/result.json)는 passed다. 기본v5와3종 각각 실제 GPU16환경 reset·16step·부분reset을 통과했고 관측/보상은 모두 유한값이었다. 같은 seed137의 물체 상태·로봇 관절·목표·활성 mask·외부 여부가 모든 변형에서 atol1e-6/rtol0 이내 일치했다. 전체 설정 대조에서 환경은 지정 관측 term 제거만, Runner는 experiment_name과 Actor/Critic raw 차원만 달랐다. 실제 관측으로 Actor/Critic forward 및 encoder16D 결합을 확인했고, 각 등록 Runner로 합성 rollout의 PPO update·양쪽 장애물 encoder gradient 갱신·export 입력 차원을 검증했다. 부분reset은 다른 행의 OBB를 보존했다. 장기 학습·성공률·대규모 처리속도는 미검증이며 학습 로그와 체크포인트는 수정하지 않았다.

검증 실행:

```powershell
python src/inspire_sweep_baseline/scripts/check_prof_final.py --goal-spawn-v5 --all-variants --headless --num_envs 16 --steps 16 --output-dir outputs/prof_final_goal_spawn_v5_ablations
```

학습 예시(이번 작업에서 학습은 실행하지 않음):

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-woFT-v5 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-woTactile-v5 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-woFT-Tactile-v5 --num_envs 2048 --headless
```
