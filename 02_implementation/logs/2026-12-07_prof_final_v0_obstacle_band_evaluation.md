# Final-v0 장애물 개수별 평가

[환경 계약](../environments/PROF_FINAL_V0.md) · [앞선 4,000개 평가](2026-12-07_prof_final_v0_4000_episode_evaluation.md)

## 요청·의도·변경 범위

동일 Final-v0 model12850으로 실제 장애물 개수 0 / 1–2 / 3–4 / 5–6 / 7–8 / 9–16의 각 구간에 대해 1,000개 에피소드를 평가한다. 사용자는 마지막 구간을 9–16개로 지정했고, 가능한 만큼만 배치하며 강제 스폰하지 말라고 명시했다. 장애물 개수에는 목표 물체를 포함하지 않는다.

기본 Final-v0는 0–6개 스폰과 17개 물리 body pool·16개 장애물 관측 슬롯을 사용한다. 따라서 7개 이상은 기존 체크포인트에 대한 분포 확장 실험이다. 환경 소스·등록 ID·모델·보상·종료·제어·관측·목표/손 위치 분포는 유지하고, outputs의 평가용 도구에서 개수 조건과 계측을 추가한다.

- [도구 생성](../../../../outputs/prof_final_v0_obstacle_bands/build.py): 기존 평가 수집기를 복사해 개수 인자·종료 직전 계측을 추가한다. 16-slot 확장 circle kernel은 native 6-slot kernel에서 슬롯 차원만 확대하고, 배치 불가능한 물체를 건너뛴다.
- [평가용 hooks](../../../../outputs/prof_final_v0_obstacle_bands/evaluation_hooks.py): 원래 coupled hand/target/goal sampler의 개수 추출만 구간에 맞추고, 7개 이상은 16개 후보를 사용하는 bounded best-effort 원형 배치를 수행한다. 원래 물체 크기·안전 간격·손 경로 예약은 줄이지 않는다. 다른 GoalSpawn 계열 스폰으로 교체하지 않는다.
- [현재 실행](../../../../outputs/prof_final_v0_obstacle_bands/run_feasible.py): 6구간×1,000개 첫 에피소드, 동일 model12850·deterministic inference·headless. GPU 작업 순차 실행, 원본 체크포인트 SHA256 `4a226186599e68cba3df1bb2ca0d55a8327db1b9dc8cc808d41cc7578fbfe146` 고정. 초기 드라이버 `run.py`와 기존 결과도 보존한다.
- [분석·검증](../../../../outputs/prof_final_v0_obstacle_bands/analyze.py): 전체 종료 결과의 오차와 성공한 에피소드만의 오차를 분리하고, 실제 장애물 수·종료 직전 좌표·순변위 계측을 검증한다.

## 배치 조건과 주의점

원래 범위 0–6개는 native exact-count 배치를 사용한다. 7–16개는 기존 원형 기하·충돌·1cm 간격·손 전체 접근/밀기 경로 예약을 유지한 bounded best-effort 배치를 사용한다. 큰 물체가 들어가지 않으면 해당 물체를 건너뛰며 뒤 후보도 검사한다. 물체 축소·겹침·안전 간격 완화는 하지 않는다.

실제 배치 후 장애물 수가 해당 구간에 속하는 장면만 최종 집계한다. 0–8개는 행당 최대 64회, 9–16개는 최대 8회 탐색하고 부족 횟수 및 실제 개수 히스토그램을 기록한다. 9개 이상에서 부족한 안전한 부분 배치는 원시 정책 결과에는 남기되 해당 구간 집계에서 제외하고 새 물체 pool로 보충한다. 원래 observer가 target-only fallback을 적용한 장면도 실제 mask 개수로 확인한다. 구간 밖 장면을 해당 구간의 평가로 보고하지 않는다. 높은 밀도 구간은 이 가능 조건에 따른 조건부 표본이므로 단순한 장애물 수만의 인과 효과라고 해석하지 않는다.

