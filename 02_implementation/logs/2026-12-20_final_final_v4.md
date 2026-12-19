# 2026-12-20 Final-Final-v4와 TiltRate 구현 및 검증

[사용자 정정을 반영한 명세](../../01_plan/environments/2026-12-20_FINAL_FINAL_V4_SPEC.md) · [두 환경의 동작과 실행](../environments/AFTER_FINAL_FINAL_V4.md) · [기존 v3 계측](2026-12-20_final_final_v4_spec.md)

## 요청과 변경 범위

작업공간 main `94c7af7`, 문서 저장소 `3f4014d` 기준. 기존 IsaacLab 변경과 문서 작업을 보존했다. 앞선 계획에서 이동 기준의 6종 제한을 해제했다. 일반 v3에서 v4를 파생하고 v4에서 TiltRate를 파생했다. GPU 메모리 절약, 2,048개 headless의 회차당 10초 미만, 배치와 회복 가능한 수치 오류에 의한 중단 방지가 추가 요구다. 학습 로그는 [별도 검증 폴더](../../../../outputs/final_v4_20261220/)에만 썼다.

| 대조 항목 | 결과 |
|---|---|
| [v3 저장본](../../../../outputs/final_v3_20261218/child.json) → 현재 v3 | Gym, 런타임, 정규화한 전체 EnvCfg와 러너 설정 일치 |
| [v3 → v4 전체 차이](../../../../outputs/final_v4_20261220/v4_delta.json) | 26개 경로. 등록 2개, 실험명, 런타임, 스포너 17개, 최종 관측 함수, object_tilt 함수와 파라미터 3개 |
| [v4 → TiltRate 전체 차이](../../../../outputs/final_v4_20261220/rate_delta.json) | 등록 2개, 실험명, target_tilt_rate 항 1개 |
| 물리·관측·제어 | 기존 17 물리 슬롯, policy 108, obstacles 176, 행동 12, 50 Hz 제어, 100 Hz 물리, 10초. 동일한 Command, Action, Observation, Termination, Curriculum, PPO 알고리즘 |
| 공통 함수 경계 | 부모의 전진 계산을 별도 메서드로 추출하고 v4에서만 밑면 XY를 전달한다. 접근·최종 오차는 원래 OBB다. 원본 프로필과 장애물 순환은 유지한다. 2뷰 녹화기의 신규 4종 강제 선택은 v4에서만 가능하다. |
| 수치 검사 | 정상 업데이트 수를 메모리에서 집계한다. 단일 장치 v4 계열에서만 거절한 rollout을 다시 수집한다. 부모 환경은 예외 전파를 유지한다. 가중치·옵티마이저·체크포인트 형식과 정상 PPO 설정을 바꾸지 않았다. |

## 속도와 메모리

Windows, RTX 4070, Isaac Sim 5.1, 원래 선반, headless, seed 42, 2,048 환경, 회차당 36스텝. 한 실행당 8회, 589,824 전이. [집계 코드](../../../../outputs/final_v4_20261220/timing.py)는 TensorBoard collection_time + learning_time을 콘솔과 비교하고 스칼라 및 체크포인트 텐서 유한성을 확인한다. 시작 직후 첫 회차를 포함하며 시뮬레이터 시작과 체크포인트 저장 시간은 iteration time에서 별도다.

| 실행 | 평균 s | 최대 s | 10초 이상 | GPU 전체 최대 표본 MiB |
|---|---:|---:|---:|---:|
| [v4 초기](../../../../outputs/final_v4_20261220/base_summary.json) | 7.968 | 8.754 | 0/8 | 7,222 |
| [TiltRate 초기](../../../../outputs/final_v4_20261220/rate_summary.json) | 7.814 | 8.548 | 0/8 | 7,221 |
| [v4에 기존 v3 15,400회 체크포인트 복원](../../../../outputs/final_v4_20261220/late_summary.json) | 8.611 | 9.088 | 0/8 | 7,220 |

[GPU 사용량](../../../../outputs/final_v4_20261220/gpu.csv)은 2초 간격 nvidia-smi 장치 전체 표본이며 프로세스 단독 최대 할당량과 구분한다. 초기 GPU 예약 캐시는 v4 842, TiltRate 840 MiB에서 각각 614 MiB로 정리됐다. 기존 Fast의 센서·배치·캐시 경로를 유지하고 6종의 최저점은 반복 계산을 줄이기 위해 하나의 GPU 배치로 묶었다. 초기 v4는 수치 재시도 추가 전 실행이고 재개 시험은 해당 처리를 포함한다. 정상 실행에서 재시도가 발생하지 않은 경우의 시간이다.

## 배치 및 실패 경로

