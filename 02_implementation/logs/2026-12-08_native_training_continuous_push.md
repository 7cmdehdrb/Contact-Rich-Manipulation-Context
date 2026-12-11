# 원래 학습 스폰 배치에서 연속 2·3·4회 밀기 재평가

> 사용자 추가 정정에 따른 현재 결과는 [좌우로 벌려 뒤 물체를 드러내는 연속 시나리오](2026-12-08_reveal_alternating_continuous_push.md)다. 이 문서의 임의 방향 계획은 해당 요구를 충족하지 않은 이전 실험이다.

2026-12-08 사용자는 이전 결과 페이지의 격자 배치가 의도가 아니며, 정책의 학습 배치에서 여러 번 밀기가 가능한 시나리오를 찾아 다시 평가·녹화하라고 정정했다. 이전 격자 실험은 이 요구를 충족하지 않은 별도 기록으로 남긴다.

## 변경 의도와 적용 범위

이전 실행기는 물체 종류·scale·yaw·XY와 손 초기 영역을 직접 지정했다. 새 실행기는 GoalSpawn-v6 native cfg/events/reset으로 생성한 배치와 손 상태를 그대로 사용한다. 등록 환경·학습 소스·학습 로그·체크포인트는 변경하지 않았다. outputs 전용 실행기와 연속 lifecycle, 검증·영상 도구를 추가했다. 기존 결과 링크는 새 결과로 이동하며 기존 HTML은 grid_index_archived.html로 보존했다.

- [실행기](../../../../outputs/native_multi_push_2026_12_08/run.py) · [연속 runtime](../../../../outputs/native_multi_push_2026_12_08/native_runtime.py) · [native reset 대조 기준](../../../../outputs/native_multi_push_2026_12_08/replay_contract.py).
- [원래 배치와 고정 시나리오](../../../../outputs/native_multi_push_2026_12_08/scenarios.json) · [후보 선정 기록](../../../../outputs/native_multi_push_2026_12_08/selection_audit.json).
- [새 영상·비교 페이지](../../../../videos/2026-12-08/continuous_push_native_training/index.html) · [이전 격자 페이지 보관](../../../../videos/2026-12-08/continuous_push_comparison/grid_index_archived.html).

## 배치 선정과 분포

물리 환경과 스폰 분포는 inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6다. startup seed280812로 원래 무작위 17-body pool을 생성하고, native reset seed281000부터 순서대로 후보를 뽑았다. 별도의 배치 sampler, 위치 변경, 종류/크기/yaw 고정, 손 영역 변경을 적용하지 않았다. 같은 물리 배치에서 Final-v0 model12850과 GoalSpawn-v6 model17200의 가중치를 각각 평가했다. 두 체크포인트는 사용자가 지정한 run의 최신 iteration이며, 과거 전체 iteration을 탐색하지 않았다.

후보 18개 중 9개를 정책 실행 전에 고정했다. 제외 사유는 {'insufficient_objects': 5, 'no_geometric_chain': 4}다. 정책 성공/실패를 보고 장면을 바꾸지 않았다. 4회, 3회, 2회 순서로 각3개의 구조 조건 충족 장면을 채운 뒤 비교는 2→3→4회 순서로 실행했다. 장면별 활성 물체 수는 4, 5, 4, 7, 6, 4, 6, 6, 7개이며 8종이 모두 포함된다.

첫 대상은 native slot0이며 원래 목표와 관측을 그대로 유지한다. 후속 대상은 같은 장면의 서로 다른 활성 물체다. 원래 cooked bounds와 실제 yaw로 중심 offset 및 외접원을 계산한다. 후속 시작 중심은 X±(20cm−반경), Y±35cm, 목표 중심은 X±(20cm−반경), Y±(50cm−반경), root 이동 거리는 5–15cm로 제한한다. 목표는 native sample_wide_goals의 분포에서 추출하고 기하 조건을 만족하는 후보를 고정한다. 추가 격자 영역은 없다.

