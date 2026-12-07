# GoalSpawn-v6 실제 구현·학습 검증

[개발 명세](../../01_plan/2026-12-07_GOAL_SPAWN_V6_SPEC.md) · [계획 정정 이력](2026-12-07_goal_spawn_v6_plan.md)

## 요청과 기준

2026-12-07 사용자가 확정한 v6 계획으로 실제 학습 환경을 구현하고 공식 `train.py` 학습 및 iteration 시간을 검증하도록 요청했다. 권장7초 미만, 필수10초 미만을 목표로 하되 주요 환경·보상 기조를 유지한다. v5 원본과 기존 작업트리/독립 문서 저장소 변경 및 `logs/rsl_rl`은 보존한다.

기준 workspace HEAD는 `64920197027109684fcdf59de2312f292e5ff919`이다. 원래 사용자 변경에는 격자 시연 실행기/설정/테스트, 영상 작업과 기존 문서 인계 변경이 있다. `outputs/prof_final_goal_spawn_v6_validation/before_source_hashes.json`에 활성 패키지592개 소스·문서 파일 hash를 기록하고 수정 예정8개 Python의 원문을 `before_source/`에 보존했다.

## 구현 전후와 의도

| 항목 | 부모 v5 | 새 v6 |
| --- | --- | --- |
| 등록 | `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v5` | `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6` |
| EnvCfg/runtime/PPO | 기존 클래스 | 각각 v5 클래스 직접 상속 |
| X 중심 경계 | 회전 OBB 반폭+4cm inset | cooked XY OBB 외접원만 선반 내부 |
| 시작 중심 Y | 크기/yaw에 따른 가변 영역 | 모든 종류/크기/yaw에서 ±35cm 고정 |
| 목표 중심 Y | 회전 반폭+4cm | 기존 v6 계획대로 회전 반폭+4cm 및 외접원 내부 교집합. 시작35cm 한도 미적용 |
| 방향 영향 완화 | outer6cm/inner3cm | outer3cm/inner1cm |
| 각도 계수 | clipped cosine | clipped cosine 8제곱 |
| 기타 | v5 | 기존 Scene/센서/물성/IK/충돌/가림/관측/제어/나머지 보상/종료/PPO 유지 |

같은 역할별 파일 안에 새 정의만 추가했다. `GoalSpawnV6Layout`은 v5 layout을 상속하고 경계 및 `sample_commands`를 분리한다. cooked 원점 offset은 회전하여 root 경계에 반영한다. 경계용 외접원 반경을 별도 필드로 계산해 장애물 배치에 쓰는 기존 radius/expanded를 바꾸지 않는다. 잘못된 고정 한도·크기·거리 설정은 ValueError로 보고하고, float32 목표 경계 실패 행만 재추첨한다.

`ProfFinalGoalSpawnV6State`는 기존 ContactAligned 상태를 상속하고 `alignment` 원래 의미를 유지한 채 `effective_alignment`와 그에 따른 진행 보상만 다시 계산한다. 3D 접촉력 norm·접촉 이력·현재 접촉/valid 게이트, 거리 민감도·후퇴·dt 적용은 보존한다. 새 runtime의 `_create_state`만 이 상태를 선택한다. v5의 reset lifecycle·손 자세 공유/재검사·실패 행 복구는 상속한다.

PPO는 `experiment_name=inspire_sweep_prof_final_goal_spawn_v6`만 달라진다. 실제 기본 rollout은36step,8epoch/4minibatch로 v5와 같다. 속도를 맞추기 위해 환경 수·rollout·PPO 학습량을 줄이지 않는다. 검증 로그/checkpoint 경로는 outputs의 절대경로로 override해 기존 `logs/rsl_rl`을 사용하지 않는다.

## CPU·설정·소스 검증

다음 두 회귀 명령을 Isaac Lab Python에서 수행했다.

```powershell
python -m pytest -q src/inspire_sweep_baseline/tests/test_prof_final_spawn_v6.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v5.py src/inspire_sweep_baseline/tests/test_prof_revision_precision.py
python -m pytest -q -p no:cacheprovider src/inspire_sweep_baseline/tests/test_prof_final_spawn_v4.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_pose.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_layout.py src/inspire_sweep_baseline/tests/test_prof_final_wrench_ablation.py src/inspire_sweep_baseline/tests/test_prof_revision_precision.py
```

