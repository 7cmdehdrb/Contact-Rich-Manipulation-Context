# Prof-Final v0 독립 계통과 센서 ablation

## 요청·기준·범위

2026-12-03 사용자 요청: `inspire_sweep_prof_revision_hard_v0_3_4_ik-v3-1`을 동작 기준으로 새 `envs/*.py`에 독립 계통을 만든다. 기존 환경 상속은 끊되 함수 재사용은 허용한다. OBB xyz/wdh는 noisy, base 기준 quaternion은 yaw만 noisy, 선반에서 똑바로 서며 밑면이 뜨지 않는 인식으로 바꾼다. `-Fast`를 참고하여 iteration 목표 <5초, 차선 <7–8초. 이후 새 환경을 상속하는 F/T·Tactile·두 센서 관측 ablation 3종을 추가한다. 질문 금지, 임의 판단은 별도 메모, GPU smoke 허용.

Workspace 기준 HEAD `06f1cde`, 문서 submodule HEAD `df531f1`. 시작부터 사용자 작업트리 변경이 다수 존재했다. 기존 코드 수정분·untracked 공통 최적화 파일과 문서 변경을 보존하고, 기존 등록에는 추가만 했다. `logs/rsl_rl`은 작업 대상에서 제외했다. 시작 시 활성 패키지 모든 Python 파일 SHA256을 `outputs/prof_final_validation/source_before.json`에 보관했다.

상세 계약과 전체 task ID는 [Prof-Final 환경 설명](../environments/PROF_FINAL_V0.md)에 있다.

## 변경 전후와 영향

| 항목 | 기준 v3-1 | Prof-Final |
| --- | --- | --- |
| EnvCfg/runtime MRO | 기존 ProfRevision 계열 | Isaac Lab 기반 클래스 직접 상속 |
| 구성 위치 | `envs/prof_revision_envs.py` | 새 `envs/prof_final_envs.py` |
| 물체·목표·제어·보상·종료·커리큘럼 | 기준 전체 계약 | 그대로 재사용/독립 최종 조합 |
| 회전 인식 오차 | 3축 rotation-vector noise | base roll/pitch 0, yaw σ2° |
| XY/크기 noise | σ3mm / σ3% | 동일 |
| Z noise | 독립 σ3mm | 높이 오차의 1/2 + 밑면 잔차 σ0.3mm |
| noise clamp | ±3σ | ±3σ |
| 정책 snapshot | reset별 고정 | 동일 |
| clean reward/success OBB | 실제 초기 가시 OBB | 동일, noisy buffer와 분리 |
| 실행 최적화 | 원본 비활성 | Fast 4종 활성 |
| PPO | 2048×36, epoch8/minibatch4 | 동일, 독립 runner/model 선언 |
| 실험명 | 기존 `...ik-v3-1` | `inspire_sweep_prof_final_v0` 및 ablation별 폴더 |

독립 runtime은 원본 lifecycle을 직접 선언하고, 기존 v3-1/Fast의 계층별 동작을 합쳤다. 물리 update → obstacle protection capture → contact capture → geometry/state finish 순서를 보존했다. reset은 기존 본체 → hand hold 초기화 → obstacle protection reset 순서다. Manager load는 기존 본체 → obstacle protection → contact reset batch 순서다. iteration queue prime과 seed reset queue invalidation도 보존했다. 기존 metric 이름도 유지했다.

Ablation은 공통 runtime/Scene/센서/Reward 등을 그대로 쓰고 `policy.wrist_wrench` 6D, `policy.tactile` 17D만 제거한다. 직접 정책 차원은 main108 / woFT102 / woTactile91 / woFT-Tactile85D, 장애물176D와 embedding16D는 동일하다. Actor/Critic 모두 같은 축소 입력을 사용한다. 새로운 모델의 명시적 차원 설정과 실제 출력·학습·export를 검사한다.

## 질문 없이 결정한 사항 — 별도 메모

1. 새 계통 이름을 `Prof-Final-v0`으로 정했다. ablation suffix는 `-woFT-v0`, `-woTactile-v0`, `-woFT-Tactile-v0`이다. F/T의 `/`는 task 이름에 넣지 않았다.
2. 사용자가 새 수치를 지정하지 않은 XY·크기·yaw 표준편차는 기존 σ3mm·σ3%·σ2°를 유지했다. 기존 3축 회전 오차만 base yaw 오차로 바꿨다.
3. Z와 h를 독립 추출하면 밑면이 뜨므로 연동했다. `noisy_z = clean_z + (noisy_h-clean_h)/2 + residual`이다. 밑면의 아주 작은 오차 허용을 σ0.3mm, ±0.9mm로 구체화했다. Z에도 noise가 있지만 높이와 상관되어 있다.
4. 선반 지지 높이는 clean 초기 OBB의 base-frame 밑면에서 가져왔다. 타겟과 각 가시 장애물 조각의 지지 높이를 보존한다. 완전히 새로운 선반 추정 오차나 기울기는 추가하지 않았다.
5. upright는 로봇 base frame 기준이다. 관측 표현은 기존 EEF frame을 유지하므로 EEF 기준 quaternion은 3D 성분을 가질 수 있다.
6. ablation은 학습에 쓰는 Actor/Critic의 센서 관측을 함께 제거했다. 센서 물리·접촉 인식·보상·진단은 유지했다.
7. 속도를 위해 환경 수·시뮬레이션 dt·rollout 길이·PPO 반복 수를 줄이지 않았다. Fast와 같은 최적화만 켰다. 시간 검증은 기존 `train.py`의 출력 경로 override로 `outputs/prof_final_validation`에 격리한다.

