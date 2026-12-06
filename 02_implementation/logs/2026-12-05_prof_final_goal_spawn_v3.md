# GoalSpawn-v3 — 혼합 손 높이와 최대 10개 장애물

## 요청과 변경 경계

2026-12-05 사용자 요청으로 새 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v3`를 구현했다. 기존 v2를 수정하는 작업이 아니다. 기준 root commit은 `76882667d921bfafa74132353b0220d831fed2a8`이며 시작 작업트리는 기존 `? IsaacLab` 상태였다. 로그와 체크포인트는 정리하지 않았다.

| 항목 | 부모 v2 | v3 |
| --- | --- | --- |
| 목표 거리 | 7–15cm | 동일 |
| 장애물 요청 | 0–5개 | 0–10개, 균등 정수 추첨; 공간 부족 시 일부만 배치 |
| 타겟 시작 | v1 안전 영역 | 동일 |
| 손가락 | 완전 개방 | Final-v0의 6 drive 범위 복원 |
| 손 높이 | 손 최하단–바닥 1–2cm | 낮은 후보와 v0 기준 EEF 높이 ±2cm 후보를 50:50으로 생성 |
| 손 배치·거리·외부 시작 | v2 | 동일; XY 10–30cm, 전체 손 안전 Y띠, 외부 요청 20% |
| 장애물 금지 | 손10cm·타겟8cm 선분 이동 면적과 정면 확장, v1 기하 검사 | 동일 |
| 관측·보상·종료·제어·PPO | 부모 계약 | 동일 |

높이의 “합집합”은 두 기존 분포를 섞는 것으로 구체화했다. 두 분포 사이의 모든 높이를 균등 추첨하는 방식은 아니다. 후보를 50:50으로 생성한 뒤 IK·자기충돌·선반 충돌·현재 타겟 및 목표 조건으로 필터링하므로 실제 채택 비율은 정확히 절반이 아니다. v0 높이 기준은 기존 `default_local[:,2]`이며 여기에는 원래 `height_offset=.01m`가 이미 포함된다. 추가 지터는 ±.02m다.

굽힌 손에는 개방 손 형상을 그대로 적용하지 않고 샘플한 손가락의 실제 FK collision corner를 계산한다. 이를 낮은 높이와 외부 정면 여유 계산에 사용한다. 기존 v0/v1/v2의 계산과 RNG 경로는 새 설정 속성이 없을 때 유지된다.

## 코드와 전체 계약 대조

- EnvCfg: `envs/prof_final_envs.py:ProfFinalGoalSpawnV3EnvCfg(ProfFinalGoalSpawnV2EnvCfg)`.
- Runtime: `runtime/prof_final.py:ProfFinalGoalSpawnV3Env(ProfFinalGoalSpawnV2Env)`, 추가 lifecycle 동작 없음.
- PPO: `agent/prof_final_ppo_cfg.py:ProfFinalGoalSpawnV3PPORunnerCfg(ProfFinalGoalSpawnV2PPORunnerCfg)`, 실험명만 `inspire_sweep_prof_final_goal_spawn_v3`로 변경.
- 등록: 패키지 `__init__.py`의 v3 task. 기존 등록은 보존했다.
- 계산: `mdp/common/prof_final_spawn_pose.py`에서 v3 전용 실제 손 형상 및 높이 혼합 분기. Event callable과 params 구조는 부모를 유지한다.
- 검증: 기존 `scripts/check_prof_final_goal_spawn.py`에 v3 선택·전체 설정 대조·혼합 높이 검사를 추가했다.

부모와 최종 EnvCfg 차이는 `/max_obstacles`, `/goal_spawn_legacy_height_fraction`, `/events/object_spawn/params/ik_params/hand_drive_bounds` 세 가지뿐이다. 이외 Scene 자산/물성/17-body pool, Command, Event callable, Observation term 순서, Action mapping, Reward callable/params/weight, Termination, Curriculum, simulation dt, 로그 계약은 같다. Actor/Critic 직접 입력108D와 장애물16×11=176D도 유지한다. 성공 XY 반경3cm, 에피소드10초, 제어50Hz, 기존 PPO rollout36 및 학습 파라미터를 변경하지 않았다.

변경 전 소스 사본과 비교하여 Final-v0·GoalSpawn-v0/v1/v2 EnvCfg 및 세 runner 설정이 정확히 같은 것을 검사했다. 실제 v2 64환경 seed421 reset을 변경 전 `_fresh_proposals`와 새 코드 양쪽에서 실행하여 물체 상태·로봇 관절·목표·active mask·policy/obstacles 관측이 bitwise 일치했다. [대조 결과](../../../../outputs/prof_final_goal_spawn_v3_validation/parent_preservation.json).

## GPU 사진과 기하 검증

RTX4070, 64환경, seed421, 24 reset batch = **1,536장면**에서 검사 통과. 네 방향 각각6장, 내부20/외부4장인24장면을 실제 native reset 그대로 촬영했다. 각 장면의 Top-Down/사선 두 시점에 이동 면적과 정책 관측 OBB를 표시한48PNG를 제공한다. 물체·손·목표를 사진용으로 이동시키지 않았다. 사진에는 렌더 전용 조명/표시 변경만 적용하며 학습 환경 구성은 바꾸지 않는다.

| 실측 | 결과 |
| --- | --- |
| 실제 장애물 수 | 0–10개, 평균4.4147개 |
| 실제 10개 장면 | 22/1,536개 |
| 목표 거리 | 7.0001–14.9889cm |
| 손–타겟 XY 거리 | 10.0233–29.9765cm |
| 손 최하단–바닥 | 0.9764–13.3614cm, FK/IK 오차 포함 |
| 낮은 시작(실측 ≤2.2cm) | 709/1,536개(46.16%) |
| 외부 시작 | 292/1,536개(19.01%) |
| 물체/목표 경계·물체 겹침·금지 영역 | 위반0 |
| seed 재현·부분 reset 보존·16 step 유한값 | 통과 |

정책 OBB는 실제 정책 입력에서 복원하므로 보이는 물체 전체의 정답 외곽과 다를 수 있고 관측되지 않은 물체에는 없을 수 있다. 사선 사진은 실제 높이 확인용이며 이동 금지 영역은 선반 평면의 XY 규칙으로 그린다. 손10cm·타겟8cm는 실제 크기 변경이 아닌 배치 계산 폭이다.

[24장면/48장 갤러리](../../../../outputs/prof_final_goal_spawn_v3_validation/gallery/index.html) · [낮은/높은 대표 모음](../../../../outputs/prof_final_goal_spawn_v3_validation/gallery/preview.jpg) · [48PNG ZIP](../../../../outputs/prof_final_goal_spawn_v3_validation/overlay_48_png.zip) · [전체 GPU 검사](../../../../outputs/prof_final_goal_spawn_v3_validation/raw/result.json) · [실측 요약](../../../../outputs/prof_final_goal_spawn_v3_validation/summary.json).

```powershell
python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v3 --num_envs 64 --headless --enable_cameras --reset-batches 24 --steps 16 --seed 421 --policy-obbs --photos-per-direction 6 --outside-photos-per-direction 1 --output-dir outputs/prof_final_goal_spawn_v3_validation/raw
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v3 --num_envs 2048 --headless
```

CPU 선분 기하 회귀4검사 통과. 첫 실행의 새 손 corner 계산에서 batched `quat_apply` 입력 broadcast 불일치가 발생해 batch 차원 명시 확장으로 수정한 뒤 위 GPU 전체 검사를 재실행했다. 최초 sandbox 실행은 Isaac Sim 사용자 설정/OptiX 캐시 쓰기 문제로 시작 지연되어 해당 실행만 종료하고 허용된 GPU 검증을 정상 권한으로 다시 수행했다.

## 학습 실행 및 iteration 시간

동일 RTX4070에서 기존 PPO를 그대로 사용해2,048환경·seed421·12iteration 신규 학습을 완료했다. 모델 생성·rollout·Actor/Critic PPO 갱신·자동 episode reset·`model_11.pt` 저장이 정상 완료됐다. 보상/관측/PPO를 속도 측정용으로 줄이지 않았다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v3 --num_envs 2048 --headless --seed 421 --max_iterations 12 --resilient-attempt-dir outputs/prof_final_goal_spawn_v3_validation/train_2048 --resilient-target-iterations 12
```

