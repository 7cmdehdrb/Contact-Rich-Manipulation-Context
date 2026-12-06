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

## 후속 — 타겟 가림에 따른 초기 reset 중단 수정

사용자의 Linux 학습에서 기본v5와 wo3종 모두 `RslRlVecEnvWrapper`의 첫 reset 중 `Hard layout occluded its target: envs=[170]`이 발생했다. 기존 소규모 reset/사진 검증은 이 희귀 조건을 포함하지 못했다. 원인은 내부 보호영역0.5r·선반 경계1.0r 검사에 통과한 장애물도 정면에서 타겟을 가릴 수 있는데, v5 sampler가 실제 관측 가능 여부를 수락 조건에 포함하지 않았기 때문이다. 이동 공간 확보와 정면 가시성은 서로 다른 조건이다.

실제 `RevisionRandomYawSpawnLayout.pack`과 Warp `observe_goal_spawn_batch`를 연결한 seed42/128장면 CPU 재현에서 완료 장면의 status1을 검출했다. `test_packed_scenes_have_a_visible_target`는 수정 전 `Hard layout occluded its target` assertion으로 실패했고 수정 후 통과했다. 랜덤 yaw를 제거하거나 센서 관측 제외 여부를 바꿀 필요 없이 같은 좌표·동일 관측 계산기로 재현된다.

수정은 다음과 같다.

- v5 `pack`이 최종 snapshot과 같은 회전 bounds 및 정면 observer를 적용한다. 실제 설정의 최소 폭/비율을 사용하고 타겟이 누락된 장면은 기존 재탐색 루프에서 새로 샘플링한다. 요청 장애물 수는 그대로 유지한다. 관측 overflow의 기존16슬롯 선택은 계속 허용한다.
- 실제 물리 좌표 기록 이후에도 누락되면 `TargetOccludedError(RuntimeError)`에 포함된 실패 env ID만 새로 배치한다. 이 경로는 v5 Events의 `retry_occluded_target=True` opt-in으로만 활성화된다. v0–v4와 Revision의 기본 예외 동작은 유지한다. 다른 RuntimeError를 포괄적으로 무시하지 않는다.
- 재시도 횟수 소진으로 종료하지 않으며32회마다 진행을 출력한다. `Reset/target_visibility_rejections`와 `Reset/target_snapshot_retries`를 기록한다. 관측 값을 꾸며내거나 가시성 기준을 완화하거나 장애물을 삭제하지 않는다.

최종 구성 변화는 v5 Event의 retry opt-in1개와 이 가시성 검증/재탐색뿐이다. yaw·S/G범위·목표 거리·내부/선반 반경·관측 차원·센서·보상·성공·종료·제어·PPO는 유지한다. 공유 예외는 기존 RuntimeError의 하위형이며 메시지와 실패 조건은 동일하다. 기본v5 및 직접 상속하는 wo3종에 함께 적용된다.

재현·검증 자료는 `outputs/prof_final_goal_spawn_v5_occlusion_fix/`에 보존한다. CPU 재현 및 관련 v4/pose 회귀28검사는 통과했다.

기존 검사 누락을 재현하는 `check_gpu.py --reproduce-old --num_envs 2048`는 seed42의 실제 `RslRlVecEnvWrapper` 첫 reset에서 사용자와 정확히 같은env170 오류를 발생시켰다. 수정본 [기본v5 GPU 결과](../../../../outputs/prof_final_goal_spawn_v5_occlusion_fix/gpu_main/result.json)는 같은2048/seed42에서 초기 가림 후보1개를 재탐색하고 PPO2iteration·72step 학습을 통과했다. 초기 requested/actual 평균은 모두2.99658이며 부분 배치0이다. 이후 최종 snapshot의 특정 행을3회 연속 status1로 강제하여 재배치 복구를 확인했다. 이미 정상인 reset 행과 reset 대상이 아닌 행의 물리 상태/관측 보존을 exact 검사했다.