각각101개/66개 통과(precision 검사는 중복되므로 합계로 해석하지 않는다). 첫 실행의 pytest cache 쓰기 경고는 테스트 실패가 아니며 다음 명령은 cacheprovider를 비활성화했다. v6 검사는 비대칭 원점·361yaw 고정 경계·S/G 별도 영역·부분행/seed·목표의35cm 초과 허용·불가능 명령·각도/거리 경계·3D 힘 norm·접촉 gate·부분reset을 검사한다.

실제 Isaac Lab registry 로드 후 전체 resolved EnvCfg 차이는 geometry callable/시작 Y 설정/fade inner/fade outer/power의5개뿐이며 PPO 차이는 experiment_name뿐이었다. 모든 기존 상위 정의를 수정하지 않고 추가만 했는지는 AST 순서 대조로 검사했다. 초기8개 확장 파일의 기존 top-level AST 노드는 모두 동일하며 나머지584개 기존 파일은 byte 동일했다. 최종 문서/README 수정과 산출물 목록은 최종 감사에 별도 구분한다.

## 실제 GPU·학습 검증 진행

Windows11/RTX4070 12GB, Isaac Sim5.1, PyTorch2.7.0+cu128에서 수행한다. 실행 Python은 `C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe`다.

```powershell
python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn_v6.py --num_envs 128 --steps 520 --headless
```

첫 제한 실행은 공식 바닥 USD URL 접근이 막혀 장면 생성 전에 종료됐다. 기존 환경을 로컬 대체 자산으로 바꾸지 않고, 원래 바닥·사설 선반 자산을 읽을 수 있는 실행 권한으로 같은 검증을 진행했다. 최초 실패 로그는 `outputs/prof_final_goal_spawn_v6_validation/gpu_console.log`, 실제 자산 실행 로그는 `gpu_console_network.log`에 보존한다.

최종 GPU 결과·학습 시간·checkpoint 대조·미검증 범위를 아래에 실행 결과 순서로 기록한다.

## 실제 GPU 결과

[GPU report](../../../../outputs/prof_final_goal_spawn_v6_validation/gpu/report.json)는 passed다. 128환경의 seed42/137/1912에서 각128reset의 경계를 검사하고 동일 seed137을2회 재현하여 물리·관측 exact 일치를 확인했다. 이후8행 부분reset에서 다른120행의 물리 상태가 exact 보존됐다. 전체 배치 재검사에서도 요청 장애물 수와 실제 수가 일치했다. 매 배치 타겟8종을 모두 포함했고, 실제 목표 Y는 최대42.0345cm로 시작 전용35cm 제한을 잘못 적용하지 않음을 확인했다. 시작 절댓값Y 최대34.9498cm로 고정 한도를 지켰다.

원래 설정의 실제 관측은 policy108D/obstacles176D, action12D다. 기존 명세의8D는 코드와 다른 표기였고 구현에서 제어를 바꾼 것이 아니므로12D로 바로잡았다. 520step에서128episode가 timeout되어 자동reset을 통과했고 모든 관측/보상과 v6 각도 계수는 유한값이었다. 종료 직후에는 상태 cache가0으로 초기화되므로 계수 검사는 reset 행과 진행 행을 구분했다.

32개 native reset 좌표를 [실제 배치 HTML](../../../../outputs/prof_final_goal_spawn_v6_validation/native-reset-preview.html)로 표시했다. 이는 실제 S/G/손 EEF/장애물 중심점의 도식이며 mesh 사진은 아니다. 브라우저에서 표본 전환과 표시를 확인했다. [독립 기하 감사](../../../../outputs/prof_final_goal_spawn_v6_validation/native_geometry_audit.json)는 저장된32장면의 장애물85개에 대해 선반 전체 원·타겟 swept disk 간격과221물체쌍 간격을 검사해 통과했다. 최소 추가쌍여유는0.4475mm다. 별도 새 손 FK 물리 감사 결과로 확대 해석하지 않는다.

## 공식 학습 1차 — 원래 디버그 표시 유지

```powershell
python -u src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6 --num_envs 2048 --max_iterations 12 --seed 42 --headless agent.experiment_name=C:/python/Contact-Rich-Manipulation/outputs/prof_final_goal_spawn_v6_validation/train_2048
```

정상 종료(exit0). [12회 시간·가중치 요약](../../../../outputs/prof_final_goal_spawn_v6_validation/train_2048_summary.json):8.24/7.09/7.32/8.38/9.20/7.93/8.51/8.69/8.72/9.07/8.31/8.45초, 평균8.326초, 최대9.20초. 모든 반복이 필수10초 미만이고 권장7초 미만은 미달했다. 초기 장면 생성/시뮬레이션 시작 비용은 iteration 시간에 포함되지 않으며 별도 console에 기록된다.

