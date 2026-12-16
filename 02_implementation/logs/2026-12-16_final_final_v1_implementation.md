# 2026-12-16 Final-Final-v1 구현 및 인수 검사

[개발 명세](../../01_plan/environments/2026-12-16_FINAL_FINAL_V1_SPEC.md) · [실행 및 지표](../environments/AFTER_FINAL_FINAL_V1.md) · [부모](../environments/AFTER_FINAL_FINAL_V0.md) · [검증 산출물](../../../../outputs/final_v1_20261216/)

## 요청과 작업 범위

일반 Final-Final-v0의 접근 동작과 Fast 최적화를 보존하고, 잘못된 방향의 전진과 불연속적인 출발 영역 문제를 개선하기 위해 v1을 새로 등록했다. 사용자는 합친 면적에서 균등 추첨하는 B안, 확률적인 스폰 실패로 학습 중단 방지, GPU 메모리 절약과 2,048환경 headless 회차 10초 미만을 요청했다.

작업 기준은 main `d09b32c`, 문서 main `ca70cd7`이다. 등록부와 PPO의 기존 High-Freq 변경, IsaacLab 작업트리, 별도 접촉 박스 스크립트와 테스트, 문서 저장소 기존 변경을 보존했다. 학습·검증 출력은 `outputs/final_v1_20261216`에 분리했다. `logs/rsl_rl`을 사용하거나 정리하지 않았다.

## 구현과 최종 대조

| 대상 | 일반 v0 | v1 | 의도 및 확인 |
|---|---|---|---|
| 등록·상속 | 일반 v0 runtime, EnvCfg, PPO | 세 클래스 모두 v0 직계 상속, 새 ID, 실험명 `inspire_sweep_after_final_final_v1` | [등록부](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/__init__.py) 및 [정규화된 차이](../../../../outputs/final_v1_20261216/diff.log) |
| 전진 방향 | 접촉력 정렬, 잔여 거리 30~10 mm에서 영향 감소 | `sweep_motion_steps=4`, 실제 XY 순변위와 구간 시작점 기준 목표 벡터의 양의 코사인 8제곱 | [상태](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py)에서 부모 힘 기반 finish 호출 제거. 호환 설정 두 개는 상속되나 v1 계산에서 참조하지 않음 |
| 거리와 접촉 | 반경 60 mm, 최대 2배, 유효 접촉 2/3, 정렬 가산, 후퇴 −200 | 동일 | 한 스텝 차분만 지급. 14개 term의 함수·순서·기본 가중치·인자 동일. 손끝 접근 15 유지 |
| 위치 | 내부 및 외부 80/20, 자세 공유, Push는 −X 쪽 | 새 [scene sampler](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_revision_spawn.py), 양 창 면적비로 새 XY 후보 생성 후 검증 | 채택된 과거 좌표가 새 위치 확률을 바꾸지 않도록 자세 은행을 우회. Push는 +X에서 선반 안쪽 −X로 확장 |
| 분류와 경계 | 기초 손 전체 분리, Pull은 목표 Y 부호 사용 | 좌우 및 Pull의 연속 Y 거리, Pull 기본 양수·반대편 음수 손바닥 내적. Push는 내부 EEF X | [초기 자세](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_initial_pose.py)와 [경계](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_directions.py). FK와 실제 센서 내적 오차 최대 약 0.000017 |
| 영역 일정 | 없음 | `lateral_spawn_phase`, `pull_spawn_phase`, `push_spawn_phase` 추가 | 5,000/6,000/7,000회 시작, 23,000/24,000/25,000회 전면 개방. 비용 변경 ±100회 동결. 각 끝점을 먼저 가용 폭으로 제한 |
| 비용 | 모두 2,500/20,000 두 점, 간격 2,500 | 행동 4,500/25,500, 장애물 접촉과 변위 5,500/26,500, 금지 반경 6,500/27,500. 간격 각 3,000 | 첫 변경은 7,500/8,500/9,500. 시작·끝 가중치와 7등분 보존. [설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/curricula/after_final_final.py) |
| 진단 | 부모 compact 지표 | 시작 위치·재시도 원인·종료 전 구간별 통계 추가 | [런타임](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/after_final_final.py)에서 GPU 합계와 분모를 누적. [접촉 집계](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/stabilize_sweep_contact.py)에서 기존 센서 결과로 손가락 채널만 별도 판정 |
| 물리·관측·행동·종료·알고리즘 | 100/50 Hz, 10초, 108+176, 6+6, TCP·낙하·선반·30 mm 기준, PPO 36, γ 0.995 | 동일 | 전체 정규화 비교에서 위 등록·실험명·이동 창·스폰 함수·커리큘럼 외 설정 차이 없음 |

[수정 전](../../../../outputs/final_v1_20261216/before.json)과 [수정 후](../../../../outputs/final_v1_20261216/after.json) 일반 v0, All, High-Freq, Stablized의 등록과 전체 EnvCfg·PPO 직렬화 결과 SHA-256이 일치했다. `before.py`, `regress.py`로 일반 v0 시드 42, 128환경을 각각 새 프로세스에서 초기화했다. 타겟·목표 root, yaw, 외부 여부, 전체 물체 위치, 손 drive, 활성 마스크 7개 텐서가 정확히 일치했다. `diff.py`로 v1과 부모를 비교했다.

## 스폰 실패 경로

