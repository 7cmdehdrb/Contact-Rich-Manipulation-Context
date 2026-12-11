# GoalSpawn-v6 장애물 피처 소실 진단과 test-v1/v2

## 요청·기준·범위

2026-12-11 사용자 요청: `inspire_sweep_prof_final_goal_spawn_v6`를 상속하는 `-test-vn` 환경을 만들고, 하나는 장애물 MLP 없이 Flatten 입력, 다른 하나는 정보 소실 원인을 검증하고 네트워크를 개선한다. Ubuntu GPU smoke가 허용됐다. 기존 v6·학습 로그·TEMP checkpoint는 보존한다.

기준 workspace HEAD는 `f3519d36c9b1a2f6cdff194c07df1090a425b4d6`, 문서 submodule HEAD는 `41baa9d9181b415b7496d33d852923f1661e3f1b`이다. 시작부터 루트 `README.md`와 문서 submodule의 `PROF_REVISION_FAMILY.md`, 과거 정리 문서/폴더에 사용자 변경이 있었으며 건드리지 않았다. 이전 Windows 진단의 [기록](2026-12-10_obstacle_encoder_partial_removal_audit.md)은 읽었지만 연결된 원시 `outputs/obstacle_encoder_partial_removal_20261210` 디렉터리는 이 Ubuntu checkout에 없었다. 따라서 이번에는 실제 native reset 관측을 새로 저장해 검증했다.

## 등록·상속·최종 변경 표

