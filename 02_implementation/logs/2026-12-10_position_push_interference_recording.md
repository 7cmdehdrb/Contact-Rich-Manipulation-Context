# Position 정책: 밀기 도중 옆 캔과 간섭하는 다른 사례

## 요청·선정 범위

사용자는 이전 접근 중 간섭 사례와 다른, 대상을 미는 도중 주변 물체와 간섭하는 비교 영상을 요청했다. 의도적 배치는 허용하되 너무 바로 옆에 두지 말라는 추가 지시를 적용했다. 기존 탐색의 저장 궤적을 먼저 검사해 추가 정책 탐색 없이 다른 배치인 batch4/env25를 선택했다. 이전 영상의 env47과 다르다.

정책은 `Inspire-Wrench-Refactor-Relative-v3` model8700이며 [이전 탐색 기록](2026-12-10_position_policy_observation_avoidance_recording.md)의 동일 체크포인트를 사용한다. physical slot13인 주변 캔의 Position 관측 행0만 제외하고 실제 물체·충돌·다른 입력은 유지한 원래 Full/제외 쌍이다. 새 결과 폴더에 별도로 기록했으며 기존 영상이나 원시 파일은 수정하지 않았다.

**이 사례는 기존에 저장된 단일 실행 쌍이다. 이전 추가 Full 재실행에서는 충돌이 발생하여 대비의 반복 재현성은 확보되지 않았다.** 이번 작업은 해당 원시 궤적에서 밀기 중 접촉 여부와 초기 간격을 확인하고 두 시점 영상을 출력한 것이며, 새 정책 실행이나 안정적 인과효과 검증으로 표시하지 않는다.

## 초기 간격·접촉 시점

초기 대상–캔 root XY 중심 거리는150.808mm다. 각 물체의 로컬 XY bounds를 둘러싸는 원의 반경 합을 빼도34.819mm가 남는다. 이는 보수적 형상 간 여유 추정이며 정확한 mesh 최단거리로 표시하지 않는다. 처음부터 물체끼리 붙어 있는 배치는 아니다.

두 실행 모두0.26초에 대상 XY 이동이10mm를 넘는다. 관측 제외 실행은0.50초, 대상이65.315mm 이동한 시점에 옆 캔–손 접촉 표본1.11888N이 기록된다. 따라서 대상 접근 중 최초 충돌을 단순히 밀기 중 간섭으로 표시한 사례와 구분된다. 대상이 계속 이동하는 동안 캔 접촉이 발생하며 두 시점 이미지에서 이를 확인했다.

| 항목 | Full | 캔 Position 행 제외 |
| --- | ---: | ---: |
| 대상 이동10mm 최초 초과 시점(s) | 0.26 | 0.26 |
| 옆 캔 최초 손 접촉(s) | 없음 | 0.50 |
| 위 접촉 시 대상 이동(mm) | 해당 없음 | 65.315 |
| 캔–손 최대 표본 normal load(N) | 0 | 1.11888 |
| 1초 시점 캔 XY 이동(mm) | 0.01331 | 90.104 |
| 첫2초 캔 최대 XY 이동(mm) | 0.01331 | 256.325 |
| 2초 시점 대상 목표 XY오차(mm) | 24.873 | 35.709 |
| 최초 native 물리 실패(s) | 없음 | 2.24 |

접촉 하중은50Hz 제어 시점 마지막 물리 substep의 normal-force magnitude 합이며 마찰 포함 순합력이나 연속 시간 최대가 아니다.3초 끝의 XY오차는 Full23.461mm/제외35.693mm지만 원래10초 deadline의 종료 성공률 평가가 아니다. 제외 조건의2.24초 이후 궤적은 자동 reset 억제 상태의 실패 이후 기록이므로 성능 지표나 간섭 원인의 근거로 사용하지 않는다.

## 영상·재사용 로그

단일 simulator를 한 번 실행해 동일 geometry에서 저장 물리 pose를 두 카메라로 재생했다. 추가 정책 rollout이나 장면 조작으로 영상을 만들지 않았다. 분홍 원은 실제 주변 캔, 노란 원은 목표다. 좌측 Full/우측 관측 제외이며 각 열의 위는 Top Down, 아래는 High Angle이다.

- [권장: 밀기 구간0.5배속 비교](../../../../videos/2026-12-10/position_push_interference/comparison_push_slow.mp4)
- [동일 구간 정상 속도](../../../../videos/2026-12-10/position_push_interference/comparison_focus.mp4)
- [Full 두 시점 원본](../../../../videos/2026-12-10/position_push_interference/full/two_views.mp4)
- [Position 제외 두 시점 원본](../../../../videos/2026-12-10/position_push_interference/neighbor_hidden/two_views.mp4)
- [접촉 직후 비교 이미지](../../../../videos/2026-12-10/position_push_interference/contact_comparison.jpg)
- [수치 요약](../../../../videos/2026-12-10/position_push_interference/summary.csv) · [50Hz 궤적](../../../../videos/2026-12-10/position_push_interference/trajectory.csv)
- [영상·결과 ZIP](../../../../videos/2026-12-10/position_push_interference/videos_and_results.zip)
- [선정 원시 기록](../../../../outputs/position_push_interference_20261210/selected.pt) · [행 제외 확인](../../../../outputs/position_push_interference_20261210/input_intervention.json)
- [검증 결과](../../../../outputs/position_push_interference_20261210/verification.json) · [소스·모델 감사](../../../../outputs/position_push_interference_20261210/audit.json)

원본은720×480·25fps·3초 운동+1초 정지다. 권장 비교는 첫1.98초까지의50개 pose frame과 마지막1초 정지로 구성하며 native 실패 전 구간만 사용한다. 느린 버전은 각 frame을2번씩 표시해 총150frame·6초다. 실시간 영상 시각과 원시50Hz 기록의 시각을 별도로 보존했다. 원본3초 파일은 실패 이후까지 포함하므로 권장 비교와 구간이 다르다.

## 변경·검증·미검증

평가 전용 `outputs/position_push_interference_20261210`와 영상 폴더만 추가했다. 원시 선택은 기존 `targeted_04.pt`와 `recovered_candidate.pt`의 hidden 물체 위치 tensor가 정확히 같은지 확인했다. 선택 env25와 slot13을 명시하고 원시 모든 배치 자료를 보존했다. 새 렌더 scene bounds와 저장 bounds 최대 차이0, 선택 행만0/다른 행 bitwise 보존/실물 유지, 소스591개·정책 SHA 불변을 검사했다.

영상9개925frame을 모두 decode해25fps·크기·frame 수를 확인했고 ZIP CRC도 통과했다. 초기·접촉 직후·후반 두 시점 비교 이미지를 직접 확인했다. 문서 수식2개 파일·외부 포함 링크399개 검사와 양 저장소 diff check를 통과했다(기존 파일의 CRLF 변환 경고만 존재). 재실행 대비의 안정성, 센서/PhysX 전체 상태의 결정적 복원, 일반 분포 성공률, 관측 제외의 인과효과는 검증되지 않았다.