## 검증 기록

구현 중 CPU 노이즈 10개+기존 인식 2개, 모델 4차원 PPO update/encoder gradient/checkpoint/JIT 검증 4개가 통과했다. 초기 모델 pytest 실행은 기본 임시 폴더 접근 오류로 setup에 실패했으며 workspace 내부 `--basetemp`와 cache 경로를 주어 통과했다. 이 실패는 모델 실행 실패가 아니다.

최종 집중 회귀 명령은 아래와 같고 **48 passed, 1 ONNX deprecation warning**이었다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -m pytest src/inspire_sweep_baseline/tests/test_prof_final_perception.py src/inspire_sweep_baseline/tests/test_prof_revision_perception.py src/inspire_sweep_baseline/tests/test_prof_final_models.py src/inspire_sweep_baseline/tests/test_prof_revision.py -q --basetemp=outputs/prof_final_validation/pytest_final_tmp -p no:cacheprovider
```

원본 보존: 최종적으로 활성 패키지의 시작 시점 Python 333개 중 331개의 SHA256이 동일했다. 등록 파일은 원래 바이트 전체가 동일한 prefix로 남고 Prof-Final 등록만 뒤에 추가되었음을 SHA256으로 검증했다. 나머지 공통 reward 파일은 아래의 관측 부재 reader fallback과 reset만 추가했다. 해당 추가 부분을 제거해 복원한 내용의 SHA256이 시작 기준과 일치하여 다른 보상 계산 변경이 없음을 확인했다. 결과는 `outputs/prof_final_validation/source_preservation.json`이다.

실제 Isaac Lab Cfg를 instantiate하여 모든 Manager·Scene·runtime option·PPO 필드를 대조했다. v3-1→Prof-Final 차이는 reset callable, support_std_m, Fast4옵션의 6개 경로뿐이었다. v3-1-Fast→Prof-Final 차이는 reset callable과 support_std_m의 2개 경로뿐이었다. main PPO 차이는 새 model class 경로 2개·명시적 raw_observation_dim 2개·실험명뿐이고 모든 학습 수치는 같다. ablation의 환경 차이는 해당 1개 또는 2개 관측 term이 None이 되는 것뿐이다. runner 차이는 실험명과 actor/critic 입력 차원뿐이다. 재생성한 기존 Cfg도 비교 기준과 일치했다.

GPU benchmark 최초 실행은 sandbox 네트워크 제한으로 기존 원격 `default_environment.usd`를 열지 못해 scene 생성 전에 실패했다. 같은 명령을 승인된 확장 실행으로 재시도하여 원본 자산·구성을 변경하지 않고 완료했다. 별도 smoke 실행기는 처음에 직접 모델/PPO 구성 시 Isaac Lab의 버전 호환 옵션을 처리하지 못했다. `train.py`와 같은 `handle_deprecated_rsl_rl_cfg`를 사용하고 PPO factory가 소비하는 `share_cnn_encoders=False` 옵션을 별도로 처리하여 실행기를 수정했다. 실제 2048 학습 경로는 이 실행기 오류와 무관하게 완료됐다.

## 2048 환경 iteration 시간 실측

조건: RTX 4070 12GB, Windows 11/D3D12, Python `env_isaaclab`, torch 2.7.0+cu128, Isaac Sim 5.1, rsl_rl 5.0.1, seed137, 2048환경, rollout36, PPO epoch8/minibatch4, 8iteration. 측정은 TensorBoard `Perf/collection_time + Perf/learning_time`의 합이다.

| iteration | 수집 초 | PPO 초 | 합계 초 |
| --- | --- | --- | --- |
| 0 | 6.0710 | 0.5791 | 6.6501 |
| 1 | 5.2209 | 0.3976 | 5.6185 |
| 2 | 5.3686 | 0.4171 | 5.7857 |
| 3 | 5.6193 | 0.3994 | 6.0187 |
| 4 | 5.6804 | 0.4581 | 6.1385 |
| 5 | 6.0152 | 0.3992 | 6.4144 |
| 6 | 5.9432 | 0.3856 | 6.3289 |
| 7 | 5.9838 | 0.4063 | 6.3902 |

평균6.1681초, 중앙값6.2337초, 범위5.6185–6.6501초. 희망 <5초는 미달, 차선 <7–8초는 첫 iteration까지 포함하여 충족했다. Scene 생성29.782초·simulation start100.780초는 초기 구성 비용이므로 iteration 시간과 별도로 기록한다. 8회 전체 학습 실행은58.92초였다. 장기 실행에서의 최악 iteration 보장은 아니다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-v0 --num_envs 2048 --headless --seed 137 --max_iterations 8 --resilient-attempt-dir outputs/prof_final_validation/train_2048_verified --resilient-target-iterations 8
```

