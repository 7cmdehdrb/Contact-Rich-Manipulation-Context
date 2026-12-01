# 2026-12-01 Hard-IK 3환경 최신 체크포인트 보상 비중

## 요청·의도·변경 범위

요청한 logs/TEMP/2026-12-01의 최신 checkpoint 기준으로 설정 가중치와 실제 기여도를 확인했다. 환경 코드·설정·checkpoint·학습 로그는 변경하지 않았다. 분석 스크립트·추출 결과·시각화·본 기록만 추가했다. 기존 사용자 변경 및 submodule 커밋은 보존했다.

## 대상과 집계 기준

| 환경 | run | checkpoint | 포함 iteration | 로그 마지막 step |
| --- | --- | --- | --- | --- |
| Hard-IK | 2026-11-29_16-32-58 | model_24100.pt | 24001–24100 (100개) | 24124 |
| IK-v1 | 2026-11-30_16-32-29 | model_9900.pt | 9801–9900 (100개) | 9930 |
| IK-v2 | 2026-11-30_17-48-50 | model_6750.pt | 6651–6750 (100개) | 6764 |

각 환경의 최신 run에서 가장 큰 checkpoint 번호를 선택했다. Hard-IK의 11-28/model14400은 제외했다. checkpoint 이후 log는 제외했다. checkpoint 내부 iteration metadata는 역직렬화하지 않았다.

checkpoint step 포함 직전100 iteration의 산술평균이다. 단일 step/직전500도 JSON에 보존했다. iteration별 완료 episode 요약값을 동일하게 평균하므로, episode 수로 가중한 전체 episode 평균은 아니다.

RewardManager는 함수값 × weight × dt를 누적하고 reset 때 완료 episode 평균을 최대 episode 길이10초로 나눠 Episode_Reward에 기록한다. 아래 값은 이미 weight와 dt가 적용된 로그 단위다. 10을 곱하면 동일한 집계의 episode 누적 기여도로 환산된다. Train/mean_reward는 집계 표본·창이 달라 정확한 일치를 기대하지 않는다.

양의 합 P와 페널티 절댓값 합 N을 구했다. 양의 항목 비중은 항목/P, 페널티 비중은 절댓값/N이다. 상쇄율은 N/P이다. 전체 절댓값 비중은 P/(P+N) 및 N/(P+N)으로 계산한다.

## 전체 균형

| 환경 | 보상 P | 페널티 −N | 순합 | 상쇄율 | 전체 절댓값 중 보상 / 페널티 |
| --- | --- | --- | --- | --- | --- |
| Hard-IK | 1.880912 | -1.058132 | 0.822781 | 56.26% | 64.00% / 36.00% |
| IK-v1 | 2.047660 | -1.721506 | 0.326154 | 84.07% | 54.33% / 45.67% |
| IK-v2 | 1.774841 | -1.228839 | 0.546002 | 69.24% | 59.09% / 40.91% |

## 항목별 실제 기여도

각 셀은 로그 평균 (같은 부호 내 비중%)이다. 양의 보상끼리100%, 페널티끼리100%가 된다. 반올림으로 표시 합계에 작은 차이가 생길 수 있다.

| 항목 | Hard-IK | IK-v1 | IK-v2 |
| --- | --- | --- | --- |
| sweep_progress | +1.261333 (67.060%) | +1.534899 (74.959%) | +1.192883 (67.211%) |
| sweep_retreat | -0.081135 (7.668%) | -0.739491 (42.956%) | -0.392772 (31.963%) |
| reaching | +0.284204 (15.110%) | +0.285304 (13.933%) | +0.281616 (15.867%) |
| shelf_collision | -0.046257 (4.372%) | -0.033395 (1.940%) | -0.036523 (2.972%) |
| shelf_failure | -0.005102 (0.482%) | -0.003329 (0.193%) | -0.004759 (0.387%) |
| obstacle_contact | -0.000085 (0.008%) | -0.000091 (0.005%) | -0.000138 (0.011%) |
| wrench_change | -0.000512 (0.048%) | -0.001156 (0.067%) | -0.000597 (0.049%) |
| object_tilt | -0.005349 (0.505%) | -0.001638 (0.095%) | -0.000649 (0.053%) |
| obstacle_displacement | -0.016495 (1.559%) | -0.066800 (3.880%) | -0.008578 (0.698%) |
| arm_action_limit | -0.087825 (8.300%) | -0.056178 (3.263%) | -0.046116 (3.753%) |
| hand_action_limit | -0.176427 (16.673%) | -0.187742 (10.906%) | -0.153046 (12.454%) |
| contact_formation | +0.335375 (17.830%) | +0.227457 (11.108%) | +0.300342 (16.922%) |
| action_rate | -0.285151 (26.949%) | -0.312497 (18.153%) | -0.260302 (21.183%) |
| joint_velocity | -0.353794 (33.436%) | -0.319188 (18.541%) | -0.325357 (26.477%) |

## 설정 가중치