전체 ID 공통 접두사는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6`이다.

| 항목 | 부모 v6 | `-test-v1` | `-test-v2` |
| --- | --- | --- | --- |
| EnvCfg | `ProfFinalGoalSpawnV6EnvCfg` | `ProfFinalGoalSpawnV6TestV1EnvCfg`, 부모 직접 상속 | `ProfFinalGoalSpawnV6TestV2EnvCfg`, 부모 직접 상속 |
| runtime | `ProfFinalGoalSpawnV6Env` | 같은 runtime 재사용 | 같은 runtime 재사용 |
| PPO runner | `ProfFinalGoalSpawnV6PPORunnerCfg` | `ProfFinalGoalSpawnV6TestV1PPORunnerCfg`, 부모 직접 상속 | `ProfFinalGoalSpawnV6TestV2PPORunnerCfg`, 부모 직접 상속 |
| experiment_name | `inspire_sweep_prof_final_goal_spawn_v6` | 부모 이름 + `-test-v1` | 부모 이름 + `-test-v2` |
| Actor/Critic 모델 | `ProfFinalModel` | `ProfFinalFlattenModel`, 부모 모델 상속 | `ProfFinalModel` 재사용 |
| 장애물 경로 | 176→128 ReLU→64 ReLU→32 ReLU→16 Linear | valid 마스킹 후 176값 그대로 전달, 학습 파라미터 없음 | 176→128 LeakyReLU→64 LeakyReLU→32 LeakyReLU→16 Linear |
| 음수 기울기 | 0 | 장애물 전달 경로 identity | 0.01, RSL-RL `lrelu` |
| 정책·가치 head 입력 | 108+16=124D | **108+176=284D** | 108+16=124D |
| head/학습 | 256→128→64, ELU, PPO | 동일 구조·PPO, 첫 Linear 입력 폭만 284 | 동일 |

공통으로 simulator가 생성하는 `policy` 108D와 `obstacles` 176D(16×11)는 바뀌지 않는다. 각 장애물 행은 `[valid, position XYZ, size XYZ, quaternion XYZW]`다. valid≤0.5인 행 전체를 0으로 만드는 부모 마스킹을 Flatten에도 유지한다. 유효하지 않은 좌표에 NaN을 넣어도 기존 출력과 동일한지 검사했다. Flatten은 유효 행의 입력을 정확히 보존하며 행 순서·가시성·슬롯 수·frame·noise·초기 snapshot 수명은 바꾸지 않는다. 사용자 예상의 “200 몇 차원”은 실제 기존 채널을 유지하면 284D다.

EnvCfg resolved 전체 차이는 두 자식 모두 **0개**다. Scene/자산·물성·센서, S/G/손/장애물 스폰·reset, Observation term/callable/순서/params, 12D Action/OSC, Command, 모든 Reward의 callable/params/weight, Termination, Curriculum(활성 0개), 물리 dt=.01/decimation2/10초 episode, 성공 `d≤.03m`가 동일하다. PPO algorithm/36step/8epoch/4minibatch/학습률·schedule·gamma·seed·정규화·분포·저장 주기 역시 보존한다. runner 차이는 모델의 장애물 전달 방식과 experiment_name뿐이다.

파일은 기존 역할별 `envs/prof_final_envs.py`, `agent/prof_final_models.py`, `agent/prof_final_ppo_cfg.py`, 등록 `__init__.py`에 추가했다. runtime이나 공유 MDP 함수는 수정하지 않았다. [전체 설정 대조](../../../../outputs/prof_final_goal_spawn_v6_test_validation/native_report_v1.json)와 [부모 소스 보존](../../../../outputs/prof_final_goal_spawn_v6_test_validation/parent_preservation.json)은 기존 최상위 AST 문장 전체가 순서대로 그대로 남았음을 확인한다. 등록도 이 대조에 포함한다.

## 재현과 이론

빠른 GPU 재현은 TEMP의 `2026-12-07_15-57-29/model_37100.pt`에서 encoder state_dict를 strict load해 0–6개 장애물의 합성 입력 256개를 비교했다. Actor 마지막 32D preactivation 최대값은 −0.43891, Critic은 −0.89013이었다. 양쪽 모두 마지막 ReLU 후 정확히 0, 출력 변화 0, 입력 gradient 0으로 expected-failure assertion이 발생했다. [합성 재현 결과](../../../../outputs/prof_final_goal_spawn_v6_test_validation/reproduction.json)를 보존한다. 이 입력은 예전 Windows 저장 장면과 다르다.

그다음 실제 native reset 64환경 중 장애물 첫 슬롯이 유효한 52환경에서, 직접 입력 108D와 나머지 행을 보존하며 첫 장애물 행 11값만 0으로 만드는 비교를 했다. 물리 물체를 삭제한 실험은 아니다. 실제 `ProfFinalModel` 전체 strict load·층별 순차 계산을 사용했다. RSL-RL은 ReLU 모듈 객체를 여러 위치에서 공유하므로 hook 호출이나 중복 제거된 `children()` 대신 Sequential의 인덱스/순회 순서를 사용한다.

마지막 hidden preactivation을 $z_3=W_3h_2+b_3$, 출력 embedding을 $e=W_4\mathrm{ReLU}(z_3)+b_4$라 하면 모든 성분이 음수인 입력 영역에서는 다음과 같다.

```math
h_3 = 0, \qquad e(x)=b_4, \qquad
\frac{\partial e}{\partial x}=0.
```

따라서 마지막 Linear bias는 남아 16D 출력 자체는 일반적으로 0벡터가 아니다. 입력 차이와 encoder 앞쪽으로의 gradient가 사라진다. 이 조건에서 앞선 가중치와 마지막 readout 가중치의 gradient도 0이고, 마지막 bias는 계속 학습할 수 있다. Adam의 기존 모멘텀·다른 입력 영역·향후 분포 변화까지 고려한 전역적 영구 비활성화를 주장하지 않는다.

LeakyReLU는 음수에서 $0.01z$, 양수에서 $z$이므로 음수 영역을 0으로 절단하지 않는다. [PyTorch 2.7 공식 정의](https://docs.pytorch.org/docs/2.7/generated/torch.nn.LeakyReLU.html) 및 설치된 RSL-RL `resolve_nn_activation('lrelu')` 구현과 실제 모듈을 확인했다. 세 활성화 모두 바꿔 앞쪽 층의 같은 실패도 피하도록 했다. 차원을 고정해 원인 개입을 분리했다.

### 동일 가중치 대조

아래는 `model_37100.pt`, native 52개 유효 장면의 최대 embedding 절댓값 차이와 입력 gradient 최대값이다. gradient는 원본 입력에서 embedding 제곱합의 미분이며 정책 보상의 gradient 크기로 해석하지 않는다.

| 개입 | Actor 반응/52 | Actor 최대 Δ | Actor 최대 gradient | Critic 반응/52 | Critic 최대 Δ | Critic 최대 gradient |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 원래 ReLU | 0 | 0 | 0 | 0 | 0 | 0 |
| 마지막 ReLU만 Identity | 52 | 14.348221 | 7101.5596 | 52 | 81.495575 | 295274.1563 |
| 마지막 ReLU만 LeakyReLU | 52 | 0.143482 | 0.718068 | 52 | 0.814956 | 29.518925 |
| 세 ReLU 모두 LeakyReLU | 52 | 0.141853 | 0.683817 | 52 | 0.794170 | 29.306976 |
| 죽은 ReLU 뒤 readout만 32/64/176D로 확장 | 0 | 0 | 해당 없음 | 0 | 0 | 해당 없음 |

같은 음수 preactivation 뒤의 활성화만 바꾸어 차이를 복원했으므로 직접 원인은 마지막 hidden ReLU의 절단임을 지지한다. 마지막 활성화 제거는 큰 출력 스케일 변화가 있어 학습 환경으로는 LeakyReLU를 선택했다. 일반적으로 176→16 압축은 임의 입력 전체의 복원을 보장할 수 없고 null direction이 있지만, 16차원이라는 사실 자체가 상수 출력을 강제하지는 않는다. 이미 0이 된 hidden 뒤의 readout만 넓혀서는 소실 정보를 복구할 수 없음을 별도로 확인했다. hidden 폭 확대나 깊이 축소의 장기 성능 효과는 이번 대조에서 검증하지 않았다.

### 학습 시점 표본

같은 52장면에서 원래 ReLU encoder에 입력 제거 반응이 있는 장면 수다.

| 체크포인트 | Actor | Critic |
| --- | ---: | ---: |
| model0 | 52 | 52 |
| model1000 | 33 | 2 |
| model2000 | 0 | 2 |
| model37100 | 0 | 0 |

입력 처리 실수나 원천적으로 16D가 항상 상수인 구조와는 맞지 않으며, 학습된 가중치에서 발생한 소실이다. 기존 Windows 단일 장면 결과와 초기 checkpoint의 반응 수가 다른 것은 입력 분포가 다르기 때문이다. 정확히 언제·어떤 PPO update가 음수 편향을 만들었는지, 목적함수에서 왜 장애물 활용이 약해졌는지, 모든 가능한 입력에서 죽었는지는 확인하지 않았다. [층별 값·SHA·대조 결과](../../../../outputs/prof_final_goal_spawn_v6_test_validation/controlled_audit.json)와 [재실행 코드](../../../../outputs/prof_final_goal_spawn_v6_test_validation/audit_controls.py)를 참고한다. 네 checkpoint의 전후 SHA가 같다.

## 실행·검증

Ubuntu 22.04 / RTX3090 24GB / driver560.35.03 / Isaac Sim5.1.0.0 / RSL-RL5.0.1 / PyTorch2.7.0+cu126의 `/home/min/miniconda3/envs/env_isaaclab/bin/python`을 사용한다. 실제 원래 Nucleus 선반 자산에 연결해 실행하며 대체 선반을 만들지 않았다. ROS의 전역 pytest 플러그인 자동 로딩은 `lark` 누락으로 실패해 해당 실행에서만 자동 로딩을 끄고 재검증했다. 시스템 패키지·환경은 바꾸지 않았다.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /home/min/miniconda3/envs/env_isaaclab/bin/python -m pytest -q src/inspire_sweep_baseline/tests/test_prof_final_encoder_variants.py src/inspire_sweep_baseline/tests/test_prof_final_models.py
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /home/min/miniconda3/envs/env_isaaclab/bin/python -m pytest -q src/inspire_sweep_baseline/tests/test_prof_final_perception.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v6.py src/inspire_sweep_baseline/tests/test_prof_final_wrench_ablation.py
```

