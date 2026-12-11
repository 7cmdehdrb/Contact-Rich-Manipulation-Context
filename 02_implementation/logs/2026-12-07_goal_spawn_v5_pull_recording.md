# GoalSpawn-v5 model10100 — 다양한 Pull 24장면 녹화

[단일 실행 실패 분석](2026-12-07_goal_spawn_v5_failure_analysis.md) · [현재 인계](../../01_plan/00_HANDOFF_BRIEF.md)

## 요청과 대상

사용자는 앞서 분석한 체크포인트로 6시 방향 ±15도에 해당하는 Pull 영상을 요청했다. 물체 시작 위치·종류·크기의 다양성을 우선했다. 지정 체크포인트는 `logs/TEMP/2026-12-07/inspire_sweep_prof_final_goal_spawn_v5/2026-12-06_22-46-38/model_10100.pt`이며 SHA256은 `e530a64b37dd13d24f8b88707e4a8062835353ba8046513fe80e0b8abd0ff3e2`이다. 후속 v6가 추가되어 있지만 이번 대상은 v5이다.

## 선정 근거와 녹화 방법

앞선 두 seed·1,024회 평가에 포함된 네이티브 Pull 84개에서 8종 각각 3개, 총 24개를 선정했다. 종류별로 표본 내 최소·최대 scale을 포함하고, 그 사이에서 시작 XY가 분산되는 중간 크기를 골랐다. 성공 여부를 선택 기준으로 사용하지 않았다. 선택은 원래 무작위 초기화에서 나온 상태를 유지하며 새 고정 격자나 강제 물체 이동을 적용하지 않는다. seed1711의 11개와 seed1912의 13개이다.

| 종류 | 선택 scale 배수(작은 순) |
| --- | --- |
| 원기둥 | 0.90 / 1.23 / 1.49 |
| 정육면체 | 0.92 / 1.31 / 1.42 |
| 머그 | 0.91 / 1.33 / 1.49 |
| 병 | 0.90 / 1.05 / 1.43 |
| 크래커 상자 | 0.92 / 1.04 / 1.49 |
| 설탕 상자 | 0.96 / 1.21 / 1.43 |
| 토마토 수프 캔 | 0.98 / 1.10 / 1.49 |
| 커피 캔 | 1.19 / 1.43 / 1.49 |

전체 scale 범위는 0.9033–1.4942배, 초기 물체 기하 중심 X는 -12.33–6.28cm, Y는 -32.02–39.62cm이다. 커피 캔의 최소 1.19배는 기존 Pull 평가 표본의 최소값이며 모든 종류에서 0.9배가 확보됐다고 주장하지 않는다. scale은 각 종류의 원형 모델 대비 배수이며 다른 종류의 절대 크기를 뜻하지 않는다. 실제 bounds 치수도 CSV와 플레이어에 보존한다.

Pull 분류는 초기 추적 OBB 중심에서 목표로 향하는 선반 XY 방향이 +X에서 ±15도인 조건이다. 선택 각도는 6시 대비 -14.78–+13.43도이다. 실제 물체 기하 중심에서 목표를 잇는 방향도 24개 모두 ±15도 이내임을 별도로 확인했다. 상단 카메라는 로봇/+X 방향이 화면 아래쪽(6시)이 되도록 기존 촬영 도구의 방향만 180도 회전했다. 사선 카메라는 전체 팔·손·물체 접촉을 보여준다.

원래 seed별 512clone을 재생성하여 batch당 최대 3개 clone을 촬영한다. 9개 batch 모두 초기 물리 hash와 관측 tensor를 원래 평가와 비교하도록 구성했다. 정책의 단일 에피소드만 촬영하며 네이티브 최대 10초·종료 판정을 유지한다. 자동 reset 직전 terminal frame을 촬영하고 후속 에피소드는 섞지 않는다. 사선960×540·상단960×540을 가로로 합치고108px 자막을 더해1920×648/25fps MP4를 만든다.

