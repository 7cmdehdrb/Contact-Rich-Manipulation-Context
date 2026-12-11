# Revision Hard v0_3_4 IK-v3-1 최신 체크포인트 timeout 오차

2026-12-07. 사용자는 v5의 중앙 시작 timeout 오차와 같은 통계를 `inspire_sweep_prof_revision_hard_v0_3_4_ik-v3-1` 체크포인트 기준으로 요청했다. 직전과 같은 초기 중앙 반경10cm 조건을 주 기준으로 삼고, 해당 Revision 원래 환경의 native 평가를 사용했다. v5 스폰에 정책을 교체한 대조 실험으로 해석하지 않는다.

## 체크포인트·자료

`logs/TEMP/2026-12-03`와 `2026-12-06`의 동명 실험을 확인해 가장 큰 iteration14900을 선택했다. 파일은 `logs/TEMP/2026-12-06/inspire_sweep_prof_revision_hard_v0_3_4_ik-v3-1/2026-12-01_22-26-18/model_14900.pt`이며 SHA256은 `7e7e9de07985a9b489e8a671e33a7fa1769c5fae725710146ac1ef9f93b76625`다. 이전12-03 사본의 최신14050과 구분했다.

[기존 최신 체크포인트 평가 기록](2026-12-06_revision_latest_checkpoint_cross_evaluation.md)에 저장된 `outputs/goal_spawn_v3_cross_eval/latest_revision_20261206/revision_on_revision_seed1711.json`과 seed1912 자료를 재사용했다. 각각256개, 총512개의 첫10초 episode이며 현재 체크포인트 hash와 일치한다. 원래 Revision 환경·정책 모두 revision, goal_cap 없음, center_grid=false인 완결 native 평가다. 이번에 GPU 평가를 재실행하거나 종료 결과를 교체하지 않았다.

중앙은 초기 물체 실제 OBB 중심 `target_xyz`의 shelf-local XY 원점으로부터 거리다. 목표나 최종 물체 위치로 필터하지 않았다. timeout native flag가 true인 episode의 auto-reset 직전 물체 추적점→목표 XY 거리를 집계하며 성공·실패를 모두 포함했다. 분산은 모집단 N 분모, P90은 정렬 인덱스(N−1)×0.9 선형 보간이다. [v5의 동일 지표 정의](2026-12-07_goal_spawn_v5_timeout_error.md)를 따른다.

## 결과

| 조건 | 전체 episode | timeout | 조기 종료 | timeout 성공/실패 |
| --- | ---: | ---: | ---: | ---: |
| 위치 무관 전체 | 512 | 484 (94.53%) | 28 | 399/85 |
| 초기 중앙 반경10cm 이내 | 148 | 139 (93.92%) | 9 | 121/18 |

| 최종 XY 오차 통계 | Revision 전체 timeout484개 | Revision 중앙 timeout139개 | v5 중앙 timeout263개 |
| --- | ---: | ---: | ---: |
| 평균 | 1.934964867cm | 1.805651449cm | 2.757493635cm |
| 중앙값 | 1.523927040cm | 1.406570990cm | 2.139484510cm |
| 모집단 분산 | 2.236604562cm² | 2.223175462cm² | 5.130214809cm² |
| P90 | 3.777833804cm | 3.213200197cm | 5.608299449cm |

Revision 중앙139개의 표본 분산은2.239285429cm², 모집단 표준편차는1.491031677cm다. 다른 중앙 반경의 민감도도JSON에 저장했다.5cm는51/51timeout·평균1.6774cm·P90 2.6376cm,15cm는241/226timeout·평균1.8354cm·P90 3.4608cm다.

중앙 조건의 평균 오차는 v5보다 약0.952cm 작지만, 각각의 원래 환경에서 측정한 서로 다른 스폰/작업 분포다. Revision 중앙 timeout 집단의 초기 목표 거리는 평균7.4583cm였다. 같은 중앙 기준이라는 사실만으로 두 집단의 목표 거리·종류·크기·손 시작 상태 등이 동일해지는 것은 아니다. 정책 단독의 인과적 우열이나 같은 배치에서의 차이로 주장하지 않는다.

## 검증·변경 전후·한계

- [계산 코드](../../../../outputs/goal_spawn_v5_failure_analysis/analyze_revision_timeout_error.py) · [반경별 정밀 통계·원본 hash](../../../../outputs/goal_spawn_v5_failure_analysis/revision_timeout_error_summary.json).
- 512개 전체에서 native timeout flag·기록 flag·500step deadline 조건이 일치하고 모든 종료 거리 값이 유한함을 검사했다. 중앙 필터는 제곱거리로 별도 재계산해 같은 episode가 선정됐음을 검증했다.
- 평균·중앙값·모집단 분산·P90을 독립 scalar 합산/정렬/보간과 대조한 차이는 모두1e-12 미만이다. 현재 최신 모델 hash가 원본 평가2개에 저장된 hash와 같은지 확인했다.
- 변경 전에는 중앙 timeout 집단의 요청 통계가 없었고, 변경 후에는 outputs 분석 코드·JSON과 이 기록만 추가했다. 환경·보상·정책·학습 로그·checkpoint·원래 평가 자료와 사용자 변경을 보존했다.
- 새 평가·재학습은 하지 않았다. 학습 전체 episode 통계와 동일 초기 배치/스폰에서의 v5 직접 대조는 이번 재집계의 검증 범위 밖이다. 변경 Markdown 수식·링크·문서 저장소 diff 검사를 수행했다.
