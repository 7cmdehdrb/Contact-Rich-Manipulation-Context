# Position 정책의 Full 관측·일부 장애물 제외 비교 영상

## 요청과 최종 범위

사용자는 이전 Position 정책에서 Full 관측은 옆 물체를 회피하지만 그 물체를 관측에서 빼면 충돌하는 사례를 찾아 녹화하도록 요청했다. Relative-IK model4250과 Relative-v3 model8700의 실제 native 관측/제어를 사용해 무작위 배치와 주변 물체 위치 변형을 탐색했다. 최종적으로 Relative-v3에서 차이가 나온 한 쌍의 저장된 물리 궤적을 두 시점으로 출력했다.

**추가 쌍별 재실행에서 대비가 일관되게 재현되지는 않았다.** 따라서 이 영상은 단일 선별 비교 사례이며, 장애물 관측에 의한 안정적 회피 경향이나 관측 제거의 충돌 증가 인과효과가 검증됐다는 자료로 사용하지 않는다. 이 한계를 결과 JSON·기록·사용자 응답에 함께 남긴다. 재실행에 실패한 다른 상위 후보를 성공 사례로 섞지 않았다.

## 정책·관측·물리 조건

- Task: `Inspire-Wrench-Refactor-Relative-v3`
- checkpoint: `logs/TEMP/1108/inspire_wrench_refactor_relative_v3/2026-11-07_18-43-11/model_8700.pt`
- checkpoint SHA256: ab2c9d9cf1e398c9cd95b930d6d29ffebb6f9fc22d3bbe31ddbf9e00c8442e23
- 원래58D direct 관측과64D 장애물 Position 관측을 실제 환경에서 사용한다. 이전 단위 검사의0 direct 벡터를 재사용하지 않았다.
- 장애물 입력은16행×`[valid, root_x, root_y, root_z]`이고 EEF 기준이다. 초기 root 위치 snapshot은 고정하고 EEF 변환 및 촉각/F/T는 계속 갱신한다.
- 최종 장면은 탐색 batch4·env47, 대상 physical slot0, 제외하는 주변 물체 slot4·관측 행0이다. 유효 관측2개 중1개만 제외해1개를 남겼다.
- 제외 조건은 선택한 행의4값만0으로 만들며, 다른 행은 순서와 값을 보존한다. 남은 행 압축은 하지 않았다. 실제 물체의 활성·충돌·RGB 가시성은 유지했다.

무작위 초기 장면을 재사용하고 관측 유무에서 손 경로가 달라지는 부분 주변으로 선택 물체를 조금 옮겼다. 처음에는 EEF 경로, 이후 실제 손 접촉 링크들의 궤적을 이용해 후보를 만들었다. 초기 물체끼리 겹치거나 손과 겹치는 후보를 제외했다. 이는 요청된 사례 탐색용 배치이며 무필터 native 분포 성능으로 해석하지 않는다. 전체손/관측/정책에 경유점이나 수작업 action을 넣지 않았다.

같은 물리·관절·제어 snapshot과 최초 관측·noise/RNG 상태를 복원하도록 Full/제외 쌍을 실행했다. 모든 PhysX 접촉 cache와 센서 내부 히스토리를 완전히 복제한 결정적 replay라고 주장하지 않는다. 이 한계와 추가 replay의 비일관성 때문에 관측 제거의 인과 효과를 확정하지 않는다.

## 기록된 단일 쌍의 결과

3초 관찰 창이며 원래10초 deadline의 최종 성공 판정 실험이 아니다. 탐색 스크립트의 `final_error_mm`은 여기서는 관찰 창 끝의 오차다. 두 실행 모두 이3초 동안 native 물리 실패 flag가 없었다.

| 항목 | Full | 주변 물체 Position 행 제외 |
| --- | ---: | ---: |
| 옆 물체 최대 XY 이동(mm) | 0.00143 | 68.77593 |
| 옆 물체–손 최대 표본 normal load(N) | 0 | 2.87556 |
| load>0.1N인 제어 step 수 | 0 | 1 |
| 최초 접촉 시각(s) | 없음 | 1.54 |
| 대상 물체 최대 XY 이동(mm) | 29.58237 | 34.03964 |
| 3초 시점 목표 XY오차(mm) | 84.53857 | 81.22511 |