이 검증은 Windows11/RTX4070에서 수행했으며 사용자 Linux 서버를 직접 실행한 것은 아니다. 원래 오류가 같은env ID에서 재현됨을 확인했다. 장기 학습과 성공률은 평가하지 않았다. PPO2회 소요는32.17/43.82초로 작은 표본이며 처리속도 개선은 이번 수정의 목표가 아니다.

woFT/woTactile/woFT-Tactile도 각각64개 실제 환경에서 PPO2iteration 및 최종 가림3회 강제 복구를 통과했다. 직접 관측 차원102/91/85D와 정상 행 보존을 확인했다. [통합 검증 결과](../../../../outputs/prof_final_goal_spawn_v5_occlusion_fix/summary.json). 전체 설정 대조에서는 이전v5 대비 retry opt-in만 추가됐고 wo와 기본v5의 차이는 기존 지정 관측 term 제거뿐이었다. 기존 패키지 소스 중 수정4파일 외에는 byte 동일함을 확인했다. 학습 체크포인트/로그는 검증용 outputs 아래에만 생성했다.

공식 `src/inspire_sweep_baseline/scripts/train.py` 진입점도 기본v5/64환경/1iteration 실행 완료(exit0, `Training time: 12.09 seconds`). 로그 경로만 outputs로 override하여 기존 `logs/rsl_rl`은 수정하지 않았다. [CLI 실행 로그](../../../../outputs/prof_final_goal_spawn_v5_occlusion_fix/train_cli.log).

[배포용 수정 소스4개 ZIP](../../../../outputs/prof_final_goal_spawn_v5_occlusion_fix/goalspawn_v5_occlusion_fix.zip)은 저장소 상대 경로를 포함한다. [해시 manifest](../../../../outputs/prof_final_goal_spawn_v5_occlusion_fix/patch_manifest.json)로 내용 일치를 확인했다. Linux 측 저장소에도 네 파일을 반영한 뒤 기존 task/학습 명령을 그대로 사용한다. 코드만 고친 것이므로 실행 중인 Python 프로세스는 새로 시작해야 한다.

## 후속 — 배치 실패 예외 경로 최종 감사

사용자가 앞선 가림 수정 이후에도 배치 실패로 학습을 중단하는 경로가 남아 있는지 최종 확인을 요청했다. 대상은 기본 GoalSpawn-v5 및 woFT/woTactile/woFT-Tactile이며 Revision 정책 실패 회고는 계속 중단한다.

추가로 `sample_wide_goals`의 `Feasible angle produced a ray shorter than the minimum`을 재현했다. 무작위·경계100만 건 검사는 통과했지만 끝값에 가까운 난수를 별도로 검사하면 발생한다. 실제 `torch.rand` 범위 안의 시작점 추첨 `[0.9999999403953552, 0.0]`, 각도 추첨0, 거리 추첨0.5에서 시작점 `[0.09205659478902817, -0.40605753660202026]`과 상한 `[0.09205660969018936, 0.40605753660202026]`을 사용하면 각도 경계의 float32 오차로 최소5cm보다 짧은 ray를 얻는다. [재현 입력](../../../../outputs/prof_final_goal_spawn_v5_final_audit/goal_failure_native_draw.json).

변경 전에는 해당 행 하나 때문에 전체 reset이 RuntimeError로 중단됐다. 변경 후 공유 helper에 선택 인자 `return_valid=False`를 추가하고 v5만 이를 활성화한다. 가능한 각도/최소 ray/유한값/목표 경계를 만족하지 않는 행을 mask로 돌려주며 v5는 해당 행의 yaw·S/G만 재추첨한다. 정상 행은 보존하고32회마다 진행을 출력한다. 기존 호출자의 반환값과 예외 동작은 유지한다. v5의 잘못된 거리·비유한 설정은 ValueError로 계속 보고한다.

v5 실제 호출 경로를 추적한 결과는 다음과 같다.

