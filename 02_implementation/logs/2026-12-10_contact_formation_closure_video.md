# 손 열림 → Contact Formation 영상 — 2026-12-10

## 요청·작업 범위

사용자는 기존 Contact Formation 촬영 코드를 참고해 손이 열린 상태에서 움켜쥐고, 지문 방향 벡터가 보이는 상태를 유지하며, 최종 자세에서 OBB 중심을 최대한 향한 뒤 약 2초 고정하는 간단한 영상을 요청했다.

Workspace HEAD `a799b9c68f89d4c90dea793a99fb6918d84deae3`, 문서 HEAD `91583d72ebebfedfaff4d520621de6940a223e58` 기준이다. 시작 시 IsaacLab·docs/SSH.md·인계 문서·기타 로그/영상에 기존 사용자 변경이 있었고 보존했다. 이번 변경은 [촬영 실행기](../../../../src/inspire_sweep_baseline/scripts/photograph_contact_formation.py)의 선택적 영상 모드와 이 문서에 한정한다. Gym 등록·환경·runtime·MDP·PPO·학습 로그에는 변경이 없다.

## 변경 전후와 의도

기존 실행기는 authored joint-frame FK와 12개 손 관절 최적화로 정적 pre-grasp 자세를 구성하고 카메라/가이드 GUI 및 PNG/USD를 저장했다. `--record-video`를 추가하여 기존 코드의 자산·FK·지문 패드 기준점·실제 +Z 법선·카메라를 재사용한다. 영상 모드를 사용하지 않을 때의 기존 자세 목적함수 가중치 1.5와 정적 동작은 유지했다.

영상 모드에서는 지문면 방향과 물체 중심 방향의 signed 정렬 잔차 가중치를 8로 높였다. 원통 반경 3cm/높이 8cm, 요청 간격 7mm, 관절 제한과 기존 손가락 굽힘 상한 1.6rad 및 다중 초기값 최소제곱 최적화를 유지했다. 물체 중심과 손목은 고정하고 `HAND_OPEN_TARGETS`의 열린 관절각에서 계산된 최종 관절각까지 smoothstep으로 보간한다.

초록 가이드는 현재 프레임의 FK로 계산한 실제 지문면 법선이며, OBB 중심 방향을 대신 그리지 않는다. 3.5cm 길이와 화살촉을 적용해 방향을 읽기 쉽게 했다. 노란 OBB와 파란 원통은 전체 영상 동안 유지한다. physics step·정책·학습을 실행하지 않는 촬영용 기구학 애니메이션이다. 접촉/자가충돌 검증이나 실제 파지 성공을 의미하지 않는다.

## 산출물·재현

- [MP4 영상](../../../../outputs/contact_formation_video_2026_12_10/hand_open_to_formation.mp4)
- [처음](../../../../outputs/contact_formation_video_2026_12_10/open.png), [중간](../../../../outputs/contact_formation_video_2026_12_10/closing.png), [마지막](../../../../outputs/contact_formation_video_2026_12_10/final.png)
- [영상 설정·최종 자세](../../../../outputs/contact_formation_video_2026_12_10/video_metadata.json), [프레임별 기하](../../../../outputs/contact_formation_video_2026_12_10/frame_geometry.json)
- [전체 디코드·정지 검증](../../../../outputs/contact_formation_video_2026_12_10/verification.json), [검증 실행기](../../../../outputs/contact_formation_video_2026_12_10/verify_video.py)

