# Hard-v0_3_4-IK-v4 — v2·v3 전체 접촉력과 원본 변위 비용

## 요청과 후속 확정

2026-12-01 새 환경 요청: 원본 `inspire_sweep_prof_revision_hard_v0_3_4_ik`를 기준으로 장애물 힘 페널티의 대상을 로봇 전체로 확대하고, 장애물 거리/변위 페널티는 원본 IK를 유지한다. 물체 배치와 손 초기화는 최신 v3를 따른다. 사용자는 이어서 **“로봇 전체 확대는 v2·v3와 같아야 한다”**고 명시했다.

이에 따라 힘 비용은 `obstacle_all_contact_load`·`ObstacleProtection`·`ProfRevisionShortSceneCfg`·v1 runtime을 v2·v3와 동일하게 직접 재사용한다. 물체에 발생한 모든 접촉 load를 유지하며 로봇 접촉만 별도로 추출하지 않는다. 직전 아이디어 논의의 도달 후 손 분리·대기 보상은 이번 범위에 포함되지 않는다.

작업 전 소스 저장소와 문서 저장소 HEAD 및 소스 SHA256은 [before.json](../../../../outputs/ik_v4_validation/before.json)에 보관했다. 시작 시 소스는 `IsaacLab` submodule 변경만 있었고 문서 저장소는 clean이었다. 사용자 변경·submodule 상태·학습 로그를 보존했다. 커밋이나 PPO 학습은 실행하지 않았다.

## 등록과 상속

