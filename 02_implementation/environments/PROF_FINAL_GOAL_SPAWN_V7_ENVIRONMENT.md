# Inspire-Sweep-After-Final-v0 (기존 GoalSpawn-v7), v1 및 v2

## Fast Pull v6 · v7 · v8

세 환경은 [Fast 실행 조건](#final-fast-v1-pull)을 유지한다. 일반 Reaching은 실시간 물체 경계 상자(OBB) 중심과 EEF의 3차원 거리, 반경 10 cm, 가중치 4.9를 사용한다. 목표 성공 판정은 기존 10초 만료 시 XY 오차 3 cm 이하와 실패 제외 조건을 유지한다.

| Gym ID | 직접 부모 | 학습 실험명 | Finger Reaching | Hook Formation | 전진 / 후퇴 |
|---|---|---|---:|---:|---:|
| `Inspire-Sweep-Final-Fast-v1-Pull-v6` | Fast v3-v0 | `inspire_sweep_final_fast_v1-pull-v6` | 15 | 없음 | 100 / −200 |
| `Inspire-Sweep-Final-Fast-v1-Pull-v7` | Fast v6 | `inspire_sweep_final_fast_v1-pull-v7` | 15 | 0.5 | 100 / −200 |
| `Inspire-Sweep-Final-Fast-v1-Pull-v8` | Fast v4-v0 | `inspire_sweep_final_fast_v1-pull-v8` | 15 | 0.5 | 150 / −300 |

- `finger_reaching`은 매 스텝 물체 중심에서 목표 반대쪽으로 향하는 수평 벡터를 OBB 로컬 XY에 투영한다. 해당 방향 ±60° 이내, 아래에서 20~80% 높이인 측면까지 가상 손끝 5개 중 최단 3차원 거리를 구한다. 목표 방향이 정의되지 않으면 접근 보상을 지급하지 않는다.
- 이 거리를 5~150 mm로 제한하고 초기화 시점부터 에피소드 최단 기록이 줄어든 양(m)에 15를 곱한다. 최대 합은 2.175이며 반복 접근에 중복 지급하지 않는다.
- v7·v8의 `hook_formation`은 같은 측면까지 10 mm 이하, 현재 유효한 손과 타겟 접촉, 최근 3스텝 중 2회 이상 접촉 인식, 힘 정렬도 0.3 이상, 현재 물체 낙하·기울기 실패 없음이 동시에 성립한 최초 1회에 0.5를 지급한다. 실제로 접촉한 손가락의 링크까지 구분하지 않는다.
- 후면 거리와 기록은 보상 전용이다. Actor·Critic 입력, 기존 Formation과 정렬도 8제곱, 물리·제어, 배치와 PPO gamma 0.995를 유지했다. v8은 [v4](#after-final-v1-pull-v4)의 관절·행동 비용과 장애물 변위 1.5 cm 이후 선형 비용도 유지한다. [전체 대조·검증](../logs/2026-12-15_fast_pull_v678.md)

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Final-Fast-v1-Pull-v6 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Final-Fast-v1-Pull-v7 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Final-Fast-v1-Pull-v8 --num_envs 2048 --headless
```

## Final-Fast-v1-Pull

2026-12-15 DRL cost 패치 7개를 반영했다. 아래 세 환경은 [4시 45분 접근 실험](#pull-v3-v0--pull-v4-v0--pull-v5-v0)의 환경 설정과 PPO 설정을 각각 직접 상속한다.

| Gym ID | 부모 접미사 | 학습 실험명 |
|---|---|---|
| `Inspire-Sweep-Final-Fast-v1-Pull-v3-v0` | After-Final-v1-Pull-v3-v0 | `inspire_sweep_final_fast_v1-pull-v3-v0` |
| `Inspire-Sweep-Final-Fast-v1-Pull-v4-v0` | After-Final-v1-Pull-v4-v0 | `inspire_sweep_final_fast_v1-pull-v4-v0` |
| `Inspire-Sweep-Final-Fast-v1-Pull-v5-v0` | After-Final-v1-Pull-v5-v0 | `inspire_sweep_final_fast_v1-pull-v5-v0` |

환경 설정은 `fast_drl_cost=True`가 추가되고 PPO 설정은 실험명만 바뀐다. 기준점은 현재 추적 OBB 중심에서 선반 좌표 (+63.47, +48.70, +100) mm다. 접근 반경 10 cm와 목표 XY 성공 반경 3 cm, 각 부모의 가중치와 일정을 유지한다.

공통 observer의 GPU 작업 공간, Warp 출력 뷰 재사용, 손목과 PPO의 유한값 검사가 최적화된다. Fast는 추가로 렌더링 없는 환경의 센서 표시 해제, 마지막 물리 서브스텝의 변위 비용 계산, 자동 리셋의 손목 관측 재마스킹, 같은 스텝의 기울기·선반 충돌 결과 재사용을 켠다. 패치 전후의 비교에는 패치 전 저장본을 사용한다. [상세 검증과 한계](../logs/2026-12-15_final_fast_pull.md)

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Final-Fast-v1-Pull-v3-v0 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Final-Fast-v1-Pull-v4-v0 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Final-Fast-v1-Pull-v5-v0 --num_envs 2048 --headless
```

## Pull-v3-v0 · Pull-v4-v0 · Pull-v5-v0

2026-12-15 추가했다. 세 환경은 각각 [Pull-v3](#after-final-v1-pull-v3), [Pull-v4](#after-final-v1-pull-v4), [Pull-v5](#after-final-v1-pull-v5)를 직접 상속하고 Reaching 기준점만 이동한다. 실험명은 부모 이름에 `-v0`을 붙인다.

선반을 위에서 보고 로봇 쪽 +X가 6시, 오른쪽 +Y가 3시다. 현재 추적하는 타겟 OBB 중심 기준으로 4시 45분 방향에 수평 8 cm, 위로 10 cm를 더한다. 선반 좌표에서 `reach_offset_shelf_m`은 약 (+0.063468, +0.048701, +0.100000) m다. 물체의 이동은 따라가고 물체 자체의 회전에 따라 시계 방향이 바뀌지는 않는다.

EEF와 이 점의 3차원 거리 중 10 cm를 초과한 부분의 감소량에 기존 계수를 곱한다. 반경 안의 추가 접근 이득은 0이다. 타겟 추적과 목표 오차, 정렬, 전진·후퇴, XY 3 cm 성공 판정에는 기존 중심을 쓴다. 손가락 접촉을 강제로 생성하지 않는다. [위치 선정과 검증](../logs/2026-12-15_pull_reach_v0.md)

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v1-Pull-v3-v0 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v1-Pull-v4-v0 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v1-Pull-v5-v0 --num_envs 2048 --headless
```

## After-Final-v1-Pull-v3

`Inspire-Sweep-After-Final-v1-Pull-v3`는 Pull-v1의 환경과 PPO를 직접 상속한다. v3부터 장애물 배치, 손 명령 변화 비용과 선반 종료를 세 버전에 공통 적용한다. v1에서 보인 우회 접근이 장애물 환경에서도 나타나는지 확인하는 기준이다. v4와 v5도 v3의 배치를 사용한다. 세 환경 모두 +X ±15° 목표, EEF와 타겟의 3D 접근 반경 10cm, 목표 XY 성공 반경 3cm와 gamma 0.995를 유지한다.

### 세 버전의 손 명령과 선반 종료

`action_rate`는 팔과 손 각각 6개 원시 명령의 전 스텝 대비 변화 제곱합을 그룹별로 100에서 자른 후 팔 1배, 손 0.5배로 합한다. 전체 계수는 v3·v5 −0.03, v4 −0.01이다. 명령 한도 초과와 관절 속도는 각 버전의 기존 계산을 유지한다.

`shelf_failure`는 손목 프레임이 선반 루트 Z + 1.05 m에서 40 mm 미만이거나 선반 6차원 속도 노름이 0.1 초과, 초기 위치 대비 변위가 50 mm 초과이면 발생한다. 손목 기준은 수평 자세에서 손바닥 위와 엄지 위 옆면의 접촉 높이 중앙값 35 mm와 45 mm의 중간이다. 손가락만으로 종료하지 않는다. 종료 마스크를 보상에서 그대로 사용해 같은 스텝에 한 번 −75를 부과한다. 별도 연속 비용 `shelf_collision`은 유지한다. [측정 조건과 검증](../logs/2026-12-14_pull_shelf_update.md)

### 세 버전의 공통 배치

처음부터 장애물 0~10개를 요청한다. 리셋에서는 기존 금지 영역과 정면 오른쪽 부채꼴의 합집합을 사용한다. 부채꼴 꼭짓점은 타겟의 회전된 경계 상자 중심, 중심 방향은 선반 +Y이고 총각은 120°다. 반경은 타겟 외접원 반경에 12cm를 더한 값이다. 일반 장애물과 왼쪽 지정 장애물 모두 판정 원이 부채꼴 안에 들어오면 배치할 수 없다. 원호와 양쪽 선분에 접하기만 하는 경우는 허용한다.

장애물 외접원 반경 r에 아래 배수를 곱해 금지 영역과의 간격을 검사한다. 5,000회부터 2,500회마다 3/14씩 총 7회 줄인다. 실제 형상, 선반 경계와 물체 사이 여유는 유지한다. 1r 미만 단계에는 실제 형상의 일부가 금지 영역에 들어갈 수 있다.

| 시작 iteration | 0 | 5,000 | 7,500 | 10,000 | 12,500 | 15,000 | 17,500 | 20,000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 반경 배수 | 2 | 1.7857 | 1.5714 | 1.3571 | 1.1429 | 0.9286 | 0.7143 | 0.5 |
| v5 장애물 계수 비율 | 10% | 22.86% | 35.71% | 48.57% | 61.43% | 74.29% | 87.14% | 100% |

리셋에서 손과 타겟을 결정한 후 정면 왼쪽인 선반 −Y에 장애물을 시도한다. 두 배치 원의 Y 방향 여유는 30~80mm이고 중심 X 차이는 40mm 이하다. 기존 장애물을 재사용하거나 한 자리만 교체한다. 기존 장애물이 없으면 1개까지 추가할 수 있고 상한은 10개다. 유효한 후보가 없으면 빈 장면도 그대로 둔다.

예상 손 경로를 비우는 후보가 우선이다. 그 경로에 한해 지정 장애물 한 개에 예외를 허용한다. 초기 손과 팔, 타겟 이동 선분, 물체 간 여유 및 선반 경계 조건은 항상 적용한다. 타겟과 지정 물체를 정면에서 볼 수 있는지 관측 잡음 적용 전에 확인한다. `Reset/left_placed_fraction`은 전체 리셋 중 배치 비율이고 `Reset/left_path_exception_fraction`은 전체 리셋 중 경로 예외를 쓴 비율이다.

## After-Final-v1-Pull-v4

`Inspire-Sweep-After-Final-v1-Pull-v4`는 [Pull-v3](#after-final-v1-pull-v3)과 같은 배치에서 미는 행동이 늘어나는지 비교한다. 진행 +150, 역행 −300, 접근 +4.9, 명령 변화 −0.01, 관절 속도 −0.015, 팔·손 한도 초과 각 −1.5, 선반 실패 −75를 적용한다. 장애물 합성 변위 비용은 1.5cm까지 제곱식, 이후 접선으로 이어지는 선형식이며 10cm에서 포화한다. 접근 반경 15cm 실험은 이전 버전의 기록이다.

## After-Final-v1-Pull-v5

`Inspire-Sweep-After-Final-v1-Pull-v5`는 [Pull-v3](#after-final-v1-pull-v3)에서 장애물 페널티만 점진적으로 높인다. v1의 접촉 계수 −0.12와 변위 계수 −1.5에 표의 비율을 곱한다. 초기 계수는 −0.012와 −0.15다. 계수는 현재 학습 iteration에 맞춰 진행 중인 에피소드에도 적용한다. 변위 비용은 v1의 제곱식을 유지한다. 센서 기준과 종료 조건은 동일하다.

실험명은 각각 `inspire_sweep_after_final_v1-pull-v3`, `inspire_sweep_after_final_v1-pull-v4`, `inspire_sweep_after_final_v1-pull-v5`다. 기존 동명 실행과 구분할 때는 저장된 설정과 실행 시점을 확인한다. [변경 전후와 검증](../logs/2026-12-14_pull_v345.md)

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v1-Pull-v3 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v1-Pull-v4 --num_envs 2048 --headless
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v1-Pull-v5 --num_envs 2048 --headless
```

## After-Final-v1-Pull

**After-Final-v1-Pull-v0·v1·v2**는 Test-v2의 당기기와 장애물 일정을 유지한다. Reaching 반경과 PPO gamma는 각각 25cm·0.98, 10cm·0.995, 25cm·0.995다. EEF와 타겟 추적점의 3D 접근 반경만 실험 변수이며 목표 성공 반경은 XY 3cm다. [전체 ID와 검증](../logs/2026-12-13_after_final_v1_pull.md)

## After-Final-v2

**Inspire-Sweep-After-Final-v2**는 v1에서 금지 구역 침범 판정용 장애물 반경만 0~10,000 iteration에 걸쳐 1.5r에서 0.5r로 선형 감소시킨다. 이후 0.5r를 유지하며 새로 리셋되는 장면에만 적용한다. 기간은 forbidden_radius_iterations로 지정한다. 실험명은 inspire_sweep_after_final_v2다. 이동 경로, 손과 로봇의 금지 구역 형상, 실제 크기, 선반 경계, 물체 간 거리, 0~10개 요청과 부분 배치는 그대로 유지한다. [검증 기록](../logs/2026-12-13_after_final_v2.md)

## v1-Test-v2 당기기 실험

**Inspire-Sweep-After-Final-v1-Test-v2**는 v1의 보상을 유지하고 선반 +X 방향 ±15°로만 당긴다. 장애물 요청 상한은 5,000 iter부터 3,000 iter마다 2개씩 늘어 17,000 iter에 10개가 된다. 실험명은 `inspire_sweep_after_final_v1-test-v2`다. 초기에는 장애물이 없다. 이후 리셋마다 0부터 현재 상한까지 균등하게 요청하며 일부만 배치될 수 있다. 목표 거리 5~15cm가 불가능한 시작점은 다시 뽑는다. [검증 기록](../logs/2026-12-13_after_final_v1_test_v2.md)

## v1-Test-v1 장애물 페널티 실험

`Inspire-Sweep-After-Final-v1-Test-v1`은 v1의 직접 자식이다. 실험명은 `inspire_sweep_after_final_v1-test-v1`이다. 장애물 접촉 가중치를 −0.12에서 −0.24로, 변위 가중치를 −1.5에서 −3.0으로 변경했다. Goal, Target, Obstacles는 부모의 EEF 기준을 유지한다. [검증 기록](../logs/2026-12-12_after_final_v1_test_v1.md)

## v1-Test-v0 관측 실험

`Inspire-Sweep-After-Final-v1-Test-v0`은 v1을 상속한다. 실험명은 `inspire_sweep_after_final_v1-test-v0`이다. Goal XYZ, 초기 인식 Target과 Obstacles의 중심·회전은 로봇 root 기준이다. 각 OBB의 크기는 자체 축 기준이며 회전은 xyzw 순서다. EEF 자체의 자세는 원래 BASE 기준이다. Finger Poses와 손목 F/T는 EEF 기준이고 이전 팔 행동은 EEF 상대 명령이다. 손가락 구동값과 촉각 접촉 상태는 좌표 변환하지 않는다. [검증 기록](../logs/2026-12-12_after_final_v1_test_v0.md)

## v1 변경점

`Inspire-Sweep-After-Final-v1`의 `AfterFinalV1EnvCfg`, `AfterFinalV1RewardsCfg`, `AfterFinalV1PPORunnerCfg`는 각각 아래 v0 구성을 상속한다. 실험명은 `inspire_sweep_after_final_v1`이다.

- 장애물을 0~10개 균등 요청한다. 4,096개 후보에서 다음 장애물을 놓지 못하면 이미 놓은 것만 유지한다. 목표물이 가려진 행은 요청 예산을 절반으로 줄여 재시도한다. 물체 간격과 손·경로 보호 기준, 실제 배치 후 가시성 검사는 유지한다.
- v6-test-v2의 다섯 손끝 거리와 현재 visible OBB 중심 방향을 유지하고 법선은 엄지 sensor_3, 나머지 sensor_2의 local +Z를 쓴다. 손가락별 거리 가중치 0.05/(0.05+d)와 cos²의 곱을 평균해 F를 얻는다. d의 단위는 m다.
- 독립 Formation을 제거했다. 스텝당 전진은 `100 × (1 + F) × precision_positive`, 후퇴는 `−200 × precision_retreat`다. `ProfRevision/formation_raw`에서 F를 확인할 수 있다. [실험과 검증](../logs/2026-12-12_after_final_v1.md)

## v0 기준 구성

[활성 환경](../08_ACTIVE_ENVIRONMENTS.md) · [개발·검증 기록](../logs/2026-12-11_goal_spawn_v7_implementation.md) · [기준 V6 계약](PROF_FINAL_GOAL_SPAWN_V6_ENVIRONMENT.md)

사용자가 지정한 [4방향 초기 배치 HTML](../../../../outputs/visualizations/goal-spawn-v6-scene-init-standalone.html),12개 패드 방향 보상,장애물 비용3배(직전 V7의2배) 및 V6-test-v2의 LeakyReLU 인코더를 조합한 환경이다. V7의 공개 ID를 After-Final-v0로 변경했으며 V6와 이전 환경은 유지한다.

## 등록과 독립 구성

| 역할 | 등록·클래스 |
| --- | --- |
| Gym ID | `Inspire-Sweep-After-Final-v0` |
| Experiment name | `inspire_sweep_after_final_v0` |
| EnvCfg | `envs/prof_final_goal_spawn_envs.py::ProfFinalGoalSpawnV7EnvCfg` |
| 직접 CFG 부모 | Isaac Lab `ManagerBasedRLEnvCfg`; 기존 프로젝트 EnvCfg 상속 없음 |
| Events | `mdp/events/prof_final_goal_spawn.py::ProfFinalGoalSpawnV7EventsCfg`; 직접 선언 |
| Rewards | `mdp/rewards/prof_final_goal_spawn.py::ProfFinalGoalSpawnV7RewardsCfg`; 직접 선언 |
| PPO | `agent/prof_final_ppo_cfg.py::ProfFinalGoalSpawnV7PPORunnerCfg`; 직접 `RslRlOnPolicyRunnerCfg` 상속 |
| Runtime | 기존 `runtime/prof_final.py::ProfFinalGoalSpawnV6Env` 재사용 |

CFG 상속과 실행 함수 재사용을 구분한다. Scene·Action·Command·Observation·Termination 구성요소와 runtime·native reset·IK/FK·observer·보상 함수는 재사용한다. 기존 EnvCfg의 post-init을 호출하여 설정을 복사하지 않는다. resolved V6-test-v2와 전체 설정을 대조하며 최종 차이는 배치 geometry 함수·4방향 시작 옵션·formation mode·세 reward weight·슬롯 관측 callable·변조 확률2개·부피 우선 observer의10개 경로다. Gym ID/experiment name을 After-Final-v0로 변경했으며 기존 파일·내부 V7 클래스명은 유지한다. PPO 차이는 experiment name뿐이다.

## 배치

선반 local X±20cm,Y±50cm를 유지하며 +X가 베이스 쪽이다. 시작 S는 타겟 cooked XY OBB 외접원 반지름 R에 대해 X 절댓값+R≤20cm,Y 중심 절댓값≤35cm다. 목표 G는 X 절댓값+R≤20cm,Y 절댓값+R≤50cm와 S–G 거리5–15cm만 적용하며,목표 외접원 경계에 별도 여유를 더하지 않는다.

`atan2(G_y-S_y,G_x-S_x)`의4방향에 따른 손 시작 조건은 다음과 같다.

| 방향 | 각도 구간 | 시작 조건 |
| --- | --- | --- |
| +X | −15°≤θ≤15° | 기존 ΔY 부호 반대쪽 전체 손 Y 간격≥3mm; ΔY=0이면 +Y쪽 |
| −X | θ≥165° 또는 θ≤−165° | EEF의 Hₓ<Sₓ; Y 부호 제한 없음; 내부 후보만 사용 |
| +Y | 15°<θ<165° | 전체 손이 타겟 −Y쪽,간격≥3mm |
| −Y | −165°<θ<−15° | 전체 손이 타겟 +Y쪽,간격≥3mm |

HTML의 방향별 예시16개를25%씩 샘플링하는 분포로 해석하지 않는다. 목표는 기존 V6의 전방위 feasible angle/ray 샘플러를 유지한다. −X에서 EEF X 조건을 손 전체 X 간격 조건으로 강화하지 않는다. 다른 물리 안전 조건은 유지한다.

손 내부 후보 EEF X는 약−19.9~19.9cm,Y±44.9cm다. −X에서는 X 상한을 S 중심보다 작게 제한하고 전체 Y 범위를 사용한다. 기타 방향의 외부 후보는 기존 X28.1~29.9cm,타겟 root 기준 반대쪽 Y offset10–18cm를 유지한다. fresh 후보의4방향 판정은 실제 rotated target center를 사용하고,공유 자세에도 동일한 Hₓ/Sₓ 및 전체 손 Y 간격을 재검사한다. 로봇 자세·손 굽힘·기울기·IK condition·손 자체 간섭·타겟/선반/팔 충돌·이동 통로 검사는 생략하지 않는다.

장애물 요청 수는0–6 균등이며17개 물리 pool 중 타겟1개와 최대 장애물6개를 활성화한다. 원래와 같은4096개 랜덤 후보에서 전체 장애물 원이 선반 안에 들어가고,반지름0.5r 원이 S/G/H 보호영역 밖에 있도록 배치한다. 물체 간 분리와 정면 부분 가시성도 유지한다. 성공한 행의 물체 수를 줄여 실패를 감추지 않는다.

V7은 `mdp/common/prof_final_goal_spawn_layout.py`의 Warp fused circle pack을 사용한다. N×4096의 보호영역 거리 행렬들을 반복 할당하는 대신,행별 단일 GPU kernel에서 target capsule·손 외피3개 triangle sweep·팔 상자·이전 물체·선반 경계를 검사한다. Torch 기준과 CPU/CUDA 수락 결과를 대조한다. 장애물 최종 yaw·root offset·실제 observer는 기존 함수를 사용한다.

## 손가락 방향 보상

손끝5개를 제외한 tactile pad12개(손바닥1+엄지3+나머지 손가락 각2)의 표면 중심과 각 pad의 local +Z를 사용한다. 기준점은 `_obb_target_pos_w`,즉 **초기 보이는 부분 OBB의 노이즈 없는 GT world 중심**이다. 2026-12-11 후속 점검에서 기존 noisy 중심 참조를 수정했다. `_snapshot`의 frontal observer가 계산한 visible fragment를 사용하며,전체 물체 root 중심으로 대체하지 않는다. Actor는 기존 `_perceived_target_pos_w`의 noisy snapshot을 계속 입력받는다. 보상 기준은 reset 때 갱신하고 episode 중에는 고정하며,정책 입력을 추가하지 않는다.

```math
R_{\mathrm{finger}}=w_f\frac{1}{12}\sum_{i=1}^{12}
\left(\frac{\mathbf{n}_i\cdot(\mathbf{c}_{\mathrm{vis,GT}}-\mathbf{p}_i)}
{\|\mathbf{n}_i\|\,\|\mathbf{c}_{\mathrm{vis,GT}}-\mathbf{p}_i\|}\right)^2,
\qquad w_f=0.85.
```

0°/180°를 모두1,90°를0으로 취급한다. 퇴화한 방향은0으로 처리한다. θ² 지수식이 아니며 이번 요청대로 cos²를 사용한다. 거리나 실제 접촉 게이트를 이 항에 곱하지 않는다. 접촉·힘 방향으로 제한하는 주 진행 보상은 V6 그대로다.

이전 보상은 손끝5개의 proximity×cos² **합**에 weight0.1715였다. 이론적 rate 상한은0.8575/s다. 이번에는12개 **평균**에0.85를 곱하여 패드 수에 따른12배 증가를 차단하고,rate 상한을0.85/s로 유지한다. 정책 dt0.02초에서 최대0.017/step이다.

`logs/TEMP`의 실제 마지막1000iteration 평균 formation episode rate는 V5 0.305308,V6 0.326784,V6-test-v2 0.337547/s다. 저장된 V6-test-v2 model7500으로 새 배치를520step 실행한 mean cos²는0.367003이므로0.85 적용 예상 rate는0.311952/s다. weight 선택용 단기 보정이며 V7 학습 수렴·성능의 증거로 사용하지 않는다.

## 나머지 보상·관측·학습

| 보상 term | V6 weight | After-Final-v0 weight |
| --- | ---: | ---: |
| sweep_progress | 100 | 100 |
| sweep_retreat | −100 | −100 |
| reaching | 9.8 | 9.8 |
| contact_formation | 0.1715(5개 합) | 0.85(12개 평균) |
| obstacle_contact | −0.04 | −0.12 |
| obstacle_displacement | −0.5 | −1.5 |
| shelf_collision | −0.5 | −0.5 |
| shelf_failure | −3 | −3 |
| wrench_change | −0.1 | −0.1 |
| object_tilt | −30 | −30 |
| arm_action_limit / hand_action_limit | 각−3 | 각−3 |
| action_rate / joint_velocity | 각−0.03 | 각−0.03 |

장애물 force free5N,변위 free0·scale1cm·raw cap100 및 함수·dt 적용 방식은 유지하고 두 weight를 직전 V7에서 추가2배로 강화하여 V6 대비3배로 설정한다. 기존 TEMP 궤적을 유지한다고 가정하면 전체 페널티 중 약8.4–12.6%로 추정하며,수렴 후 실측 비중을 보장하는 값은 아니다. 목표 거리·힘 방향8제곱 및3→1cm 완화·성공 $d\le0.03$m·episode10초·기존 실패 종료를 유지한다. 활성 curriculum은0개다.

Actor/Critic 관측 그룹은 `policy`108D+`obstacles`176D다. 각자의 장애물 encoder는 valid 마스킹 후176→128→64→32→16,세 hidden **LeakyReLU(negative_slope=.01)**를 사용한다.16D embedding과 직접108D를 합한124D head는256→128→64,ELU다. flatten encoder가 아니다. 행동은 팔6+손6의12D,OSC·손 mimic·관절 한계·센서·물성·타겟8종·생성 시0.9–1.5배는 V6와 같다.

관측 가능한 장애물 조각이16개를 넘으면 **clean visible-fragment OBB의 부피(sizeX×sizeY×sizeZ)가 작은 것부터 제외**하고 큰16개를 남긴다. 투영 폭·물리 객체 전체 부피·노이즈가 섞인 size를 사용하지 않는다. 목표 OBB 선택은 기존대로 유지한다. overflow status2는 truncation 통계로 기록하고 reset을 계속하며,실제 물체를 제거하거나 재배치하지 않는다. sampler와 최종 snapshot 모두 `observe_goal_spawn_volume_batch`를 사용한다. 이 선별 후 기존 perception noise·BASE Y 정렬·1% 누락/교환을 적용한다.

장애물 슬롯은 reset 시 **noisy visible-part OBB 중심의 robot base Y 오름차순**(작은 Y부터,사용자 지정 왼쪽 우선)으로 정렬한다. 각 감지 슬롯을 독립적으로1% 확률로 누락하고 뒤쪽 항목을 당긴다. 이후 유효한 인접 슬롯 쌍마다1% 확률로 두 OBB 전체의 순서를 교환한다. 과거 Revision의 인접 교환 방식과 동일하게 뒤쪽 pair는 앞쪽 교환 결과를 본다. 따라서 교환이 발생한 pair는 Y 정렬의 의도된 예외다. MASK는 항상 유효 prefix+0 suffix이며 빈 슬롯11값 전체가0이다. OBB 중심·size·quaternion의 기존 연속 noise는 유지한다.

정렬·누락·교환은 초기 관측 생성 때 한 번만 수행하고 episode 중에는 고정한다. 1개 물리 객체가 여러 visible fragment로 나뉘면 각 fragment 슬롯을 독립 처리한다. BASE는 정렬 기준이며 encoder로 들어가는 BBOX 좌표는 기존 EEF 기준을 유지한다. Actor/Critic이 같은 변조 관측을 받는다. 별도 slot index/mask로 처리하므로 clean OBB·source 연결·물리 객체·장애물 비용과 손가락 GT 보상 기준은 보존한다. 기존 `observation_swap_probability=.1`은 OBB 경로에서 사용되지 않던 legacy 인자다. V7의 실제 활성 확률은 `obstacle_slot_swap_probability=.01`, `obstacle_slot_dropout_probability=.01`이며 다른 환경에는 새 경로가 활성화되지 않는다.

기본2048환경,물리dt.01초·decimation2·정책dt.02초,PPO36step·8epoch·4minibatch,gamma.98·lambda.95 등 V6-test-v2의 학습량을 유지한다. 속도 목표를 맞추려고 환경 수나 PPO 갱신 횟수를 줄이지 않는다.

## 배치 실패 처리와 실행

목표 ray의 수치 실패는 valid mask로 해당 행만 재추첨한다. 손 IK/FK 후보 부족은 incomplete로 반환하고,packing 부족은 complete=false로 처리하여 남은 행의 손/명령을 다시 찾는다. 최종 관측의 `TargetOccludedError`는 `retry_occluded_target=True`로 해당 행만 다시 배치한다. 기존 finite budget의 `RuntimeError` sampler는 호출하지 않는다. 잘못된 설정·shape·자산·실제 GPU 오류까지 숨기는 포괄적 예외 처리는 없다. 모든 난수/형상 조합의 유한시간 완료나 장기 무중단을 증명한 것은 아니다.

workspace root에서 실행한다.

```bash
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v0 --num_envs 2048 --headless
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn_v7.py --headless --num_envs 64 --steps 520 --stress-reset
```

실제 CPU/GPU 검사·공식 학습 iteration 시간·checkpoint 및 장기 미검증 범위는 [개발·검증 기록](../logs/2026-12-11_goal_spawn_v7_implementation.md)을 따른다. benchmark 산출물은 [검증 폴더](../../../../outputs/prof_final_goal_spawn_v7_validation/)에 저장한다. workspace의 기존 `logs/TEMP`와 `logs/rsl_rl`은 수정하지 않는다.

초기 구현 단계의109개 CPU/CUDA 회귀와 native64의 실제 IK/packing/가림 실패 주입 복구,동일 seed/부분reset 보존을 통과했다. 공식2048환경·16iteration의 평균7.345초/최대7.87초로16회 모두10초 미만이다. **권장 평균7초 미만에는 미달**했다. 실제 마지막 formation episode rate는0.310325/s였다. checkpoint의 actor/critic 및 양쪽 encoder 갱신·유한 loss를 확인했다. 장기 학습 성능은 미검증이다.

2026-12-11 첫 후속 코드 감사 당시에는 슬롯이 source/fragment 출력 순서였고 BASE 좌우 정렬이 없었다. 이후 사용자 요청으로 위의 BASE Y 오름차순·누락/인접 교환 각1%·빈 슬롯 압축을 V7에 직접 적용했다. 손가락 보상은 앞선 감사에서 수정한 clean visible-part GT 기준을 유지한다. CPU/CUDA41개와 실제64환경32step에서 보상 노이즈 독립성을 확인했다. 앞선16iteration 속도·지급량은 이 GT 수정 전 noisy 중심 버전의 결과이며 수정 후 공식 학습을 다시 실행한 수치는 아니다. [후속 감사·페널티 비중](../logs/2026-12-11_goal_spawn_v7_implementation.md#후속--제어관측gt-보상-감사와-장애물-비용-비중).


앞선 슬롯 변경 직후,이번 부피/weight/ID 변경 전 공식2048환경4iteration도 exit0으로 완료했다. **평균7.54초·최대8.10초**,4회 모두10초 미만이며 권장 평균7초 미만에는 미달했다. 회귀163개·native64환경520step/자동64episode reset·slot prefix/빈 행0·seed/부분reset·실패 주입 복구를 확인했다. [슬롯 변경·검증·학습 시간](../logs/2026-12-11_goal_spawn_v7_implementation.md#후속--장애물-슬롯-base-y-정렬과1-변조).


최종 After-Final-v0 변경 후 RTX3090·2048환경8iteration은 **평균7.52125초·최대8.50초**,모두10초 미만이며 권장 평균7초 미만에는 미달했다. 회귀167개(CPU/CUDA 실제 조각 초과 포함),native64/64step·overflow status2 reset 지속·기존 실패 주입 복구 및 최종 checkpoint의 양쪽 encoder 갱신/전체 finite를 확인했다. 기존 장기 로그 환산 장애물 비중8.35–12.59%와 달리 이번 초기8회 실측은1.41171%다. 초기 hand_action_limit 비용이 커서 수렴 후 비중을 이 수치로 예측하지 않는다. [최종 ID·부피·weight·학습 검증](../logs/2026-12-11_goal_spawn_v7_implementation.md#후속--after-final-v0-id와-부피-우선-슬롯-및-비용-추가2배).