TensorBoard `Perf/collection_time + Perf/learning_time` 합계는 첫 회 포함12회 평균 **7.579초**, 최소7.118초, 최대 **8.523초**였다. **12회 모두10초 미만이며 권장7초는 모두 초과**했다. 로그 경계 wall time11개는 평균7.598초·최대8.609초였다. 환경 생성/초기화 시간은 iteration 시간에 포함되지 않는다. 짧은 검증 결과로 장기 전체 회차의10초 미만을 보장하지 않는다. [전체 실측](../../../../outputs/prof_final_goal_spawn_v3_validation/iteration_timing.json) · [학습 상태](../../../../outputs/prof_final_goal_spawn_v3_validation/train_2048/training_status.json).

프로덕션 변경은 등록/EnvCfg/runtime/PPO/공통 sampler의5파일이며 기존 정의39개를 AST 대조로 보존했다. 공통 `_fresh_proposals`만 v3 속성 분기를 추가했고 기존 v2 결과를 실제 GPU로 대조했다. 기존 검사 스크립트의 v3 지원과 README/문서는 별도 변경이다. [소스 대조](../../../../outputs/prof_final_goal_spawn_v3_validation/scope_preservation.json). PNG48개 decode/ZIP48개 무결성·갤러리99개 로컬 링크 검사·대표 모음과 개별 낮은/높은 사진 육안 검사를 통과했다. 수정 문서4개 수식·링크 검사와 양 저장소 `git diff --check`도 통과했다.