개수 변경 이전에 만들어진 scene queue가 유입되지 않도록 평가에서 prefetch를 끈다. 새 장면 탐색 시 개수 조건에 맞지 않는 certified scene cache를 재사용하지 않는다. 원래 손 IK·collision 검사는 유지한다. cfg의 원래 `max_obstacles=6` 값을 바꿔 native reset의 Hard 전용 분기를 켜지 않으며, 평가 sampler의 실제 생성 수·active mask와 별도 `obstacle_band` 메타데이터가 확장 조건을 명시한다.

## 지표 정의

- 작업 성공률: native success 수 / 구간 전체 1,000회. 10초 종료 시 목표 XY 오차 3cm 이하이며 native 물리 실패가 없어야 한다.
- 오차 평균·중앙값·분산·P90: 성공·timeout 실패·조기 종료를 포함한 전체 최종 XY 오차. cm 및 모집단 분산 cm², 선형 보간 P90. 성공만의 값은 별도 저장한다.
- 장애물 전도 실패율: native object fall/tilt 종료가 발생했고, 종료 시 실제 활성 장애물 중 하나 이상이 0.9rad(약 51.566°) 이상 기울어진 실패 에피소드 수 / 전체 1,000회. target-only 전도는 제외하며 target/shelf 동시 실패와 중복될 수 있다. 전도 원인의 독점적인 인과 귀속을 뜻하지 않는다.
- 최대 기울기: 매 0.01초 physics scene update 및 종료 직전 기록에서 실제 활성 장애물의 local +Z와 현재 선반 법선 사이 각도의 전체 최댓값. 타겟·비활성 주차 물체·관측 OBB는 제외한다.
- 최대 이동 거리: 물리 bounds 중심의 초기 위치로부터 선반 XY 평면에서의 순변위를 각 물체·시점·에피소드에 걸쳐 최댓값으로 집계한다. 누적 경로 길이가 아니다.
- 평균 이동 거리: 각 실제 활성 장애물의 실행 중 최대 XY 순변위를 모든 장애물 인스턴스에 대해 평균한다. 움직이지 않은 장애물도 포함한다. 에피소드별 최대의 평균·최종 순변위·3D 순변위도 보충 저장한다.
- 장애물 0개는 전도 실패 0회이며, 물체 기울기·이동 거리의 통계 모집단이 없으므로 null/해당 없음으로 보고한다.
- 실패하면 원래 환경의 종료 시점까지만 관측한다. 실패 후 10초까지 추가로 물리 실행하지 않는다.

## 실행·검증 기록

평가 진행 중. 준비 단계에서 torch `no_grad` wrapper의 globals를 잘못 복제한 오류와 EventManager의 함수 서명 검사가 발생했다. `inspect.unwrap`으로 실제 sampler globals를 사용하고 reset wrapper에 native signature를 보존했다. 실패한 준비 시도의 로그·JSON은 `setup_attempt1`·`setup_attempt2` 이름으로 보존했으며 시드나 체크포인트를 바꾸지 않았다. 이 시도들은 정책 에피소드 시작 이전의 오류로 평가 표본에 포함하지 않는다.

완료 후 실제 개수 히스토그램·성공/오차·장애물 안전 지표·소스 보존·미검증 범위를 이 문서에 기록한다.

### 7개 이상 평가의 관측기 용량 확장

0 / 1–2 / 3–4 / 5–6 각 1,000개는 각각 성공 854 / 796 / 831 / 812개로 완료했다. 다음 7–8개 구간의 첫 reset에서 native `observe_batch`가 target+장애물 합계 7개만 허용하는 내부 scratch capacity 제한으로 status 3을 반환했다. 정책 에피소드 시작 전 오류이며 완료한 4,000개 결과를 재실행하거나 바꾸지 않았다.