위 검사는 각각 9개·71개 통과했다. 새 검사는 실제 모델/PPO를 거쳐 dead-ReLU fixture, 입력 민감도·gradient, invalid masking, Actor/Critic head·encoder 갱신, checkpoint round trip, JIT 추론 일치를 CPU/CUDA에서 확인한다. 기본 부모 모델의 네 센서 차원 회귀도 포함한다.

```bash
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/check_prof_final_encoder_variants.py --variant 1 --num_envs 64 --steps 64 --headless
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/check_prof_final_encoder_variants.py --variant 2 --num_envs 64 --steps 520 --headless
/home/min/miniconda3/envs/env_isaaclab/bin/python outputs/prof_final_goal_spawn_v6_test_validation/audit_controls.py
```

GPU 실행기는 `train.py`와 같은 RSL-RL deprecated-config 변환을 거친 뒤 모델을 구성한다. 첫 검증기의 이 변환 누락으로 `stochastic` 인자 TypeError가 있었고 검증기에 변환을 추가했다. 환경 모델의 API나 부모 코드를 변경한 수정은 아니다. native 실행 최종 상태는 JSON의 `status`로 확인한다. Isaac Sim 종료가 프로세스 exit code를 덮을 수 있어 exit0만 성공 근거로 삼지 않았다.

