# 우회 접근 Case1의 물병 OBB 관측만 제거한 녹화

## 요청과 변경 범위

사용자는 직전 장애물 우회 접근3개 사례 중 첫 번째 배치에서, 바로 옆 회피 대상 물병만 장애물 관측에서 제거한 영상을 요청했다. 기존 두 시점 녹화 방식을 유지했다.

참조는 `videos/2026-12-10/v6_avoidance_demos/case_01`이며 원시 후보4다. 같은 V6 model37100, 조작 대상 cracker box 물리 ID9, 목표 및 초기 물리·제어 상태를 복원했다. 물병의 물리 ID는8이다. 물병의 시각적 렌더링·충돌·마찰·질량·활성 상태를 유지하고 정책 입력의 장애물 OBB 한 항목만 제거했다. 첫 사례를 다른 배치로 교체하거나 성공 후보를 다시 탐색하지 않았다.

학습 패키지·정책·학습 로그·원래 영상은 수정하지 않았다. 새 평가 스크립트만 기존 demonstration runtime을 재사용한다. 기존 사례와 동일한 목표 범위/경로 사전 검사 예외와 native 물리 실패 판정·30mm/1초 도달 유지·정지·10초 상한을 사용한다.

## 정확한 관측 개입

정책의 `obstacles` 입력은16개 OBB×11값=176D다. 한 OBB는 valid flag, 위치3개, 크기3개, 회전4개 값으로 구성된다. `_obb_sources`의 실제 물리 ID로 대응한 결과 유효 항목은 [0,4,8,12]이고, 물병은0기준 행2였다.

매 정책 호출 직전에 행2의11값을 모두0으로 만들었다. 원래 valid prefix [1,1,1,1]은 [1,1,0,1]로 바뀐다. 다른 항목을 앞으로 당기거나 순서를 바꾸지 않는다. `ProfFinalObstacleEncoder.forward`는 valid flag가0인 행 전체를0으로 처리하므로 이 항목의 좌표·크기·회전 정보는 encoder에 들어가지 않는다. 대상 OBB·나머지 장애물 OBB·정책108D의 관절/손/목표/촉각/F/T 입력은 해당 시점의 원래 값 그대로 전달한다. 환경의 clean `_obb_valid`, 물체 활성 mask, reward/종료 판정은 변경하지 않는다.

첫 정책 입력은 기존 파일의 관측·센서 잡음 샘플을 재사용해 물병 외 입력을 bitwise 동일하게 맞췄다. 원래 EEF 기준 OBB로 초기 noisy world snapshot을 복원해 이후에는 같은 world OBB를 현재 EEF 기준으로 정상 변환한다. 시각 snapshot은 호출 내 고정되며, 이후 촉각·F/T 센서는 실제 새 실행에서 정상 갱신된다. 첫 입력 재사용은 원래 첫 관측을 재현하기 위한 것이며, 미래 관측이나 물리 상태를 정책에 추가하지 않는다.

초기 로봇 root·관절 위치/속도·action/previous_action은 참조와 정확히 같았다. 물체/선반 상태 버퍼의 최대 차이는2.3842e-7 이하, 복원한 시각 관측의 최대 차이는2.3842e-7 이하였다. 원 관측으로 계산한 첫 행동은 기존 첫 행동과 정확히 일치했다. 물병을 제외한 최초 입력도 bitwise 동일했고, 이후134개 모든 입력에서 물병 행만0이고 다른 행은 개입 전 입력과 정확히 같은 것을 독립 검증했다.

## 실행 결과

| 지표 | 기존 Case1 | 물병 OBB만 제외 |
| --- | --- | --- |
| 밀기 성공 | 성공 | 성공 |
| 최종 XY 오차 mm | 14.56 | 15.77 |
| 물병 최대 XY 이동 mm | 5.95 | 0.0815 |
| 물병 접근 중 최대 XY 이동 mm | 5.95 | 0.0809 |
| 접근 EEF 직선 대비 최대 이탈 mm | 97.97 | 97.83 |
| 대상 최대 XY 이동 mm | 110.20 | 110.58 |
| 최초 대상5mm 이동까지 s | 1.28 | 1.28 |
| 정책 step | 134 | 134 |