- [설정·실제 배치 검사](../../../../outputs/final_v4_20261220/check.py)와 [실행 로그](../../../../outputs/final_v4_20261220/check.log)에서 일정 3,301개 비교, 256 병렬 환경의 0~31,000회 구간과 되감기, 부분 리셋, 관측 재시도, 밑면 좌표와 OBB 최종 거리 대조를 통과했다. 14종 모두 생성됐고 장애물은 0~9번만 사용했다. [배치 11,008건](../../../../outputs/final_v4_20261220/placements.json) 중 일반 4,864건에서 2,209건, 최대 10개 요청 6,144건에서 6,061건이 부분 배치였다. 최대 탐색은 각각 7·9라운드였다. 기존 부분 배치 규칙을 유지했다.
- [목표·손 후보](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_revision_spawn.py)는 return_valid 및 complete 마스크를 사용한다. 목표 무효 시 재추첨하고 IK가 거절된 행은 두 라운드마다 명령까지 다시 뽑는다. 기존의 한도 소진 예외가 있는 일반 hand-aware 및 비결합 IK 경로는 선택되지 않는다. 장애물 배치 후 가림은 예산을 줄인다. [최종 관측](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_observer.py)의 상태 3은 원래 17개 소스 상한과 현재 활성 수에서 예상되지 않지만 주입 시 예외가 나므로 v4에서 상태 1과 같은 행 단위 재추첨으로 보낸다. 상태 2의 유효한 잘림은 유지한다.
- [실패 주입기](../../../../outputs/final_v4_20261220/inject.py)가 별도 프로세스에서 train.py를 실행했다. [결과](../../../../outputs/final_v4_20261220/injected.json)에서 목표 35회 거절, IK 두 행 각 40회 실패, 장애물 10 → 5 → 2 → 1 → 0, 최종 관측 가림·용량 초과 3회에도 정상 행을 보존했다. 재배치 행 수는 6 → 2 → 2 → 2였다.
- 이어서 NaN과 2,000,000 보상을 각각 넣었다. [실행 기록](../../../../outputs/final_v4_20261220/recovery.log)에서 실패 회차 1을 두 번 다시 시작하고 [3회차 학습을 완료](../../../../outputs/final_v4_20261220/recovery/training_status.json)했다. 총 115스텝 중 7스텝을 폐기하고 108스텝만 업데이트에 사용했다. [비정상값 기록](../../../../outputs/final_v4_20261220/recovery/numerical_failure.json)을 남겼다. CPU에서는 잘못된 gradient의 옵티마이저 롤백도 검사했다.
- [테스트 로그](../../../../outputs/final_v4_20261220/pytest3.log)는 297개 통과, 2개 실패다. 두 실패는 기존 별도 train_resilient.py를 위한 Windows 미지원 SIGINT 전송과 os.killpg에 관한 테스트다. 요청된 train.py 경로와 분리해 기록하고 해당 실행기의 프로세스 종료 동작은 변경하지 않았다.

- [환경 및 실제 학습 경로 재검사](../../../../outputs/final_v4_20261220/pytest4.log)는 아래 pytest 선택식에서 별도 실행기의 training_recovery 묶음을 제외하고 280개 모두 통과했다. 전체 929개 Markdown 링크, 변경한 문서 저장소 5개 파일의 수식과 외부 경로 검사, 두 저장소의 공백 검사도 통과했다. 브라우저 수식 렌더링은 별도로 확인하지 않았다.

## 실행 및 한계

작업공간 루트 기준이다. 새 실행에서는 기존 산출물을 보존하기 위해 검증 출력 경로를 분리한다.

```powershell
& "$HOME/miniconda3/envs/env_isaaclab/python.exe" src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v4 --num_envs 2048 --headless --seed 42 --max_iterations 8 --resilient-attempt-dir outputs/final_v4_20261220/base --resilient-target-iterations 8 *> outputs/final_v4_20261220/base.log
& "$HOME/miniconda3/envs/env_isaaclab/python.exe" src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v4-TiltRate --num_envs 2048 --headless --seed 42 --max_iterations 8 --resilient-attempt-dir outputs/final_v4_20261220/rate --resilient-target-iterations 8 *> outputs/final_v4_20261220/rate.log
& "$HOME/miniconda3/envs/env_isaaclab/python.exe" src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v4 --num_envs 2048 --headless --seed 42 --max_iterations 15408 --resilient-attempt-dir outputs/final_v4_20261220/late --resilient-target-iterations 15408 --resilient-checkpoint logs/TEMP/2026-12-19/inspire_sweep_after_final_final_v3/2026-12-18_17-52-35/model_15400.pt *> outputs/final_v4_20261220/late.log
& "$HOME/miniconda3/envs/env_isaaclab/python.exe" outputs/final_v4_20261220/inject.py --task Inspire-Sweep-After-Final-Final-v4-TiltRate --num_envs 256 --headless --seed 42 --max_iterations 3 --resilient-attempt-dir outputs/final_v4_20261220/recovery --resilient-target-iterations 3 *> outputs/final_v4_20261220/recovery.log
& "$HOME/miniconda3/envs/env_isaaclab/python.exe" outputs/final_v4_20261220/check.py *> outputs/final_v4_20261220/check.log
& "$HOME/miniconda3/envs/env_isaaclab/python.exe" -m pytest -q src/inspire_sweep_baseline/tests -k "after_final_final or record_two_views or numerical_ppo or prof_final_spawn or training_recovery or prof_final_models or prof_final_perception" --disable-warnings --maxfail=3 --basetemp=outputs/final_v4_20261220/pytest3 *> outputs/final_v4_20261220/pytest3.log
foreach ($run in 'base','rate','late') {
    & "$HOME/miniconda3/envs/env_isaaclab/python.exe" outputs/final_v4_20261220/timing.py $run
}
```

검증은 짧은 실제 학습과 고정 체크포인트 재개, 배치 및 오류 주입 범위다. 전체 장기 학습의 최대 회차 시간, 예기치 않은 시스템 장애, 분산 환경의 동시 복구, 실물 검증, Easy·Medium·Hard의 실제 난이도 순서와 장기 성공률은 미검증이다. 가림이나 수치 실패가 영구적으로 계속되면 재시도로 진도가 멈출 수 있다. 사용자 중단과 잘못된 설정, 손상된 체크포인트, GPU·파일 시스템 장애를 묵살하지 않는다.
