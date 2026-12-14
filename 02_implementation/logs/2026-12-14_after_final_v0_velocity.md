# After-Final-v0 팔 관절 속도 측정

실기 배포 전 움직임 확인을 위해 기존 보상 평가에 없던 부호 있는 관절 속도를 별도 수집했다. 환경 코드, 학습 설정과 정책은 그대로 두었다. [수집기](../../../../outputs/after_final_v0_velocity_7250/collect.py)를 env_isaaclab Python으로 --headless 실행하고 [분석기](../../../../outputs/after_final_v0_velocity_7250/analyze.py)로 집계했다.

## 측정 및 결과

지정한 2026-12-12 TEMP 내 2026-12-11_22-25-00의 최고 번호 model_7250.pt, SHA256 9e7438c4ab284047ff2a1e6d74cb6de6c4ef55473b6ceffafb128500fe7a0fdf. seed 42, 원래 관측과 초기화, 결정론적 추론. 480개 첫 에피소드 중 10초 종료 시 추적점 XY 오차 3cm 이하이며 물리 실패가 없는 success 272건을 전부 사용했다.

물리 갱신 직후 100Hz joint_vel을 기록했다. [6축 극값](../../../../outputs/after_final_v0_velocity_7250/signed.csv) 중 최대 +3.140172 rad/s는 env 410 wrist_3 0.72초, 최소 −3.140133은 env 376 wrist_1 0.08초다. [에피소드별 절대 피크](../../../../outputs/after_final_v0_velocity_7250/episodes.csv) 중앙값 1.969, P95 3.140. 3 rad/s 이상 32건, 첫 1초 이후 3건. 같은 축의 연속 최장 16샘플. 10ms 사이 부호 반전과 속도 변화량 5 rad/s 초과 동시 발생 4건. [시간 이력](../../../../outputs/after_final_v0_velocity_7250/signed.png).

## 검증과 한계

체크포인트 해시와 반복 번호, 6축 제한 3.14, 제어 주기마다 2회 수집 및 종료 전 속도 일치, 유한성, 1000×480×6 저장을 확인했다. 수집 명령 종료 코드 1이나 Saved 이후 traceback이 없고 NPZ 재개방 후 첫 종료와 실패 제외 조건, 272건 전체 피크를 독립 대조했다. 물리 엔진의 속도 잡음 경고가 있었다. 급반전 원인, 실기 추종, 접촉 안전성 및 실패 사례 속도는 미검증이다.

## 시간별 그래프 추가

사용자 요청에 따라 기존 극값 표와 개별 사례에 [6축 시점별 분포](../../../../outputs/after_final_v0_velocity_7250/joint_timeline.png)와 [개별 구간 확대](../../../../outputs/after_final_v0_velocity_7250/joint_detail.png)를 추가했다. [그림 코드](../../../../outputs/after_final_v0_velocity_7250/timeline.py)는 기존 NPZ에서 성공 272×1000시점×6축을 확인하고 0.01~10초의 부호 있는 rad/s를 표시한다. 각 시점의 최솟값·최댓값과 5~95백분위수는 서로 다른 환경에서 나올 수 있다. 개별 확대는 env 410과 456의 원시값이다. 그림과 극값을 대조했다. 추가 시뮬레이션이나 환경 변경, 실기 검증은 없다.