## 미검증 범위

장기 학습 수렴·성공률·Pull 성능 개선은 검증하지 않았다. 후보 손 자세만 캐시하며 목표·장애물 배치 전체를 재사용하지 않는다. 10개는 강제로 채우는 수가 아니다.

## 후속 — v3 센서 관측 ablation 3종

사용자의 추가 요청으로 v3를 직접 상속하는 센서 관측 제외 환경3개를 추가했다. 기본 v3와 이전 환경은 보존한다. 제거 대상은 Actor와 Critic이 함께 사용하는 `policy` 그룹의 관측 term이며 실제 F/T·Tactile 센서와 센서 기반 보상/제어 계산을 비활성화하지 않는다.

| 전체 task ID의 `inspire_sweep_baseline/` 이후 | 제거 term | 직접 관측 차원 | 장애물 OBB | 실험명 |
| --- | --- | --- | --- | --- |
| `Inspire-Sweep-Prof-Final-GoalSpawn-woFT-v3` | `wrist_wrench` 6D | 102D | 176D | `inspire_sweep_prof_final_goal_spawn_woft_v3` |
| `Inspire-Sweep-Prof-Final-GoalSpawn-woTactile-v3` | `tactile` 17D | 91D | 176D | `inspire_sweep_prof_final_goal_spawn_wotactile_v3` |
| `Inspire-Sweep-Prof-Final-GoalSpawn-woFT-Tactile-v3` | 두 term 23D | 85D | 176D | `inspire_sweep_prof_final_goal_spawn_woft_tactile_v3` |

EnvCfg는 `ProfFinalGoalSpawnV3WoFTEnvCfg` / `ProfFinalGoalSpawnV3WoTactileEnvCfg` / `ProfFinalGoalSpawnV3WoFTTactileEnvCfg`이며 모두 `ProfFinalGoalSpawnV3EnvCfg`를 직접 상속한다. Runner도 대응하는 `ProfFinalGoalSpawnV3WoFTPPORunnerCfg` / `ProfFinalGoalSpawnV3WoTactilePPORunnerCfg` / `ProfFinalGoalSpawnV3WoFTTactilePPORunnerCfg`가 `ProfFinalGoalSpawnV3PPORunnerCfg`를 직접 상속한다. Runtime은 세 환경 모두 부모 `ProfFinalGoalSpawnV3Env`를 그대로 사용한다. 별도 runtime 클래스를 추가하지 않았다.