시각화 marker·촬영 대상 clone visibility·렌더 빈도·GPU buffer 외에 환경 동작은 바꾸지 않는다. 물성·크기·목표·초기 손 배치·관측·보상·학습·정책을 수정하지 않는다. 기존 v4의 진단용 녹화 도구를 이번 `outputs/goal_spawn_v5_failure_analysis`에 복사해 v5 및24개 구성으로 적용했다. 기존 v4 파일과 영상은 수정하지 않는다.

## 산출물과 실행

- [선정 manifest](../../../../outputs/goal_spawn_v5_failure_analysis/pull_video_selection.json)
- [녹화 실행 도구](../../../../outputs/goal_spawn_v5_failure_analysis/run_pull_matrix.py) · [단일 batch 실행](../../../../outputs/goal_spawn_v5_failure_analysis/record_pull_cases.py) · [카메라/자막](../../../../outputs/goal_spawn_v5_failure_analysis/pull_render_support.py) · [패키징/검증](../../../../outputs/goal_spawn_v5_failure_analysis/finish_pull_videos.py)
- [전체24개 두 시점 모음](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/pull_all_24_two_views.mp4):232.28초,5,807frame,18,442,880bytes.
- [종류별·개별 영상 플레이어](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/index.html) · [24개 미리보기](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/contact_sheet_24.jpg)
- [원기둥3개](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/pull_cylinder.mp4) · [정육면체3개](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/pull_cube.mp4) · [머그3개](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/pull_mug.mp4) · [병3개](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/pull_bottle.mp4)
- [크래커 상자3개](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/pull_cracker_box.mp4) · [설탕 상자3개](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/pull_sugar_box.mp4) · [토마토 수프 캔3개](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/pull_tomato_can.mp4) · [커피 캔3개](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/pull_coffee_can.mp4)
- [장면별 크기·좌표·실제 결과 CSV](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/cases.csv) · [타임라인](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/chapters.json) · [검증 결과](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/pull_model10100_24/verification.json)

workspace root에서 실행한다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goal_spawn_v5_failure_analysis/select_pull_videos.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goal_spawn_v5_failure_analysis/run_pull_matrix.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goal_spawn_v5_failure_analysis/finish_pull_videos.py
```

## 검증 상태

9개 촬영 batch 모두 exit0·passed, 전체 패키징도 exit0·passed로 완료됐다. 9개 batch의 초기 물리 hash와512행 Actor108D/Obstacle176D 관측이 원래 평가와 bitwise 동일했다. 원본/사본 체크포인트 hash 및 작업 시작 시 기반 패키지 Python590개 hash가 끝까지 유지됐다. 기존 v4 자료와 다른 사용자 변경은 수정하지 않았다.

실제 녹화 결과는 성공4개·실패20개다. 참조 평가와 결과가 같은 장면은22/24개이며, 설탕 상자16번·18번은 앞선 평가 성공에서 이번 녹화 실패로 바뀌었다. 전체 최종 오차 차이의 최대는2.265cm다. 초기 물리/관측이 같아도 반복 렌더를 포함한 재실행의 궤적과 결과까지 동일하다고 주장하지 않는다. 영상 결과 자막은 실제 녹화 결과를 사용했다.

23개는251frame/10.04초,17번 설탕 상자는65step/34frame/1.36초다. 17번은 물체 기울기 실패 직전 상태를 촬영했고 reset 장면이 끼지 않는 것을 terminal frame에서 확인했다. 전체 모음은3분52.28초다. 종류별 모음은 설탕 상자21.44초, 나머지 각30.12초다.

최종 개별24개와 모음9개, 총33개 MP4를 끝까지 디코딩해 프레임 수·길이·1920×648·25fps를 검사했다. 미리보기, 실패 장면 중간 프레임, 실제 결과 자막, 조기 종료 마지막 프레임, 전체 모음의 마지막 프레임을 직접 열어 확인했다. HTML의 모든 영상·이미지·링크 대상 파일 존재를 검사했다. 초기 선정/녹화/렌더/패키징 도구의 Python compile 검사도 통과했다.

선정 표본은 다양성을 위한 모음이며 성공률 추정용 무작위 표본이 아니다. 렌더를 포함한 재실행의 미세한 궤적 차이는 허용하되, 종료 자막에는 실제 녹화 결과를 사용한다. 손끝축 기울기·바닥간격만으로 파지 여부를 확정하지 않는다.
