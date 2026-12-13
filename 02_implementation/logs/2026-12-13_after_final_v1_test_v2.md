# 2026-12-13 After-Final-v1-Test-v2 당기기 실험

사용자가 관찰한 당기기 실패를 조사하기 위해 장애물이 없는 초기 구간과 단계별 난이도를 구성했다. 기준은 main e501ce2이며 기존 IsaacLab 및 문서 작업트리 변경을 보존했다. [부모 환경 계약](../environments/PROF_FINAL_GOAL_SPAWN_V7_ENVIRONMENT.md)

## 최종 대조

| 항목 | After-Final-v1 | 직접 자식 Inspire-Sweep-After-Final-v1-Test-v2 |
| --- | --- | --- |
| 등록 | AfterFinalV1EnvCfg | AfterFinalV1TestV2EnvCfg, 동일 ProfFinalGoalSpawnV6Env |
| PPO | AfterFinalV1PPORunnerCfg | AfterFinalV1TestV2PPORunnerCfg, 실험명만 inspire_sweep_after_final_v1-test-v2 |
| 목표 | 가능한 전체 방향 | 선반 +X 기준 ±15°, 거리 5~15cm 유지 |
| 장애물 요청 상한 | 10 | 초기 0, 5000/8000/11000/14000/17000부터 2/4/6/8/10 |

mdp/common/prof_revision_layout.py에서 가능한 각도 구간을 당기기 범위와 교차한다. prof_final_revision_spawn.py에서 불가능한 행은 시작점과 yaw를 다시 뽑고 손 탐색 재시도에도 같은 제한을 사용한다. 따라서 선반 앞쪽의 시작점 분포도 달라진다. CurriculumOnPolicyRunner가 전달하는 learning_iteration으로 리셋 시 요청 수의 균등분포 상한만 바꾼다. 진행 중인 장면과 물리 용량, 부분 배치 규칙을 유지한다.

실제 등록 설정 전체 비교에서 pull_half_angle_deg와 obstacle_cap_schedule만 추가됐다. Scene, Command, Event 설정, 관측, 행동, 보상 함수와 가중치, 종료, 기존 Curriculum Manager 및 로그 키는 동일하다. 부모 클래스와 등록은 변경하지 않았고 두 옵션이 없는 경로는 기존 전체 방향과 고정 상한을 사용한다.

## 검증

workspace 루트 env_isaaclab에서 실행했다.

```powershell
python outputs/after_final_v1_test_v2_validation/check.py --headless
python -m pytest -q src/inspire_sweep_baseline/tests/test_prof_final_spawn_v5.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v6.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v7.py
```

GPU seed 42, 64환경에서 0과 각 전환 직전 및 해당 iteration, 90000을 직접 지정해 12회 reset 및 각 1 step을 실행했다. 768개 모두 각도와 거리 범위, 요청 상한 및 실제 수 이하 조건을 통과했다. 17000에서 요청 최대 10개와 실배치 최대 9개, 90000에서 각각 10개였다. 회귀 검사 91개 통과. PPO 학습과 정책 성능은 검증하지 않았다. 이 비교만으로 보상과 환경 중 실패 원인을 확정할 수 없다.