기존 `ProfFinalWoFTObservationsCfg` 등 관측 구성을 재사용하고 Actor/Critic 모델의 `raw_observation_dim`만102/91/85로 줄였다. 장애물 encoder176→16, MLP hidden layer, action12D, PPO hyperparameter는 유지한다. 최종 EnvCfg 전체 차이는 제거한 term이 `None`이 되는 항목뿐이며, runner 전체 차이는 실험명과 Actor/Critic 직접 관측 차원뿐이다. 목표7–15cm·장애물 요청0–10개·혼합 손 높이·랜덤 손가락·v2 안전 띠/거리/선분 규칙·Scene/Command/Event/Action/Reward/Termination/Curriculum/physics는 모두 부모와 동일하다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-woFT-v3 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-woTactile-v3 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-woFT-Tactile-v3 --num_envs 2048 --headless
```

검증 스크립트 `scripts/check_prof_final.py`에 `--goal-spawn-v3`를 추가했다. 기존 v0/v1 경로는 이 옵션을 지정하지 않으면 유지한다.

```powershell
python src/inspire_sweep_baseline/scripts/check_prof_final.py --goal-spawn-v3 --all-variants --num_envs 64 --steps 16 --headless --output-dir outputs/prof_final_goal_spawn_v3_ablations/checks
```

실제 GPU에서 기본v3와 세 변형을 각각64환경·16step으로 실행해4개 모두 통과했다. 전체 EnvCfg/runner 차이 검사, 실제 관측 차원 및 Actor/Critic forward, 부분 reset 보존, 관측 OBB의 episode 내 고정, 유한값 검사와 물체 지지 검사를 통과했다. 센서 목록과 수50개는 네 환경에서 같았다. 동일 seed137의 물체 상태·로봇 관절·목표·active mask·외부 flag도 기본v3와 세 변형에서 bitwise 일치했다. 네 차원의 모델에 실제 PPO update/양쪽 장애물 encoder gradient 및 JIT export 검사를 수행했다. [전체 결과](../../../../outputs/prof_final_goal_spawn_v3_ablations/checks/result.json) · [초기 물리 정확 일치](../../../../outputs/prof_final_goal_spawn_v3_ablations/exact_initial_physics.json).

이 후속 작업의 변경 전 소스와 AST 대조 결과 기존 클래스/함수 정의23개는 동일하며 runtime/sampler는 byte 단위로 변하지 않았다. 프로덕션3파일에 자식 클래스/등록만 추가했고 기존 검사 스크립트와 문서만 보완했다. [소스 보존](../../../../outputs/prof_final_goal_spawn_v3_ablations/source_preservation.json). 센서 제외 버전의2,048환경 iteration 시간·장기 수렴·성공률은 이번 작업에서 측정하지 않았다. 앞의 기본v3 타이밍을 세 변형의 실측으로 해석하면 안 된다.

## 후속 — 설명 없는 16:9 모음 이미지

학습 중인 GPU를 사용하지 말고 기존 촬영 이미지만 재배열하라는 사용자 요청으로 Pillow CPU 처리만 수행했다. `gallery/annotated`의48PNG에서 실제 환경+오버레이 영역인 `(43,56,1238,728)`만 crop하여 제목/상하 설명/흰 여백을 제거했다. S/G/H·정책 OBB·거리 원·금지 영역 등 이미지 내부 오버레이는 유지한다. 원본48개 SHA256이 모두 동일한 것을 검증했다. 환경 코드·HTML·기존 모음 이미지는 변경하지 않았다.

새 모음은3840×2160,4×4패널,간격/외곽8px의16:9이다. 낮은/높은 손과 네 방향을 고른 대표16패널1장 및 전체48패널을16개씩 담은3장을 PNG/JPEG로 저장했다. 개별 crop48개도 함께 보존한다. [대표 모음](../../../../outputs/prof_final_goal_spawn_v3_validation/gallery/collage_clean_16x9.png) · [전체1](../../../../outputs/prof_final_goal_spawn_v3_validation/gallery/image_only/collage_01_16x9.png) · [전체2](../../../../outputs/prof_final_goal_spawn_v3_validation/gallery/image_only/collage_02_16x9.png) · [전체3](../../../../outputs/prof_final_goal_spawn_v3_validation/gallery/image_only/collage_03_16x9.png) · [crop/배열/원본 보존 기록](../../../../outputs/prof_final_goal_spawn_v3_validation/gallery/image_only/manifest.json).

재현: `python outputs/prof_final_goal_spawn_v3_validation/compose_clean_collages.py`. 저장 PNG 크기와 decode를 검사하고 대표 모음을 육안으로 확인했다. 새 시뮬레이션/촬영/학습 프로세스는 실행하지 않았다.
