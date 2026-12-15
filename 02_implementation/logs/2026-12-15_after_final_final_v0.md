# After-Final-Final-v0 신규 계통과 2,048환경 검증

2026-12-15. Workspace `main` 기준 `f219a99`, 문서 기준 `f52e83b`. 기존 IsaacLab의 미추적 파일과 선행 Pull 분석 기록을 유지했다. 학습 로그는 별도 [검증 폴더](../../../../outputs/after_final_final_v0_20261215/)에 기록했다.

## 요청과 결정

After-Final-v1의 전 방향 배치와 기본 보상을 유지하면서 Pull에만 후면 접근과 오른쪽 공간을 제공한다. 사용자 확인을 받아 `Inspire-Sweep-After-Final-Final-v0`, `inspire_sweep_after_final_final_v0`, γ 0.995, 초기 선반 +X ±15° 이내의 Pull, Pull만 오른쪽 부채꼴, 왼쪽 추가 배치 제외, 5,000~20,000회 사이 일곱 번 변경을 적용했다. [환경 구성과 실행 방법](../environments/AFTER_FINAL_FINAL_V0.md)

## High-Freq 파생 환경

2026-12-15. 작업 공간 `main`의 `f219a99`와 기존 작업트리의 40 mm 종료 변경을 기준으로 삼았다. 사용자의 물리 400 Hz·정책 100 Hz 실험을 위해 `Inspire-Sweep-After-Final-Final-v0-High-Freq`를 등록했다. 기존 환경 파일에 `AfterFinalFinalV0EnvCfg`의 직계 자식 `AfterFinalFinalV0HighFreqEnvCfg`를 추가했다. 부모 초기화 후 `sim.dt`를 0.01에서 0.0025로, `decimation`을 2에서 4로 바꾼다. [실행 방법과 시간 변화](../environments/AFTER_FINAL_FINAL_V0.md#high-freq-파생-환경)

- [검증 스크립트](../../../../outputs/after_final_final_v0_20261215/high_freq.py)를 Isaac Lab Python으로 headless 실행했다. [출력](../../../../outputs/after_final_final_v0_20261215/high_freq.log)에서 부모는 직전 shelf40.json과 차이 0개다. 자식은 등록상 EnvCfg 경로와 위 두 설정값만 다르다. 런타임 AfterFinalFinalV0Env, 모든 Manager 구성, AfterFinalFinalV0PPORunnerCfg 및 실험명은 동일하다.
- 시드 42, GPU 16환경에서 초기화와 12회 제어를 통과했다. 제어당 물리 스텝과 타겟·장애물 표본이 각각 4개, 제어 간격 0.01초, 최대 길이 1,000스텝이다. 관측 108·176차원과 보상 유한성, 8개 행의 강제 시간 만료 및 부분 리셋을 확인했다. 기존 커리큘럼·배치·보상 pytest 6건도 통과했다.
- 사용자 지정 두 값 외에는 보존했다. 렌더 간격 2가 decimation 4보다 작다는 Isaac Lab 경고가 발생했다. 렌더링 사용 시 제어당 두 번 호출될 수 있다. 2,048환경 속도와 장기 학습 성능, GUI 재생은 측정하지 않았다.

## 후속 문서화 — 현재 환경 전체 설명

사용자가 관측의 획득 과정·기준 좌표계와 보상식을 포함한 전체 명세를 요청했다. [환경 문서](../environments/AFTER_FINAL_FINAL_V0.md)를 기존 실행·차이 요약에서 현재 40 mm 구성의 단독 설명으로 확장했다. 환경 코드와 등록, 자산, 학습 설정, 학습 로그에는 변경이 없다.

- 관측 108개와 장애물 16 × 11개의 원천, EEF의 wxyz와 손끝·OBB의 xyzw, 초기 가시성·오차와 실시간 추적, 촉각 34비트의 17채널 변환, 반력의 기준점 이동·중력 및 관성 보정과 정규화를 구분했다.
- 초기화·제어와 14개 보상의 시간 간격 적용을 실제 호출 경로에 따라 대조했다. 진행 보상에 곱하는 다섯 손가락 지문 정렬, 장애물 힘과 가시 조각 최대 변위, 선반의 근접 비용·실패 비용·종료 기준, 성공률 분모와 단계 복원을 별도로 기술했다.
- [변경 후 설정](../../../../outputs/after_final_final_v0_20261215/shelf40.json)의 신규 Gym ID에서 직접 관측 10개 구간의 연속성과 합계, 장애물 차원, 보상 이름·초기 가중치 14개, 종료 이름 5개, 커리큘럼 8단계 × 4개 수치를 문서와 대조했다. Markdown 수식, 변경 문서 외부 파일 링크, 문서 저장소 내부 링크, 공백 검사를 통과했다.
- 이전 GPU 검증 범위와 문서 계산 예시를 구분했다. 이번 문서 작업에서 추가 학습·시뮬레이션과 GitHub 화면의 수식 렌더링 확인은 수행하지 않았다.

## 후속 변경 — 선반 종료와 장애물 인코더 확인

사용자가 요청한 Fast Pull v6의 선반 종료 기준을 신규 v0의 모든 방향에 적용했다. `envs/after_final_final_envs.py`에서 종료용 손목 높이만 기본 30 mm에서 40 mm로 올렸다. 목표 반경 30 mm와 선반 실패 보상 −3의 기존 조건은 유지했다. 30 mm 이상 40 mm 미만의 손목 높이만으로 종료된 경우 선반 실패 보상은 0이다.

[검증 스크립트](../../../../outputs/after_final_final_v0_20261215/shelf40.py)를 작업 공간 루트에서 `python outputs/after_final_final_v0_20261215/shelf40.py`로 실행했다. [검사 결과](../../../../outputs/after_final_final_v0_20261215/shelf40.log)에서 기존 세 환경 및 신규 v0의 등록·EnvCfg·PPO를 직전 스냅샷과 대조해 신규 종료 인자 1개만 변경됐고 v6 종료 설정과 완전히 일치함을 확인했다. 두 장애물 인코더 모두 LeakyReLU 기울기 0.01인 은닉층 3개를 사용하므로 모델은 유지했다. 손목 39.999·40·40.001 mm, 선반 속도와 변위 경계를 검사했다. GPU 16환경에서 초기화와 6스텝, 그중 8건의 강제 시간 만료를 통과했다. 아래 2,048환경 성능 측정은 이 변경 전 결과이며 변경 후 장기 학습과 속도는 재측정하지 않았다.

## 최초 구현과 전체 대조

- `envs/after_final_final_envs.py`에 독립적인 ManagerBasedRLEnvCfg를 구성했다. 기준 설정과 같은 물리 설정 함수를 호출한다. 실험명과 gamma를 제외한 PPO 설정, 장면·명령·관측·행동·종료·이벤트의 직렬화 결과가 기준과 일치한다.
- 기준 After-Final-v1 및 Fast-Pull-v3-v0·v6의 작업 전후 등록·EnvCfg·PPO 설정 차이는 0건이었다. [설정 대조](../../../../outputs/after_final_final_v0_20261215/after.log)의 신규 차이 19개는 등록 경로 3개, PPO 2개, Fast 플래그와 방향·영역 상수 4개, 커리큘럼 4개, 시작 가중치 3개, 접근 함수·배율·손끝 항 3개다.
- `runtime/after_final_final.py`는 최종 승인된 시점의 선반 좌표 목표 변위로 Pull을 고정한다. 기존 Pull 전용 명령 제한과 왼쪽 배치 함수는 사용하지 않았다. `mdp/common/prof_final_goal_spawn_layout.py`의 Warp 배치에 행별 조건을 추가했다. 마스크를 주지 않은 기존 호출은 원래의 전 행 부채꼴 적용 또는 전 행 미적용을 유지한다. 재시도 중 환경 ID의 순서가 바뀌어도 현재 후보 배치의 행과 조건이 대응한다.
- `mdp/rewards/after_final_final.py`와 `mdp/reward_functions/after_final_final.py`에서 Pull에만 기존 Reaching 9.8의 0.5배와 v6 손끝 보상 15를 적용한다. 나머지는 9.8과 0이다. 가림 재배치, 부분 초기화 및 자동 초기화 시 해당 행의 손끝 최단 거리도 갱신한다.
- Isaac Lab manipulation의 `lift/lift_env_cfg.py` 및 `reach/reach_env_cfg.py`에서 CurriculumTermCfg로 가중치를 갱신하는 구조를 확인했다. 사용자 지정 다단계 일정에 맞춰 현재 프로젝트의 PPO 절대 회차와 `reward_schedule`을 사용한다. `mdp/curricula/after_final_final.py`와 `mdp/curriculum_functions/after_final_final.py`에서 접촉·변위의 값을 각각 기록한다. 금지 반경 배수는 다음 장면 초기화부터 적용한다.
- `runtime/prof_final.py`에서 새 계통만 반복적인 손끝별 진단과 중복 스텝 보상 계산을 생략한다. 기존 환경은 원래 경로가 기본값이다. TensorBoard에는 환경 측 27개와 학습 기본 12개를 합쳐 39개 태그가 기록됐다.

## 실행 결과

1. [CPU·CUDA 단위/회귀 검사](../../../../outputs/after_final_final_v0_20261215/tests.log) 213개 통과. 경계 ±15° 및 ±0.001° 이웃, 마스크 없는 부모 호출, 부분 배치 순서, 손끝 5·150 mm와 재접근, 커리큘럼 매 경계 직전·당일·직후와 이전 회차 복원, 기존 환경을 포함한다. 기존 PyTorch ONNX API 폐기 예정 경고 한 건이 있었다.
2. [128환경 GPU 검사](../../../../outputs/after_final_final_v0_20261215/probe.log)는 80스텝, 초기 Pull 12개, 부분 초기화 세 차례, 강제 시간 만료 78건으로 수행했다. 5,000→20,000→0회 순서로 가중치와 반경을 확인했다. 검사한 초기·부분·자동 초기화의 Pull 장면에서 실제 장애물 배치가 부채꼴 조건을 만족했다. 일반 목표의 손끝 보상 누계는 0이었다. 각 스텝의 접근 보상, 초기화 외 행의 마스크·최단 기록, Warp 출력과 Fast 캐시 해제를 확인했다.
3. [공식 학습](../../../../outputs/after_final_final_v0_20261215/bench2048.log) 및 [저장 자료 검사](../../../../outputs/after_final_final_v0_20261215/audit.log)는 RTX 4070, seed 42, headless 2,048환경, 36스텝, 12회다. `Perf/collection_time`과 `Perf/learning_time`의 합은 평균 6.828초, 중앙값 6.829초, 최대 7.541초였다. 12회 모두 10초 미만이다. 최초 장면 생성 32.70초, 물리 시작 98.89초는 별도다. model_0 및 model_11의 각 132개 텐서가 유한했다.
4. [압축 일정 실행](../../../../outputs/after_final_final_v0_20261215/compressed2048.log)과 [TensorBoard 대조](../../../../outputs/after_final_final_v0_20261215/compressed_audit.log)는 별도 Hydra 실행에서만 양 끝을 0·7회, 간격을 1로 지정했다. 2,048환경 12회에서 4개 항목의 48개 표본이 기대값과 일치했다. 최종 가중치 적용 5회 평균 7.123초, 최대 7.391초였다. 이미 배치된 장면은 다음 초기화부터 변경 반경을 사용하므로 이 구간에도 이전 단계의 장면이 남을 수 있다.

단기 실행은 환경 속도와 보상·로그 연결을 확인하는 용도다. 20,000회의 실제 학습, 장기 수렴·방향별 성공률, 다른 GPU와 실물은 검증하지 않았다.

## 재현

작업 공간 루트에서 Isaac Lab Python 환경을 사용한다. `snapshot.py`의 최초 비교본은 코드 변경 전에 저장했다. 기존 검증 폴더를 보존하려면 결과물을 별도 새 경로에 저장한다.

```powershell
$t = "src/inspire_sweep_baseline/tests"
python -m pytest -q "$t/test_after_final_final_rewards.py" "$t/test_after_final_final_layout.py" "$t/test_after_final_final_curriculum.py" "$t/test_prof_final_spawn_v7.py" "$t/test_prof_final_spawn_v6.py" "$t/test_prof_revision_precision.py" "$t/test_prof_revision.py"
$train = (Resolve-Path src/inspire_sweep_baseline/scripts/train.py).Path
Set-Location outputs/after_final_final_v0_20261215
python snapshot.py --after
python probe.py --headless
$task = "Inspire-Sweep-After-Final-Final-v0"
python $train --task $task --num_envs 2048 --headless --seed 42 --max_iterations 12 --resilient-attempt-dir bench2048 --resilient-target-iterations 12
python audit.py bench2048
$overrides = @()
foreach ($item in 'action_rate_weight','obstacle_contact_weight','obstacle_displacement_weight','forbidden_radius_scale') {
    $term = "env.curriculum.$item.params"
    $overrides += "$term.interval=1","$term.points.0.0=0","$term.points.1.0=7"
}
python $train --task $task --num_envs 2048 --headless --seed 42 --max_iterations 12 --resilient-attempt-dir compressed2048 --resilient-target-iterations 12 @overrides
python audit.py compressed2048
```