평가 전용 `evaluation_observer.py`는 원래 scalar OBB 알고리즘을 그대로 복사하여 source·polygon·box 내부 배열을 7→17개로 늘리고, edge cut 저장 공간을 406→2,346개, interval 공간을 405→2,345개로 늘린다. 68개 polygon edge의 끝점 68개와 최대 교차점 조합 2,278개를 수용한다. 모델 입력 16개 슬롯·가시성 임계값·target-only fallback·overflow 처리·관측 노이즈는 그대로다. 물리 물체를 강제로 제거하거나 관측기 때문에 관통 배치하지 않는다.

실행 시 0–6개 장애물을 포함한 8개 CUDA 장면에서 native와 확장 관측기의 target·obstacle·valid·source·status 출력 전부 exact equality를 확인했다. 이 검증은 슬롯 확장의 기존 범위 동등성을 확인하는 대표 표본이며 모든 임의 장면의 전수 검증은 아니다. 높은 개수에서는 같은 기하 알고리즘의 입력 source 용량만 늘어난다.

첫 7–8개 시도의 오류 JSON은 `band_7_8_seed4515.setup_attempt1.json`으로 보존했다. Isaac Sim 종료 정리에 남은 이번 평가 프로세스만 명령줄·PID로 확인해 종료한 뒤 같은 seed 4515로 재개했다. 해당 시도의 startup stdout 로그는 파일 잠금으로 이동하지 못한 상태에서 재실행 로그로 덮어써졌고, 오류 traceback은 보존한 JSON에 남아 있다. 다른 학습·편집 프로세스는 종료하지 않았다.

### 9–16개: 배치 불가능한 구성의 강제 재시도 대신 새 구성 보충

7–8개는 실제 7개 689회·8개 311회, 성공725개로 완료했다. 이어 9–16개의 첫 strict 시도는 고정된 물체 pool의 일부 행에서 64회 새 장면 탐색 후에도 9개를 배치하지 못했다. 이 시도는 첫 정책 실행 전에 중단됐으며 실패한 정책 에피소드로 계산하지 않는다. 로그·오류 JSON·`spawn_failure.json`·strict 감사 기록을 보존했다. 이번 실패 프로세스만 PID·명령줄로 확인해 정리했다.

사용자의 ‘가능한 한, 강제 스폰 X’를 반영하여 9–16개만 행당 새 장면 탐색을 8회로 제한했다. 이후에도 부족하면 그 안전한 부분 배치를 유지하고 초기 실제 개수가 구간에 맞지 않음을 기록한다. 실제 평가 에피소드에서는 이런 장면을 해당 구간 통계에서 제외하고, 새 시드의 새 물체 pool로 부족분을 보충한다. 최종 1,000개 선정은 **초기 실제 개수 조건 → batch 순서 → env ID 순서**로 고정하며 정책 결과를 사용하지 않는다. 마지막 batch의 정원을 초과한 적격 표본도 뒤쪽 ID부터 제외한다. 제외·초과 표본 수와 모든 원시 정책 결과를 보존한다.

이 변경은 앞서 완료한 0–8개 5,000개를 바꾸지 않는다. 최종 구간별 파일은 `band_<lo>_<hi>_selected.json`이고 각 행에 `evaluation_seed`를 추가해 원시 seed/env ID와 연결한다. 분석은 원시 JSON hash 및 실제 초기 개수에 따른 선정 ID를 다시 계산해 최종 표본이 결과로 선별되지 않았음을 검사한다. 초기 개수 부족 장면은 작업 실패율의 분모에 넣지 않고 배치 가능성 지표로 별도 기록한다.

## 최종 결과

구간별 유효 에피소드 1,000개, 합계 6,000개를 확보했다. [통합 결과](../../../../outputs/prof_final_v0_obstacle_bands/summary.json) · [6,000개 에피소드 CSV](../../../../outputs/prof_final_v0_obstacle_bands/episodes.csv) · [원시 결과·선정 ID·소스 보존 감사](../../../../outputs/prof_final_v0_obstacle_bands/audit.json).