이번 단일 실행에서는 물병 OBB를 제외해도 돌아가는 접근 형태가 유지됐다. 물병 관측을 제거한 첫 행동도 기존과 정확히 같았고, 전체 동일 tick에서 EEF 위치 차이의 최댓값은11.45mm였다. 따라서 이 사례의 큰 접근 곡선만으로 해당 물병의 시각 OBB가 우회의 원인이라고 단정하지 않는다. 하나의 paired 사례이며 반복 성능이나 전 장애물 조건의 인과적 효과를 추정한 실험은 아니다. 재실행의 물리 변동도 구분해야 한다.

## 영상과 재사용 자료

한 simulator 실행에서 정책 수행1회와 saved pose 렌더링을 완료했다. 물리 동작2.68초, 결과 정지 패널1초를 포함해 시점별93프레임·25fps다. Top Down/High Angle 원본은각720×480이며 동일 물리 궤적의 두 시점 합본은1440×544다. 물병은 실제 영상에 계속 보이고, 합본 헤더는 bottle OBB omitted 상태를 표시한다.

- [두 시점 합본 MP4](../../../../videos/2026-12-10/v6_avoidance_bottle_obb_removed/case_01_bottle_hidden/two_views.mp4)
- [Top Down MP4](../../../../videos/2026-12-10/v6_avoidance_bottle_obb_removed/case_01_bottle_hidden/top_down.mp4)
- [High Angle MP4](../../../../videos/2026-12-10/v6_avoidance_bottle_obb_removed/case_01_bottle_hidden/high_angle.mp4)
- [뷰 선택·기존 사례 비교](../../../../videos/2026-12-10/v6_avoidance_bottle_obb_removed/index.html)
- [조건 비교 CSV](../../../../videos/2026-12-10/v6_avoidance_bottle_obb_removed/comparison.csv)
- [궤적·정책 OBB 입력 CSV](../../../../videos/2026-12-10/v6_avoidance_bottle_obb_removed/case_01_bottle_hidden/trajectory.csv)
- [영상·원시 trace·초기 입력·실행 로그 ZIP](../../../../videos/2026-12-10/v6_avoidance_bottle_obb_removed/video_and_logs.zip)
- [평가 스크립트](../../../../outputs/v6_avoidance_bottle_obb_removed_20261210/run.py)
- [입력 개입 감사](../../../../outputs/v6_avoidance_bottle_obb_removed_20261210/input_intervention.json)
- [독립 검증](../../../../outputs/v6_avoidance_bottle_obb_removed_20261210/independent_verification.json)

전체134개 actor 입력의 마스킹·다른 항목 보존·물병 물리 활성, checkpoint 및 원본591개 소스/참조15개 파일 SHA 보존을 확인했다. 원본2개와 합본1개의 총279프레임을 모두 decode하고 해상도/fps/프레임 수를 대조했다. 초기·접근·밀기 완료 장면의 두 시점 contact sheet를 직접 보아 물병의 실재와 실제 밀기 완료를 확인했다. ZIP CRC도 통과했다. 문서2개 수식 검사와 내부 링크393개 검사는 오류0이었으며, 양 저장소 diff check는 기존 CRLF 경고 외 오류가 없었다. simulator와 검증 프로세스도 정상 종료했다.


## ?? ?? ?? ??

?? ?? ? ??? ???? ??? ?? ?? ?? ????, ?? model37100? ??? ??? ?? ??? ??? ??? ??? ???? ??0?? ??? ? ??? ?? ?? actor ?? ???0???.3?? ?? ?????? ?? ?? ?? ??? ???? ???. ? ??? ?? ??? ??? ?? ??? ?? ??? ?? ??? ???? ???. [?? ?????/?? ?????](2026-12-10_v6_obstacle_obb_counterfactual_search.md)? ????.
