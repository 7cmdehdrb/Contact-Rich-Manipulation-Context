# Hard-v0_3_4-IK-v2 구현

현재 계약은 문서 하단의 **후속 수정 — weight −1·에피소드 상한100**을 따른다. 아래 최초 구현은 변경 전 이력이다.

작성일: 2026-11-30. 사용자 요청에 따라 IK-v1을 부모로 하는 새 환경을 추가했다. 1cm 허용 구간만 제거하고 정규화 기준 1cm와 weight −8을 유지한다. 기존 IK/v1은 보존한다.

## 기준·등록·상속

작업 전 workspace HEAD는 `0935d39137b89ba1e517333b173345e68954944d`, 문서 HEAD는 `fcbc0011edf3eac466f3ff6d753779825511a46b`다. 기존 `docs/SSH.md`와 문서 submodule 변경을 보존했다. `logs/rsl_rl`은 수정하지 않았다.

- task: `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v2`
- EnvCfg: `ProfRevisionHardV0_3_4IKV2EnvCfg` → `ProfRevisionHardV0_3_4IKV1EnvCfg`
- runtime: 부모와 동일한 `ProfRevisionHardV0_3_4IKV1Env` 재사용
- PPO: `ProfRevisionHardV0_3_4IKV2PPORunnerCfg` → `ProfRevisionHardV0_3_4IKV1PPORunnerCfg`
- 실험명: `inspire_sweep_prof_revision_hard_v0_3_4_ik-v2`

## 수식·영향

초기 유효 가시 OBB slot j의 초기 중심에서 현재 중심까지의 3D 거리 중 에피소드 최대값을 M으로 사용한다. 물리 substep 추적, 초기 source mapping, 부분 reset, step cache는 v1 그대로다.

```math
\Phi(M) = (M/0.01)^2
```

```math
r_t = -8\sum_j[\Phi(M_{j,t})-\Phi(M_{j,t-1})]
```

`obstacle_free_displacement_m`만 .01→0으로 바꾼다. `obstacle_displacement_scale_m=.01`, weight −8 유지. 보상 함수의 `/step_dt`와 manager의 `step_dt`가 상쇄되므로 위 식이 실제 step 보상이다. 초기 OBB의 최대 변위 1mm/1cm/2cm/3cm에서 단일 slot 누적 비용은 −.08/−8/−32/−72다. 1cm→2cm 증가 step 비용은 −24다. 원위치 복귀 환급과 이전 최대값 이내 반복 이동 비용은 없다. 미관측 장애물 및 정적 메시 접촉 계측의 한계는 [v1 구현 기록](2026-11-30_prof_revision_hard_v0_3_4_ik_v1_implementation.md)과 같다.

## 최종 전체 대조

| 구분 | 부모 v1 대비 v2 |
| --- | --- |
| 등록·EnvCfg·Runner | 새 task/자식 Cfg/실험명 추가 |
| 변위 허용 거리 | .01m → 0m |
| 변위 callable·weight·scale·term 순서·dt | 동일 |
| runtime·Scene·센서·Command·Event·reset | 동일 객체/클래스 상속·재사용 |
| Actor/Critic 관측·Action·제어·물리 | 동일 상속 |
| 나머지 보상·종료·성공·커리큘럼·일정·로그 키 | 동일 상속 |
| PPO 수치·정책 | 실험명 외 동일 상속 |

변경 3개 production 파일의 모든 기존 top-level AST 정의·등록을 작업 전 HEAD와 대조하여 전부 동일함을 확인했다. 추가는 파일별 하나뿐이다. v2 EnvCfg의 직접 상속과 유일한 수치 override가 허용 거리 0임을 확인했다. 공유 계산·기존 runtime는 수정하지 않았다.

## 실행·검증

```bash
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v2 --num_envs 2048 --headless
```

