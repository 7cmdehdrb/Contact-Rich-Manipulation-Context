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
