# 2026-12-12 After-Final-v1-Test-v0 관측 좌표계 실험

사용자 요청에 따라 [v1](2026-12-12_after_final_v1.md)의 자식에서 로봇이 움직여도 고정된 장면 관측을 유지하도록 했다. 패키지 등록 ID는 `Inspire-Sweep-After-Final-v1-Test-v0`, 실험명은 `inspire_sweep_after_final_v1-test-v0`이다.

## 구현과 대조

- envs/prof_final_goal_spawn_envs.py의 AfterFinalV1TestV0EnvCfg에서 부모 초기화 후 goal_pos, target_obs_state, obstacles.initial_positions만 교체했다. agent/prof_final_ppo_cfg.py의 AfterFinalV1TestV0PPORunnerCfg는 실험명만 바꿨다. 등록된 두 설정을 각각 직렬화해 차이를 확인했다.
- Goal은 기존 goal_position_in_root를 재사용했다. mdp/common/prof_revision_geometry.py에서 기존 OBB 변환을 공용화하고 mdp/observation_functions/prof_final.py에서 로봇 root 역변환으로 중심과 회전을 표현했다. 초기 인식 노이즈, OBB 자체 축 크기, xyzw, 슬롯 순서·누락·교환·0 채움은 보존했다. 현재 물체의 실제 위치는 정책에 추가하지 않았다.
- Finger Poses와 보정한 손목 힘·토크는 EEF 축, 이전 행동 중 팔 6축은 EEF 상대 명령이다. 사용자 확인에 따라 이 항목과 제어를 유지했다. EEF pose 자체는 이미 BASE 기준이다. 관절·손 구동량과 17개 촉각 상태는 공간 벡터가 아니다. 보상과 리셋은 v1과 같다.

## 검증

Windows headless, seed 42. `outputs/after_final_v1_test_v0_validation/check.py`에서 64환경 초기 관측과 12스텝을 회전행렬로 독립 대조했다. 정책 108D, 장애물 176D이며 64환경 모두 리셋 없이 EEF가 최대 8.97 mm 이동하는 동안 Goal, Target, Obstacles가 일정했다. 검증 스크립트의 비교 함수 범위 오류를 수정한 뒤 재실행했다.

test_prof_final_perception.py에 임의로 회전·이동한 BASE와 EEF 이동 검사를 추가했다. 관련 7개 테스트 파일 182개 통과, ONNX 경고 1건. 같은 검증 폴더에서 공식 train.py로 64환경 2 iteration 학습을 완료했다. 장기 학습 성능 및 실센서 축 보정은 검증하지 않았다. 입력 차원은 같아도 좌표 의미가 달라 v1과 별도 학습한다.