| 항목 | Hard-IK | IK-v1 | IK-v2 |
| --- | --- | --- | --- |
| sweep_progress | 100.0 | 100.0 | 100.0 |
| sweep_retreat | -100.0 | -100.0 | -100.0 |
| reaching | 9.8 | 9.8 | 9.8 |
| shelf_collision | -0.5 | -0.5 | -0.5 |
| shelf_failure | -3.0 | -3.0 | -3.0 |
| obstacle_contact | -0.04 | -0.04 | -0.04 |
| wrench_change | -0.1 | -0.1 | -0.1 |
| object_tilt | -30.0 | -30.0 | -30.0 |
| obstacle_displacement | -300.0 | -8.0 | -1.0 |
| arm_action_limit | -3.0 | -3.0 | -3.0 |
| hand_action_limit | -3.0 | -3.0 | -3.0 |
| contact_formation | 0.1715 | 0.1715 | 0.1715 |
| action_rate | -0.03 | -0.03 | -0.03 |
| joint_velocity | -0.03 | -0.03 | -0.03 |

공통14항 중 obstacle_contact와 obstacle_displacement의 callable 또는 weight가 다르다. 나머지12항은 저장 env.yaml의 callable/params/weight가 일치함을 검증했다.

- Hard-IK 변위: 활성 비타겟 물체의 초기 위치 대비3D 변위 제곱합을 매 step 과금. 함수 상한0.04, weight −300.
- IK-v1변위: 초기 유효 가시OBB 중심의 episode 최대변위에서 허용1cm를 제외, 1cm 정규화 제곱potential 증가분에 weight −8. 같은 최대변위를 반복 과금하지 않는다.
- IK-v2변위: 허용0cm, 정규화1cm, weight −1, episode 전체potential 합 상한100.
- Hard-IK 접촉은 기존 손 접촉force 경로다. v1/v2는 전체 장애물 접촉load 경로이며 static mesh는 normal residual로 마찰·상쇄 측정 제약이 있다. 작은 평균 접촉비용은 전체 충돌이 없다는 증거가 아니다.

## 해석·한계

Hard-IK는 관절속도와 행동변화가 페널티의60.4%다. v1/v2는 후퇴가43.0%/32.0%로 가장 크다. 장애물 변위 비중은1.56%/3.88%/0.70%, 접촉 비중은0.008%/0.005%/0.011%다. 현 평균 비용 구성에서는 후퇴·운동·행동한계가 장애물 보호보다 큰 비중이다.

평균 비중이 작다고 드문 큰 사건·센서 누락·개별 episode 피해가 없다고 결론 내리지 않는다. 목표거리 분포와 변위 정의, 학습 iteration 수가 달라 설계 변경의 인과 효과나 정책 우열을 확정할 수 없다. 새 deterministic Play를 실행하지 않았으며 학습 중 탐색 정책의 완료 episode 로그 분석이다.

## 민감도·검증·최종 대조

| 환경 | 단일 checkpoint step 상쇄율 | 직전100 | 직전500 |
| --- | --- | --- | --- |
| Hard-IK | 54.55% | 56.26% | 55.43% |
| IK-v1 | 86.15% | 84.07% | 87.01% |
| IK-v2 | 70.16% | 69.24% | 75.41% |

모든 창에서 상쇄율 순서는 v1 > v2 > Hard-IK다. v2는500보다100구간의 상쇄율이 낮으므로 창 선택에 따른 수치 차이를 유지한다.

검증: checkpoint 전수 목록, EventAccumulator의14항 존재·step범위·말단 값 확인, protobuf 직접 추출과 대조, 중복 scalar step0개, 1/100/500창 연속 공통step·유한값, 부호별/전체 비중 합100%, math.fsum으로 절댓값 합계 및 순합을 별도 대조했다. 공통12항의 전체 저장 설정이 일치한다. HTML payload도 JSON 및 같은 추출값과 대조했다.

최종 대조: 기존 환경·학습 파일은 변경하지 않았다. 기존 IsaacLab 작업트리 변경을 보존했다. 정책 재실행·GPU·동일seed평가·episode별 위험분포와 브라우저 실제 렌더링은 미검증이다. Markdown 수식·링크 및 diff검사는 아래 확인 기록에 덧붙인다.

확인 결과: Markdown 수식 검사1파일 통과, 전체 문서 링크 검사720파일/오류0, git diff --check 통과. 시각화 checker는 payload1개, JavaScript 문법·정적DOM참조·고정import 검사 통과(rendering not checked)였다. 기본 render.py --check는 Windows의 python3 실행 별칭 EACCES로 실패해 같은 checker에 실제 python.exe 경로를 지정하여 검증했다. 분석 문서를 처음 생성할 때 PowerShell 파이프 인코딩으로 한글이 손실되어 UTF-8로 다시 기록하고 첫 문단을 재확인했다.

## 재현 자료

- [분석 스크립트](../../03_assets/2026-12-01_reward_balance/analyze.py)
- [정확한 추출값·설정·입력 해시](../../03_assets/2026-12-01_reward_balance/results.json)
- [페널티 구성](../../03_assets/2026-12-01_reward_balance/penalty-composition.html)

```powershell
python example/Contact-Rich-Manipulation-Context/03_assets/2026-12-01_reward_balance/analyze.py
```