최종 native/PPO smoke 결과와 명령은 아래 최종 검증 절에 기록한다. 원래 합성 재현 입력도 `reproduce.py --activation lrelu`로 다시 실행해 입력 차이와 gradient가 복원되는 것을 확인했다.

## 미검증 범위·인계

이 실험은 초기 및 짧은 학습에서 장애물 전달·입력 민감도·학습 경로를 검증한다. LeakyReLU는 projection의 가중치 소실, 작은 singular value, downstream head의 장애물 무시를 막는 보장이 아니다. 원시 Flatten도 정책 head가 그 채널을 실제 활용할지는 학습 결과에 달렸다. 장기 학습의 피처 소실 재발, 장애물 회피·충돌률·성공률 개선은 아직 검증하지 않았다. 기존 checkpoint를 활성화만 바꾸어 play/resume하는 것을 성능 개선으로 제시하지 않으며, 두 환경 모두 새 학습으로 비교하는 것이 기본이다.


## 최종 GPU·PPO 검증 결과

| 검사 | test-v1 | test-v2 |
| --- | --- | --- |
| 실제 GPU 초기화·native reset | 64환경 통과 | 64환경 통과 |
| 부분 reset의 다른 물리 행 보존 | exact | exact |
| 실제 고정 action rollout | 64step, 유한 | 520step, 유한·64episode 자동 reset |
| 초기 관측 두 자식 대조 | policy108/OBB176 bitwise 동일 | 왼쪽과 동일 |
| 공식 `train.py` | 64환경×36step×3iteration | 64환경×36step×3iteration |
| PPO 학습량 | 부모8epoch/4minibatch 유지 | 동일 |
| checkpoint | train-v1/model_0.pt·model_2.pt | train-v2/model_0.pt·model_2.pt |
| 학습 후 피처 반응 | Actor/Critic 52/52 | Actor/Critic 52/52 |
| 학습 후 head 출력 반응 | Actor/Critic 52/52 | Actor/Critic 52/52 |
| 유한 scalar event | 309개 | 309개 |
| 학습 후 strict load·JIT 일치 | 통과 | 통과 |

기존 로그를 건드리지 않도록 `train.py`의 기존 `--resilient-attempt-dir` 옵션으로 이번 smoke 저장 위치만 `outputs`로 지정했다. 복구/resume checkpoint는 주지 않아 새 모델로 시작했다. 3회 PPO update는 index0/1/2이며 index0 저장은 첫 update 뒤라 bootstrap 초기 모델과 혼동하지 않는다. 실제 가중치 갱신은 model0과 model2 사이에서 확인했다. 두 Actor/Critic의 첫 head Linear가 갱신됐고, test-v2는 encoder의 모든 Linear weight가 갱신됐다. test-v1에는 encoder 학습 파라미터가 없다. 체크포인트의 모든 tensor와 기록된 loss·학습 지표가 유한하다.