| 경로 | 처리 및 검증 |
| --- | --- |
| 목표점 경계 수치 오차 | 이번 수정으로 실패 행 재추첨. 실제 오류 입력 및40회 연속 거절 회귀 검사 |
| 핸드 후보 부족·IK 실패 | `select_hand_start`의 incomplete 결과를 외부 반복 탐색으로 복구. 후보40회 및 실제 IK solve16회 invalid 강제 주입 |
| 장애물 배치 후보 부족 | bounded pack의 incomplete 행만 새 핸드/명령으로 재탐색. 요청 장애물 수 유지,40회 강제 실패 복구 |
| 정면 타겟 가림 | pack의 실제 observer 검사 및 최종 snapshot의 typed 예외 재배치. 최종 관측40회 강제 누락 복구 |
| 예전 손/장애물 예산 소진 예외 | v5의 coupled custom sampler가 우회. 이전 sampler·초기 pose·CircleResetLayout 진입에 trap을 설치한 실제 reset/step에서 호출0회 |
| scene queue 고갈·legacy reset recovery | v5가 상속한 `prefetch_reset_scenes=False`, `reset_recovery_enabled=False`로 사용하지 않음 |
| OBB capacity·잘못된 자산/shape/설정 검사 | 유지. 정상v5의 최대7개 활성 물체는 물리17슬롯 용량을 넘지 않음. 관측 overflow는 기존16슬롯 선택 처리 |

CPU 회귀는 v5/v4/pose/RevisionShort/RevisionHardIK5개 파일의74검사를 통과했다. 새로운2검사는 수정 전 실패했고 수정 후 통과했다. 과거 helper가 동일한 입력에서 기존 RuntimeError를 유지하는 것도 검사한다. [회귀 로그](../../../../outputs/prof_final_goal_spawn_v5_final_audit/regression.log).

[실제 GPU 최종 감사 결과](../../../../outputs/prof_final_goal_spawn_v5_final_audit/gpu_main/result.json):512환경×8seed=4,096reset에 마지막512reset을 더해 명시적4,608건을 통과했다. 위5종 실패 강제 주입은 모두 복구됐으며 다른 행의 물리 상태와 perceived target은 exact 보존됐다. 요청/실제 장애물 수 일치, 유한 관측, 타겟 관측 존재를 검사했다. 이후520step에서512episode가 종료되어 자동 reset 경로도 통과했다. 이전 sampler 예외 경로의 trap은 한 번도 호출되지 않았다.

수정 후 공식 `train.py`로 woFT/woTactile/woFT-Tactile 각각64환경·PPO1iteration을 실행해 모두 완료(exit0, checkpoint 저장)했다. [CLI 검증 결과](../../../../outputs/prof_final_goal_spawn_v5_final_audit/train_results.json). 각 Training time은11.55/11.15/12.63초이며 성능 비교 목적은 아니다. `agent.experiment_name`을 outputs의 절대경로로 override하여 `logs/rsl_rl`은 수정하지 않았다. 기본v5의 공식 CLI/PPO 검증은 앞선 가림 수정 단계에서 수행했고 이번 단계에서는 위 reset/step 스트레스 검사를 수행했다.

[소스 대조](../../../../outputs/prof_final_goal_spawn_v5_final_audit/source_audit.json): 앞선 가림 수정 직후의 패키지346개 Python 중344개 byte 동일. 이번 감사에서 수정한 소스는 `prof_revision_layout.py`의 선택적 validity 반환과 `prof_final_revision_spawn.py`의 명령 재추첨2개뿐이다. 별도로 테스트2개를 추가했다. 환경/PPO 구성·센서·보상·관측·목표5–15cm·보호 반경·최초 외부20%·외부 fallback을 보존한다.

[최신 누적 수정5파일 ZIP](../../../../outputs/prof_final_goal_spawn_v5_final_audit/goalspawn_v5_reset_final_fix.zip)에는 앞선 가림 수정과 이번 수치 오차 수정이 모두 포함된다. 저장소 상대 경로이며 [SHA256 manifest](../../../../outputs/prof_final_goal_spawn_v5_final_audit/patch_manifest.json)와 ZIP 내용을 대조했다. Linux 저장소에 반영하고 Python 학습 프로세스를 새로 실행한다. 기존 task/명령을 유지한다.

