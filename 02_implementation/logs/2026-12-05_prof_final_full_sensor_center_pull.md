# 전체 센서 Final-v0 중앙 고정 Pull 평가 작업 기록

## 요청과 범위

사용자는 `logs/TEMP/2026-12-04/inspire_sweep_prof_final_v0`의 정책도 같은 중앙 고정 평가를 수행하여 Pull이 약한지 확인하도록 요청했다. 최신 checkpoint는 `2026-12-03_22-39-44/model_12850.pt`다. 앞선 모델 audit의 hash와 경로를 재확인했다.

환경·보상·관측·PPO·모델은 변경하지 않는다. `outputs/goal_spawn_center_full_sensor`에 실행기·집계기와 원시 결과/그림을 추가했다. 평가기는 앞서 검증한 `--center-grid`를 그대로 사용한다. F/T와Tactile 직접 관측을 모두 사용하는108D+장애물176D 입력 모델이다.

## 방법과 대조

타겟 전체 물리 OBB 중심 shelf XY=(0,0),8방향×7/10/15cm, seed1711/1912×384clone로768개 첫 native episode를 추가 실행한다. 목표점당32회이며 형상 안전 경계를 넘는 행은 placeholder만 실행하고 집계에서 제외한다. 성공은10초 종료 시 실제 목표 XY 오차≤3cm이고 조기 물리 실패가 없는 경우다.

Pull 비교에는 공통 학습 거리7·10cm의6시 목표64회를 사용하고 나머지7방향448회와 비교한다. 기존 woFT-v0/woFT-Tactile-v0의 원시 결과를 재사용하되, seed별 초기 OBB/손/목표/관절 및 장애물 관측 exact 일치를 확인한다. 전체 센서 모델의12850iteration과 다른 모델7100/11600iteration은 다르므로 F/T 센서의 순수 인과 효과로 해석하지 않는다.

## 산출물과 검증

[보고서·목표별 그림](../experiments/2026-12-05_prof_final_full_sensor_center_pull.md) · [실제 집계/95% 구간/paired 결과](../../../../outputs/goal_spawn_center_full_sensor/summary.json) · [실행 목록](../../../../outputs/goal_spawn_center_full_sensor/matrix.log).

실제 episode의 성공 조건·분모·중앙/목표 좌표를 검사하고 생산 코드345개와 원본 모델 SHA256를 대조한다. 보고서의 수식/링크·두 저장소 diff와 실제 PNG 렌더를 확인한다. 새 학습·여러 학습 seed·장기 수렴·힘 방향 원인 분리는 수행하지 않는다.

## 최종 결과

두 process/768개 첫episode를 완료했고 형상 경계 제외74개를 뺀 전체 성공은491/694(70.7%)다. 공통7/10cm 성공은386/512(75.4%), Pull18/64(28.1%)·나머지7방향368/448(82.1%)였다. Pull7cm15/32(46.9%),10cm3/32(9.4%)로 전체 센서 모델에서도 약했다. Pull 접촉64/64·도중 목표 영역 도달21/64·조기 물리 실패3/64, 종료 XY 오차 중앙값4.11cm다.

기존 두 v0 정책과4쌍의 초기 OBB/손/목표/관절·장애물 관측 exact 일치를 확인했다. 추가 원시 데이터에서8방향×각64개 공통 거리의 종료 success flag를 독립 재집계했다. [독립 검사 요약](../../../../outputs/goal_spawn_center_full_sensor/verification.json)에 결과를 보존했다. 두 PNG 렌더에서 label·성공 횟수·CI·N/A·색 범례를 확인했다. 변경3문서 수식/링크 및 두 저장소 diff 검사를 수행했다.
