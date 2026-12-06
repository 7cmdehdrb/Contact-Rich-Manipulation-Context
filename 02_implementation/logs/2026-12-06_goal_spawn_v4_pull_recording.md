# GoalSpawn-v4 model9550 — Pull 사례20개 두 시점 녹화

## 요청과 가설

사용자는 앞서 실패를 분석한 Pull 사례만 영상으로 모으도록 요청했다. 이전에 성공 가능한 동작은 팔을 크게 꺾어 수직 각도를 만들거나 물체를 잡아 옮기는 경우였으며, 현재 큰 물체와 강화한 간섭 페널티가 두 동작을 어렵게 만든다는 가설을 제시했다. 이번 작업은 현행 조건을 유지한 영상 수집이며 보상·크기 변경 대조 실험은 아니다. 손끝축 기울기와 물체의 선반 바닥간격을 함께 표시해 동작을 직접 검토할 수 있게 한다.

## 대상·선택과 녹화 방식

앞선 [실패 분석](2026-12-06_goal_spawn_v4_resumed_failure_analysis.md)의 `model_9550.pt`를 그대로 사용한다. 새 체크포인트로 바꿔 이전 설명과 다른 정책을 촬영하지 않는다. SHA256은 `fabd8480d1cd66629c4acd207ddbdf203ce4ef740a437bf0756f447433ddd7b4`다.

전체1,024개 평가에서 선택한 native Pull20개를 재실행한다.

- 손이 목표 방향 쪽인 실패8개: 물체8종 각각1개, 내부4/외부4, 두seed 각4개.
- 반대쪽에서 시작한 실패6개: 두seed 각3개, 형상·높이·오차를 섞었다.
- 성공했던 배치6개: 이전 평가에서 성공한 Pull6개 전부 포함한다.

선택 목록은 [영상 선택 manifest](../../../../outputs/goal_spawn_v4_failure_analysis/pull_video_selection.json)에 있다. 설명용으로 성공을 많이 포함한 표본이므로 모음의 성공 비율을 환경의 성공률로 해석하지 않는다. 특히 이 성공 사례만으로 긴 거리 Pull이나 모든 물체 형상에서도 같은 방식이 통한다고 주장하지 않는다.

각seed의 원래512clone 초기화를 그대로 재현하고 한 batch에 최대3개 장면만 녹화한다. 선택 clone마다 사선·상단 singleton camera2개를 사용한다. 사선은 팔의 관절과 손/물체 접촉, 상단은 S/G/H와 접근 경로를 보여준다. native10초 종료 전의 terminal frame을 자동reset 직전에 촬영해 마지막 프레임에 새 장면이 섞이지 않도록 했다. 정상 timeout 장면은 초기 프레임과250개의25fps 프레임으로10.04초다. 조기 종료 시 그 시점까지 촬영한다.

시각화만 변경한다.960×540 두 카메라를 가로로 합쳐1920×648 자막 영상으로 저장하고 실제 종료 결과를 별도로 입힌다. 렌더는 수동25fps로 수행한다. 목표 초록 표시·타겟 경계상자와 촬영 대상 clone의 visibility만 조절하며 물체/관절/목표를 임의로 이동하지 않는다. 보상·물체 종류/scale·마찰/질량·학습/정책·초기화 규칙을 변경하지 않는다.

자막의 손끝축 기울기는 실제 EEF와 손 frame으로 계산한 축의 수평 대비 각도(0도=수평,90도=수직)다. 손목 단일 관절 각도나 손바닥 평면의 각도와는 다르다. 물체 바닥간격은 회전한 실제 target bounds8개 모서리의 최하단과 선반 바닥 사이 거리다. 이 수치만으로 파지 여부를 판정하지 않는다. 모든 팔 관절과 접촉 인식·장애물 접촉 비용 신호도 metadata trace에 보존한다.