- V7 이벤트의 `coupled_hand_spawn=True`가 활성화되어 단독 IK 실패 예외 분기로 가지 않는다. 별도 예산 소진 예외가 있는 `sample_hand_aware_scene`, `select_initial_pose`, 과거 자세 은행을 호출하지 않는다. 명령 거절은 해당 행에서 새로 뽑는다.
- 한 라운드에서 행당 최대 64개 자세를 검사한다. 초기 2,048환경에서 동시에 최대 8,192개 후보로 제한하고 소수 행은 한 배치로 검사한다. 전체 영역에 다시 제안하며 두 라운드마다 미해결 행의 명령·yaw를 다시 뽑는다. 이미 승인된 행은 보존한다. 가림 시 부분 배치 예산은 10 → 5 → 2 → 1 → 0까지 감소한다.
- 활성 물체는 최대 11개로 17개 소스 용량 안이다. 관측 조각 초과는 16개로 절단해 승인한다. 타겟 누락은 [최종 snapshot 재시도](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/prof_final.py)에서 `TargetOccludedError`의 행만 다시 쓴다. CPU에서 40회 연속 자세 실패·가림 4회 혼합, GPU에서 기록 후 가림 3회 강제 주입을 통과했다.
- 임의 횟수 초과로 학습을 중단하는 경로는 정상 v1 설정에서 발견되지 않았다. 불가능한 고정 자산, 잘못된 구성, 라이브러리 오류나 GPU 메모리 부족까지 삼키지 않는다. 모든 후보가 영구적으로 불가능한 외부 조건에서는 재시도에 종료 시한이 없다.

## 배치 검증

[실행 기록](../../../../outputs/final_v1_20261216/audit.log) · [검증 스크립트](../../../../outputs/final_v1_20261216/audit.py). GPU 256환경, 시드 133으로 절대 회차를 직접 적용하고 0회로 되감았다. 4,864건에서 실제 예약한 손 경계와 타겟 yaw로 거리를 재계산했다. 전체 허용 폭과 X/Y 안전 간격, Pull 센서 부호, Push 내부 조건을 확인했다. 별도 부분 reset에서 미대상 행의 이력·위치·태그도 유지됐다.

| 적용 회차 | 표본 | 확장 영역 승인 | 비고 |
|---:|---:|---:|---|
| 0 및 되감기 | 1,024 | 0 | 기본 구간만 허용 |
| 5,000 | 256 | 1 | 좌우 한도 0.4545 mm, Left 실제 0.1633 mm |
| 8,000 | 512 | 16 | 좌우 20, Pull 10, Push 5 mm |
| 15,000 | 768 | 109 | 좌우 중간 89, Pull 중간 3, Push 안쪽 17 |
| 25,000 | 2,048 | 983 | Right 42+379, Left 33+386, Pull 4+78, Push 61. 앞 수는 중간, 뒤 수는 완전 반대편 |
| 27,500 | 256 | 130 | 최종 금지 반경 배율 0.5 |

이는 초기 배치 건수다. 정책의 우회 성공률이나 스폰 할당률로 해석하지 않는다.

## 학습 및 회귀 검사

검증 폴더에서 `src/inspire_sweep_baseline/scripts/train.py`의 절대 경로로 실행했다. RTX 4070, 시드 42, 물리 0.01초, 정책 0.02초, 회차당 73,728 전이다.

```powershell
$train = (Resolve-Path ../../src/inspire_sweep_baseline/scripts/train.py).Path
python $train --task Inspire-Sweep-After-Final-Final-v1 --num_envs 2048 --headless --seed 42 --max_iterations 10 --resilient-attempt-dir bench1 --resilient-target-iterations 10
python $train --task Inspire-Sweep-After-Final-Final-v1 --num_envs 2048 --headless --seed 42 --max_iterations 24 --resilient-attempt-dir final2048 --resilient-target-iterations 24 --resilient-checkpoint bench1/model_9.pt
```

- 첫 구현은 10회 7.06~9.03초였다. 상세 지표 추가 후 128환경 재개를 확인하고, 최종 코드에서 2,048환경으로 9회 체크포인트를 복원했다. [학습 로그](../../../../outputs/final_v1_20261216/final2048.log)와 [완료 상태](../../../../outputs/final_v1_20261216/final2048/training_status.json)에서 9~23회 15회 모두 10초 미만, 평균 **8.418초**, 최소 7.53초, 최대 9.32초였다. 환경 생성 시간은 RSL의 Iteration time에 포함되지 않는다. 학습 루프 총 131.53초, `model_23.pt` 저장, TensorBoard 스칼라 232종에서 비유한 값 0건이다.
- Fast의 Warp IK·충돌 FK, 촉각 쌍 투영, 접촉 센서 reset, step 캐시, 비활성 물체 주차와 시작 시 CUDA 정리를 보존했다. 시작 시 PyTorch 예약/할당/정리 후 예약은 840/207/612 MiB였다. [약 2초 간격 GPU 기록](../../../../outputs/final_v1_20261216/final2048_gpu.csv)에서 학습 구간 장치 전체 사용량의 관측 최대는 7,169 MiB였다. 다른 앱의 메모리를 포함하며 순간 최고치 측정은 아니다.
- [테스트](../../../../src/inspire_sweep_baseline/tests/test_after_final_final_v1.py) 포함 `python -m pytest -q --tb=short`로 Final-Final, ProfRevision, ProfFinal, Fast 관련 19개 파일을 실행했다. [323 통과, 2 건너뜀](../../../../outputs/final_v1_20261216/suite.log). 별도 대형 합성 Circle 스트레스 옵션과 독립 Python의 USD 네이티브 경로가 필요한 기존 검사다. ONNX 변환 경고 1건이 있었다. 초기 이력 시험의 쓰기 후 커서 기대값을 다음 스텝 기준으로 수정한 뒤 재실행했다.
- 29,500회 장기 학습, 복수 시드 성공률, 방향별 평가 영상, 실제 학습 후반 회차 시간, 1스텝과 4스텝의 학습 성능 비교는 미검증이다. 초기화 검증에서 적용한 25,000회 설정은 학습이 그 시점에 도달했다는 뜻이 아니다.