| 항목 | v4 |
| --- | --- |
| Gym ID | `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v4` |
| EnvCfg | `ProfRevisionHardV0_3_4IKV4EnvCfg(ProfRevisionHardV0_3_4IKEnvCfg)` |
| runtime | v2·v3와 동일한 `ProfRevisionHardV0_3_4IKV1Env` 재사용 |
| RewardsCfg | `ProfRevisionHardV0_3_4IKV4RewardsCfg(ProfRevisionV0_3_4RewardsCfg)`; 원본 Hard-IK의 보상에서 파생 |
| SceneCfg | v2·v3의 `ProfRevisionShortSceneCfg` 재사용 |
| EventCfg | 최신 `ProfRevisionHardV0_3_4IKV3EventsCfg` 재사용 |
| PPO | `ProfRevisionHardV0_3_4IKV4PPORunnerCfg(ProfRevisionHardV0_3_4IKPPORunnerCfg)` |
| 실험명 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v4` |

## 최종 전체 대조

Isaac Sim의 실제 configclass 인스턴스를 생성하고 전체 `to_dict()`를 대조했다. 원본 인스턴스의 v4 생성 전후 설정과 원본 재생성 설정은 동일하다. **v3와 v4의 최종 EnvCfg 차이는 `rewards.obstacle_displacement`의 callable·params·weight 세 경로뿐이다.** [contract.json](../../../../outputs/ik_v4_validation/contract.json)에 전체 경로와14개 보상 설정을 보관했다.

| 항목 | 원본 Hard-IK | v4 | 요청 연결 |
| --- | --- | --- | --- |
| 장애물 힘 비용 | object→hand normal 합력 | v2·v3의 전체 접촉점 load; normal/friction 크기 합+정적normal 잔차 | 1 및 후속 확정 |
| load 상대 | 핸드 | 로봇 전체·target·다른장애물·정적접촉; v2·v3와 동일 | 1 및 후속 확정 |
| 힘 비용 계수 | weight−.04 | v2·v3와 동일 weight−.04/raw cap100 | 1 |
| 지지하중/허용힘 | 핸드 normal합력에서5N 허용 | v2·v3와 동일 실제질량 지지하중+5N 차감 | 1 |
| 센서·runtime | 원본 | v3 scene/runtime 전체 동일; 기존 핸드/촉각센서와 obstacle_load16개 | 1·3 |
| 장애물 변위 | 매 스텝 현재3D물리원점 변위 제곱합, 합산후cap.04/weight−300 | 동일 callable·params·weight | 2 |
| 물리 크기 | .9–1.1 | v3 동일 .9–1.5,17개 슬롯startup샘플/reset간고정 | 3 |
| Z·크기별 기하 | 실제bounds 기반 | v3 동일: spawnZ=1.05−minZ, 실제bounds·작업영역·충돌검사 | 3 |
| 목표/배치 | wide layout·최소6cm~안전경계 목표 | v3 short layout·목표5–10cm∩크기별 안전영역 | 3 |
| 내부 손 시작 | 양측Y창 | v3 동일: 손 전체가 밀기 반대쪽Y에3mm 이상 분리 | 3 |
| 외부 손 시작 | X .25–.50m 고정창 | v3 동일: X .28–.30m, 타겟 기준 반대쪽Y .10–.18m | 3 |
| 내부 실패/캐시 | 기존 재선정 | v3 동일: 같은command/장애물로 외부 먼저 시도·캐시 방향 재검사 | 3 |
| 복구/주차 | 기존 wide 초기화 | v3 동일: scene2round/hand1batch·인증복구·크기별 비활성주차 | 3 |
| roster/물성 | cylinder target+16 pool/활성장애물0–6·기존물성 | v3와 물리scene 전체 동일 | 3 |
| 관측 | 기존 policy/critic·obstacles | term·차원·순서·frame·노이즈·scale·clip·GT경계 모두 동일 | 보존 |
| 행동/제어 | arm6 OSC+hand6, 기존scale/clip/controller | 동일 | 보존 |
| 종료/성공 | 목표XY≤3cm·timeout10s·기존fall/tilt/shelf/TCP속도 | callable·params·순서 포함 동일 | 보존 |
| 주기 | physics .01s·decimation2·policy .02s | 동일 | 보존 |
| Curriculum | 비활성 | 동일 | 보존 |
| PPO | 원본 runner 수치/모델 | experiment_name만 변경 | 새 환경 식별 |

v4는 원본을 직접 상속하면서 v3의 reset 복구/주차/힘 계산용 필드를 명시한다. `obstacle_free_force_n=5`, `obstacle_free_displacement_m=0`, `obstacle_displacement_scale_m=.01`, `obstacle_displacement_max_cost=100`도 v3와 동일하다. 뒤3개는 공통 `ObstacleProtection`의 변위 진단 계산용이며 **v4 변위 reward에는 사용하지 않는다**. 원본 변위 함수는 `_initial_object_positions_w`와 현재 물리원점을 직접 읽는다.

## 전체 활성 보상

원본 대비 변경 term은 `obstacle_contact` 하나다. params는 기존 `free_force/max_cost` 대신 v2·v3와 동일한 빈 dict이며 임계값은 공통 상태에서 읽는다. 나머지13개 활성 term과 비활성 term, 순서를 보존한다. RewardManager가 rate에 weight와 policy dt를 한 번 적용한다.

| term | weight | 원본 대비 |
| --- | --- | --- |
| sweep_progress | +100 | 동일 |
| sweep_retreat | −100 | 동일 |
| reaching | +9.8 | 동일 |
| shelf_collision | −.5 | 동일 |
| shelf_failure | −3 | 동일 |
| obstacle_contact | −.04 | v2·v3 전체 접촉 load로 교체 |
| wrench_change | −.1 | 동일 |
| object_tilt | −30 | 동일 |
| obstacle_displacement | −300 | 동일; raw cap .04 |
| arm_action_limit | −3 | 동일 |
| hand_action_limit | −3 | 동일 |
| contact_formation | +.1715 | 동일 |
| action_rate | −.03 | 동일 |
| joint_velocity | −.03 | 동일 |

힘 항은 각 활성 장애물의 접촉점 normal 크기와 friction anchor 크기를 합하고, 동적필터로 설명되지 않는 전체normal 잔차의 norm을 더한다. 실제질량 지지하중·5N을 빼고 양수 초과량에 기존 지수비용을 적용하며 활성 장애물 비용합을100으로 제한한다. 각 physics substep의 비용을 policy step 안에서 평균한다. invalid sensor는 공통 방식대로 보수적으로cap처리한다. 정적메시 마찰과 다중정적접촉의 상쇄는 기존GPU API 한계이며 v2·v3와 동일하다.

변위 비용은 활성 비타겟 물체의 `||p_now-p_reset||²` 합을 .04m²에서 제한한 rate다. 가시OBB 여부와 무관하게 활성 물체를 계산하며 최대변위 이력이 아니다. 되돌아오면 현재 비용이 줄어든다. 단일 장애물1cm 변위는 rate−.03, policy dt .02s에서−.0006이다. cap에서는 rate−12/step−.24이며 에피소드 누적 상한이 아니다. v3의weight−.5/에피소드최대비용50과 구분한다.

## 구현 이력과 기존 환경 보존

1. 최초 해석은 별도 object→robot normal합력 필터17개를 추가하는 방식이었다. 해당 구현의 CPU119개·실제16환경 검증을 수행했지만, 사용자 후속의 “v2·v3와 동일”과 다르므로 최종 구현에서 전부 제거했다. 관련 `superseded_robot_only_result.json`은 폐기된 설계의 기록이며 현행 검증이 아니다.
2. 최종 구현은 기존 v2·v3 구성요소를 직접 재사용한다. 새 force helper·sensor class·runtime를 추가하지 않는다. 변경 소스는 등록·EnvCfg·PPO·RewardsCfg와 아래 공통 커널 인자 이름뿐이다.
3. 신규CPU커널 검사에서 기존 `_load_points(..., static, ...)`의 `static`이 Warp1.15 CPU C++ 코드의 예약어와 충돌하여 컴파일에 실패했다. 이를 `static_load`로 이름만 바꿨다. 입력순서·형·수식·분기·출력은 동일하며 기존v1~v3도 같은 커널을 사용한다. 3개 재현검사가 수정 후 통과했다. 센서 계산을 변경한 것이 아니라 CPU커널 컴파일 호환성을 복구한 것이다.

[source_audit.json](../../../../outputs/ik_v4_validation/source_audit.json)은 기존52개 class/function의 AST와 기존25개 Gym 등록문 보존을 확인한다. `_load_points`만 인자 alpha-renaming을 정규화한 뒤 전후 AST가 동일함을 검사한다. 기존 v0~v3의 수치·설정·reward 동작은 보존된다. [감사 코드](../../../../outputs/ik_v4_validation/audit_source.py).

## 검증

### CPU

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
$env:CUDA_VISIBLE_DEVICES=''
$taskTemp='outputs/ik_v4_validation/pytest_corrected_'+[guid]::NewGuid().ToString('N')
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -m pytest src/inspire_sweep_baseline/tests/test_prof_revision_hard_ik_v4.py src/inspire_sweep_baseline/tests/test_prof_revision_short.py src/inspire_sweep_baseline/tests/test_prof_revision_hard_v0_3_4_ik.py src/inspire_sweep_baseline/tests/test_prof_revision_precision.py src/inspire_sweep_baseline/tests/test_clutter_fusion_v1_0_contacts.py src/inspire_sweep_baseline/tests/test_clutter_fusion_v1_0_rewards.py --basetemp $taskTemp -q -p no:cacheprovider --tb=short
```