계획상 앞 물체가 지정 목표까지 이동했다고 놓고, 각 후속 대상의 native 가시성(최소 폭2cm/비율20%) 및 원형 swept 경로를 검사한다. sweep는 대상 외접원+장애물 외접원+5mm, 선반 정면 접근은 native의 반 장애물 반경 예약 규칙+5mm를 적용한다. 이 검사는 물체 경로·접근 공간의 구조 조건이며, 로봇 전체의 연속 IK/손 충돌 회피 경로 존재를 증명하지 않는다. 실제 조작으로 물체가 회전하거나 다른 물체를 건드린 결과는 그대로 평가한다.

이 배치들은 학습 환경의 원래 스폰 규칙으로 생성한 표본이다. 학습 중 실제로 방문했던 과거 episode를 복원한 것이라고 주장하지 않는다. Final-v0는 고정 target yaw와 5–10cm 거리 등 원래 reset 분포가 다르므로, 이번 값은 공통 V6 배치에서의 비교다. 두 환경의 고유 분포 각각의 성능 비교나 공통 support만의 비교로 해석하지 않는다.

## 연속 호출과 보존

단계 사이에 물체·손·관절·action/previous action·제어기 tensor를 bitwise 보존한다. 실제 현재 배치를 관측해 대상/목표와 시각 OBB snapshot만 갱신하며 손을 원래 시작 위치로 돌리지 않는다. 첫 시각 snapshot은 native reset 값을 유지한다. 정책은 feedforward이며 매0.02초 실행된다. 여기서 새 호출은 대상·목표·시각 snapshot의 단계 갱신이다. 호출 내 시각 관측은 계속 고정하고 촉각/F/T는 native 방식으로 업데이트한다.

기존 전환 규칙인 목표3cm 미만 최초 진입 후1초, 오차5cm 미만·선속도≤2cm/s·각속도≤0.25rad/s 연속3초, 또는10초 제한을 유지했다. 종료 순간 XY≤3cm이고 물리 실패가 없으면 성공이다. timeout 실패도 다음 단계로 진행한다. 넘어짐/선반/TCP 속도 실패, 후속 대상 관측 불가 또는 현재 상태 기준 native 후속 목표 범위 이탈은 중단하며 미실행 단계는 성공0으로 집계한다. 후속 목표를 다시 뽑아 실패를 회피하지 않는다.

비연속적인 native 물리 slot을 순서대로 선택하므로, 출력 전용 contact helper의 capture를 sequence_stage가 아닌 실제 sequence_slots[stage]로 지정했다. 이로써 접촉 sensor와 대상 COM이 같은 물체를 가리킨다. 학습 패키지의 원본 helper는 수정하지 않았다. native rewards 설정은 유지했으나 slot0을 전제한 일부 obstacle reward telemetry는 연속 단계 성능 지표로 사용하지 않는다. actor 입력과 XY/물리 실패 판정으로 평가했다.

## 도구 보완과 재실행

선정 중 7차원 목표 명령에서 위치3차원만 분리하도록 수정했다. 첫 실행 뒤 native reset이 inference-mode tensor를 갱신하는 문제를 수정해 전체 평가를 같은 inference context에서 실행했다. 이어서 native reset이 OSC의 Jacobian/질량/EE pose/속도 등 임시 캐시를 지우지 않는 것을 확인했다. 해당 캐시는 process_actions/apply_actions/set_command/compute에서 사용 전에 덮어쓰며, replay_contract.py에 명시한 항목만 초기 동일성 판정에서 분리하고 차이를 원자료로 보존했다. 캐시·물리 상태를 수동으로 복원하거나 수정하지 않았다. 그 외 물리·제어·관측·goal/active/bounds를 대조했다. 단계 전환에서는 임시 캐시까지 포함해 모든 tensor의 exact 보존을 계속 검사했다.

완료된 영상은 재실행하지 않고 --resume으로 나머지를 수행했다. 후보9개와 목표는 도구 보완 전 고정된 scenarios.json을 유지했다. 각 시도의 run.log/run_retry.log/run_fixed.log/resume.log/resume2.log와 failure.txt는 보존한다. 중단된 초기화·진단 시도는 별도의 성공 표본으로 집계하지 않는다.

## 최종 결과

