# 2026-12-17 Final-Final-v1-Object 구현과 검증

## 목적과 기준

사용자가 [전도 취약 후보](2026-12-17_v1_object_candidates.md) A와 B를 골랐다. 좁은 원형 굽과 방향에 따라 지지 폭이 달라지는 타원형 밑면을 타겟과 장애물 양쪽에서 경험하도록 했다. 기준은 작업공간 `d117b96`의 일반 [Final-Final-v1](../environments/AFTER_FINAL_FINAL_V1.md)이다. 전도 감소 여부는 별도의 학습·평가 대상이다.

## 변경 전후

- [등록](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/__init__.py)에서 요청한 `Final-Final-v1-Object`와 계열 표기 `Inspire-Sweep-After-Final-Final-v1-Object`를 동일하게 연결했다. [환경 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py)과 [PPO](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/after_final_final_ppo_cfg.py)는 각각 일반 v1 설정을 직접 상속한다. 런타임은 기존 `AfterFinalFinalV1Env`, 실험명은 `inspire_sweep_after_final_final_v1_object`다.
- [메시](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/final_spawners.py)는 후보와 동일한 단면별 96점으로 구성했다. A는 청록색 텀블러로 Ø68 × 120 mm, 밑면 Ø38 mm다. B는 주황색 병으로 74 × 38 × 120 mm, 바닥 56 × 26 mm다. 어깨와 뚜껑 사이를 하나의 볼록 껍질로 채우지 않도록 높이 104 mm에서 분할했다. A는 한 개, B는 두 개의 볼록 충돌체를 쓰고 각 물체는 한 강체다. 후보 검토 파일에 대한 실행 의존성은 없다.
- [스포너](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/revision_spawners.py)는 기존 인덱스 0~7을 보존하고 새 환경에서만 8번 `tumbler`와 9번 `oval_bottle`을 사용한다. 타겟은 생성 시 8종 균등 추첨에서 10종 균등 추첨으로 변경했다. 장애물은 8종씩 두 벌이던 16슬롯을 유지하며 각 슬롯에 환경 번호와 0부터 세는 슬롯 번호의 합을 10으로 나눈 나머지를 배정한다. 매 환경에 10종이 포함되고 중복 6종은 순환한다. 기존 활성화 과정에서 최대 10개를 배치하므로 활성 집합에 두 물체가 매번 들어가지는 않는다.
- 등방 배율 0.9~1.5, 독립 질량 0.345~0.750 kg, 정지·운동 마찰계수 0.235~0.395와 0.188~0.316 및 4,096 버킷을 유지했다. 종류·배율·물성은 리셋에서 유지한다. 기존 17슬롯의 접촉 센서, 경계 상자, 관측 108·176차원, 행동 12차원, 보상, 종료, 커리큘럼, 제어 50 Hz 및 PPO는 그대로다.
- [2뷰 녹화기](../../../../src/inspire_sweep_baseline/scripts/record_two_views.py)의 8종 이름표로는 새 장애물의 인덱스조차 읽을 수 없었다. 10종 메타데이터를 지원하고 추가 두 종류의 타겟 지정은 새 스포너에서만 허용했다. [형상 테스트](../../../../src/inspire_sweep_baseline/tests/test_final_versions.py)와 [녹화 테스트](../../../../src/inspire_sweep_baseline/tests/test_record_two_views.py)에 단면 크기·폐곡면 및 타겟 선택 검사를 추가했다. 패키지 안내와 인계, 활성 환경 색인, [실행 설명](../environments/AFTER_FINAL_FINAL_V1.md#object-파생-환경)을 갱신했다.

## 최종 대조와 검증

검증 산출물은 [별도 폴더](../../../../outputs/v1_object_20261217/)에 저장했다. 원래 학습 로그와 IsaacLab 작업트리는 수정하지 않았다.

1. 변경 전후 v1·v1-Stablized·v0·v0-Stablized·v0-High-Freq·v0-All의 등록·환경·PPO 설정이 일치했다. [부모 비교](../../../../outputs/v1_object_20261217/parent.log)에서 시드 42의 128개 환경에 대해 타겟·목표·yaw·손 외부 시작 여부·배치·손 구동 초기값·활성 마스크와 슬롯별 크기 경계·종류·배율이 전부 일치했다. 두 신규 ID의 설정도 일치했다. [부모 대비 차이 36건](../../../../outputs/v1_object_20261217/delta.json)은 등록 설정 경로 2개, 실험명 하나, 스포너 함수 17개, 장애물 고정 종류 해제 16개다.
2. [Isaac Sim 검증](../../../../outputs/v1_object_20261217/child.log)에서 후보 좌표와 A 1,152점, B 1,536점이 일치했다. 128개 환경의 2,176개 강체 중 A·B는 각각 타겟 13·12개, 장애물 슬롯 205·204개였다. 첫 리셋에서 활성 장애물 A 40개와 B 48개를 확인했다. 배율을 제거한 PhysX 무게중심 높이는 A 70.84 mm, B 57.00 mm다. 볼록 충돌체로 근사하므로 원본 메시 계산값 70.48 mm, 56.99 mm와 소폭 다르다.
3. 48스텝 진행 중 절반의 행에 타임아웃을 유도하고 5,000·6,000·7,000·25,000회 설정에서 리셋을 확인했다. 관측과 보상은 유한했고 모든 표본 집합에서 두 종류 모두 활성 장애물에 포함됐다. 질량, 마찰, 관성, 무게중심과 형상·배율은 리셋 후에도 유지됐다.
4. [학습 로그](../../../../outputs/v1_object_20261217/bench2048.log)와 [검사 결과](../../../../outputs/v1_object_20261217/audit.log)를 대조했다. 작업공간의 `src/inspire_sweep_baseline/scripts/train.py`를 검증 폴더에서 절대 경로로 실행했다. 인수는 `--task Final-Final-v1-Object --num_envs 2048 --headless --seed 42 --max_iterations 3 --resilient-attempt-dir bench2048 --resilient-target-iterations 3`이다. 총 221,184스텝을 완료했다. 보상 14항의 초기 가중치는 부모와 같았고 TensorBoard 232개 지표와 체크포인트 2개 각각의 132개 텐서가 모두 유한했다. 기존 Fabric 시각화 경고가 있었으나 학습과 저장은 완료됐다.
5. `model_2.pt`를 다시 불러와 시드 42와 `--preview-only`로 [A 사선](../../../../outputs/v1_object_20261217/tumbler/high_angle.png)·[A 상단](../../../../outputs/v1_object_20261217/tumbler/inside_top_down.png)·[B 사선](../../../../outputs/v1_object_20261217/oval_bottle/high_angle.png)·[B 상단](../../../../outputs/v1_object_20261217/oval_bottle/inside_top_down.png)을 저장했다. 각 타겟에 대해 배율과 장애물 16슬롯의 종류·배율이 같았다. 이 장면의 활성 장애물은 0개다.
6. [관련 테스트](../../../../outputs/v1_object_20261217/focused.log) 34건 통과. [확장 회귀](../../../../outputs/v1_object_20261217/suite.log)는 498건 통과, 2건 건너뜀, 1건 실패였다. 기존 `test_shelf_termination_is_union`에서 `None`을 인수로 넘겨 `env.cfg` 접근에 실패한다. [변경 전 테스트](../../../../outputs/v1_object_20261217/baseline_test.log)에서도 재현했고, 검증 폴더의 복사본에만 cfg가 있는 모의 환경을 넣으면 [통과](../../../../outputs/v1_object_20261217/fixture.log)한다. 기존 종료 함수와 해당 테스트는 유지했다.

## 미검증 범위

장기 학습, 수렴, 일반화 4종의 전도율과 성공률 비교는 수행하지 않았다. 3회 학습 산출물은 실행 경로 검증용이다.

## 후속 검증 기준과 배치 실패 경로

사용자가 [일반 v1 검증](2026-12-16_final_final_v1_implementation.md)과 같은 학습 중단 경로와 속도 검사를 요청했다. 최초 3회는 각각 8.480초, 7.575초, 7.485초였다. 초기 검사에는 Object 전용 GPU 강제 실패와 장시간 연속 회차 측정이 없었다. 검증용 스크립트와 결과만 같은 별도 폴더에 추가했다. 런타임, 환경, 학습 스크립트, 기존 체크포인트와 학습 로그는 변경하지 않았다.

- [실제 설정](../../../../outputs/v1_object_20261217/child.json)의 `coupled_hand_spawn=True`와 `sample_motion_spawn_scene`이 [Fast reset](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/wrench_refactor_relative_ik_test.py)의 단독 IK 실패와 이전 자세 탐색 예산 소진 분기를 우회한다. `reset_recovery_enabled=False`여도 이 경로의 재추첨은 동작한다.
- [명령·자세 탐색](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_revision_spawn.py)은 목표 유효성 마스크로 거절 행만 재추첨한다. [자세 탐색](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_initial_pose.py)의 한 라운드 한도는 행당 64개다. 미해결 행은 새 후보를 받고 두 라운드마다 명령과 yaw를 다시 뽑는다. 32라운드 도달은 진행 로그만 남긴다.
- [V7 배치](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_goal_spawn_layout.py)는 남은 공간이 부족하면 성공한 장애물만 유지한다. 가림 거절 시 해당 행의 요청 상한을 절반으로 줄인다. [관측](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_observer.py)에서 조각 초과 상태 2는 16개를 남겨 승인한다. [최종 기록 후 재검사](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/prof_final.py)는 `TargetOccludedError`에서 누락된 행만 다시 배치한다.
- 소스 용량 17개에 타겟 포함 최대 11개가 활성화된다. 잘못된 자산 크기·구성, 초기화 후 기하 변경, 소스 용량 위반과 GPU 오류는 예외로 남는다. 탐색이 영구히 불가능한 조건에서는 재시도 기한이 없다.

### 2,048환경 회차 시간

RTX 4070에서 검증 폴더를 작업 디렉터리로 삼고 같은 `train.py`에 아래 인수를 적용했다. 원본 Object 검사에서 저장한 `model_2.pt`를 복원했고 강제 실패 검사는 속도 측정이 끝난 뒤 별도 프로세스에서 수행했다.

```powershell
python $train --task Final-Final-v1-Object --num_envs 2048 --headless --seed 42 --max_iterations 24 --resilient-attempt-dir resume2048 --resilient-target-iterations 24 --resilient-checkpoint bench2048/model_2.pt
```

- [학습](../../../../outputs/v1_object_20261217/resume2048.log)과 [완료 상태](../../../../outputs/v1_object_20261217/resume2048/training_status.json)에서 복원 번호 2부터 23까지 22회, 1,622,016스텝을 완료했다. [회차별 수집 및 갱신 시간](../../../../outputs/v1_object_20261217/resume2048_times.csv)은 TensorBoard의 두 시간 합과 RSL 콘솔 표시를 대조했다. 환경 생성 시간은 제외했다.
- [실측 요약](../../../../outputs/v1_object_20261217/resume2048_summary.json)은 최소 7.328초, 평균 8.352초, 중앙값 8.379초, 95백분위 8.917초, 최대 8.989초(19회)다. 10초 이상은 0회다. 학습 루프 전체는 189.66초였다. [감사](../../../../outputs/v1_object_20261217/resume_audit.log)에서 232개 스칼라와 두 체크포인트의 텐서 각 132개가 유한했다. Right와 Left는 22회 모두, Pull은 21회에서 자연 재시도가 기록됐다. 가림으로 분류된 재시도는 없었다.
- 시작 시 CUDA 예약·할당·정리 후 예약은 840·207·614 MiB였다. [약 2초 간격 장치 기록](../../../../outputs/v1_object_20261217/resume2048_gpu.csv) 158개 중 최대는 7,069 MiB다. 다른 앱을 포함한 장치 사용량이며 순간 최댓값을 보장하지 않는다.
- [reset 관련 5개 테스트 파일](../../../../outputs/v1_object_20261217/reset_suite.log)에서 169건 통과, 2건 건너뜀. 별도 합성 Circle 대형 검사와 독립 Python의 네이티브 USD 경로가 필요한 검사다.

### 실제 GPU 배치

[검증 스크립트](../../../../outputs/v1_object_20261217/placements_check.py)에서 256환경, 시드 133을 사용했다. [실행 결과](../../../../outputs/v1_object_20261217/placements_check.log)와 [배치별 통계](../../../../outputs/v1_object_20261217/placements.json)에서 전체 43회 리셋을 확인했다. 0~27,500회 커리큘럼을 직접 설정하고 0으로 되감았다. 27,500회까지 학습을 진행한 결과는 아니다.

| 조건 | 장면 | 장애물 요청 합계 | 실제 배치 합계 | 요청보다 적은 장면 | 최대 탐색 라운드 | 재시도 행 누계 | 그중 가림 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 일반 | 4,864 | 24,219 | 16,888 | 2,151 | 11 | 955 | 6 |
| 전부 10개 요청 | 6,144 | 61,440 | 30,773 | 6,030 | 9 | 1,344 | 15 |

전부 10개를 요청한 경우 장면당 평균 5.009개가 활성화됐다. 일부만 배치된 장면도 부모 기준에 따라 유효하다. 두 조건 모두 A와 B가 타겟으로 네 방향에 모두 출현했고 활성 장애물로도 관측됐다. 타겟 크기, 관측 유한성, 방향과 영역, 손 예약 경계와 안전 간격, Pull 센서 부호, Push 내부 조건을 확인했다. 부분 리셋에서 제외된 행의 상태를 보존했고, 10개 행 중 하나에 기록 후 가림을 세 번 유도했을 때 다른 아홉 행의 타겟을 유지했다.

첫 검증 스크립트가 `torch.no_grad` 래퍼와 실제 호출부를 혼동해 10개 고정이 적용되지 않았다. 첫 학습 주입 검사의 [실제 예산](../../../../outputs/v1_object_20261217/first_harness.json)은 4와 6에서 시작해 검증용 단언이 실패했다. 종료 중 남은 해당 검사 프로세스만 실행 인수를 확인 후 종료했다. 검증 코드의 호출부 필터를 수정하고 10개 고정을 각 행에서 확인한 재실행 결과만 집계했다.

### PPO 학습 중 강제 실패

[주입 스크립트](../../../../outputs/v1_object_20261217/injected_check.py)에서 `train.py`의 `main()`을 실행했다. 256환경·시드 133·headless·3회로, 첫 rollout의 네 번째 스텝에서 A와 B 각각 세 행의 타임아웃을 유도했다. 해당 스텝에서만 프로세스 내부에서 실제 후보 계산 후 유효성 결과와 가림 상태를 바꾸고 장애물 요청 수를 10으로 지정했다. 재시도, 실패 처리, PPO 갱신과 체크포인트 저장은 원본 경로를 사용했다.

- [주입 기록](../../../../outputs/v1_object_20261217/injected.json)에서 목표 후보를 35회 연속 거절했다. A·B 한 행씩 자세를 40라운드 연속 거절했고 미해결 명령의 재추첨을 확인했다. 두 번째 쌍은 각각 배치 중 가림 4회로 상한이 10 → 5 → 2 → 1 → 0으로 감소했다.
- 세 번째 쌍은 최종 관측에서 타겟 누락을 3회 연속 유도해 실제 `TargetOccludedError`를 발생시켰다. 초기 리셋 7행 중 두 행만 세 번 다시 배치했다. 다른 다섯 행의 타겟과 활성 마스크가 유지됐다. 마지막 관측에서 조각 초과 상태 2를 한 행에 주입했고 승인을 확인했다.
- [학습 로그](../../../../outputs/v1_object_20261217/recovery256.log)와 [완료 상태](../../../../outputs/v1_object_20261217/recovery256/training_status.json)에서 재시작 없이 108번의 벡터 스텝과 PPO 3회, 총 27,648스텝을 완료하고 `model_2.pt`를 저장했다. [수치 검사](../../../../outputs/v1_object_20261217/recovery_audit.log)에서 스칼라 232종과 체크포인트 두 개의 텐서가 모두 유한했다.
- [회차별 시간](../../../../outputs/v1_object_20261217/recovery256_times.csv)은 13.959초, 9.095초, 8.909초다. 강제 실패 및 검사 코드가 포함된 첫 회차는 10초를 넘었다. 해당 스텝은 2.971초였다. 이 검사는 정상 학습 2,048환경 회차 시간과 별도로 집계한다. 장기 학습과 후반 커리큘럼의 실제 회차 시간은 미검증이다.