최종 **119 passed in9.04s**. 새4개 검사는 원본3D현재변위합·target/비활성제외·cap·복귀 시 비용감소, 공통실제Warp커널에서 반대방향8N+8N의 load16N 보존, friction3N 추가 시19N, 정적잔차4N 추가 시23N을 확인한다. 나머지는 v3 손방향/캐시/외부전환/큰물체/Z·기존 보상·접촉 회귀다. 최초 robot-only 설계의 테스트는 해당 코드 제거와 함께 대체했다.

### 실제 Isaac Sim

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u outputs/ik_v4_validation/validate_sim.py --headless --device cuda:0
```

Isaac Sim5.1/RTX4070/CUDA16환경/seed902174에서 실제 Gym/runner 로딩, 전체설정 대조, reset, policy4step, 부분reset[1,4,9]를 통과했다. 관측·보상finite, 초기scale .907033–1.494693, 장애물0–6개, 최소전체손–타겟Y간격11.468mm다. 테스트 전용으로 장애물1개를 upper_arm_link 위치로 이동한4physics step에서 핸드 접촉0N·원본handcost0인 상태에서도 전체load와 v4비용이 발생함을 확인했다. 강제접촉은 검증 코드에만 존재하며 실제초기화에는 적용되지 않는다.

첫 제한 실행은 사용자캐시 쓰기·외부USD자산 접근으로 진행되지 않아 검증 프로세스만 종료했다. 캐시·자산 접근 허용 실행으로 재시도했고, 사용자 후속 적용 및 커널 이름 수정 뒤 최종 명령도 exit0으로 완료했다. [검증 코드](../../../../outputs/ik_v4_validation/validate_sim.py) · [최종 결과](../../../../outputs/ik_v4_validation/result.json) · [최종 콘솔](../../../../outputs/ik_v4_validation/console_final.txt).

### 문서와 미검증 범위

변경Markdown5개 수식 검사와 두 저장소 `git diff --check`를 수행한다. 새 링크는 모두 존재한다. README의 기존 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락 링크는 작업 전부터 존재한 오류로 이번 범위에서 수정하지 않는다.

PPO학습·2048환경 처리속도/메모리·장기성공률·비핸드접촉 감소는 미검증이다. 팔 접촉이 비용으로 반영되는 것은 물리검사로 확인했지만 정책의 학습된 회피성능은 별도 평가가 필요하다. 도달 후 손 분리/대기 보상도 추가하지 않았다.

## 학습 실행

workspace 루트에서 Isaac Lab 환경의 Python으로 실행한다.

```bash
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v4 --num_envs 2048 --headless
```