| 연속 횟수 | Final-v0 전체 성공 | V6 전체 성공 | Final-v0 단계 성공 | V6 단계 성공 |
| --- | --- | --- | --- | --- |
| 2 | 0/3 | 0/3 | 3/6 | 3/6 |
| 3 | 0/3 | 0/3 | 2/9 | 3/9 |
| 4 | 0/3 | 0/3 | 1/12 | 5/12 |

선택 체크포인트는 goalspawn_v6다. 전체 연속 성공 수, 성공 단계 수, 실행 단계 평균오차 순서로 선택했다.

- final_v0: 전체 성공0/9, 단계 성공6/27, 실행21/27, 실행 단계 평균오차6.8440cm. 첫 호출 성공5/9, 후속 호출 성공1/18.
- goalspawn_v6: 전체 성공0/9, 단계 성공11/27, 실행24/27, 실행 단계 평균오차5.1940cm. 첫 호출 성공8/9, 후속 호출 성공3/18.

평균오차에는 미실행 단계가 없으므로 전체27단계 평균으로 해석하지 않는다. 작은 구조 조건부 시나리오9개의 결과이며 학습 분포 전체 성공률 추정이 아니다.

## 최종 대조·검증·산출물

두 정책의 9쌍 초기 상태에서 물리/지속 제어/정책 관측의 exact 여부는 True다. 모든 실행에서 물리 reset0과 성공한 단계 전환의 모든 물리/제어 tensor exact 보존을 확인했다. 활성 패키지 Python 590개와 두 체크포인트의 SHA256을 대조했다. cfg의 events/actions/observations/rewards는 원래 값과 동일함을 실행 중 확인했다.

사선+상단 원본 각각800×450, 합성1600×530,25fps다. 표시 전용으로 현재 대상의 cooked OBB와 고정3cm 목표 원을 상단 영상에 투영했다. 이 표시는 관측·물리 환경에 입력되지 않는다. 두 정책18개 모두 원시 두 시점 및 합성 영상, trace·metadata를 보관하고 선택 정책9개와 횟수별3개 모음을 제공한다.

영상 57개를 끝까지 디코딩하여 프레임 수·fps·해상도 및 빈 화면 여부를 확인했다. 저장 trace에서 18개 실행의 전환 clock·성공·단계 내 목표 불변을 독립 재계산했고 HTML local link 62개를 검사했다.

- [모든 비교 결과](../../../../videos/2026-12-08/continuous_push_native_training/comparison.json) · [54개 요청 단계 CSV](../../../../videos/2026-12-08/continuous_push_native_training/stage_results.csv).
- [영상·초기상태 검증](../../../../videos/2026-12-08/continuous_push_native_training/verification.json) · [clock/성공 독립 검증](../../../../videos/2026-12-08/continuous_push_native_training/independent_validation.json).

미검증 범위: 과거 전체 iteration 탐색, 학습 중 실제 방문 episode 여부, 각 정책의 고유 분포 성능, 다른 asset startup seed 반복·신뢰구간, 로봇 전체 경로의 수학적 가용성, 실물 수행·재학습. 기존 사용자 변경·서브모듈 HEAD·logs/rsl_rl은 보존했다.

최종 후처리에서 reset 후 남은 task frame/desired pose 캐시 차이도 확인했다. native pose_rel process_actions와 set_command가 첫 물리 적용 전에 이 값들을 새 관절 상태와 action으로 덮어쓰는 것을 소스로 대조해, 임시 캐시 목록에 명시했다. 물리·지속 제어·정책 입력의 9쌍 exact 결과는 변하지 않았다. 후처리만 다시 수행했으며 시뮬레이션·장면·목표·실패 결과를 수정하지 않았다. 두 체크포인트 hash는 앞선 격자 실험 전에 고정했던 hash와도 일치했다.

변경 Markdown3개의 수식 검사와 외부 workspace를 포함한 문서 링크 검사를 통과했다. git diff --check도 통과했으며 기존 v5_failure_analysis 문서의 CRLF 경고만 남았다. 영상 표시의 실제 프레임을 확인했으며 HTML 페이지는 local link 검사까지 수행했다.