오차는 성공·실패·조기 종료 전체의 마지막 XY 거리이다. 평균·중앙값·P90은 cm, 분산은 모집단 cm²이다.

| 실제 장애물 수 구간 | 성공 수 / 1,000 | 성공률 | 평균 | 중앙값 | 분산 | P90 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 854 | 85.4% | 1.7744 | 1.3465 | 2.1265 | 3.4846 |
| 1–2 | 796 | 79.6% | 2.1260 | 1.5997 | 3.3946 | 4.4161 |
| 3–4 | 831 | 83.1% | 1.8972 | 1.4310 | 2.6782 | 3.8551 |
| 5–6 | 812 | 81.2% | 2.0065 | 1.5376 | 2.7690 | 4.1891 |
| 7–8 | 725 | 72.5% | 2.3272 | 1.6670 | 4.1571 | 5.2290 |
| 9–16, 실제 9–12 | 676 | 67.6% | 2.6333 | 1.9192 | 4.5801 | 5.8527 |

기울기는 degree, 이동 거리는 cm이다. 평균 이동은 실행 중 물체별 최대 순변위의 평균과 최종 시점 순변위의 평균을 구별해 둘 다 제시한다. 모든 실제 장애물을 포함한다.

| 구간 | 장애물 전도 실패 | 최대 기울기 | 최대 XY 이동 | 평균 최대 XY 이동 | 평균 최종 XY 이동 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 / 0.0% | 해당 없음 | 해당 없음 | 해당 없음 | 해당 없음 |
| 1–2 | 0 / 0.0% | 5.7096° | 16.1801 | 0.0853 | 0.0769 |
| 3–4 | 2 / 0.2% | 56.2426° | 14.6938 | 0.0847 | 0.0772 |
| 5–6 | 9 / 0.9% | 57.9876° | 17.7930 | 0.0955 | 0.0866 |
| 7–8 | 11 / 1.1% | 58.0554° | 14.9790 | 0.1178 | 0.1064 |
| 9–16 | 13 / 1.3% | 58.0613° | 18.4343 | 0.1695 | 0.1574 |

최대값은 모든 물체·에피소드·기록 시점을 통틀은 값이다. 전도 실패율 분모는 각 구간 전체 1,000회다. 이 전도 정의는 종료 시 장애물 기울기 임계값을 충족한 경우이며, 기울어지지 않은 채 선반 아래로 추락한 경우를 별도로 귀속한 통계는 아니다. native object fall/tilt 종료에는 타겟도 포함되므로 그 flag 전체를 장애물 전도라고 세지 않았다.

### 실제 개수와 표본 수

| 구간 | 실제 초기 개수별 에피소드 | timeout | 조기 종료 |
| --- | --- | ---: | ---: |
| 0 | 0개: 1,000 | 983 | 17 |
| 1–2 | 1개: 482, 2개: 518 | 971 | 29 |
| 3–4 | 3개: 516, 4개: 484 | 978 | 22 |
| 5–6 | 5개: 492, 6개: 508 | 958 | 42 |
| 7–8 | 7개: 689, 8개: 311 | 947 | 53 |
| 9–16 | 9개: 782, 10개: 190, 11개: 27, 12개: 1 | 954 | 46 |

9–16개를 시도했지만 최종 집계 표본에는 13–16개가 없었다. 이는 이번 bounded 배치·물체 크기·안전 간격 조건에서 확보한 표본의 범위이며 물리적으로 영원히 불가능하다는 증명이 아니다. 강제 스폰하지 않았다.

