# After-Final-v1-Pull 세 환경

2026-12-13. [당기기 분석](2026-12-13_after_final_v1_test_v2_pull_audit.md)에서 관찰한 직접 접근 편향을 분리해 실험한다. 사용자가 기존 당기기 실험을 공통 조건으로 선택했다. 비교 기준 Inspire-Sweep-After-Final-v1-Test-v2는 원래 10cm, gamma 0.98이다.

| Gym ID | EEF 접근 반경 | gamma | 실험명 |
| --- | ---: | ---: | --- |
| Inspire-Sweep-After-Final-v1-Pull-v0 | 25cm | 0.98 | inspire_sweep_after_final_v1-pull-v0 |
| Inspire-Sweep-After-Final-v1-Pull-v1 | 10cm | 0.995 | inspire_sweep_after_final_v1-pull-v1 |
| Inspire-Sweep-After-Final-v1-Pull-v2 | 25cm | 0.995 | inspire_sweep_after_final_v1-pull-v2 |

## 부모와의 대조

패키지 __init__.py에 세 ID를 추가했다. envs/prof_final_goal_spawn_envs.py의 AfterFinalV1PullV{0,1,2}EnvCfg와 agent/prof_final_ppo_cfg.py의 대응 PPORunnerCfg가 각각 AfterFinalV1TestV2EnvCfg와 AfterFinalV1TestV2PPORunnerCfg를 직접 상속한다. ProfFinalGoalSpawnV6Env와 CurriculumOnPolicyRunner를 그대로 사용한다. 최초 확인 중 클래스 속성 algorithm 참조가 실패해 인스턴스 초기화 후 gamma만 지정하도록 수정했다.

Reaching은 3D 거리 초과분 감소량에 기존 가중치 9.8을 적용한다. 목표 XY 성공 반경 3cm와 10초 종료, +X ±15° 당기기, 장애물 요청 상한 0→2→4→6→8→10개(5000, 8000, 11000, 14000, 17000회), Arm 6축·Hand 6축, 관측 108+176, 보상·종료·물리·관측·행동·PPO 나머지 항목은 [부모 계약](../environments/PROF_FINAL_GOAL_SPAWN_V7_ENVIRONMENT.md)을 유지한다.

## 검증

workspace 루트 env_isaaclab에서 실행했다.

```powershell
foreach ($variant in 0,1,2) { python outputs/after_final_v1_pull_validation/check.py --headless --variant $variant }
python -m pytest -q src/inspire_sweep_baseline/tests/test_prof_final_spawn_v5.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v6.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v7.py
```

기존 소스 스냅샷 대비 신규 정의·등록 외 AST 동일. 실제 Gym 등록에서 불러온 전체 환경·PPO 설정을 부모와 비교해 표의 차이만 확인했다. 두 반경 각각 ±1mm와 경계값에서 초과 거리·진척 부호를 검증했다. 관련 테스트 104개 통과. 동일 Isaac Sim 인스턴스에서 v0가 완료된 뒤 v1 생성이 진행되지 않아 해당 검사 프로세스를 종료하고 검증 스크립트에서 버전별로 프로세스를 분리했다. Gym은 낮은 버전에 대한 경고를 표시하나 지정한 ID를 로드한다. GPU 64개 환경에서 각 12시점(초기, 각 전환 직전과 직후, 90000회) reset·첫 step, ±15°와 요청 상한, 유한 보상, 관측 차원, 접근항 상태 대조 통과. v0는 result.log, v1과 v2는 v1.log, v2.log에 각각 12개 결과가 있다. v1은 PASS 뒤 PowerShell이 종료 코드 1을 반환했으며 Python traceback 없이 Gym 경고가 NativeCommandError로 기록됐다. 장기 학습 및 성능은 미검증이다.

학습은 프로젝트 루트에서 아래 명령의 버전만 바꿔 실행한다.

```powershell
.\IsaacLab\isaaclab.bat -p src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v1-Pull-v0 --headless --num_envs 2048
```
