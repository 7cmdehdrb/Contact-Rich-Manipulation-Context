# 전체 센서 Final-v0 중앙 Pull 전용 녹화

## 요청과 구성

사용자는 전체 센서 Final-v0의 중앙 고정 Pull 평가를 확인한 뒤 Pull만 녹화하도록 요청했다. 최신 `logs/TEMP/2026-12-04/inspire_sweep_prof_final_v0/2026-12-03_22-39-44/model_12850.pt`를 사용한다. 두 시점 기존 recorder의 기본60초·1280×720·50fps를 적용했다.

프로덕션 환경과 기존 `record_two_views.py`는 변경하지 않았다. `outputs/pull_only_recording/record_pull.py`가 녹화 프로세스 안에서만 명령 샘플러와 reset 진입점을 감싼다. 타겟의 전체 OBB 중심을 선반 XY=(0,0)에 고정하고 목표 절대 XY=(+.07,0)/(+.10,0)을 reset마다 교대로 지정한다. 목표를 손 IK/장애물 배치 전에 고정하며 완성 장면에서 물체만 옮기지 않는다.

사선 `high_angle`과 내부 `inside_top_down` 두 카메라만 사용한다. 원래 recorder의 fresh native 손/장애물 배치 및 reset recovery/prefetch 비활성화를 유지한다. 타겟 종류와 스케일은 native 생성이며 한 프로세스의 물리 자산은 고정된다. 특정 평가768배치를 재생한 녹화가 아니라 같은 중앙 Pull 조건의 새 배치 시연이다. 짧은 영상의 성공률을 평가 성공률로 인용하지 않는다.

## 종료와 자막

native auto-reset 전에 종료 success·오차·종료 사유·step을 수집한다. 실제 terminal 결과를 각 영상 장면의7/10cm 및 episode 번호와 함께 자막에 표시한다. 원본 MP4는 보존하고 `_labeled.mp4`를 별도로 생성한다. 자막의 성공/실패는 해당 장면의 최종 판정이며 온라인 예측값이 아니다.

기존 recorder는 post-step/auto-reset 후의 프레임을 저장하므로 장면 경계는 metadata의 simulation time보다20ms 앞선 video frame time으로 계산한다. 마지막 reset 뒤1frame 등 미완료 장면도 별도 표시한다. Top-Down은+X(베이스 방향)가 화면 위쪽임을 출력 설명에 명시한다.

## 산출물·검증

[영상/장면별 설명](../../../../outputs/pull_only_recording/full_v0_center_pull_60s/README.md) · [녹화 metadata](../../../../outputs/pull_only_recording/full_v0_center_pull_60s/metadata.json) · [원본 영상/좌표 검증](../../../../outputs/pull_only_recording/full_v0_center_pull_60s/verification.json) · [자막 영상 검증](../../../../outputs/pull_only_recording/full_v0_center_pull_60s/caption_verification.json).

매 reset에서 실제 OBB 중심과 목표 좌표20µm 이내, 목표+X만 존재,7/10cm 교대를 검사한다. 두 원본과 두 자막 영상의3000frame/60초/1280×720/50fps를 실제 디코드로 확인하고2초 프레임을 추출해 렌더를 육안 검사한다. 프로덕션345파일·체크포인트 hash 보존, 문서 링크/수식·두 저장소 diff 검사를 수행한다. 새 학습·추가 센서/보상 변경은 없다.

## 최종 결과

두 원본/두 자막 MP4는 모두60.0초·3000frame·1280×720·50fps를 통과했다. native 생성 타겟은 `002_master_chef_can`, scale1.0788245다. 완료6episode 중7cm는2/3성공,10cm는1/3성공이며 마지막 reset 직후0.02초 장면은 미완료로 구분했다. 종료 오차 순서는10cm3.10실패,7cm1.77성공,10cm8.01실패,7cm1.99성공,10cm2.40성공,7cm3.35실패다. 이 작은 시연 비율은 앞선 평가 결과와 구분한다.

최초 SRT style 자막이 화면 중앙에 놓이는 것을 렌더 검사에서 확인하여, ASS의 명시적인1280×720좌표/26px폰트/좌상단 위치로 바꿨다. 최종 두 preview에서 손/타겟을 가리지 않고 목표·종료 판정을 읽을 수 있음을 확인했다. 원본은 불변이며 자막 판정은 reset 직전 native terminal 값이다. 실제영상 시간을 metadata의 post-step frame과 맞춰20ms 경계 차이도 반영했다.
