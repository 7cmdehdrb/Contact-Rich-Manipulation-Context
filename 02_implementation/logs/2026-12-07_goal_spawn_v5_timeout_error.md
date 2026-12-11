# GoalSpawn-v5 전체 평가의 timeout 종료 오차 분포

2026-12-07. 사용자는 초기 거리·위치에 관계없이 전체 episode 수, timeout 종료 횟수, timeout 집단의 최종 XY 오차 평균·중앙값·분산·P90을 요청했다.

## 대상과 분모

앞선 분석과 동일한 v5 model10100의 기존 native 평가 seed1711/1912 각512회, 총1024개를 합쳤다. 학습 전체 episode나 직전 영상 재실행·추가 계측·model2000 결과를 합산하지 않았다. TensorBoard의 iteration 평균을 다시 평균한 값도 아니다.

timeout은 각 episode에 기록된 native `terminations.timeout` flag로 판정했다.1024개 모두 이 flag, 저장된 `timeout`, 실제 episode 길이500step 이상(10초)이 일치했다. 이 환경은 성공도 deadline 시점에 판정하므로 성공과 timeout은 배타적인 분류가 아니다. timeout 집단에서 성공·실패를 모두 포함했다. 초기/목표 거리·중앙 위치·물체 종류·이동량·방향 필터를 적용하지 않았다.

| 구분 | 횟수 |
| --- | ---: |
| 전체 평가 episode | 1024 |
| timeout 종료 | 994 (97.0703%) |
| timeout 이전 종료 | 30 |
| timeout 중 native 성공 | 649 |
| timeout 중 native 실패 | 345 |

seed1711은500/512, seed1912는494/512가 timeout이었다. timeout과 물리 실패가 동시에 true인 표본은0개다.

## timeout994개 최종 XY 오차

오차는 auto-reset 직전의 물체 추적점과 목표 사이 평면 유클리드 거리다. episode별 거리를 cm로 변환하고994개를 동일 가중으로 집계했다.

| 통계 | 값 |
| --- | ---: |
| 평균 | 2.883293979cm |
| 중앙값 | 2.197450772cm |
| 모집단 분산 (N으로 나눔) | 5.308671610cm² |
| P90 | 5.877947770cm |
| 모집단 표준편차 (보조) | 2.304055470cm |

분산은994개 관측 집단 자체의 분산으로 정의했다. 표본 분산(N−1로 나눔)은5.314017704cm²다. P90은 정렬 인덱스(N−1)×0.90에서 선형 보간했다. 각 episode의 최소 거리나 실행 중 시간 평균 거리를 사용하지 않았다.

## 재현·검증·변경

- [계산 코드](../../../../outputs/goal_spawn_v5_failure_analysis/analyze_timeout_error.py) · [전체 정밀도·정의·원본 hash](../../../../outputs/goal_spawn_v5_failure_analysis/timeout_error_summary.json).
- 원본은 `v5_seed1711.json`, `v5_seed1912.json`이다. status/iteration/512개 행과 동일 checkpoint hash를 확인했다. 모든 종료 거리의 유한성 및1024개 timeout flag 대조를 통과했다.
- NumPy 계산을 별도의 scalar 합산·statistics.median·정렬 후 P90 보간과 대조했고 평균·중앙값·모집단 분산·P90 차이는 모두1e-12 미만이었다.
- 변경 전에는 전체 timeout 집단의 네 통계가 한 곳에 정리되지 않았고, 변경 후에는 outputs의 집계 코드·JSON과 이 기록만 추가됐다. 환경·보상·정책·checkpoint·학습 로그·기존 평가와 사용자 변경은 보존했다. 새 GPU 평가나 재학습은 수행하지 않았다.
- 변경 Markdown 수식·링크·문서 저장소 diff 검사를 수행했다. 학습 전체 episode의 원시 오차 분포와 다른 checkpoint에 대한 일반화는 이번 집계로 검증하지 않았다.

## 후속: 초기 물체가 중앙 인근인 timeout 집단

같은 사용자 요청의 후속으로 중앙 인근의 값을 재집계했다. 앞선 중앙 분석과 동일하게 **초기 실제 OBB 중심이 선반 local XY 원점에서 반경10cm 이내**인 조건을 주 기준으로 사용했다. 목표 위치나 최종 물체 위치에는 중앙 필터를 적용하지 않았다. 성공·실패를 모두 포함하며 timeout/오차/분산/P90 정의는 위 전체 집계와 같다.

반경10cm 시작은268회, 이 중 timeout263회(98.1343%), 조기 종료5회다. timeout263회에는 성공177회와 실패86회가 포함된다.

| 중앙 초기 반경 | 전체/timeout | 평균 | 중앙값 | 모집단 분산 | P90 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5cm 이내 | 63/61 | 2.852348384cm | 2.267747000cm | 4.595041221cm² | 5.802669376cm |
| 10cm 이내 | 268/263 | 2.757493635cm | 2.139484510cm | 5.130214809cm² | 5.608299449cm |
| 15cm 이내 | 467/458 | 2.872598620cm | 2.085502446cm | 5.873078677cm² | 6.395512372cm |
| 20cm 이내 | 650/636 | 2.842125450cm | 2.103753854cm | 5.633177098cm² | 5.848179758cm |

주 기준10cm의 표본 분산은5.149795782cm², 모집단 표준편차는2.264997750cm다. 앞서 보고한 중앙 전체268회의 평균2.785634167cm와 달리, 이번2.757493635cm는 timeout263회만의 값이다. 조기 종료5개 포함 여부로 분모가 다르다.

[중앙 timeout 집계 코드](../../../../outputs/goal_spawn_v5_failure_analysis/analyze_central_timeout_error.py)와 [정의·반경별 결과·원본 hash](../../../../outputs/goal_spawn_v5_failure_analysis/central_timeout_error_summary.json)를 추가했다.1024개 timeout flag·deadline 대조, 반경 필터의 별도 제곱거리 재계산, scalar 평균·중앙값·분산·P90 대조가 통과했다. 모든 통계의 독립 계산 차이는1e-12 미만이다. 변경은 이 분석 코드·JSON·기록뿐이며 환경·정책·학습 로그·원시 평가를 수정하거나 새 평가를 실행하지 않았다. 위치별 표본 차이를 중앙 위치의 인과 효과로 해석하지 않는다.