`model_0.pt`와 `model_11.pt`를 실제 로드해 모든 가중치의 유한값을 확인했다. Actor17개/Critic16개 tensor가 변경됐고 양쪽 obstacle encoder도 각각 최대1.0797/1.1494만큼 변했다. optimizer step은32→384로 증가했고 value/surrogate/entropy loss가 유한했다. 이는 업데이트가 실행된 근거이며12회로 정책 성공률 개선을 주장하지 않는다.

2차 비교는 동일2,048환경/seed42/36step/8epoch/4minibatch를 유지하고 target box·EEF·goal 디버그 marker3개만 끈다. 결과를 보고 task 동작을 바꾸지 않는 범위에서 기본 설정 반영 여부를 결정한다.

## 속도 비교와 최종 채택

| 실행 | 12회 평균 | 최대 | 전 반복10초 미만 | 채택 |
| --- | ---: | ---: | --- | --- |
| 최초 v6, 기존 표시/버퍼 | 8.326초 | 9.20초 | 예 | 비교 기준 |
| marker3개 비활성 | 8.852초 | 15.44초 | 아니오 | 미채택 |
| 원래 표시 + GPU aggregate pair 버퍼4M | **7.742초** | **8.19초** | **예** | v6 기본값에 반영 |

marker 비교는 첫2회15.44/13.85초 뒤7–8초대로 안정됐다. 당시 전체 GPU 메모리는 약11.9GB였고 CPU collection뿐 아니라 동일 PPO learning 시간도 증가했다. 메모리 압박/초기 warm-up/marker 비용을 후보로 두었으나2회 지연의 정확한 원인을 확정하지 않았다. marker 비활성 자체를 필수10초 해결책으로 보고하지 않으며 원래 표시를 유지한다. [비교 요약](../../../../outputs/prof_final_goal_spawn_v6_validation/train_no_debug_2048_summary.json)의 학습 통과와 성능 실패를 분리한다.

최종 비교는 **GPU found/lost aggregate pair 버퍼 예약 용량만** $2^{25}$→$2^{22}$로 바꿨다. solver·물성·센서·reset·종료·관측·보상·환경 수·rollout/PPO 양은 그대로다. 사용자가 허용한 작은 성능 수정으로서 v6 `__post_init__`에만 적용하고 v5의 원래 용량은 유지했다. 최종 resolved EnvCfg 차이는 앞선5개+이 버퍼1개, 총6개다. PPO는 여전히 experiment_name만 다르다.

```powershell
python -u src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6 --num_envs 2048 --max_iterations 12 --seed 42 --headless agent.experiment_name=C:/python/Contact-Rich-Manipulation/outputs/prof_final_goal_spawn_v6_validation/train_buffer_2048 env.sim.physx.gpu_found_lost_aggregate_pairs_capacity=4194304
```

측정 후 같은4194304를 v6 기본값에 반영했으므로 일반 학습 명령에는 위 `env.sim...` override가 필요 없다. [최종 시간·가중치 검증](../../../../outputs/prof_final_goal_spawn_v6_validation/train_buffer_2048_summary.json):7.80/7.09/7.15/7.50/7.53/7.59/7.86/7.83/8.12/8.07/8.19/8.17초, 평균7.742초·최대8.19초. 전체 GPU 메모리 관측은 약11.5GB였다. 공식 학습이 exit0으로 완료됐고 버퍼 부족/overflow/CUDA 실패는 관측하지 않았다. 각12회 비교는 하드웨어/OS 부하 영향을 포함하는 짧은 표본이며 지속적인 최악 시간을 보장하지 않는다.

최종 actor/critic·양쪽 encoder 가중치 갱신과 유한 loss, optimizer32→384 step 및 checkpoint11 저장을 확인했다. [원래 버퍼와 최종 checkpoint 대조](../../../../outputs/prof_final_goal_spawn_v6_validation/buffer_equivalence.json)에서 두 모델의 **모든 tensor가 exact 동일**했다. marker 변경 비교도 exact 동일했다. 버퍼 변경이 이번 동일seed/12회 학습 궤적을 바꾸지 않았다는 근거이며 모든 seed/장기 실행의 bit 동일성 보장은 아니다.