normal load는 해당 물체와 손 필터의 normal-force magnitude 합이며 순합력/마찰력 포함 접촉 하중과 구별한다.50Hz 제어 시점의 마지막 물리 substep을 표본으로 읽었으므로 모든 물리 substep의 접촉을 완전히 기록한 것은 아니다. 실제 손 접촉 표본과 물체 변위를 함께 제시한다. Full 목표 도달 성공 영상이라고 표시하지 않는다.

## 영상·로그

Top Down·High Angle은 같은 저장 pose에서 렌더링했다. 물리 궤적을 다시 정책 실행해 만든 영상이 아니다. 분홍 원은 비교할 실제 옆 물체이며, 노란 원은 목표 지점이다. 각 원본720×480·25fps·100frame(3초 운동+1초 정지), 두 시점 합본1440×544, 양 조건 비교1440×1024다.0.5배속 비교는200frame·8초로 각 원본 frame을2번씩 표시했다.

- [0.5배속 양 조건·두 시점 비교](../../../../videos/2026-12-10/position_observation_avoidance/comparison_slow.mp4)
- [정상 속도 비교](../../../../videos/2026-12-10/position_observation_avoidance/comparison.mp4)
- [Full 두 시점](../../../../videos/2026-12-10/position_observation_avoidance/full/two_views.mp4)
- [Position 제외 두 시점](../../../../videos/2026-12-10/position_observation_avoidance/neighbor_hidden/two_views.mp4)
- [수치 요약 CSV](../../../../videos/2026-12-10/position_observation_avoidance/summary.csv) · [50Hz 궤적 CSV](../../../../videos/2026-12-10/position_observation_avoidance/trajectory.csv)
- [영상·결과 ZIP](../../../../videos/2026-12-10/position_observation_avoidance/videos_and_results.zip)
- [선정 조건·원 기록](../../../../outputs/position_avoidance_relative_v3_20261210/selected.json) · [정확한 관측 개입](../../../../outputs/position_avoidance_relative_v3_20261210/input_intervention.json)
- [반복 비교 비일관성 기록](../../../../outputs/position_avoidance_relative_v3_20261210/repeat_consistency_failure.json)
- [독립 수치·영상 검증](../../../../outputs/position_avoidance_relative_v3_20261210/verification.json) · [코드/모델 보존 감사](../../../../outputs/position_avoidance_relative_v3_20261210/audit.json)

원시 `selected.pt`에는 공통 초기 상태와 두 조건의 실제 action·물체/손 위치·손 링크 위치·선택 물체 접촉·실패 flag·원 렌더 pose가 저장돼 있다. 탐색의 다른 초기 배치들은 함께 포함되어 있고 최종 선택 env47을 명시한다. 원본 `recovered_candidate.pt`와 batch별 기록도 보존한다.

## 재현·검증·변경 영향

코드 추가는 `outputs/position_avoidance_counterfactual_20261210` 및 `outputs/position_avoidance_relative_v3_20261210`의 평가 전용 파일이다. 기존 환경/행동/보상/모델 소스를 수정하지 않았다. 탐색은 native raw runtime에 자동 reset만 억제한 고정3초/5초 관찰 창을 사용하고 native 실패 flags를 저장했다. 종료 뒤에만 일어나는 접촉이나 Full 물리 실패가 있는 최종 사례는 선택하지 않았다.

검색 중 정적 geometry의 tensor version을 불필요하게 증가시키는 복원과 디스크 snapshot의 CPU/CUDA 혼합 복원 오류를 수정했다. 해당 실패 런은 선정 결과로 사용하지 않았다. 추가 replay 검증은 성공으로 처리하지 않고 비일관성 결과를 보존했다. 마지막 출력은 실제 저장 궤적 재생만 사용했다.

```powershell
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/position_avoidance_relative_v3_20261210/record_saved.py --headless
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/position_avoidance_relative_v3_20261210/verify.py
```

실행 소스591개·체크포인트 SHA 불변, 선택 행만 제외/다른 행 bitwise 보존/관측2→1/물리 active 유지, 원 pose와 새 렌더 scene geometry bounds 차이0, 저장 궤적으로 이동량·접촉을 독립 재계산했다.8개 영상900frame을 전부 decode하고 크기·25fps·frame 수를 검사했다. 두 시점 비교 이미지를 직접 확인했고 ZIP CRC도 통과했다. 문서 수식/링크와 양 저장소 diff check를 확인했다. 검증된 것은 단일 쌍의 기록/표현과 관측 개입이며, 반복적 회피 성능과 충돌 차이의 인과 일반화는 미검증이다.