실제로 수행한 CPU 검사는 다음과 같다.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /home/min/miniconda3/envs/env_isaaclab/bin/python -m pytest src/inspire_sweep_baseline/tests/test_prof_revision_short.py src/inspire_sweep_baseline/tests/test_prof_revision_hard_v0_3_4_ik.py src/inspire_sweep_baseline/tests/test_prof_revision_precision.py -q -p no:cacheprovider
```

62개 통과(9.25초). 새 검사는 1mm 비용, 1cm→2cm의 −24 비용, 복귀·반복 무환급, step 분할과 무관한 누적 비용을 확인했다. 기존 v1의 1cm 허용 구간 검사도 통과했다. 최초 pytest 실행은 ROS 자동 plugin의 `lark` 누락으로 수집 전 실패하여, 외부 plugin 자동 로딩만 비활성화하고 재실행했다. production 3개 파일 compile 및 AST 대조 통과. Markdown 수식 5개 파일과 양 저장소 diff 검사가 통과했다. 변경 문서 링크 검사에서 기존 `PROF_REVISION_V0.md`의 `outputs/prof_revision_hard_scatter_20261125/before_after.png` 누락 1개를 확인했다. HEAD에도 같은 링크가 있으며 이번 추가 링크 오류는 없다. 실제 Markdown 렌더링은 수행하지 않았다.

GPU reset/step, Isaac Sim 전체 import, Gym 런타임 생성, 실제 학습과 장기 성능은 미검증이다. CPU 검사 통과를 물리·성능 검증으로 해석하지 않는다.


## 후속 수정 — weight −1·에피소드 상한100

2026-11-30 사용자 후속 요청으로 v2를 직접 수정했다. 기존 계수 −8의1/8인 −1로 변경하고, 장애물을 친 뒤 큰 변위 비용으로 학습이 중단될 가능성을 검토했다. 새 버전 등록은 추가하지 않았다.

### 위험 확인과 상한 선택

기존 잠재 비용은 상한 없는 제곱이다. weight를 −1로 낮춰도 단일 OBB의 최대변위1m는 비용 −10,000,10m는 −1,000,000이다. 선반 이탈·충돌 발사·큰 좌표 오류에서 큰 return/critic target이 가능하고, float32 제곱 overflow에서는 inf-inf→NaN이 가능하다. 이 문제를 실제 학습 중단 사건으로 재현한 것은 아니며, 수식·코드상 가능한 위험이다. NumericalPPO의 return/value-loss 한도는 기본1e6이며 이 보상항을 미리 제한하지 않는다.

선택한 상한은 **전체 OBB 합산 에피소드 잠재 비용100**이다. 이는 정상 영역의1–3cm 비용1–9를 유지하고 큰 이탈의 비용만 제한하려는 설계값이며, 학습으로 최적화한 값은 아니다. 단일 OBB는10cm에서 상한에 도달하고, 여러 OBB는 합계 기준으로 더 일찍 도달한다. step 비용만 자르면 reset까지 큰 비용이 반복될 수 있어 잠재 비용 자체를 제한한다.

```math
P_t = \min\left(\sum_j\left(\frac{M_{j,t}}{0.01}\right)^2,100\right)
```

```math
r_t = -(P_t-P_{t-1}),\qquad -100\leq\sum_t r_t\leq0
```

정상 입력에서 최대변위의 단조 증가와 차액 지급을 유지한다. 동일 최대거리 내 반복 이동·복귀 환급은 없다. 초기 유효 가시 OBB만 포함하고, 부분 reset 시 초기화도 유지한다. 변위 자체의 제곱 전에 각 거리값을 상한에 대응하는 거리로 제한하여 overflow를 막고, 추적 거리 NaN/Inf는 잠재 비용을 한 번 포화시킨다. 이는 보상값만 유한하게 만들며 비정상 물리 상태·관측까지 복구하지 않는다.

| 단일 OBB 최대변위 | 최초 v2 | 현재 v2 |
| --- | --- | --- |
| 1mm | −.08 | −.01 |
| 1cm | −8 | −1 |
| 2cm | −32 | −4 |
| 3cm | −72 | −9 |
| 10cm | −800 | −100 |
| 1m | −80,000 | −100 |

### 코드·최종 대조

- `mdp/rewards/prof_revision.py`: v1 RewardCfg 직접 상속의 v2 RewardCfg 추가, `obstacle_displacement` weight만−1로 override. callable·term 순서·나머지 term은 부모 유지.
- `envs/prof_revision_envs.py`: 기존 v2에 위 RewardCfg와 `obstacle_displacement_max_cost=100.` 및 양의 유한 상한 검증 추가. free0/scale.01 유지.
- `mdp/common/prof_revision_obstacle_protection.py`: 공통 capture가 증가량 helper를 호출한다. cap 설정이 없는 v1은 기존 연산 순서 그대로의 uncapped 분기를 사용한다. v2만 capped aggregate potential 분기를 사용한다.
- runtime·등록·PPO·Scene·Command·Event·reset·관측·action·제어·물리·나머지13개 보상·종료·커리큘럼·일정·로그 키는 변경하지 않았다. 기존 작업트리와 학습 로그를 보존했다.

작업 시작 source7개 파일을 `/tmp/hard_ik_v2_before_cap.json`에 snapshot한 뒤 AST를 대조했다. 기존 정의 중 변경은 v2 EnvCfg와공통 ObstacleProtection의 capture 호출뿐이다. 기존 RewardCfg·runtime·PPO·등록은동일하다. 실제 자식 class body를 최소 base stub 위에서 실행하여 weight−1/cap100과 잘못된cap(0/음수/NaN/Inf) 거부를 확인했다. 이는 Isaac Sim 전체 Cfg import 검증은 아니다.

### 검증·미검증

앞서 기록한 CPU pytest 명령으로 **65개 통과(8.47초)**. 추가 검사는 작은 변위 비용과1cm→2cm 차액−3, 전체slot 합산100, step분할과무관한 누적상한,상한도달후추가비용0,1e30/Inf/NaN에서도유한한증가량,다른step_dt에서도최종보상−100을 확인했다. 기존v1 uncapped 경로는64×16 무작위입력에서원본수식과bitwise일치했다. 기존부분reset·v1회귀도통과했다. 변경production7개파일compile과AST대조통과.

문서수식·변경링크·양저장소diff검사를수행한다. 기존환경설명에HEAD부터존재하는before_after.png누락1개는이전작업과같다. GPU reset/rollout/PPO 및 장기 학습은 실행하지 않았다. 이 비용항의 유한 상한을 검증했으며, 다른 관측·물리 이상·보상항으로 인한 학습 중단까지 방지한다고 보장하지 않는다.