원시 정책 실행 수는 6,768개다. 앞선 5구간은 각각 1,000개를 그대로 사용했다. 9–16개는 seed4716에서 1,000개 중 632개가 적격, seed14723에서 768개 중 485개가 적격이었다. 이 중 앞선 368개만 추가해 1,000개를 채웠다. 초기 개수 부족 제외 651개, 마지막 적격 tail 제외 117개가 원시 JSON에 보존된다. 실행 시작 전 오류 시도는 이 원시 정책 에피소드 수에 들어가지 않는다. 전체 6,000개 단순 합산 성공 수는 4,694개이나, 구간 균등 가중 표본이므로 원래 자연 스폰 분포의 성공률과 같다고 해석하지 않는다.

### 검증 결과·최종 대조·한계

- 6,000개의 `(band, evaluation_seed, env_id)`가 모두 유일하고 각 구간 정확히 1,000개다. raw JSON hash·초기 실제 개수·ID 순서로 선정 과정을 재계산했고 selected JSON 전체 row와 일치했다.
- 6,000개 전부 최종 XY 거리와 실제 종료 직전 물체/목표 좌표의 거리 대조 통과. timeout flag와 500-step 종료 여부 일치, 결측·비유한 값 없음.
- 모든 장애물 계측 배열 길이와 초기 실제 개수 일치. 최대 tilt·순변위가 종료 tilt·최종 순변위 이상임을 전수 확인했다.
- [독립 CSV 검증](../../../../outputs/prof_final_v0_obstacle_bands/verify_results.py)으로 성공 수·오차 평균·중앙값·모집단 분산을 `statistics`로 재계산했다. P90은 명시적 순위 보간과 NumPy를 대조했다. 장애물 XY/3D 평균·최댓값도 NumPy로 별도 재계산하여 일치했다.
- [해결된 cfg 대조](../../../../outputs/prof_final_v0_obstacle_bands/config_delta_vs_native.json)는 seed·출력 경로·prefetch off·개수 reset wrapper, 보충 batch의 clone 수 외 차이가 없다. 모든 관측·보상·제어·종료 구성 동일. 런타임의 count sampler·16-slot best-effort placement·17-source observer 확장은 이 문서에 별도로 명시했다.
- 체크포인트 SHA256·활성 패키지 Python 590개 hash 보존. 기존 완료 구간의 raw JSON을 재사용했고 환경·학습 로그 원본은 변경하지 않았다. 정상 완료 로그에서 overflow·Traceback·Error·illegal·NaN 미검출. 준비 실패 시도는 별도 JSON/로그에 보존했다.
- Python syntax compile 및 실제 CUDA 실행·원래 범위 observer exact 대표 표본 대조를 수행했다. 새 학습·실물·연속시간 최대값·모든 가능한 장면의 기하 전수 검증은 하지 않았다. 100Hz 기록과 native 종료까지의 측정이며 실패 후 추가 실행은 없다.
- 구간별 seed·물체 구성·배치 가능성 조건이 다르므로 수치 차이를 장애물 개수만의 독립 인과 효과로 단정하지 않는다. 높은 개수는 학습 범위 밖 확장 평가이며 9–16개 표본의 실제 범위는 9–12개다.

## 2026-12-08 후속: 장애물 수별 성공률·평균 XY 오차 그림

### 2026-12-09 정정: 표의 최대값/평균 및 cm/mm 혼동

사용자는 표의9+ 평균 최대 변위18.4343mm가 기존 그림 약11mm와 다르다고 지적했다. 원본 selected JSON의 각 물체100Hz peak 배열과 summary/6,000행 CSV를 다시 대조한 결과, 18.4343은 `obstacles.max_displacement_xy_cm`인 전체 최댓값18.4343cm였다. 평균 최대 변위(mm)라는 표의 열 이름/단위와 불일치한다. 실제 전체 최댓값은184.342935681mm이며, 그림의 지표인 에피소드별 최대 변위 평균은11.116268556mm(1.111626856cm)이다. 기존 그림 선의 계산값은 맞았고 표의 지표명·단위 결합이 잘못됐다. 임의로 선을18.4343mm에 맞추지 않았다.

