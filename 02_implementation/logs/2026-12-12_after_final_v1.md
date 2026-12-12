# 2026-12-12 After-Final-v1 구현 및 검증

## 목적과 기준

사용자가 요청한 Final-v1은 직전 [After-Final-v0](../environments/PROF_FINAL_GOAL_SPAWN_V7_ENVIRONMENT.md)의 자식으로 등록했다. 기존 Isaac-Inspire-Final-v1은 보존했다. 밀기를 끝낸 뒤 손 모양만 맞춰 받는 보상을 없애고, 추가 보상 때문에 후퇴와 전진을 반복하는 유인을 막는다. 장애물 최대 개수를 늘리되 불가능한 배치가 학습 지연으로 이어지지 않게 한다.

## 변경 전후와 영향

- 등록과 상속은 패키지 __init__.py, envs/prof_final_goal_spawn_envs.py, mdp/rewards/prof_final_goal_spawn.py, agent/prof_final_ppo_cfg.py에 추가했다. ID는 `Inspire-Sweep-After-Final-v1`, 실험명은 `inspire_sweep_after_final_v1`이다.
- mdp/common/prof_final_revision_spawn.py와 prof_final_goal_spawn_layout.py, mdp/event_functions/prof_final_goal_spawn.py에서 v1의 요청 범위를 0~6개에서 0~10개로 늘렸다. v1은 4,096개 후보 소진 시 유효한 배치만 유지한다. 가시성 실패 행만 배치 예산을 10→5→2→1→0처럼 줄인다. 원래 요청 수는 보존한다. 기존 IK 탐색과 실제 write 후 가시성 재검사는 유지했다.
- mdp/common/prof_revision_geometry.py에서 v0의 초기 중심 기준 12패드 평균을 [지문 법선 실험](2026-12-12_fingerprint_cos2_cma.md)의 normal 방식으로 바꿨다. test-v2의 현재 visible OBB와 손끝 표면점 기준 거리·방향은 유지한다. 엄지 3번, 나머지 2번 센서의 +Z와 중심 방향 사이 cos²에 0.05/(0.05+d)를 곱한다. 다섯 기여도의 평균 F는 0~1이다.
- mdp/reward_functions/prof_revision.py에서 전진은 기존 100에 (1+F)를 곱한다. 독립 0.85 Formation을 제거했고 runtime/prof_final.py는 활성 항만 기록한다. 후퇴는 −100에서 −200으로 변경했다. 접촉 및 정렬 계수가 최대 1이므로 동일 가중 거리의 왕복에서 두 항의 할인 전 합은 0 이하다. 다른 보상 및 시간 할인까지 합친 정책 행동을 보장하지 않는다.
- 실제 등록 설정을 비교했다. 환경은 max_obstacles, allow_partial_packing, formation_mode, contact_formation, sweep_progress 함수, sweep_retreat 가중치만 달라졌다. PPO는 실험명만 변경됐다. 16개 슬롯, 4방향 시작, 장애물 비용, LeakyReLU와 관측·제어는 동일하다.

## 최종 검증

- Windows 11 RTX 4070, seed 42, headless. `src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v1 --num_envs 2048 --max_iterations 6 --seed 42 --headless`로 36스텝씩 6회 실행했다. 초기화 제외 7.76, 7.11, 6.90, 6.93, 7.01, 7.15초로 평균 7.14초, 최대 7.76초다. 검증 작업 경로는 `outputs/after_final_v1_validation/train1`이다.
- `outputs/after_final_v1_validation/check.py --headless`에서 256환경을 8회 reset했다. 요청 평균 4.99개, 실제 4.10개, 부분 배치 655/2048, 10개 요청 176회 중 14회 전량 배치했다. 각 배치에서 한 스텝 후 회전행렬과 cosine_similarity로 재계산한 F가 일치했다.
- test_prof_final_spawn_v5/v6/v7, test_prof_final_spawn_observer, test_prof_revision, test_prof_revision_precision 총 162개 통과. 지문 법선만 회전, 부분 리셋, 왕복 보상, 네 번째 물체 배치 불가, 가시성 실패 행 예산 감소를 검증했다. ONNX 사용 중단 예정 경고 1건이 있었다.
- 장기 학습의 자세 개선과 모든 iteration의 10초 미만 여부는 확인하지 않았다. 장애물 요청 수만 균등하며 실제 개수는 공간과 가시성에 좌우된다.
