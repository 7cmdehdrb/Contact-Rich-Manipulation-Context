# 2026-12-18 Final-Final-v3 구현과 검증

## 근거와 의도

[성공률 분석](2026-12-18_v1_training_decline.md)과 [사용자가 채택한 설정](2026-12-18_spawn_curriculum_review.md)을 [v1-Object](../environments/AFTER_FINAL_FINAL_V1.md#object-파생-환경)에 적용한 [v3](../environments/AFTER_FINAL_FINAL_V3.md)를 추가했다. 반대편 출발이 갑자기 늘어나는 구간을 제외하고 손의 출발 범위에 적응할 동안 장애물 간격을 유지한다. 두 물체의 좁은 굽이 바닥에 닿을 때 외접 상자의 빈 모서리를 낙하로 판정하던 문제도 교정한다.

## 전체 설정 대조

작업공간 기준 커밋은 `cca2ff9`다. [변경 전 설정](../../../../outputs/final_v3_20261218/baseline.json)은 v0의 기본·All·High-Freq·Stablized, v1의 기본·Stablized 및 v1-Object 두 등록명에서 추출했다. 변경 후 같은 8개 설정이 일치했다. [새 설정](../../../../outputs/final_v3_20261218/child.json)과 부모의 [차이 16개](../../../../outputs/final_v3_20261218/delta.json)를 다음과 같이 분류했다.

| 대상 | 변경 전 | 변경 후 | 차이 수 |
|---|---|---|---|
| EnvCfg, PPO 등록과 실험명 | v1-Object | 각각 부모를 직접 상속한 v3 | 3 |
| PPO 감마 | 0.995 | 0.98 | 1 |
| Action Rate, 접촉, 변위 초기값 | −0.005, −0.012, −0.15 | −0.03, −0.12, −1.5 | 3 |
| 위 세 가중치 일정 | 각각 7단계 증가 | 삭제, 고정 비용 | 3 |
| 좌우, Pull, Push | 단계 11까지 확장 | 21,000회부터 10, 9.5, 9 | 3 |
| 금지 반경 일정과 갱신 간격 | 3,000회 간격, 최종 0.5r | 매회 선형 보간, 17,000~23,000회 1.35r, 31,000회 이후 1.0r | 2 |
| object_fall_or_tilt 함수 | 모든 슬롯 경계 상자 | 텀블러와 타원형 병만 메시 단면 | 1 |

런타임, 장면, 17개 슬롯의 물리 자산·물성, 명령, 이벤트, 리셋, 관측, 액션, 보상 함수·순서, 나머지 종료·PPO 구성은 부모와 같다. 초기 바닥 중심 배치와 이동 추적 OBB는 기존 구현에서 이미 충족했다. 실시간 선반 법선을 물체 좌표로 변환해 각 단면 96각형의 최소 투영을 계산한다. 슬롯별 종류와 배율은 고정이므로 단면 치수만 캐시한다. 유효 슬롯, 기울기 0.9 rad, 바닥 10 mm, 타임아웃 목표 XY 거리 30 mm 이하 조건을 유지했다. 세 가중치의 Curriculum 로그는 제거하고 기존 보상 로그를 유지했다.

## 검증

[CPU 회귀 테스트](../../../../src/inspire_sweep_baseline/tests/test_after_final_final_v3.py)에 메시 꼭짓점 대조, 두 역할의 낙하, 기울기, 비활성 마스크, 비유한 높이, 스폰 및 금지 반경 경계와 되감기를 추가했다. 기존 목표 반경 아래·일치·초과 검사를 포함해 [31개](../../../../outputs/final_v3_20261218/suite.log)가 통과했다. [실제 구성과 배치 검사](../../../../outputs/final_v3_20261218/check.py)에서 제안 CSV의 3,301개 행과 실제 커리큘럼 함수를 대조했다.

RTX 4070에서 학습 출력은 별도 검증 폴더로 보냈다. [2,048환경 8회](../../../../outputs/final_v3_20261218/bench2048_summary.json)에서 589,824스텝을 수집했다. [수집과 PPO 갱신 합계](../../../../outputs/final_v3_20261218/bench2048_times.csv)는 평균 8.033초, 최대 8.474초였다. 회차 시간에 장면 초기화와 파일 저장 등은 포함되지 않는다. 학습 루프는 69.51초였다. 스칼라 229종과 체크포인트 2개의 텐서가 유한했다.

[43개 전체 리셋 결과](../../../../outputs/final_v3_20261218/placements.json)에서 환경 256개와 시드 133으로 0~31,000회를 직접 지정하고 0으로 되감았다. [실행 기록](../../../../outputs/final_v3_20261218/check.log)에서 일반 요청 4,864건과 전부 10개 요청 6,144건이 중단 없이 끝났다. 요청 대비 적게 배치된 장면은 각각 2,236건과 6,063건이며 기존 부분 배치 허용 조건을 따른다. 최대 탐색은 각각 7라운드와 11라운드였다. 두 조건에서 10종을 타겟과 활성 장애물로 확인했다. 초기 관측은 정책 108차원과 장애물 176차원이다. 부분 리셋에서 제외한 행의 상태 보존과 가림 재시도를 확인했다.

[기존 6,600회 v1-Object 종료 자세 재판정](../../../../outputs/final_v3_20261218/replay.py)에서 저장된 2,048건의 종료 순간을 비교했다. 기존 함수는 기록과 모든 행에서 일치했다. 낙하·기울기 종료 349건이 새 기준에서 88건이 됐다. 해제된 261건의 해당 물체는 텀블러 161개, 타원형 병 100개다. 새로 종료된 행은 없다. 이 실험으로 해제 이후의 전도나 성공 여부는 알 수 없다.

[배치 실패 주입](../../../../outputs/final_v3_20261218/inject.py)은 별도 프로세스에서 train.py의 첫 rollout에만 적용했다. [기록](../../../../outputs/final_v3_20261218/injected.json)에서 목표 후보를 35회 거절하고 두 행의 자세 탐색을 각각 40회 실패시켰다. 다른 두 행은 가림을 유도해 요청량이 10 → 5 → 2 → 1 → 0으로 줄어들었다. 최종 관측에서 또 다른 두 행의 가림 예외를 3회 유도하고 해당 행만 재시도했다. [256환경 PPO 3회](../../../../outputs/final_v3_20261218/recovery256_summary.json)는 재시작 없이 27,648스텝을 완료했다. 최대 6.653초, 스칼라 229종과 두 체크포인트의 텐서가 유한했다.

## 실행 명령

작업공간 루트에서 Isaac Lab Python으로 수행했다. 별도의 검증용 로그와 명령용 스크립트는 outputs 아래에 보관했다.

```powershell
$v = "outputs/final_v3_20261218"
python -m pytest -q src/inspire_sweep_baseline/tests -k after_final_final --disable-warnings --maxfail=1 --basetemp="$v/pytest"
python "$v/check.py"
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v3 --num_envs 2048 --headless --seed 42 --max_iterations 8 --resilient-attempt-dir "$v/bench2048" --resilient-target-iterations 8 *> "$v/bench2048.log"
python "$v/timing.py" bench2048
python "$v/inject.py" --task Inspire-Sweep-After-Final-Final-v3 --headless --seed 133 --num_envs 256 --max_iterations 3 --resilient-attempt-dir "$v/recovery256" --resilient-target-iterations 3 *> "$v/recovery256.log"
python "$v/timing.py" recovery256
```

## 범위

장기 수렴, 후반 학습 시간, 물체별 실제 전도율 및 최종 성공률은 미검증이다. 손 출발 상한과 장애물 일정은 확정된 회차 기준으로 구현했다. 이전 검토의 고정 평가 및 성능 하락 시 연기는 실험 운영 권고로 남겨 두었다.
