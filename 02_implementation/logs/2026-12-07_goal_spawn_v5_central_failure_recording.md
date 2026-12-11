# GoalSpawn-v5 중앙 시작 실패6개 녹화

2026-12-07. 사용자는 [중앙 위치별 성공률](2026-12-07_goal_spawn_v5_central_success.md)에 이어 실패한 사례 몇 개의 영상을 요청했다. 직전 주 비교인 초기 물체 중심의 선반 중앙 반경10cm 이내로 범위를 유지했다.

## 선정·보존 범위

동일 v5 model10100, seed1711/1912의 기존1024개 native 평가에서 초기 실제 OBB 중심 반경10cm 이하, 실패, 정상10초 종료, 최종 목표 XY 거리3cm 초과인 사례를 선택했다. 물체6종과 횡오차·부족전진·과진행·목표 진입 후 이탈을 포함하도록 녹화 전에6개를 확정했다. 각 seed3개를 같은512clone 초기화에서 촬영했다. 결과가 달라진다고 다른 사례로 교체하지 않았다.

체크포인트 SHA256은 `e530a64b37dd13d24f8b88707e4a8062835353ba8046513fe80e0b8abd0ff3e2`다. 환경·보상·관측·정책·물성·초기화·종료 규칙·학습 로그를 변경하지 않았다. 기존 저이동 녹화 도구를 outputs 안에 별도로 파생했고, 카메라와 타겟/목표 표시만 추가했다. 영상 연결은 개별 단일 정책 episode의 편집이며 순차 목표 실행이 아니다.

## 실제 녹화 결과

| 번호 | 물체 | seed/env | 초기 중앙 반경 | 참조 실패 유형 | 참조 최종 오차 | 녹화 최종 오차 |
| --- | --- | --- | ---: | --- | ---: | ---: |
| 1 | 설탕 상자 | 1711/164 | 0.46cm | 횡오차 우세 | 8.33cm | 7.41cm |
| 2 | 머그 | 1711/248 | 2.70cm | 부족 전진 | 3.85cm | 3.91cm |
| 3 | 커피 캔 | 1711/154 | 8.87cm | 목표 진입 후 이탈 | 4.58cm | 4.36cm |
| 4 | 정육면체 | 1912/226 | 2.93cm | 횡오차 우세 | 5.80cm | 5.81cm |
| 5 | 원기둥 | 1912/437 | 7.08cm | 과진행 | 3.48cm | 3.36cm |
| 6 | 병 | 1912/13 | 7.53cm | 목표 진입 후 이탈 | 4.72cm | 3.77cm |

6개 모두 이번 녹화에서도 실패이며 최종 거리3cm 이상이었다. 실패 유형은 참조평가의 분류이고, 렌더를 포함한 재실행의 세부 경로·힘·최종 위치까지 동일하다는 뜻은 아니다. 초기 위치와 관측의 재현 여부와 실제 녹화 결과를 분리했다. 새 녹화 결과를 기존 성공률 집계에 섞지 않았다.

사선+상단을1920×648/25fps로 저장했다. 초록은 목표, 주황 경계상자는 타겟이다. 실시간 t/목표 거리와 참조/이번 녹화의 최종 오차를 표시한다. 개별 영상은 실제10초 episode에 시작2초·끝1초 정지 화면을 추가한326frame/13.04초다. 모음은1956frame/78.24초다.

## 산출물

- [실패 재현6개 모음 영상](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/central_failures_model10100_6/central_failures_confirmed_6.mp4)
- [개별 영상·결과 목록](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/central_failures_model10100_6/index.html) · [6장 미리보기](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/central_failures_model10100_6/contact_sheet.jpg)
- [검증 결과·실제 오차](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/central_failures_model10100_6/verification.json) · [모음 타임라인](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-GoalSpawn-v5/central_failures_model10100_6/chapters.json)
- [선정·파생 코드 생성](../../../../outputs/goal_spawn_v5_failure_analysis/select_central_failure_videos.py) · [선정 manifest](../../../../outputs/goal_spawn_v5_failure_analysis/central_failure_video_selection.json)
- [녹화 실행 driver](../../../../outputs/goal_spawn_v5_failure_analysis/run_central_failure_recordings.py) · [정책 재생](../../../../outputs/goal_spawn_v5_failure_analysis/record_central_failure_cases.py) · [카메라 지원](../../../../outputs/goal_spawn_v5_failure_analysis/central_failure_render_support.py)
- [자막·모음·검증 코드](../../../../outputs/goal_spawn_v5_failure_analysis/finish_central_failure_videos.py) · [기반 코드 hash](../../../../outputs/goal_spawn_v5_failure_analysis/central_failure_recording_source_audit.json)

## 검증·변경 전후·한계

2개 batch가 exit0/passed로 끝났다. 기존 평가와 초기 물리 hash, 저장된 모든 snapshot tensor 및512행 Actor108D/장애물176D 관측이 exact 일치했고 체크포인트 hash도 일치했다. 환경 패키지Python590개는 녹화 전후 hash가 동일하다.

개별6개와 모음2개를 끝까지 디코딩해 프레임 수·재생 길이·해상도·fps를 검사했다. HTML의 모든 로컬 링크 존재를 확인했다. 실제 중간 프레임과 최종 자막이 있는6장 contact sheet를 열어 시점·타겟·목표·자막을 확인했다. 영상 도구Python5개 구문 검사도 통과했다. 변경 Markdown 수식·내부/외부 링크·문서 저장소 diff 검사를 수행했다.

변경 전에는 중앙 실패 사례 전용 녹화가 없었고, 변경 후에는 outputs의 선정/녹화/편집 도구와 videos의 신규 전용 폴더 및 이 기록/인계만 추가했다. 기존 영상·원시 평가·학습 로그와 사용자 변경을 보존했다. 재학습이나 환경 기능 수정은 실행하지 않았다.

초기 snapshot exact는 GPU 내부 상태·속도까지 완전히 동일함을 뜻하지 않는다. 참조와 실제 최종 오차 차이를 그대로 기록했다. 이번6개는 유형별 사례를 보여주기 위한 의도적 선정이며 실패 유형의 전체 빈도를 추정하는 무작위 표본이 아니다. 다른 checkpoint·수정 정책의 실패 재현은 미검증이다.
