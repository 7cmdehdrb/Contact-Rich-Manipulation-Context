# GoalSpawn-v5 — 실패·순이동3cm 미만17개 영상

[선정 근거와 전체 비율](2026-12-07_goal_spawn_v5_failure_analysis.md#후속--실패-중-초기최종-순이동-거리-3cm-미만) · [이전 Pull 녹화](2026-12-07_goal_spawn_v5_pull_recording.md)

## 요청과 대상

사용자는 앞서 전체1,024개 평가에서 집계한 실패·초기/최종 XY 순이동3cm 미만17개 사례의 영상을 요청했다. 같은 GoalSpawn-v5/model10100을 사용한다. 체크포인트 SHA256은 `e530a64b37dd13d24f8b88707e4a8062835353ba8046513fe80e0b8abd0ff3e2`이다. 성공률·학습·환경·보상·관측·물성·크기·초기화 규칙은 변경하지 않는다.

원래 평가에서 `실패 AND norm(final_target_xyz[:2] - anchor_xyz[:2]) < 0.03m`인17개를 전부 선정했다. 이는 전체1.66%·실패375개 중4.53%였던 참조평가 표본이다. 16개는 도중 최대변위도3cm 미만,1개는3cm 이상 움직였다가 돌아왔다. 영상의 정렬은 참조평가 순이동 거리가 작은 순서다. 재실행 결과를 기준으로17개를 다시 선정하거나 참조평가의 비율을 바꾸지 않는다.

## 방식과 변경 범위

이전 Pull24개 녹화에 이미 포함된3개(seed1912 env70/274/355)는 원본 `two_views.mp4`와 metadata를 복사해 재사용했다. 재사용 영상은 파일 hash로 원본과 같은지 확인하도록 구성했다. 이전 파일과 자막은 수정하지 않는다. 나머지14개는 기존과 동일한512clone 초기화를 seed별로 재현해5개 batch(최대3개 사례/6카메라)로 촬영한다. 새 도구는 `outputs/goal_spawn_v5_failure_analysis`에만 추가했다. 기반 패키지 파일은 수정하지 않는다.

사선·상단 두 시점을1920×648/25fps로 함께 저장한다. 상단 아래쪽은 로봇/+X 방향이며,17개는 Pull에 한정되지 않는다. terminal frame은 자동 reset 전에 수집한다. 영상의 상단108px는 새 자막으로 교체해 참조평가와 실제 녹화의 순이동·최대변위·성공/실패를 구분한다. 재사용 영상의 이전 Pull24개 번호/설명은 새 모음에 남기지 않는다.

최종 편집본에는 처음2초·끝1초의 정지 화면을 추가한다. 이는 시뮬레이션을 더 실행한 시간이 아니다. 실제 episode 길이는 자막에 별도로 표시한다. 목표 잔여 거리와 순이동 거리를 서로 다른 항목으로 표시한다.

렌더를 포함한 재실행에서 종료 궤적/판정이 달라질 수 있으므로, 원래17개 전체와 이번 녹화에서도 실패·순이동3cm 미만 조건을 유지한 사례의 모음을 별도로 만든다. 참조평가에서 움직였다 돌아온1개와 나머지16개 모음도 따로 제공한다. 실제 결과가 바뀐 사례를 원래 조건이 유지됐다고 표시하지 않는다.

## 실행 도구

- [17개 선정·3개 재사용](../../../../outputs/goal_spawn_v5_failure_analysis/select_low_motion_videos.py) · [선정 manifest](../../../../outputs/goal_spawn_v5_failure_analysis/low_motion_video_selection.json)
- [5개 batch 실행](../../../../outputs/goal_spawn_v5_failure_analysis/run_low_motion_matrix.py) · [네이티브 단일 episode 녹화](../../../../outputs/goal_spawn_v5_failure_analysis/record_low_motion_cases.py) · [카메라·녹화 지원](../../../../outputs/goal_spawn_v5_failure_analysis/low_motion_render_support.py)
- [결과 자막·모음·검증](../../../../outputs/goal_spawn_v5_failure_analysis/finish_low_motion_videos.py)

workspace root에서 실행한다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goal_spawn_v5_failure_analysis/select_low_motion_videos.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goal_spawn_v5_failure_analysis/run_low_motion_matrix.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goal_spawn_v5_failure_analysis/finish_low_motion_videos.py
```

## 검증 상태

신규5개 batch가 모두 exit0·passed로 종료됐다. 새5개 및 재사용 영상 근거2개, 총7개 batch의 저장된 초기 물리 hash와512행 Actor108D/Obstacle176D 관측이 원래 평가와 exact 일치했다. hash는 기존 평가에서 수집한 중심·회전·크기·active mask·손/목표·관절 위치에 대한 대조이며 모든 GPU 내부 상태나 속도까지 동일함을 증명하는 것은 아니다.

이번 녹화에서도 실패·순이동3cm 미만인 것은13개다. 나머지4개 중2개는 성공,2개는 실패이지만 순이동3cm 이상으로 바뀌었다. 조건이 바뀐 사례는 seed1711/env47·399·433 및 seed1912/env355이다. 참조평가에서 선반 실패였던env47은 이번 녹화에서 성공했으므로, 과거의 조기 종료가 영상에서도 그대로 재현됐다고 해석하지 않는다. 원래17개를 제외하거나 대신 다른 사례를 추가하지 않았다. 기존1,024개 평가의1.66%와 이번 선정17개 재생의13개를 혼합해 새로운 전체 비율을 산출하지 않는다.

모든17개 실제 녹화 episode는500step/10초였다. 원본은 각251frame/10.04초이며, 정지 화면3초를 추가한 개별 편집본은 각326frame/13.04초다. 전체17개는5,542frame/221.68초(3분41.68초), 실제 조건 유지13개는4,238frame/169.52초(2분49.52초)다. 참조평가 최대변위3cm 미만16개 모음은208.64초, 참조평가 이동 후 귀환1개는13.04초다. 후자의 이번 녹화에서는 최대변위도3cm 미만이었으므로 링크/자막에 참조평가의 분류임을 명시했다.

순이동은 최종 자막에 cm 소수점 셋째 자리까지 표시한다. seed1912/env176의 실제 순이동이 약2.999cm로 엄격한3cm 미만 조건을 통과하는데, 소수점 둘째 자리에서는3.00cm로 보이는 문제를 방지했다. 이 자막 변경 후17개 편집본과 모음을 재생성하고 다시 검사했다.

최종 개별17개와 모음4개, 총21개를 끝까지 디코딩해 프레임 수·재생 길이·1920×648·25fps를 검사했다. 기반 Python590개와 원본/사본 체크포인트 hash 불변, 재사용 원본3개의 복사본 hash 일치, HTML 로컬 링크 존재를 패키징의 완료 조건으로 확인했다. 영상의 새 자막과 사례 중간 프레임을 직접 열어 확인했다. 최종 패키징은exit0·passed로 종료됐으며 결과를 아래 검증 JSON에 저장했다. 변경 문서의 수식·링크 및 작업트리 diff 공백 검사도 통과했다.

## 최종 산출물

- [이번 녹화에서도 조건을 유지한13개 모음](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/low_motion_model10100_17/confirmed_low_motion_13.mp4)
- [원래17개 사례 재실행 전체 모음](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/low_motion_model10100_17/low_motion_all_17_two_views.mp4)
- [개별 영상·참조/실제 결과 목록](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/low_motion_model10100_17/index.html) · [미리보기](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/low_motion_model10100_17/contact_sheet_17.jpg)
- [참조평가 최대변위3cm 미만16개](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/low_motion_model10100_17/never_displaced_3cm_16.mp4) · [참조평가 이동 후 귀환1개](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/low_motion_model10100_17/moved_then_returned_1.mp4)
- [비교 CSV](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/low_motion_model10100_17/cases.csv) · [타임라인](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/low_motion_model10100_17/chapters.json) · [검증 JSON](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/low_motion_model10100_17/verification.json)