```bash
PYTHONUNBUFFERED=1 /home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6-test-v1 --num_envs 64 --max_iterations 3 --seed 42 --headless --resilient-attempt-dir outputs/prof_final_goal_spawn_v6_test_validation/train-v1 --resilient-target-iterations 3
PYTHONUNBUFFERED=1 /home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6-test-v2 --num_envs 64 --max_iterations 3 --seed 42 --headless --resilient-attempt-dir outputs/prof_final_goal_spawn_v6_test_validation/train-v2 --resilient-target-iterations 3
/home/min/miniconda3/envs/env_isaaclab/bin/python outputs/prof_final_goal_spawn_v6_test_validation/verify_training.py
```

| 학습 후 최대값 | test-v1 Actor | test-v1 Critic | test-v2 Actor | test-v2 Critic |
| --- | ---: | ---: | ---: | ---: |
| 장애물 제거 embedding Δ | 1.0 | 1.0 | 0.240552 | 0.008487 |
| head 출력 Δ | 0.107231 | 0.036578 | 0.054458 | 0.00006038 |
| embedding 제곱합의 입력 gradient | 2.0 | 2.0 | 0.273705 | 0.002268 |

위 head 출력 Δ는 다른 가중치의 정책 간 성능 지표가 아니라 각 학습 모델이 동일 직접 입력에서 장애물 변경에 반응하는지의 검사다. 특히 Critic 반응 크기가 작다는 점을 숨기지 않으며, task에 충분한 표현인지 판단하지 않는다.

[최종 native-v1 결과](../../../../outputs/prof_final_goal_spawn_v6_test_validation/native_report_v1.json) · [native-v2 결과](../../../../outputs/prof_final_goal_spawn_v6_test_validation/native_report_v2.json) · [학습 체크포인트·피처·JIT·loss 검증](../../../../outputs/prof_final_goal_spawn_v6_test_validation/training_verification.json) · [학습 검증 코드](../../../../outputs/prof_final_goal_spawn_v6_test_validation/verify_training.py).

모든 변경 Python 파일의 compile, Markdown 수식 검사와 두 저장소 `git diff --check`가 통과했다. 새 개발 로그의 외부 workspace 산출물 링크도 통과했다. 수정된 기존4문서의 전체 링크 검사에서는 이 Ubuntu checkout에 없는 과거 산출물·문서 링크28개가 남아 있다. HEAD 원문의 링크와 대조해 전부 기존 링크임을 확인했으며 이번 추가 링크 오류는0개다. [링크 대조 결과](../../../../outputs/prof_final_goal_spawn_v6_test_validation/document_links.json)를 남겼다. 과거 산출물을 만들거나 링크를 임의로 정리하지 않았다.

2,048환경 확장·장기 학습·학습 후 native 회피 성능 평가는 수행하지 않았다. `logs/rsl_rl`과 `logs/TEMP`는 수정·정리하지 않았다.

실측 iteration 시간은 test-v1 [5.4, 4.11, 3.48]초, test-v2 [5.72, 4.04, 3.92]초다. 소규모3회 smoke이므로2,048환경 처리량이나 안정적 속도 차이로 해석하지 않는다.

## 후속 — TEMP test-v2 실제 학습 run의 장애물 배치 민감도

2026-12-11 사용자 요청은 `logs/TEMP/2026-12-11/inspire_sweep_prof_final_goal_spawn_v6-test-v2`의 학습 모델에서 장애물 배치가 달라질 때 인코더 출력도 달라지는지 확인하는 것이다. 위의 3iteration smoke와 구분해, 지정 run `2026-12-11_11-45-41`의 실제 저장 체크포인트를 검사했다. 작업 기준 workspace HEAD는 `468e239802d1087facf3be9430dc2b07f3eb2a0c`, 문서 HEAD는 `8d7dcbab6d5ea83f01ec4d92e932511ffa4de8af`다. 시작 시 루트 `docs/SSH.md`, 미추적 `scripts/optimize_pad_alignment_cma.py`와 문서 저장소의 다른 미추적 로그 4개가 있었으며 보존했다.