## 실행

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goal_spawn_v4_failure_analysis/run_pull_matrix.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goal_spawn_v4_failure_analysis/finish_pull_videos.py
```

실행 상태는 `outputs/goal_spawn_v4_failure_analysis/pull_matrix.log`와 각 `pull_record_<batch>.json`에 기록한다. 처음 미리보기 뒤 native marker의 내부 속성명을 바로잡았고, 너무 엄격했던 종료 오차0.2mm 동일 조건을 제거했다. 초기 물리/관측을 exact 비교하되 렌더 실행의 미세한 궤적 차이를 기록한다. 영상 상단의 참조평가와 실제 녹화 종료 결과를 구분한다.

## 산출물·검증

20개 모두 녹화와 패키징을 완료했다. 각251frame/10.04초, 합계5,020frame/200.8초(약3분21초)다. 모든 영상은1920×648/25fps/H.264다. 전체 모음은15,891,312bytes다.

- [전체20개 두 시점 모음](../../../../videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v4/pull_model9550_20/pull_all_20_two_views.mp4)
- [목표 쪽 시작 실패8개](../../../../videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v4/pull_model9550_20/pull_goal_side_8.mp4):80.32초.
- [반대쪽 시작 실패6개](../../../../videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v4/pull_model9550_20/pull_rear_failure_6.mp4):60.24초.
- [성공했던 배치6개](../../../../videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v4/pull_model9550_20/pull_reference_success_6.mp4):60.24초.
- [개별20개 플레이어·미리보기](../../../../videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v4/pull_model9550_20/index.html) · [전체 미리보기](../../../../videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v4/pull_model9550_20/contact_sheet_20.jpg)
- [프레임·코드·모델 검증](../../../../videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v4/pull_model9550_20/verification.json) · [장면별 타임라인](../../../../videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v4/pull_model9550_20/chapters.json)

모든7개 촬영batch의 초기 물리 상태 해시와512행 Actor/Obstacle 관측이 원래 평가와 bitwise 동일했다. 각20개 선택 장면의 실제 녹화 종료 성공/실패도 원래 결과와 일치했다(성공6/실패14). 다만 최종 오차의 수치까지 같은 것은 아니며 차이의 최대는0.488cm였다. 반복 렌더가 있는 재실행과 앞선 비렌더 평가의 궤적을 수치적으로 동일하다고 주장하지 않는다. 자막은 실제 녹화 종료 결과를 사용한다.

개별20개 최종 영상과 모음4개의 전체 프레임을 디코딩해 프레임 수·duration·25fps·1920×648 해상도를 확인했다. 실제 실패·성공 영상 중간 프레임, 최종 모음의 마지막 성공 장면과 결과 자막을 직접 확인했다. 원본 clean/caption 영상과 각case metadata/trace는 폴더에 보존한다. 녹화matrix와 패키징은exit0으로 종료했다. 프로덕션 코드582개 파일과 원본/복사본 체크포인트 해시가 변하지 않았다. 환경 구현·보상·물체 크기·학습 로그를 변경하지 않았다.

## 영상에서 확인 가능한 범위

이20개에서 손끝축의 수평 대비 최대 기울기는42.64도였고, 타겟 bounds 최하단의 바닥간격은 최대0.000203cm였다. 물체 전체를 바닥에서 들어 운반한 사례는 기록되지 않았다. 그러나 바닥에 닿은 상태의 파지/끌기를 이 지표만으로 배제하지 않는다. 손끝축 각도는 팔꿈치나 손목 단일 관절 각도와 다르므로 사용자가 말한 팔 전체 꺾임과 영상으로 함께 비교해야 한다.

성공6개는 목표 거리5.16–6.56cm로 짧다. 성공 허용 오차가3cm이므로, 이 성공 영상을 긴 거리의 정교한 Pull이나 파지 운반 성공으로 일반화하지 않는다. 사용자의 크기/간섭 페널티 가설을 확인하려면 요인별 대조 학습/평가가 필요하며 이번 영상만으로 인과를 확정하지 않았다.