`plot_obstacle_counts.py --extended --millimeters`를 추가하여 기존0–8/9+ grouping, 성공률, XY 오차 평균/IQR, 평균 최대 변위 정의와(0,0) 표시를 유지하면서 거리축과 거리 시리즈를 모두mm로 통일했다. 새 범례는 `Mean episode-max. obstacle XY displacement`로 명확히 했다. 기존cm 그림·메타데이터와 원본 평가 자료는 보존한다. 새 PNG/SVG/PDF는 `obstacle_count_9plus_iqr_displacement_mm`이며, Times New Roman·제목 없음·PNG2100×1350/300dpi를 유지한다. 새 평가나 환경 수정은 없다.

| 장애물 수 구간 | 에피소드별 최대 XY 변위의 평균 mm | 전체 최대 XY 변위 mm |
| --- | --- | --- |
| 0 | 해당 없음 | 해당 없음 |
| 1–2 | 1.164016208 | 161.800786853 |
| 3–4 | 2.249378037 | 146.937593818 |
| 5–6 | 3.920411696 | 177.930414677 |
| 7–8 | 6.364339786 | 149.790331721 |
| 9+ | 11.116268556 | 184.342935681 |

에피소드별 최대값은 해당 에피소드의 모든 활성 장애물·기록 시점에 걸친 초기 대비 XY 순변위의 최댓값이다. 그 값들을 에피소드 간 평균하며, 개별 장애물 가중 평균이나 누적 이동 거리가 아니다. 각 구간1,000회이며9+는 기존 실제9–12개 표본이다. 그림은 정수 개수별이고 표는 원래 구간별이므로1–2 등의 값을 선의 단일1개/2개 점과 직접 동일시하지 않는다.0개 통계는 null이며 그래프에서만 사용자가 요청했던0점이다.

- [수정 PNG](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_9plus_iqr_displacement_mm.png), [SVG](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_9plus_iqr_displacement_mm.svg), [PDF](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_9plus_iqr_displacement_mm.pdf).
- [정정 구간별 전체 표 CSV](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_band_statistics_corrected_mm.csv), [정수 개수별mm 표 CSV](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_9plus_statistics_mm.csv).
- [독립 대조 코드](../../../../outputs/prof_final_v0_obstacle_bands/reconcile_displacement.py), [정정 근거와 검증 JSON](../../../../outputs/prof_final_v0_obstacle_bands/displacement_reconciliation.json).

원시6개 selected JSON의 감사hash와 기존 CSV/summary/audit hash를 보존했다. plotting 집계와 별도로 원시 개별 물체peak_m 배열에서max→statistics.mean 및max→max를 직접 재계산하여 summary와 대조했다. 정수 개수별mm 값도 CSV에서 별도 재계산하여 plotting 메타데이터와 일치했다. 모든 선ydata·cm→mm 변환 및IQR 검증, 실제 완성 PNG의 눈금/범례/잘림 확인, 코드 컴파일·문서 서식/링크·공백 diff 검사를 수행했다. 시뮬레이션 재실행이나 연속시간 최대값 검증은 하지 않았다.

### 최종 후속: 9+ 통합·IQR·장애물 최대 변위 평균

추가 사용자 요청으로 장애물 변위 선의 시작점(0,0)을 표시했다. 기존0개 통계의 null은 CSV에 그대로 보존하고 plotting에서만0.0으로 치환했다. 메타데이터 `zero_obstacle_display`에 명시했으며, 같은 최종 PNG를 다시 저장해 원점과1개 점이 연결되는 것을 직접 확인했다. 원래6,000개 집계·다른 선·IQR·폰트·축 범위는 유지한다. 재실행의 원본hash/통계/선값 검사를 통과했다.

