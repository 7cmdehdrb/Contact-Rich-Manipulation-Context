# After-Final-v1-Test-v1 장애물 페널티 실험

사용자가 [장애물 간섭 평가](2026-12-12_obstacle_p95.md) 이후 간섭을 더 줄이기 위해 v1의 장애물 페널티 가중치를 두 배로 요청했다. 기준 커밋은 5a05fd5f32b65a248e7d398d9b4d4b59ea89cdf1이다.

패키지 __init__.py에 `Inspire-Sweep-After-Final-v1-Test-v1`을 등록했다. envs/prof_final_goal_spawn_envs.py의 AfterFinalV1TestV1EnvCfg는 AfterFinalV1EnvCfg를 직접 상속한다. 부모가 초기화할 때 접촉 가중치를 다시 설정하므로 부모 초기화 후 장애물 접촉 −0.12→−0.24, 변위 −1.5→−3.0을 지정했다. agent/prof_final_ppo_cfg.py에서는 v1의 실험명만 `inspire_sweep_after_final_v1-test-v1`로 변경했다.

공식 train.py로 seed 42, 64환경, headless PPO 2회를 완료했다. 각 4.76초와 3.73초였으며 활성 보상표에서 두 값을 확인했다. outputs/after_final_v1_test_v1_validation과 기존 outputs/after_final_v1_validation/train1의 env.yaml 및 agent.yaml 전체를 대조했다. 실행 인자와 로그 경로를 제외하면 두 가중치와 실험명만 다르다. EEF 관측, 최대 장애물 10개, 지문 Formation, 전진 100, 후퇴 −200, 제어와 종료 조건은 유지했다. 2,048환경 속도와 학습 후 간섭·성공률 변화는 미검증이다.