**필수10초 미만은 충족했다. 권장7초 미만에는 이 RTX4070/Windows 측정에서 도달하지 못했다.** 기존 v5 기록의 평균7.70초/최대8.31초와 비슷한 수준이며 task/PPO 학습량을 줄여 목표를 맞추지 않았다. 장기 학습 성공률, Linux/다른 GPU 속도, 다른 seed의 장기 메모리 peak는 미검증이다.

## 최종 대조·재검증·인계

최종 기본 버퍼4M을 반영한 소스로 다음 검증을 다시 수행했다.

```powershell
python -u src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn_v6.py --num_envs 128 --steps 16 --output outputs/prof_final_goal_spawn_v6_validation/final_gpu --headless
```

[최종 GPU report](../../../../outputs/prof_final_goal_spawn_v6_validation/final_gpu/report.json)는 passed다. 전체 resolved 차이6개와 PPO experiment_name 차이만 확인했고 실제128환경·8종/3seed 배치·동일seed exact 재현·8행 부분reset 보존·16step 유한값/보상식 검사를 통과했다. 이16step에서는 episode 종료가 없었고 자동reset 근거는 앞선520step/128episode 결과다. 이를 합쳐 최종 상태 계산·경계·학습 경로를 검증했다. 버퍼4M의 대규모 실제 물리·자동reset은 최종2,048환경 학습에서도 실행됐다.

최종 CPU v6/v5/precision101개 재검사도 통과했다. 원래 위5파일의66개 검사는 보존 경로 회귀 근거이며 최종 변경은 v6 전용 buffer 설정/검증 스크립트/문서뿐이다. 실제 최종 config가 buffer 실험에 사용한 값과 같음을 registry 로드로 확인했다.

[소스 감사](../../../../outputs/prof_final_goal_spawn_v6_validation/source_audit.json): 기존592파일 중583개 byte 동일,8개 Python은 **모든 기존 top-level AST 노드가 동일한 채 v6 정의/import/등록만 추가**, 나머지1개는 README에 v6 안내만 추가했다. 신규 source는 v6 CPU test/실제 GPU 검사 스크립트2개다. v5 및 wo3종의 원래 클래스·등록·상태 함수·PPO는 보존됐고 기존 사용자 작업은 건드리지 않았다. 부모 보존은 코드/설정 대조 및 기존 회귀 테스트 근거이며 기존 환경의 새 장기 정책 평가를 수행한 것은 아니다.

[적용 소스 ZIP](../../../../outputs/prof_final_goal_spawn_v6_validation/goalspawn_v6_source.zip)은 수정8개 Python+README+신규검사2개, 총11파일을 workspace 상대경로로 포함한다. [manifest](../../../../outputs/prof_final_goal_spawn_v6_validation/patch_manifest.json)와 ZIP 각 entry를 SHA-256 대조했다. 별도 머신에서 적용한다면 기존 파일의 사용자 변경을 먼저 대조하고 학습 프로세스를 새로 시작한다.

최종 일반 학습 명령:

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6 --num_envs 2048 --headless
```

검증 run/checkpoint는 모두 outputs 아래에 있으며 기존 `logs/rsl_rl`은 수정·정리하지 않았다. 활성 환경 안내·현재 인계·README·개발 명세에 현재 상태와 실제12D 행동 표기,7초 권장 미달을 반영했다. 원격 자산을 로컬 대체물로 바꾸지 않았으며 Linux/다른 GPU·장기 수렴/성공률·장기 메모리 최악값은 미검증이다.

최종 수식 검사6파일 통과, 변경한 문서5개의 외부workspace 링크 포함 검사 오류0, 전체771 Markdown/데이터셋 링크 검사 오류0, workspace/독립 문서 저장소 `git diff --check` 통과다. README 전체를 외부 링크까지 검사했을 때 기존 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락1개가 발견됐다. 이 링크가 작업 시작 HEAD에도 있음을 `git show HEAD:src/inspire_sweep_baseline/README.md`로 확인했고 관련 없는 과거 문서는 수정하지 않았다. 새 v6 README 링크는 존재한다.

최종 인수 감사는 현재 소스/ZIP byte·부모 AST·최종 registry 설정6차이·실제 reset/rollout·가중치/encoder 갱신·유한 loss·12회 필수10초 gate를 다시 읽어 통과했다. 최종 공식 CLI의 `Training time`은97.19초(12회 wall 평균8.10초, 장면 초기화 제외)로 별도 logging/checkpoint overhead를 포함해도 평균10초 미만이다. 7.742초/최대8.19초는 RSL-RL이 출력한 각 iteration의 collection+learning 시간이다.