사용자는12개를 별도 표시하지 않고9+로 합치며 XY 오차의 산포(IQR)와 장애물 최대 XY 변위의 평균을 추가하도록 요청했다. 기존6,000개를0–8개 및9+로 재집계했다. 9+는실제9–12개1,000회를 합친 값이며12개1회도 버리지 않고 포함한다. [최종 통합 PNG](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_9plus_iqr_displacement.png), [집계 CSV](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_9plus_statistics.csv), [정의·원본해시·메타데이터](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_9plus_iqr_displacement_metadata.json)를 저장했다. 재현은 `plot_obstacle_counts.py --extended`다. 이전 산출물과 실행 모드는 보존했다.

XY 오차 평균은 그대로 유지하고, 선형 보간25–75백분위(Q1–Q3)를 주황 음영으로 추가했다. IQR은 분포 중간50%를 나타내며 수학적 분산이나 평균의 신뢰구간이 아니다. 수치 분산(ddof0, cm²)도 요청의 산포 해석을 위해 CSV에 함께 저장했다. 중앙값·Q1·Q3·IQR 폭도 기록했다. 모든 성공/실패/조기 종료를 포함한다.

새 보라 선은 에피소드마다 활성 장애물 전체와 기록된 모든 시점에 걸친 초기 위치 대비 최대 XY 순변위를 구한 뒤 그 값을 에피소드 간 평균한 값이다. 즉 CSV `max_obstacle_displacement_xy_cm`의 그룹 평균이다. 개별 물체 최대값들의 물체 가중 평균이나 누적 이동 거리가 아니다. 종료까지100Hz 계측 범위를 사용한다. 장애물0개는 null/NaN으로 비워 가짜0점을 만들지 않았다. 매 에피소드 CSV값을 selected JSON의 개별 물체 peak 배열 최댓값과 대조했다.

왼쪽성공률0–100%, 오른쪽거리0–4cm에 평균오차·IQR·평균최대변위를 함께 표시했다. 선/음영 식별을 위한 범례를 그래프 위2열에 배치하여 데이터를 가리지 않게 했다. 제목없음·Times New Roman·2100×1350/300dpi를 유지했다. 완성 PNG를 직접 열어0–8/9+눈금·음영·세 선·범례·축 표시를 확인했다. 9+ 성공률67.6%, 평균오차2.633303765cm, Q1=1.022773143/Q3=3.703895584cm, IQR폭2.681122441cm, 평균최대장애물변위1.111626856cm다.

기존6,000개/성공4,694개/오차합 보존·selected JSON해시와좌표계측·사분위수 수동순위 보간과NumPy 일치·그림선값·원본CSV/summary/audit해시 보존을 확인했다. 새 평가·환경 수정은 없다. 높은 개수의 가능 조건 표본과13–16개 미관측 한계는 유지된다.

### 최종 후속: 실제 정수 개수별 재집계

사용자는 구간이 아닌0,1,2,…의 x축을 요청했다. CSV의 `obstacles` 필드를 기준으로 기존 선정6,000개를 실제 정수 개수별로 재집계했다. [정수 x축 이중 y축 PNG](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_integer_dual_axis.png), [개수별 표본 수·성공률·평균 CSV](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_integer_statistics.csv), [메타데이터](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_integer_dual_axis_metadata.json)를 저장했다. 재현은 기존 `plot_obstacle_counts.py --actual-counts`이며 인자가 없으면 이전 구간 그림을 유지한다. 이전 그림/자료를 덮어쓰지 않는다.

x축0–12는 실제 개수의 수치 좌표와 정수 눈금을 사용한다. 왼쪽 성공률0–100%, 오른쪽 평균 최종 XY 오차0–3.5cm로 두 선 전체를 표시한다. 기존 색·마커·Times New Roman·제목없는2100×1350/300dpi 형식을 유지한다. 각 개수별 표본 수는0부터 순서대로1000/482/518/516/484/492/508/689/311/782/190/27/1개다. 11개(n27)와12개(n1)는 표본이 적으며 특히12개의 성공률0%는 단1회 실패의 관측값이다. 13–16개는 데이터가 없어 점을 만들거나 외삽하지 않았다.

