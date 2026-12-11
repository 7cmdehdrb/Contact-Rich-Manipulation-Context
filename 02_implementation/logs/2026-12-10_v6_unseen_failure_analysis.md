# 신규 물체 4종 종료 사유·timeout 실패 분석

## 요청·범위·변경

사용자는 기존 신규 물체 실험의 각 termination과 timeout 실패 원인 분석 데이터를 요청했다. 기존 신규52,000회와 학습8종13,000회 CSV·평가 당시 config·episode capture 코드·현재 해당 termination 함수를 대조했다. 재평가·시뮬레이터 실행 없이 outputs/v6_unseen_failure_analysis_20261210에 독립 분석 코드와 진단/집계/보고서/ZIP만 추가했다. 환경·정책·관측·보상·종료 조건·원 평가·학습 로그·기존 그림은 수정하지 않았다.

## 정확한 종료 집계

신규52,000회는 성공25,929, 낙하/기울어짐 단독17,286, 선반 조건 단독267, 두 조건 동시3, timeout 실패8,515, TCP 속도 종료0이다. 물체별 각13,000회이며 성공 수는 주전자7,124·세정제6,186·L자7,947·삼각4,672다. raw flag 집계와 중복 없는 outcome 집계를 모두 저장했다. timeout은 성공도 포함하는10초 종료이며, timeout flag 자체를 실패로 집계하지 않았다.

object_fall_or_tilt는 대상 또는 활성 장애물 중 어느 물체든 경계상자 바닥이 선반 표면 아래10mm를 넘거나 기울기≥0.9rad(약51.57도), 또는 비유한 바닥 좌표이면 종료다. 대상만의 전도율로 해석할 수 없다. shelf_failure는 선반6차원 root 속도 norm>0.1·손목 여유<30mm·선반 변위>50mm의 복합 조건이며 check_fingers=False다. 개별 하위 조건 bit와 완전한 대상 terminal 자세가 저장되지 않아 발생 물체, 낙하 대 기울어짐, 선반 충돌 대 손목 여유 위반 등을 모두 분리하지 못한다. 성공은10초에 XY≤30mm 및 물리 실패 없음이며 별도 체류/정지 gate는 없다.

물리 실패로 조기 종료되면 timeout까지 관측되지 않으므로 신규 timeout 실패율16.38%가 학습20.30%보다 낮은 것을 개선으로 해석하지 않는다. 낙하/기울어짐 발생률은 학습201/13,000=1.55%, 신규17,289/52,000=33.25%로 차이가 크다. 신규 물체별18.09–49.44% 범위다. 실패지만 최종≤30mm 사례는7,176개이며, 낙하 flag7,158·선반 flag19 중1중복이다.

## Timeout 관측 패턴과 한계

8,515개 timeout 실패를 순서 있는 상호 배타적 관측 패턴으로 분류했다. 도달 후 이탈842, 미도달·인식 접촉 없음1,468, 접촉 있으나 최대 이동≤5mm1,447, 최종 목표방향 과이동83, 최종 횡편차>30mm2,074, 최종 목표방향 이동 부족1,803, 나머지 복합 오차798이다. 최종 along/cross는 초기 anchor→goal 방향으로 투영했으며 최종 오차와의 일치도 검사했다.

이들은 물리적 근본 원인 확정이 아닌 사후 관측 패턴이다. 최근3step 중2개 이상의 valid contact로 인식되므로 contact_steps=0은 실제 접촉 전무의 증명이 아니다. 저이동5mm는 분석 기준이며2/5/10mm 민감도를 함께 저장했다. 손목 막힘·마찰·부족한 힘·특정 형상 간섭은 로그만으로 단정하지 않았다. 통계는 실패 포함이며 분산은 모분산mm²다. 반복 geometry cluster의 독립성을 가정한 유의성 주장은 하지 않았다.

## 산출물·검증

