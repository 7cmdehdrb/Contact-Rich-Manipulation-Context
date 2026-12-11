# 좌우로 벌려 뒤 물체를 드러내고 이어 미는 연속 시나리오

2026-12-08 사용자 정정: 정책은 좌우로 헤치는 구조이며 좌→우→좌→우로 반복해야 한다. 앞 물체를 밀어 뒤에 있는 물체를 찾아 더 밀어내는 구조를 원하고, 필요하면 같은 물체를 같은 방향으로 연속 두 번 미는 것도 허용한다고 추가했다. 이전의 임의 방향 시나리오는 이 요구를 충족하지 않은 별도 실험으로 보존한다.

## 변경 전후와 보존

이전 outputs/native_multi_push_2026_12_08는 임의 목표 방향과 서로 다른 대상만 고려했다. 방향 교대만 추가하던 중 사용자의 가림 해소 설명을 받아 outputs/alternating_native_push_2026_12_08의 후보 선정을 정책 실행 전에 중단했다. 새 outputs/reveal_alternating_push_2026_12_08는 좌우 벌리기·뒤 물체 가시성 증가·앞 물체 제거의 반사실 검증·동일 물체 반복 호출 허용을 추가한다. 활성 학습 패키지와 등록 환경, 모델, 학습 로그는 수정하지 않았다.

- [실행기](../../../../outputs/reveal_alternating_push_2026_12_08/run.py) · [연속 runtime](../../../../outputs/reveal_alternating_push_2026_12_08/native_runtime.py).
- [좌우 규칙](../../../../outputs/reveal_alternating_push_2026_12_08/direction_rule.py) · [가림 측정](../../../../outputs/reveal_alternating_push_2026_12_08/reveal_geometry.py) · [고정 계획](../../../../outputs/reveal_alternating_push_2026_12_08/scenarios.json).
- [새 영상·전후 가시성·비교](../../../../videos/2026-12-08/continuous_push_reveal_alternating/index.html) · [후보 선정 기록](../../../../videos/2026-12-08/continuous_push_reveal_alternating/selection_audit.json).

## 배치와 구조 조건

GoalSpawn-v6 native reset의 물체 종류·크기·yaw·XY·활성 수·손 시작 상태·첫 목표를 보존했다. startup seed280812의 native 17-body pool을 사용한다. 로봇이 선반을 보는 기준으로 왼쪽은 −Y, 오른쪽은 +Y이며, 물체의 절대 Y 부호를 양분하는 조건은 적용하지 않는다. 원래 배치의 국소 가림을 좌우로 치우는 구조다. 순서는 기본 LEFT→RIGHT→LEFT→RIGHT이고 앞뒤 성분은 좌우 축의 ±15° 이내로 제한한다. 새 대상을 고르면 반대 방향으로 전환하고, 같은 대상·같은 방향의 연속 두 번 호출을 계획 탐색의 예외로 허용한다. 반복은 연속일 때만, 한 시나리오에서 최대 한 번 허용한다.

후속 목표는 native sample_wide_goals에서 뽑아 v6의 5–15cm 거리, 시작 중심 Y±35cm와 X 외접원 경계, 목표 전체 외접원 선반 경계를 유지한다. 물체를 정해진 좌표에 옮기거나 손을 유리한 위치로 바꾸지 않았다. 초기 원래 native 목표가 LEFT 벌리기를 만족하는 후보만 사용했다.

native sampler의 첫 명령을 독립 shallow copy와 별도 generator로 먼저 계산해 방향/물체 수가 맞지 않는 seed를 제외한다. 실제 환경의 RNG나 layout target_yaw는 변경하지 않는다. 통과한 seed는 원래 raw.reset(seed) 전체를 실행하고 최종 실제 배치·목표를 다시 검사한다. native IK나 packing에서 명령이 재추출되면 최종 결과가 조건을 만족하는지로 판단한다. 이 사전 검사는 후보 생성 속도만 개선하며 정책 성공을 기준으로 하지 않는다.

독립 명령 후보 7814개, 실제 native reset 342개에서 9개 시나리오를 정책 실행 전에 고정했다. 제외 사유는 {'independent_native_command_not_left_outward': 7399, 'no_outward_reveal_chain': 132, 'independent_native_requested_count_too_small': 73, 'native_first_goal_not_left_outward': 98, 'no_initial_rear_occlusion': 103}다. 각2·3·4회 계획을3개씩 구성했고, 결과에 따른 장면/목표 교체는 하지 않았다.