이 감사는 Windows11/RTX4070 실제 환경에서 수행했다. Linux 서버 실행·장기 학습·모든 조합의 유한시간 탐색 완료는 미검증이다. 정상 설정에서 발견된 배치 후보 실패는 재탐색으로 처리하지만, 불가능한 사용자 설정까지 무한 탐색하지 않는다는 보장은 하지 않는다. 구성/자산 오류나 GPU 오류를 포괄적으로 숨기는 try/except는 추가하지 않았다.

문서 수식 검사는 변경5파일 통과, 문서 저장소4파일 링크 검사 오류0, 양쪽 저장소 `git diff --check` 통과. 패키지 README까지 포함한 링크 검사에서는 작업 전 HEAD에도 존재하는 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락 링크1건이 남아 있으며 이번 범위 밖의 기존 자료라 유지했다. 새 링크 오류는 없다.

## 후속 — v5 초기화 병목 및 학습 반복 시간 개선

사용자 목표는 실제 `train.py`의 GoalSpawn-v5를 2,048환경에서 반복당 10초 미만으로 낮추는 것이다. Windows 11/RTX 4070에서 변경 전 공식 학습3회는 33.10/37.51/29.01초(평균33.21초)였다. 대부분은 PPO 갱신이 아닌 rollout 수집 중 reset에 들었다. 별도 reset 계측에서 512환경·24step·64환경씩12회 reset은 33.735초였으며 `select_hand_start`가 27.62초, 그 안의 손 관절 샘플링이 9.83초(자체 간섭 판정7.80초)였다. 한 장면당 평균135–171개 손 후보와 6–7회 장면 재탐색이 발생했다. 반면 reset 없는 512환경·48step은 5.17초였다.

한 환경의 직전 자세를 재사용하는 캐시는 같은 계측에서 35.215초로 오히려 느려 폐기했다. 여러 환경에서 검증한 손 자세를 공유하는 방식을 비교하니 512자세를 일부만 조회할 때28.25초, 전체 조회할 때20.523초였다. 최종적으로 공유 자세로 가능한 장면을 먼저 고르고, 부족하면 시작점·목표점을 다시 뽑으며, 새 IK 탐색은 8회마다 수행하도록 했다. 이 방법의 동일 계측은 5.542초였다. 매 재탐색에서 항상 새 IK를 호출하지 않아 수집 병목을 제거했다.

공유 은행은 실내/실외별 최대512개의 **로봇 자세·손 형상·FK 충돌 상자**만 보관한다. 타겟·목표·장애물·완성된 장면은 저장하지 않는다. 적용할 때 현재 행의 랜덤 타겟 yaw·물체 크기·손/팔 충돌·밀기 경로·선반 통과·반대Y 간격·실외 시작 조건을 다시 검사한다. 장애물 종류에 따라 높이가 달라지므로 팔/장애물 간섭 높이 마스크는 목적지 환경의 물체 높이로 재계산한다. 로봇/선반 프레임, 기본 관절, 초기 자세와 관절 한계가 공유할 수 없으면 기존 새 IK 선택기로 돌아간다. 명시적 seed 재설정에서는 은행을 비워 동일 seed의 정확한 재현을 보존한다.

변경 전에는 배치 실패 시 4회마다 시작점·목표점을 다시 뽑았다. 변경 후에는 2회마다 재추첨하고 8회마다 새 IK를 시도한다. 장애물 요청 개수, 생성 규칙과 가림 검사, 목표5–15cm, yaw, 초기 외부20%와 외부 fallback, 관측·보상·제어는 그대로다. `Reset/hand_pose_reuse_fraction`은 최종 채택된 장면 중 공유 자세 비율이고 `Reset/hand_pose_reuse_attempts_per_scene`은 시도 횟수다. 기존 `Reset/pose_candidates`는 새 IK 후보에만 해당한다.

