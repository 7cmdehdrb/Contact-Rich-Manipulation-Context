# Revision IK-v3-1 최신 체크포인트 재평가

2026-12-06. 새로 제공된 model14900을 이전 model14050 및 GoalSpawn model9450과 비교했다.

체크포인트: `logs\TEMP\2026-12-06\inspire_sweep_prof_revision_hard_v0_3_4_ik-v3-1\2026-12-01_22-26-18\model_14900.pt`. SHA256: `7e7e9de07985a9b489e8a671e33a7fa1769c5fae725710146ac1ef9f93b76625`.

## 조건

이전과 같은 원본 환경, seed1711/1912, seed당256개 초기 장면, 결정론적 정책,10초/500step의 첫 완전 에피소드를 사용했다. 종료 직전 결과를 기록했다. 초기 물리 상태 해시와 policy108/obstacles176 초기 관측 텐서는 이전 Revision 평가와 네 조합 모두 exact 일치했다. 바뀐 것은 평가 정책 체크포인트다.

GoalSpawn9450의 두 환경 평가 결과는 기존 측정값이며 이번에 다시 실행하지 않았다. 최신 Revision 정책은 두 환경에서 각각512개, 총1024개 새 에피소드를 실행했다. 환경·보상·관측·스폰 및 학습 로그는 수정하지 않았다.

## 결과

| 정책 | 실행 환경 | 성공/전체 | 전체 성공률 | 성공/timeout | timeout 성공률 |
| --- | --- | ---: | ---: | ---: | ---: |
| revision14050 | revision | 393/512 | 76.76% | 393/494 | 79.55% |
| revision14900 | revision | 399/512 | 77.93% | 399/484 | 82.44% |
| goalspawn9450 | revision | 245/512 | 47.85% | 245/505 | 48.51% |
| revision14050 | goalspawn | 212/512 | 41.41% | 212/462 | 45.89% |
| revision14900 | goalspawn | 237/512 | 46.29% | 237/459 | 51.63% |
| goalspawn9450 | goalspawn | 218/512 | 42.58% | 218/497 | 43.86% |

timeout 성공률은 기존 TensorBoard 지표처럼 timeout 에피소드만 분모로 사용한다. 전체 성공률은 조기 실패를 포함한다. 서로 다른 환경 사이의 관측값 exact 일치를 의미하는 것은 아니다.

## 최신 Revision 정책의 GoalSpawn 실패 조건

| 조건 | 성공/장면 | 성공률 |
| --- | ---: | ---: |
| Pull | 10/39 | 25.64% |
| non_Pull | 227/473 | 47.99% |
| approach_under30deg | 88/124 | 70.97% |
| approach60to90deg | 55/199 | 27.64% |
| lateral_under10cm | 91/142 | 64.08% |
| lateral_over15cm | 98/255 | 38.43% |
| target_absY_under20cm | 159/294 | 54.08% |
| target_absY_over30cm | 14/66 | 21.21% |

## 기존 실패 이미지20개의 최신 Revision 정책 결과

원래 GoalSpawn9450이 실패한 그림20개 중 최신 Revision14900은 6개에 성공했다. 선택 편향이 있는 사례 묶음이므로 전체 성공률 추정으로 사용하지 않는다. 원래 그림의 GoalSpawn 실패 판정은 그대로 유효하다.

| 이미지 번호 | 선택 그룹 | 최신 Revision 성공 | 최신 최종 오차(cm) |
| --- | --- | --- | ---: |
| 01 | Pull 시작 | False | 5.31 |
| 02 | Pull 시작 | False | 7.96 |
| 03 | Pull 시작 | False | 5.42 |
| 04 | Pull 시작 | False | 18.08 |
| 05 | Pull 시작 | False | 20.23 |
| 06 | 옆으로 치우친 접근 | True | 0.64 |
| 07 | 옆으로 치우친 접근 | False | 11.17 |
| 08 | 옆으로 치우친 접근 | True | 0.97 |
| 09 | 옆으로 치우친 접근 | False | 4.48 |
| 10 | 옆으로 치우친 접근 | False | 13.50 |
| 11 | 선반 Y 가장자리 | False | 7.01 |
| 12 | 선반 Y 가장자리 | True | 2.18 |
| 13 | 선반 Y 가장자리 | False | 8.25 |
| 14 | 선반 Y 가장자리 | False | 9.95 |
| 15 | 선반 Y 가장자리 | False | 11.96 |
| 16 | 목표 진입 후 이탈 | True | 1.73 |
| 17 | 목표 진입 후 이탈 | False | 3.01 |
| 18 | 목표 진입 후 이탈 | False | 7.87 |
| 19 | 목표 진입 후 이탈 | True | 1.02 |
| 20 | 목표 진입 후 이탈 | True | 2.00 |

GoalSpawn 정책이 실패했으나 최신 Revision 정책이 성공한 동일 GoalSpawn 초기 장면: 95개. 두 정책 모두 실패: 199개.
이는 일부 장면의 도달 가능성을 실제로 보여 주지만 두 정책 모두 실패한 장면의 물리적 불가능성을 입증하지는 않는다. 정책 학습 분포와 손 기준 자세 차이도 함께 고려해야 한다. 층화 통계는 관찰된 연관성이며 배치 조건의 인과 효과를 분리한 실험은 아니다.

## 학습 로그 및 보존

최신 제공 TensorBoard 확인: `{"Metrics/timeout_success_rate": {"last_step": 14942, "last_value": 0.80938321352005, "previous100_mean": 0.7996083205938339, "previous100_steps": [14801, 14900]}, "Episode_Termination/success": {"last_step": 14942, "last_value": 0.8087971806526184, "previous100_mean": 0.7820985317230225, "previous100_steps": [14801, 14900]}}`.
기존/새 로그의 params/env.yaml byte 일치: True. 프로덕션 Python581파일 불변: True. 체크포인트 SHA256 불변을 확인했다.

## 재현

workspace 루트의 Isaac Lab Python 환경에서 실행한다. 원본 원격 자산 접근이 필요하다.

```powershell
python outputs/goal_spawn_v3_cross_eval/run_latest_revision.py
python outputs/goal_spawn_v3_cross_eval/analyze_latest_revision.py
```

manifest.json은 실행 시작 시 발견한 최신14900을 고정한다. 이전 결과는 상위 폴더에 보존되며 새 결과는 latest_revision_20261206에 분리했다. 분석기에서 에피소드 수·성공 집계·초기 물리·초기 관측·원본 코드 및 모델 해시를 검사했다. 재학습과 환경 수정은 수행하지 않았다.

산출물: [재평가 원시 결과와 요약](../../../../outputs/goal_spawn_v3_cross_eval/latest_revision_20261206/README.md).