각 시나리오에는 앞 물체의 계획상 이동 이후 뒤쪽의 다른 물체를 이어서 미는 단계가 최소 하나 있다. 학습의 CPU 정면 OBB observer를 그대로 사용해 가장 넓은 유효 fragment의 폭을 측정한다. 이 폭이 초기보다 2cm 이상이면서 전체 정면 투영 폭의20% 이상 증가해야 한다. 해당 앞 물체를 처음 위치로 되돌려 놓는 기하 반사실 계산에서 후방 대상의 가시 폭이 다시1.5cm 이상 줄고, 앞 물체의 초기 X가 대상보다2cm 이상 앞에 있어야 제거 원인으로 기록한다. 실제 물리 배치를 되돌리는 동작은 수행하지 않는다. 초기 유효 fragment가0인 경우는 native 관측 불가이며, 실제 완전 가림과 최소 폭 미달을 구분해 증명한 값은 아니다.

대상은 자기 차례 전에 native observer로 관측 가능해야 하고, 대상 외접원+장애물 외접원+5mm swept 경로, native 정면 접근 예약(대상 반경+장애물 반경 절반+5mm)을 만족해야 한다. 앞 단계 물체는 계획 목표로 이동했다고 놓고 검사한다. 이는 물체 경로·접근 공간 조건이며 로봇 전체의 연속 IK 경로 존재를 증명한 것은 아니다.

| 계획 | seed | 방향 순서 | 동일 물체 반복 | 새로 드러날 뒤 물체 |
| --- | --- | --- | --- | --- |
| push2_1 | 290220 | LEFT→RIGHT | False | 2단계 slot8 0.00→5.15cm |
| push2_2 | 290295 | LEFT→RIGHT | False | 2단계 slot4 5.12→10.03cm |
| push2_3 | 290813 | LEFT→RIGHT | False | 2단계 slot7 0.00→8.02cm |
| push3_1 | 286281 | LEFT→RIGHT→LEFT | False | 3단계 slot8 0.00→7.65cm |
| push3_2 | 290089 | LEFT→RIGHT→LEFT | False | 3단계 slot14 3.38→11.01cm |
| push3_3 | 290096 | LEFT→RIGHT→LEFT | False | 3단계 slot3 8.78→14.00cm |
| push4_1 | 283307 | LEFT→RIGHT→LEFT→RIGHT | False | 4단계 slot2 5.89→12.06cm |
| push4_2 | 284109 | LEFT→RIGHT→LEFT→RIGHT | False | 3단계 slot4 6.14→9.36cm |
| push4_3 | 284784 | LEFT→RIGHT→LEFT→RIGHT | False | 3단계 slot12 0.00→9.11cm |

최종 계획의 동일 물체 반복 사용은 0/9개다. 허용 옵션과 실제 선정·실행된 범위를 구분한다.

## 실제 호출·실패·비교 기준

첫 시각 관측과 첫 목표는 native reset 값을 유지한다. 매 호출은 feedforward 정책을50Hz로 실행하고, 호출 내 시각 OBB snapshot은 고정하며 촉각/F/T를 갱신한다. 전환 시 손·물체·관절·action history·controller tensor를 보존하고 관측/대상/목표만 갱신한다. 동일 물체를 반복할 때도 현재 위치에서 새 고정 목표를 사용하며 물리 reset은 하지 않는다.

실제 다음 대상이 뒤 물체로 계획된 단계에서는 현재 정면 가시 폭 증가를 다시 검사한다. 앞 물체를 충분히 밀지 못해 노출이 부족하면 rear_not_revealed로 중단한다. native 관측 불가, 실제 목표의 좌우 방향/거리/경계 위반, 물리 실패도 별도 중단 사유다. 계획의 ±15°와 실제 전환의 방향 판정을 분리한다. 실제 전환은 해당 좌우 부호와 좌우 성분 우세(±45°)를 요구한다. 원래 고정 목표를 다시 뽑거나 장면을 복구하지 않는다.

전환은 기존 목표3cm 미만 최초 진입 후1초, 오차5cm 미만에서 선속도≤2cm/s·각속도≤0.25rad/s 연속3초, 또는10초 제한이다. 종료 순간 XY≤3cm이고 물리 실패가 없으면 단계 성공이다. 미실행 단계는 성공0으로 분모에 포함한다.

사용자가 지정한 두 run의 최신 Final-v0 model12850과 GoalSpawn-v6 model17200을 같은 V6 배치에서 비교했다. 이는 Final-v0 고유 native reset 분포의 성공률이나 과거 전체 checkpoint 탐색 결과가 아니다. 선택 순서는 전체 연속 성공 수, 성공 단계 수, 실행된 단계 평균오차다.

## 결과

| 횟수 | Final 전체 성공 | V6 전체 성공 | Final 단계 성공 | V6 단계 성공 |
| --- | --- | --- | --- | --- |
| 2 | 0/3 | 0/3 | 3/6 | 3/6 |
| 3 | 0/3 | 0/3 | 2/9 | 3/9 |
| 4 | 0/3 | 0/3 | 4/12 | 6/12 |

선택은 goalspawn_v6다.