Workspace 루트에서 실행한다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe src/inspire_sweep_baseline/scripts/photograph_contact_formation.py --headless --record-video --pose side_near --width 1280 --height 960 --output-dir outputs/contact_formation_video_2026_12_10
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/contact_formation_video_2026_12_10/verify_video.py
```

1280×960/25fps/H.264、175프레임 총 7초다. 열린 자세 1초, 닫는 동작 4초, 최종 고정 2초로 구성했다. SHA256은 `4cb67acc99dce2165ea26736be1267e8cd9c895cd9038b6ca4e72c8f421440a1`이다.

## 검증·최종 대조

실제 렌더링 후 MP4 전체 175프레임을 디코드했고 크기·fps·길이를 검사했다. 시작 12개 손 관절은 모두 열린 값 0이고, 닫힘 보간 계수는 0→1로 단조 증가한다. 마지막 50프레임의 관절각이 정확히 같아 2초 고정을 확인했다. 매 프레임 초록 방향선 색상 픽셀이 최소 804개 있어 가이드가 영상 전체에 표시됨을 확인했다. 처음·중간·마지막 PNG와 실제 MP4 마지막 디코드 프레임도 직접 열어 확인했다.

실제 최종 signed cosine은 엄지/검지/중지/약지/소지 순서로 0.60448/0.79670/0.93251/0.98839/0.89817이다. 초기 평균 −0.32368에서 최종 평균 0.84405로 개선됐고, 모두 물체 중심 쪽을 향한다. 모든 법선이 중심과 정확히 일치하거나 전역 최적해임을 보장하지 않는다. 관절 범위·원통/OBB 근접 목표를 함께 만족시키는 다중 초기값 국소 최적화 결과다.

렌더러/종료 시 USD joint·fabric 경고가 있었다. FFmpeg의 중복 pixel format 경고가 PowerShell stderr에 기록되어 명령 세션은 exit1을 반환했지만, `Complete`와 메타데이터 저장까지 완료됐고 영상 전체 디코드 검증은 exit0으로 통과했다. 후속 정리에서 중복 pixel format 인자와 불필요한 무동작 코드를 제거했다. 인코딩 형식·기하 동작에는 영향이 없다. 기존 정적 촬영 모드는 새로 렌더링하지 않았다.

Python AST·변경 파일 diff 공백 검사를 통과했다. 문서 수식·링크 검사도 수행했다. 최종 diff에서 요청한 촬영 스크립트 외 기존 환경 코드는 변경하지 않았음을 확인했고, 기존 PNG/USD·사용자 작업·`logs/rsl_rl`을 보존했다.

## 후속 — 손등 접근·음의 cosine 버전

사용자는 cos²가 앞뒤 방향을 구분하지 않는 점을 설명하도록 주먹을 쥔 상태에서 펴며 손등이 물체 쪽을 향하는 영상을 요청했다. 촬영 실행기에 선택적 `--backhand`를 추가했다. 기존 palm-side 정적/영상 경로는 유지했다.

단순히 기존 영상을 역재생하거나 벡터 방향을 바꾸지 않았다. 열린 손의 검지~소지 지문면 법선 평균의 반대쪽에 새 물체 상대 위치를 정하고, 거의 열린 관절 범위에서 법선과 중심 방향의 **음의 정렬**을 최적화했다. 손등 쪽 근접 배치는 지문 패드에서 법선 반대쪽으로 12mm 떨어진 근사점으로 구성했다. 손등 mesh 접촉·비관통을 물리적으로 검증한 장면은 아니다. 실제 +Z 법선 화살표는 그대로 두고, `HAND_CLOSED_TARGETS`에서 계산된 최종 열린 관절각으로 smoothstep 보간했다.

- [손등 방향 MP4](../../../../outputs/contact_formation_backhand_video_2026_12_10/hand_closed_to_open_backhand.mp4)
- [처음 주먹](../../../../outputs/contact_formation_backhand_video_2026_12_10/closed.png), [펴는 중간](../../../../outputs/contact_formation_backhand_video_2026_12_10/opening.png), [최종 열린 손](../../../../outputs/contact_formation_backhand_video_2026_12_10/final.png)
- [설정·최종 자세](../../../../outputs/contact_formation_backhand_video_2026_12_10/video_metadata.json), [프레임별 기하](../../../../outputs/contact_formation_backhand_video_2026_12_10/frame_geometry.json), [검증 결과](../../../../outputs/contact_formation_backhand_video_2026_12_10/verification.json)

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe src/inspire_sweep_baseline/scripts/photograph_contact_formation.py --headless --record-video --backhand --pose side_near --width 1280 --height 960 --output-dir outputs/contact_formation_backhand_video_2026_12_10
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/contact_formation_backhand_video_2026_12_10/verify_video.py
```

실제 실행 exit0, 1280×960·25fps·175프레임·7초 영상이 완성됐다. 주먹 1초 → 펴기 4초 → 마지막 고정 2초다. 전체 MP4 디코드·프레임 크기/fps·초기 대비 4손가락 굽힘 감소·마지막 50프레임 관절각 exact 유지·전 프레임 초록 가이드 색상(최소 502픽셀)을 검사했고 처음/중간/마지막 PNG를 직접 확인했다.

최종 signed cosine은 엄지/검지/중지/약지/소지 순서로 −0.06216/−0.85526/−0.96552/−0.99152/−0.89295다. 검지~소지 평균 −0.92631, 네 손가락 cos² 평균 약 0.86104다. 엄지는 중심 방향과 거의 직교하므로 다섯 손가락 모두 강한 역정렬이라고 주장하지 않는다. 손의 거의 열린 자세를 유지하면서 네 손가락 뒷면이 물체 쪽을 향하는 시각적 예시다. 물리 접촉·전역 최적해·정책 성능은 검증하지 않았다. 기존 학습 환경·보상 함수·로그·앞선 영상은 보존했다.