최종 소스 기준 CPU 관련 회귀76개가 통과했다. 128환경 실제 GPU reset에서 요청 장애물 모두 배치, 보호영역/선반 위반0, yaw−173.24~179.19도, 최종 외부52/128, 목표5–15cm, 16step·부분 reset·동일 seed 정확성·실패40회 주입 복구를 확인했다. 공식 `train.py`/2,048환경/12회 반복의 각 시간은 7.97/7.15/7.08/7.47/7.48/7.66/7.90/7.43/8.09/7.95/7.95/8.31초, 평균7.70초, 최대8.31초다. 모든 반복이 필수 10초 미만이다. 권장 7초 미만에는 이 하드웨어에서 도달하지 못했다. 반복 시간을 기록한 뒤 공유 불가 프레임에 대한 안전 fallback만 추가했으므로 일반 동일 프레임 경로의 계측 결과는 유지된다.

원본 성능 로그는 `outputs/prof_final_goal_spawn_v5_perf_baseline.log`, 최종 학습 로그는 `outputs/prof_final_goal_spawn_v5_perf_final_2048.log`, [기계 판독 요약](../../../../outputs/prof_final_goal_spawn_v5_perf/benchmark_summary.json)은 원본에서 추출했다. 회귀 결과는 `outputs/prof_final_goal_spawn_v5_perf_final_regression.log`, 실제 장면 결과는 `outputs/prof_final_goal_spawn_v5_perf/validation_128/report.json`이다. 벤치마크 산출물은 모두 `outputs`에 저장했고 `logs/rsl_rl`은 변경하지 않았다. Linux 서버·장기 학습·수렴률은 검증하지 않았다.

woFT/woTactile/woFT-Tactile은 기본v5와 같은 runtime sampler를 상속한다. 최초 추가 학습은 검증 실행의 네트워크 제한으로 원격 `default_environment.usd`를 읽지 못했고, 시험용 로컬 평면을 지정해도 사설 Omniverse 선반 USD에서 `FileNotFoundError`로 종료됐다. 이때는 스폰 코드에 진입하지 못했으며 로컬 평면 결과를 성능 근거로 사용하지 않았다. 서버 접근이 가능한 실행 권한으로 같은 공식 `train.py` 명령을 다시 돌려 원래 바닥·선반 자산과 현재 최종 소스를 사용한 wo3종 2,048환경×3회 학습을 모두 정상 종료했다.

| 환경 | 3회 반복 시간 (초) | 평균 (초) | 최대 (초) |
| --- | --- | ---: | ---: |
| `woFT-v5` | 8.43 / 7.20 / 7.12 | 7.58 | 8.43 |
| `woTactile-v5` | 8.25 / 7.04 / 7.53 | 7.61 | 8.25 |
| `woFT-Tactile-v5` | 7.62 / 6.90 / 7.18 | 7.23 | 7.62 |

세 환경 모두 매 반복10초 미만이고 정상 checkpoint를 저장했다. 로그는 각각 `outputs/prof_final_goal_spawn_v5_perf_final_woFT_network.log`, `outputs/prof_final_goal_spawn_v5_perf_final_woTactile_network.log`, `outputs/prof_final_goal_spawn_v5_perf_final_woFT-Tactile_network.log`이다. [기계 판독 요약](../../../../outputs/prof_final_goal_spawn_v5_perf/benchmark_summary.json)에 네 환경의 원본 시간·평균·최댓값을 함께 기록했다. wo는 각3회만 측정했으므로 장기 학습의 최악 시간은 별도 미검증이다.

[최신 누적6파일 ZIP](../../../../outputs/prof_final_goal_spawn_v5_perf/goalspawn_v5_reset_speed_final.zip)은 앞선 배치 예외 수정5파일과 이번 공유 자세/seed 초기화 수정을 함께 담는다. [SHA256 manifest](../../../../outputs/prof_final_goal_spawn_v5_perf/patch_manifest.json)와 ZIP 내부 파일을 byte 대조했다. Linux에서 저장소 상대 경로에 적용한 뒤 학습 프로세스를 새로 시작해야 반영된다.