산출물은 `outputs/prof_final_validation/iteration_timing.json`, `train_2048_verified_console.log`, `train_2048_verified/params/{env,agent}.yaml`, TensorBoard events, `training_status.json`, bootstrap/iteration checkpoint다. `training_status.json`의 completed/learning_iterations8과 model_7.pt를 확인했다. 실험 출력은 모두 `outputs`이며 기존 `logs/rsl_rl`에 기록하지 않았다.

## 후속 수정 — F/T 관측 제거와 보상 reader 분리

첫 woFT GPU step에서 `WrenchMagnitudeChangePenalty`가 `observation_manager.cfg.policy.wrist_wrench.func`를 읽기 때문에 관측 term이 None이면 실패하는 기존 의존성을 발견했다. 사용자 요청은 관측만 제거하고 보상용 센서 구현을 유지하는 것이므로, 공통 `mdp/reward_functions/contact_sweep_clutter_fusion.py`에 **관측 term이 None인 경우에만** 같은 `PureWristWrench`를 보상 내부에 생성하는 fallback을 추가했다. 내부 reader의 reset도 기존 센서 reader와 동일하게 처리한다. 관측 term이 존재하는 기존 환경은 원래 함수 호출을 그대로 사용한다. 보상 수식·이전 sample 유효성·같은 step cache·weight·params·budget·순서에는 변경이 없다.

새 `test_prof_final_wrench_ablation.py`는 같은 물리 F/T 열에 대해 관측 경로와 fallback 경로의 보상값 및 부분 reset 결과가 bitwise 일치하는지 검사한다. 다음 회귀 검사 **41 passed**로 기존 Fusion/Revision 동작도 확인했다. 앞의 48개와 합계89개다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -m pytest src/inspire_sweep_baseline/tests/test_prof_final_wrench_ablation.py src/inspire_sweep_baseline/tests/test_clutter_fusion_v1_0_rewards.py src/inspire_sweep_baseline/tests/test_revision_v1.py -q -p no:cacheprovider
```

2048 속도 측정은 F/T 관측이 활성인 main의 기존 reader 경로에서 수행했다. 추가된 관측 부재 fallback은 이 경로에서 사용하지 않는다.

## 최종 GPU smoke와 전체 대조

한 프로세스에서 Sim을 닫고 두 번째 stage를 재생성할 때 Windows/Isaac Sim이 지연되는 문제가 있어 검증 실행기를 환경별 자식 프로세스 방식으로 바꿨다. 지연된 검증용 프로세스만 종료했고 사용자 세션은 보존했다. 최종 명령은 다음과 같고 **전체 passed**다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' src/inspire_sweep_baseline/scripts/check_prof_final.py --headless --all-variants --num_envs 64
```

4종 각각 실제 CUDA64환경에서 전체 reset → zero action4step → env0/32 부분 reset을 수행했다. Main108 / woFT102 / woTactile91 / woFT-Tactile85D 정책과 장애물176D를 확인했다. 관측·보상 finite, step 사이 clean/noisy snapshot 고정, 부분 reset의 다른 행 bitwise 보존, base quaternion x/y=0, noise의 XY·크기·밑면 잔차 bound를 통과했다. 타겟64개와 초기 유효 장애물187개를 검사했으며, 관측 밑면 최대 잔차는 타겟0.8154mm/장애물0.7507mm였다. 모든 환경에서 센서50개·reset buffer233개가 동일하여 관측 제거와 센서 구현 보존을 대조했다.

각 자식 실행은 전체 설정 대조와 4개 모델의 실제 선언 PPO epoch8/minibatch4 기반 synthetic update도 수행했다. Actor/Critic encoder gradient와 finite loss를 모두 확인했다. 최종 `result.json`에서 configuration·models4·GPU4 모두 passed, 기존 Cfg 재생성 불변을 확인했다.

산출물: `outputs/prof_final_validation/result.json`, `{main,woFT,woTactile,woFT-Tactile}/result.json`, `smoke_completed_console.log`, `pytest_console.log`, `wrench_regression_console.log`. 이전 실패/지연 console 로그도 삭제하지 않고 보존했다. Markdown 수식·변경 문서 상대/외부 링크·workspace와 문서 저장소 `git diff --check`를 통과했다. 문서 렌더링 검사는 별도로 수행하지 않았다.

## 미검증 범위

장기 학습 수렴·성공률·실물 전이·학습 후 ablation 성능 비교는 이 작업의 짧은 검증으로 입증하지 않는다. 속도 수치는 명시한 GPU·환경 수·seed·측정 구간에 한정한다.