- final_v0: 전체 성공0/9, 단계 성공9/27, 실행20/27, 실행 단계 평균오차5.2482cm. 실제 뒤 물체 노출 검사6/7 통과.
- goalspawn_v6: 전체 성공0/9, 단계 성공12/27, 실행22/27, 실행 단계 평균오차3.8277cm. 실제 뒤 물체 노출 검사6/6 통과.

첫 호출 성공은 Final5/9, V6 8/9이고 후속 호출 성공은 두 모델 모두4/18이다. 총 단계 성공 차이3개는 첫 호출 성공 수의 차이다. 이 비교만으로 후속 호출 능력이 개선됐다고 결론 내리지 않는다. 노출 검사 분모는 해당 단계에 도달해 검사한 횟수이며, 미도달 시나리오는 이 비율에 포함되지 않는다.

## 보존과 검증

초기9쌍 물리·지속 제어·정책 입력 exact 일치는 True다. 단계 사이 물리 reset0이며, 전환 전후 모든 물리/controller tensor가 bitwise 보존됐다. native reset이 지우지 않고 다음 action 전에 재계산하는 OSC 임시 캐시는 기존 replay_contract.py에서 분리해 대조한다. 비연속 physical slot과 동일 slot 반복의 contact sensor/COM을 실제 대상에 연결했다. native rewards 설정은 보존하되 slot0을 가정한 일부 obstacle reward telemetry는 성능 지표로 쓰지 않는다.

활성 패키지 Python 590개와 checkpoint hash를 대조했다. native events/actions/observations/rewards cfg의 변경0을 실행 중 검사했다. 원시 사선·상단800×450, 합성1600×530,25fps다. 영상 57개를 끝까지 디코딩했고, trace 18개에서 clock/성공/목표 불변과 계획 방향·가림 해소 구조를 재검산했다. HTML local link 62개를 검사했다. 표시 전용 목표 원/대상 OBB는 actor나 물리 입력에 포함되지 않는다.

합성 영상에는 마지막1초 결과 패널을 추가했다. delivery metadata의 annotated_delivery_video_frames는 원시 video_frames보다25프레임 많다. 실제 뒤 물체 진입에는 REAR 표시를 넣었다. 표시 프레임과 결과 패널을 실제 디코드 이미지로 확인했고 HTML은 local link 검사까지 수행했다.

- [비교 수치](../../../../videos/2026-12-08/continuous_push_reveal_alternating/comparison.json) · [요청54단계 CSV](../../../../videos/2026-12-08/continuous_push_reveal_alternating/stage_results.csv).
- [영상·초기상태 검증](../../../../videos/2026-12-08/continuous_push_reveal_alternating/verification.json) · [방향·가림·clock 검증](../../../../videos/2026-12-08/continuous_push_reveal_alternating/independent_validation.json).

후보 생성 보완을 위한 중단/재시작은 정책 평가 전이다. 초기 full reset 후보 검사는 selection_full_reset_attempt.json, 절대 Y 부호 조건을 추가했던 검사는 selection_absolute_side_attempt.json으로 보존했다. 방향 사전검사 속도를 보완하고 불필요한 절대 Y 양분 조건을 제거했으며, 이미 고정된 기하 후보는 유지했다. 초기 평가에서 실제 전환에도 계획의15°를 적용해 뒤 물체가2.8cm 이동한 뒤 여전히 왼쪽인18.5° 호출까지 막는 것을 확인했다. 실제 방향 판정을 좌우 부호·좌우 성분 우세로 보완하고, 해당 중단/진행 중 기록은 strict_actual_angle_attempt에 보존한 뒤 같은 seed·목표로 재실행했다. 이 분기에 걸리지 않은 완료 기록은 유지했다. 고정9개 장면·목표와 성공 판정은 바꾸지 않았다. 기존 영상 페이지는 보관본을 남기고 새 결과로 연결한다.

미검증 범위: 과거 실제 학습 방문 episode 여부, 학습 분포 전체 성공률·신뢰구간, 별도 asset startup seed 반복, 완전 시각 가림의3차원 광학 검증, 로봇 전체 경로 증명, 실물 수행·재학습. 현재 geometry/reference observer를 따른 구조 조건부 표본9개 비교다.

초기 tensor의 exact 일치와 전체 동역학 궤적의 bitwise 재현은 구분한다. 도구 재실행에서 같은 seed의 일부 종점·궤적 차이가 관찰됐고 원인은 진단하지 않았다. PhysX 내부 상태 전체는 감사하지 않았으며, 이번 단일 실행 수치로 통계적 우월성을 주장하지 않는다. 결과가 더 좋은 재실행을 골라 채택하지 않았다.

최종 문서 검증: 변경 Markdown3개 수식 검사 통과, 내부 링크355개·외부 workspace 링크40개 오류0, git diff --check 통과. 기존 v5_failure_analysis 문서의 CRLF 경고만 남았다. 두 checkpoint SHA256은 이전 실험 전에 고정한 값과도 일치한다. 기존 두 영상 페이지는 보관본을 유지한 채 현재 결과로 연결했다.