6,000개 전부 재배정되고 성공 수 합계4,694개가 보존되며, 개수별 평균의 표본 수 가중합이 원래 오차 합과 일치함을 확인했다. 기존 selected/CSV/summary 대조·원본hash·두 선 ydata/폰트 검사도 통과했다. 완성 PNG를 직접 열어0–12 눈금·두 선·단위·축 표시를 확인했다. 추가 평가나 환경 수정은 없다.

### 최종 후속: 이중 y축 선 그래프

사용자가 막대 대신 `plt.plot()` 형태로 두 지표를 합치도록 요청했다. [같은 재현 코드](../../../../outputs/prof_final_v0_obstacle_bands/plot_obstacle_counts.py)를 `plot`+`twinx`로 변경하고 [통합 PNG](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_dual_axis.png)를 저장했다. 왼쪽 성공률0–100%(청록 실선/원), 오른쪽 전체 평균 XY 오차0–3cm(주황 점선/사각형)이며 각 선과 해당 y축의 색을 맞췄다. x축6구간·원래6,000개 집계값은 동일하다. 제목/주석없이 축 라벨과 눈금만 유지했다. Times New Roman·2100×1350·300dpi. 기존 막대 PNG와 메타데이터는 보존했다.

[새 메타데이터](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_dual_axis_metadata.json)에 데이터·해시·축 범위를 기록했다. 실행에서 CSV/selected JSON/summary 통계 재대조·원본 해시 보존·두 선의 ydata와 집계값 일치·폰트를 확인했다. 최종 PNG를 직접 열어 두 선·마커·축 색/단위·라벨 표시를 확인했다. 마지막 구간 실제9–12개라는 기존 한계도 그대로 적용된다.

사용자 요청에 따라 기존6,000개 평가를 재사용하여 x축을 원래6개 장애물 수 구간, y축을 각각 작업 성공률(%)과 전체 최종 XY 오차 평균(cm)으로 한 독립 막대그래프2개를 저장했다. 직전60장면 녹화의 결과로 통계를 대체하지 않는다. 개별 정수 개수로 재분할하지 않고 각 구간1,000개라는 기존 비교 단위를 유지한다.

- [성공률 PNG](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_success_rate.png)
- [평균 XY 오차 PNG](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_mean_xy_error.png)
- [재현 코드](../../../../outputs/prof_final_v0_obstacle_bands/plot_obstacle_counts.py) · [값·원본 해시·설정](../../../../outputs/prof_final_v0_obstacle_bands/obstacle_count_plot_metadata.json)

이전 그림의 사용자 선호를 유지해 제목·설명·값 주석을 넣지 않고 축 라벨/눈금만 남겼다. Times New Roman(`C:/Windows/Fonts/times.ttf`, fallback없음), 흰 배경, 1950×1350·300dpi PNG다. 막대 y축은0부터 시작하며 성공률0–100%, 오차0–3cm를 사용한다. 오차는 성공·실패·조기 종료를 모두 포함한 최종값이다. 마지막9–16 구간의 실제 기록은9–12개이며13–16개 데이터는 없다.

CSV6,000행의 고유(seed, env_id), 각 구간1,000개, 실제 개수 조건, 유한한 비음수 오차를 확인했다. selected JSON의 감사 해시/ID와 CSV를 대조했고, CSV에서 다시 계산한 성공 수와 평균이 summary 및 selected JSON과 일치했다. 성공률85.4/79.6/83.1/81.2/72.5/67.6%, 평균1.774392713/2.125983865/1.897215639/2.006484195/2.327155221/2.633303765cm다. 막대 높이와 집계값·폰트·제목 없음도 코드에서 확인했다. 두 PNG를 직접 열어 라벨·단위·눈금·막대 표시를 확인했다. CSV/summary/audit는 작업 전후 SHA256이 동일하다. 평가 재실행·원본 수정·환경 소스 변경은 없다.