### 대상과 통제

- task는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6-test-v2`다. 저장된 `params/agent.yaml`과 실제 `ProfFinalModel`을 사용해 Actor/Critic 전체 state_dict를 strict load했다. 양쪽 모두 장애물 인코더의 hidden 활성화 3개가 `LeakyReLU(negative_slope=0.01)`인지 확인했다. 정책 head는 기존 ELU다.
- 새 simulator 실행 없이 앞 절에서 실제 test-v2 reset으로 저장한 `native_observations_v2.pt` 64장면을 재생했다. 장애물 0–6개 장면 수는 각각 12/10/8/5/9/11/9다. 비어 있지 않은 장면은 52개, 유효 슬롯은 186개다. 이번 학습 run에서 새로 수집한 관측이라고 해석하지 않는다.
- 위치 변경은 유효 슬롯 각각의 OBB 중심만 해당 OBB의 local X/Y축으로 ±10mm씩 옮긴 744개 쌍이다. 쿼터니언으로 변환해 현재 EEF 좌표의 중심에 적용했다. 각 축은 perceived OBB의 수평면 방향이다. 직접 입력 policy108, valid, 크기, 방향, 다른 슬롯과 행 순서를 고정했고, 단 하나의 중심만 이동거리 10mm로 바뀌는지 검사했다.
- 추가로 유효 슬롯 하나씩 관측에서 제외한 186쌍, 다른 native 장면의 장애물 전체 입력으로 교체한 52쌍을 비교했다. 전체 교체는 종류·크기·개수도 달라질 수 있으므로 순수 위치 변경 근거는 744쌍으로 한정한다. 슬롯 제외 역시 실물 삭제 실험이 아니다.
- 같은 입력 반복과 invalid 슬롯의 좌표·크기·방향만 123으로 바꾼 음성 통제에서 embedding은 exact 동일했다. 비교 양쪽의 batch 크기를 맞춰 GEMM의 batch 크기 차이가 반응으로 집계되지 않게 했다.

### 최신 model7650 결과

검사 시점 최신 파일은 `model_7650.pt`다. 수치는 CPU float32이며, Δ는 각 비교 쌍의 출력 성분별 절댓값 차이 중 최댓값이다. 아래 중앙값은 PyTorch `median`의 하위 중앙값이다.

| 검사 | Actor | Critic |
| --- | ---: | ---: |
| 위치 변경 embedding 반응 | **744/744** | **744/744** |
| 위치 변경 embedding Δ 최솟값 | 0.00010709 | 0.00018083 |
| 위치 변경 embedding Δ 중앙값 | 0.00099121 | 0.00104713 |
| 위치 변경 embedding Δ 최댓값 | 0.08640265 | 0.00388157 |
| 슬롯 하나 제외 embedding 반응 | 186/186 | 186/186 |
| 슬롯 하나 제외 embedding Δ 최댓값 | 2.24347234 | 0.58694905 |
| native 장애물 입력 교체 embedding 반응 | 52/52 | 52/52 |
| 위치 변경 후 최종 head 반응, float32 | 744/744 | 743/744 |
| 위치 변경 후 최종 head Δ 최댓값 | 0.25456953 | 0.00319862 |
| 위치에 대한 embedding Jacobian 비영 슬롯 | 186/186 | 186/186 |

744개 위치 변경 모두 양쪽 embedding Δ가 1e-6보다 컸으며, 각 쌍에서 16개 embedding 성분 모두 바뀌었다. Jacobian은 각 embedding 출력 성분을 실제 입력으로 미분한 16×3 행렬의 norm으로 검사했다. Actor 최소 norm 0.06140767, Critic 0.08825322다. 실제 모듈 출력은 masking·Linear·LeakyReLU를 독립 functional 계산한 값과 허용오차 내에서 일치했다.

RTX3090 CUDA float32에서도 양쪽 embedding과 Actor head가 744/744 반응했다. Critic 최종 head는 CUDA float32에서 742/744, CPU float64에서 744/744 반응했고, float64 최소 Δ는 1.7255e-7이었다. 따라서 일부 작은 가치 변화가 float32에서 동일 값으로 반올림되는 현상과 인코더 상수 출력을 구분한다. Critic embedding은 CPU/CUDA/float64 모두 744/744 반응했다. Actor head 값은 결정적 12D 정책 출력으로, 물리 단위 이동량이나 충돌회피 성능 지표가 아니다.

### 학습 중 저장 시점과 보존

`model_0`, `1000`, `2000`, `3000`, `4000`, `5000`, `6000`, `7000`, `7450`, `7500`, `7550`, `7600`, `7650`의 13개 체크포인트를 모두 검사했다. **모든 저장 시점에서 Actor/Critic 양쪽 모두 위치 변경 744/744, 슬롯 제외 186/186, native 입력 교체 52/52의 embedding 반응이 있었다.** 총 25,532개 encoder 비교다. 검사 표본에서는 기존 ReLU model37100과 같은 상수 embedding 소실을 발견하지 못했다.

학습 가중치·환경·PPO·등록·runtime은 수정하지 않았다. 변경 전후는 진단 산출물 추가와 본 로그 후속 기록뿐이다. 각 체크포인트 전후 SHA256, 모델 소스·저장 agent YAML·fixture SHA256과 원본 관측 tensor 보존 검사를 통과했다. `logs/TEMP`와 `logs/rsl_rl`에는 쓰기나 정리를 하지 않았다. 원래 사용자 작업과 문서 submodule HEAD도 보존했다.

### 재현·산출물·한계

```bash
/home/min/miniconda3/envs/env_isaaclab/bin/python outputs/goal_spawn_v6_test_v2_encoder_audit_20261211/audit.py
```

[재현 코드](../../../../outputs/goal_spawn_v6_test_v2_encoder_audit_20261211/audit.py) · [전체 수치·설정·SHA256](../../../../outputs/goal_spawn_v6_test_v2_encoder_audit_20261211/report.json) · [25,532개 비교 CSV](../../../../outputs/goal_spawn_v6_test_v2_encoder_audit_20261211/pairs.csv) · [최신 입력·출력·Jacobian tensor](../../../../outputs/goal_spawn_v6_test_v2_encoder_audit_20261211/latest_counterfactuals.pt) · [실행 로그](../../../../outputs/goal_spawn_v6_test_v2_encoder_audit_20261211/run.log).

진단 실행기의 첫 시도에서 저장 TensorDict의 CUDA device metadata가 `map_location='cpu'` 뒤에도 남아 tensor 대입 시 device 충돌이 발생했다. 명시적 `.cpu()`로 컨테이너까지 맞췄다. 다음 시도의 보존 검사에서는 TensorDict 순회가 key가 아닌 행을 반환해 `.keys()`로 수정했다. 최종 실행은 exit0·report `status=completed`이며 모든 보존/독립계산 검사를 통과했다. 학습 소스의 오류나 수정이 아니다.

CSV를 독립적으로 다시 읽어 25,532행과 모든 checkpoint/side/case의 표본·반응 수를 JSON과 대조했다. Markdown 수식, 본 문서 링크 검사(외부 workspace 링크 포함, 오류 0개), 루트와 문서 저장소 `git diff --check`가 통과했다. Markdown 실제 렌더링은 확인하지 않았다.

이번 결과는 관측된 초기 배치의 위치 변화가 학습된 인코더와 Actor 출력에 전달됨을 보인다. 1cm 이동 후 실물 충돌·경계·가시성을 다시 검사하거나 native 배치기로 재생성하지 않았으므로 물리적으로 유효한 새 장면 평가라고 해석하지 않는다. 새 simulator rollout, 충돌회피·성공률, 모든 배치·학습 후반의 민감도는 검증하지 않았다. 장애물 snapshot은 reset에서 저장되고 현재 EEF frame으로 표현되므로, **조작 중 실물 장애물 이동을 실시간 시각으로 갱신하는 구조는 아니다.** EEF 자세 변화에 따른 좌표 변화와 실물 장애물 위치 갱신을 구분한다.