- [분석 보고서](../../../../outputs/v6_unseen_failure_analysis_20261210/analysis_report.md)
- [물체별 종료 결과](../../../../outputs/v6_unseen_failure_analysis_20261210/outcomes_by_shape.csv)
- [물체×장애물 수별 종료 결과](../../../../outputs/v6_unseen_failure_analysis_20261210/outcomes_by_shape_count.csv)
- [52,000행 에피소드 진단](../../../../outputs/v6_unseen_failure_analysis_20261210/episode_diagnostics.csv)
- [Timeout 관측 패턴](../../../../outputs/v6_unseen_failure_analysis_20261210/timeout_patterns.csv)
- [종료 flag 원 집계](../../../../outputs/v6_unseen_failure_analysis_20261210/termination_flags_nonexclusive.csv)
- [동시 종료 조합](../../../../outputs/v6_unseen_failure_analysis_20261210/termination_combinations.csv)
- [오차 구간별 실패](../../../../outputs/v6_unseen_failure_analysis_20261210/failure_error_bins.csv)
- [저이동 문턱 민감도](../../../../outputs/v6_unseen_failure_analysis_20261210/low_motion_threshold_sensitivity.csv)
- [대표 사례 ID](../../../../outputs/v6_unseen_failure_analysis_20261210/representative_cases.csv)
- [정의·원본 해시](../../../../outputs/v6_unseen_failure_analysis_20261210/definitions_and_validation.json)
- [전체 데이터 ZIP](../../../../outputs/v6_unseen_failure_analysis_20261210/failure_analysis_data.zip)
- [독립 검증](../../../../outputs/v6_unseen_failure_analysis_20261210/verification.json)

검증은65,000개 입력 분류·원본 데이터셋 ID 고유성·물체별 장애물52cell 수량·성공 flag/오차/물리 실패 부재·10초 deadline·최소 오차와 ever_goal·최종 투영 오차를 확인했다. 결과52,000행을 원 CSV와 다시 join해 flag·물체·성공·오차 전부 대조했고 exact outcome 전체 합과 timeout8515패턴 합, 중복3건을 조정한 종료 합을 재대조했다. 원본 입력 SHA 보존·보고서 링크·ZIP CRC 검사를 통과했다. 누락된 물체별 terminal predicate와 힘/관절 시계열이 필요한 인과 진단은 미검증으로 명시했다.


## ?? ??: ?? ??? timeout ?? ???

???? ?? ?? ?? ??? ???? ??? ????. ?? ?? ? ???? ???? ?? ?? ?? ????? ?? ?? ???100% ?? ?? ???, ??? timeout ?? ??? ??? ??? ????? ????. ?? ? ??(??8??????????L???????4???)? ? ???? ???? Times New Roman, ?? ?? ??? ?/??? ????.

?? ??? ??? ? ?? ?? ?????? ?????/?????timeout ????? ??4??? ??100%?. ?? ??+??3?? ??/????? ? ?? ???? TCP0?? ???? ????. ?? ??? ?? ??/????1.55%? ?? ?? ?? ??? ????. ??? ??? ? ??? timeout ????7? ?? ??? ??100%?. ?? ???? ????? ??? ???/?? ??/?? ?? ??/???/?? ? ??/?? ????/??? ???. ?? ????? ?? ???? ???? ???.

- [?? ?? PNG](../../../../outputs/v6_unseen_failure_analysis_20261210/figures/termination_outcomes.png) ? [PDF](../../../../outputs/v6_unseen_failure_analysis_20261210/figures/termination_outcomes.pdf) ? [SVG](../../../../outputs/v6_unseen_failure_analysis_20261210/figures/termination_outcomes.svg)
- [Timeout ?? PNG](../../../../outputs/v6_unseen_failure_analysis_20261210/figures/timeout_failure_patterns.png) ? [PDF](../../../../outputs/v6_unseen_failure_analysis_20261210/figures/timeout_failure_patterns.pdf) ? [SVG](../../../../outputs/v6_unseen_failure_analysis_20261210/figures/timeout_failure_patterns.svg)
- [????? CSV??? ?? ZIP](../../../../outputs/v6_unseen_failure_analysis_20261210/figures/failure_mode_figures.zip)
- [?? ????](../../../../outputs/v6_unseen_failure_analysis_20261210/plot_failure_modes.py)
- [?? ??](../../../../outputs/v6_unseen_failure_analysis_20261210/figures/plot_metadata.json) ? [??](../../../../outputs/v6_unseen_failure_analysis_20261210/figures/verification.json)

??: ?? ??24? ?? ?? ???42? cell? ? ?? CSV? ?? ??, ?? ?/??100% ?, ?? SHA ??, ZIP CRC ??. ?? PNG2?? ?? ?? ??/?????????1.55 ??? ??? ?? ??? ????. PDF/SVG? ?? figure ???? ?? ?? ??? ??? ?? ???. ? ??/???/ZIP? ???? figures ??? ? ??? ????. ?? ??????? ?? ?? ??? ??.
