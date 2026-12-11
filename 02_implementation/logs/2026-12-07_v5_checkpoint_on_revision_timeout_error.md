# Revision IK-v3-1 환경에서 GoalSpawn-v5 정책의 timeout 오차

2026-12-07. 사용자는 직전 Revision 환경에 `inspire_sweep_prof_final_goal_spawn_v5`의 체크포인트를 적용했을 때의 데이터를 요청했다. 기존과 동일한 v5 model10100을 사용하고 Revision 원래 환경의 관측·스폰·제어·보상·종료를 유지했다. 재학습이나 Final 인식 sampler로의 교체는 하지 않았다.

## 평가 조건

- 실행 task: `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-1`.
- 적용 정책: v5 `model_10100.pt`, SHA256 `e530a64b37dd13d24f8b88707e4a8062835353ba8046513fe80e0b8abd0ff3e2`.
- 비교 정책: [Revision model14900 기존 native 평가](2026-12-07_revision_ik_v3_1_timeout_error.md), SHA256 `7e7e9de07985a9b489e8a671e33a7fa1769c5fae725710146ac1ef9f93b76625`. 비교 정책은 이번에 재실행하지 않았다.
- seed1711/1912 각256clone, 총512개 첫 episode, 결정론적 추론,500step/10초. terminal 상태는 auto-reset 전에 수집했다. 정책 등록은 v5 모델 구조를 사용하되 실제 환경은 Revision 등록으로 생성했다.
- baseline에 저장된 중심·회전·크기·active mask·손·추적점·목표·관절 위치·모든 초기 관측을 두 seed에서 tensor exact로 대조했다. 초기 물리 hash도 일치했다. 새 평가기가 추가 저장한 `hand_low/high`는 이전 baseline에 없어서 별도 비교 대상으로 주장하지 않았다.
- 중앙 조건은 **초기 실제 물체 OBB 중심이 선반 local XY 원점에서 반경10cm 이내**다. 두 정책 모두 같은148개 초기 배치가 선정된다. 목표·최종 위치·물체 종류·이동량으로 추가 제한하지 않았다.
- timeout은 native flag이면서 길이500step 이상인 경우다. 성공도 deadline에서 판정돼 성공·실패를 모두 포함한다. 최종 XY 오차는 종료 직전 물체 추적점→목표의 평면 유클리드 거리다. 분산은 모집단 N 분모, P90은 선형 보간이다.

## v5 정책을 Revision 환경에서 구동한 결과

| 지표 | 전체 위치 | 초기 중앙 반경10cm 이내 |
| --- | ---: | ---: |
| 전체 episode | 512 | 148 |
| timeout | 496 (96.875%) | 141 (95.270%) |
| 조기 종료 | 16 | 7 |
| timeout 성공/실패 | 334/162 | 105/36 |
| timeout 최종 평균 | 2.587568025cm | 2.231584391cm |
| timeout 최종 중앙값 | 2.247643005cm | 2.048369497cm |
| timeout 최종 모집단 분산 | 3.028397333cm² | 1.772092514cm² |
| timeout 최종 P90 | 4.563754983cm | 4.028849676cm |

중앙 timeout141개의 모집단 표준편차는1.331199652cm이며 표본 분산은1.784750317cm²다. 기존 v5 원래 환경의 중앙 timeout 평균2.7575cm와 달리, 위2.2316cm는 Revision 환경에서 실행한 값이다.

## 같은 Revision 초기 배치에서의 정책 대조

| 중앙 조건 지표 | Revision model14900 | v5 model10100 |
| --- | ---: | ---: |
| 시작 episode | 148 | 148 |
| timeout | 139 | 141 |
| 조기 종료 | 9 | 7 |
| timeout 평균 | 1.805651449cm | 2.231584391cm |
| timeout 중앙값 | 1.406570990cm | 2.048369497cm |
| timeout 모집단 분산 | 2.223175462cm² | 1.772092514cm² |
| timeout P90 | 3.213200197cm | 4.028849676cm |

v5는 조기 종료가2개 적고, timeout 평균 오차는0.4259cm 크다. 분산은 더 작지만 평균과 중앙값은 더 크므로 분산만으로 정확도가 더 높다고 판단하지 않는다.

### 공통 timeout 집단 대조

정책에 따라 조기 종료 대상이 달라지므로 양쪽 모두 timeout인 같은 episode만 별도로 비교했다. 주 결과의 timeout 조건을 대체하지 않는 보조 분석이다.

| 공통 timeout 집단 | 개수 | Revision 평균 | v5 평균 | v5−Revision |
| --- | ---: | ---: | ---: | ---: |
| 전체 | 476 | 1.903807599cm | 2.535691853cm | +0.631884254cm |
| 중앙 반경10cm | 137 | 1.739930566cm | 2.217800843cm | +0.477870277cm |

중앙 공통137개의 P90은 Revision3.142570332cm, v5 3.990208879cm다. 양쪽 집단의 평균 순서는 timeout 표본 차이를 통제한 이 보조 분석에서도 유지된다. 학습 seed 반복이나 완전한 GPU 동역학 재현성을 검증한 것은 아니다.

## 산출물·검증·변경 범위

- [평가 driver](../../../../outputs/goal_spawn_v5_failure_analysis/run_v5_on_revision.py) · [기존 native evaluator](../../../../outputs/goal_spawn_v5_failure_analysis/evaluate.py) · [집계·초기 관측/공통집단 대조 코드](../../../../outputs/goal_spawn_v5_failure_analysis/analyze_v5_on_revision.py).
- [정밀 통계·원본 hash·초기 대조 결과](../../../../outputs/goal_spawn_v5_failure_analysis/v5_on_revision_summary.json) · [checkpoint/환경 소스 보존 감사](../../../../outputs/goal_spawn_v5_failure_analysis/v5_on_revision_audit.json).
- 원시 결과는 `v5_on_revision_seed1711.json` 및 seed1912와 각 `.pt`, `.config.json`, `.log`다. 기존 Revision 결과는 이전 위치에 보존했다.
- 두 GPU 평가 모두 exit0/passed. 총512개가 유한 관측·보상 및 종료 검사를 통과했다. timeout 저장 값·native flag·episode deadline 조건이 모두 일치한다.
- 평균·중앙값·분산·P90을 scalar 합산/정렬/보간과 대조한 차이는1e-12 미만이다. 초기 위치 필터와 episode ID 순서, 모델 hash, 비교 baseline의 모든 저장된 초기 tensor 및 관측이 일치했다.
- 환경 패키지Python590개 hash와 v5 체크포인트 hash가 실행 전후 동일하다. 추가한 실행·분석 도구2개는 Python 구문 검사를 통과했다. 변경 Markdown 수식·링크·문서 저장소 diff 검사를 수행했다.
- 변경 전에는 v5 model10100의 native Revision 데이터가 없었고, 변경 후에는 outputs 평가 driver·분석·결과와 이 기록/인계만 추가했다. 환경·학습 설정·보상·관측·모델·기존 평가/영상·학습 로그와 사용자 변경은 보존했다.
- 미검증: 추가 학습 seed, 다른 checkpoint, baseline의 이번 동시 재실행, 초기 hash에 없는 모든 속도/PhysX 내부 상태의 exact 재현. 현재 결과는 같은 초기 배치에서의 고정 정책 실행 대조이며 재학습에 따른 인과 효과를 분리하지 않는다.
