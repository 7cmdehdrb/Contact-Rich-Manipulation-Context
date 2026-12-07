# GoalSpawn-v6 여섯 항목 동작 점검

[현재 환경 계약](../environments/PROF_FINAL_GOAL_SPAWN_V6_ENVIRONMENT.md) · [실제64환경 검증 JSON](../../../../outputs/prof_final_goal_spawn_v6_contract_audit/report.json) · [점검 스크립트](../../../../outputs/prof_final_goal_spawn_v6_contract_audit/run.py)

## 요청·범위·검증

사용자는 v6의 물성/크기·손 초기화·OSC/손 제어·가시 OBB/노이즈·장애물 가시성·밀기 보상이 제대로 적용되는지 확인하도록 요청했다. 현재 목표 경계 완화가 반영된 동일 task를 읽고 별도64환경의 실제 초기화와16step을 검사했다. 환경 구현은 수정하지 않았다. 점검 전후 활성 패키지 Python590개 해시가 동일함을 확인했다.

```powershell
python -u outputs/prof_final_goal_spawn_v6_contract_audit/run.py --headless
python -m pytest -q -p no:cacheprovider src/inspire_sweep_baseline/tests/test_prof_final_perception.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_observer.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v6.py src/inspire_sweep_baseline/tests/test_bounded_osc.py src/inspire_sweep_baseline/tests/test_sweep_simple_finger.py
```

Windows11/RTX4070/Isaac Sim5.1, seed42/137,64환경. 실제 점검 JSON `status=passed`, CPU87개 통과. 실제 학습을 재실행하거나 기존 로그를 변경하지 않았다. 최초 점검기는 마스크0인 빈 OBB 슬롯의 zero quaternion까지 유효 회전처럼 비교해 실패했다. 무효 슬롯은 전체 정보0이므로 이를 회전 비교에서 제외하고 재실행했다. 수정은 점검 스크립트에만 적용했고 최종64환경 검사 전체가 통과했다.

## 1. 질량·마찰·크기

활성 경로는 `ProfRevisionEventsCfg.object_physics(mode=startup)` → `wrench_refactor.initialize_physics`다. `realistic_physics.sample_episode_properties`의 Gaussian 에피소드 샘플러를 호출하지 않는다. 실제 활성 경로는 uniform이다.

| 항목 | 실제 설정 | 적용 시점 |
| --- | --- | --- |
| 물체 질량 | 각 물체 독립 uniform0.345–0.750kg, 기존0.230–0.500kg×1.5 | startup |
| 물체 크기 | 각 root 독립 uniform scale0.9–1.5, XYZ 같은 비율 | spawn/cooking |
| 물체 마찰 | 정지0.235–0.395, 운동0.188–0.316 | startup |
| 선반 마찰 | 정지0.213–0.417, 운동0.170–0.334 | startup |
| 손 마찰 | 정지0.295–0.875, 운동0.236–0.700 | startup |

마찰은 role별4096쌍의 유한 uniform bucket에서 뽑고 물체는17×환경수 각 row에, 선반/손은 환경마다 적용한다. combine mode는 average다. 크기에 맞춰 형상과 관성을 구성하고 질량 변경 시 관성도 질량 비율로 갱신한다. 질량과 scale은 독립이며 일정 밀도로 묶지 않는다.

실제1088개 body의 PhysX 질량/관성을 설정 버퍼와 대조했다. 질량0.345213–0.749139kg, scale0.900691–1.498523이었다.136개 USD root의 scale을 메타데이터와 직접 대조했다. 선반/물체/손의 실제 collider material 값이 적용 버퍼와 일치했다. 물체/선반은 첫 실제 collider, 손은 선택된 hand collider를 비교했다. reset seed를 바꿔도 질량·마찰·크기는 exact 동일했다. **에피소드마다 재추첨하는 물성/크기 랜덤화는 아니다.**

근거: [물성 적용](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/wrench_refactor.py), [크기 스포너](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/revision_spawners.py), [v6 기반 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_final_envs.py).

## 2. 초기 손 자세·손가락

`HandPostureSampler.sample`은 roll/pitch/yaw 후보를 각각±10°/±5°/±15°에서 뽑으며 합성 기울기10° 이하와 자가 충돌 조건을 적용한다. 높이 후보 jitter는±2cm다.6개 normalized drive 범위는 채널 순서대로0–0.30,0–0.55,0–0.55,0–0.55,0–0.50,0–0.15다. URDF 상한과 mimic 관계로12개 실제 손 조인트 상태를 계산해 `write_joint_state_to_sim`으로 기록한다. reset 후 hold target도 같은 자세로 설정한다.

실제64환경에서6개 drive와3개 rpy 모두 분산이 있었고 수락된 고유 drive 자세는48개, 합성 기울기 최댓값9.7255°였다. 실제 손12개 조인트와 hold target이6개 drive/mimic 계산과 일치했다. 다른 reset에서 손 자세가 바뀌었다.

v5에서 상속한 공유 인증 자세 풀을 재사용하며 현재 목표·선반·충돌 적합성은 재검사한다. 따라서 매 reset마다 새로운 연속 자세를 완전히 독립 추첨하는 방식은 아니며, IK/충돌 거절과 풀 재사용에 따라 최종 수락 분포가 달라진다.

근거: [초기 자세 계산](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_initial_pose.py), [현재 손 선택/공유](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_revision_spawn.py).

## 3. 팔 OSC·손 Joint Position Control

총12D 행동은 팔6D+손6D다. 실제 팔 term은 `SweepOnlyClippedOSCAction`이며 EEF body offset까지 포함한 제어점과 현재 EEF 축을 명령 프레임으로 사용한다. 상대 pose OSC, motion6축·force target0축·고정 임피던스·관성 디커플링·중력보상이다. 팔 joint PD stiffness/damping은0이고 최종 출력은 joint effort target이다.

actual EEF offset=(0,0,0.1427)m이다. EEF의+X action0.1이0.003m EEF-local 이동 목표로 변환됨을 실제 센서 pose에서 독립 계산해 대조했다. 팔 joint stiffness/damping0, 유한 OSC effort를 확인했다.

손 term은 `NormalizedFingerJointPositionAction`이다.6D 입력을0–1로 clamp한 뒤 각 drive의 URDF radian 상한을 곱하고 mimic 비율로12개 joint position target을 만든다. 위치 목표는 절대값이며 delta가 아니다. actual 손 stiffness=1.2, damping=.06, effort limit10Nm/velocity limit1rad/s 설정이다. `[0,.2,.4,.6,.8,1]` 입력에 대한 실제12개 position target이 매핑식과 일치했다.

근거: [OSC](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/action_functions/wrench_refactor.py), [손 제어](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/action_functions/sweep_simple.py), [6drive→12joint](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/hand_kinematics.py).

## 4. 가시 부분 OBB·EEF frame·노이즈

reset의 정면 observer가 실제 전체 OBB를 가시 구간으로 잘라 OBB를 계산하고 clean snapshot을 저장한다. 타겟은 기준을 통과한 가시 조각 중 가장 넓은 조각이다. 그 snapshot에 perception noise를 적용하여 actor용 버퍼를 별도로 보관한다. 노이즈는 robot base에서 XY 위치σ3mm, 각 크기σ3%, yawσ2°, 바닥 support residualσ0.3mm이며 각각 표준 정규 표본을±3σ로 제한한다. yaw만 흔들고 base 기준 upright를 유지하며, Z 중심은 noisy height의 절반과 support residual에 연동한다.

actor target10D는 현재 EEF 기준 중심XYZ + OBB 자체 축 크기XYZ + 현재 EEF 기준 quaternion XYZW다. OBB 크기를 EEF AABB로 다시 계산하지 않는다. 실제 policy[60:70]과 장애물16×11D를 world로 독립 복원해 noisy 버퍼와 대조했다. 실제 XY noise 표준편차2.866mm·상대 크기 오차 표준편차3.148%였으며 설정의3σ 범위에 들어갔다.

**물체/장애물의 world snapshot과 가시성 마스크는 초기 시점에 고정되고, 매 step 현재 EEF 좌표계로만 재표현한다.** 실제16step 동안 이 고정과 변환을 확인했다. 물체가 이동할 때 초기 시각 snapshot을 물체 현재 위치로 갱신하지 않는다. 보상·성공 판정용 clean/live OBB는 별도 경로다.

근거: [정면 snapshot](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/prof_revision.py), [활성 노이즈](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/prof_final.py), [EEF 관측](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/prof_revision.py).

## 5. 보이는 장애물만 관측

초기 shelf+X 정면에서−X 방향의 XY 정사영 가림을 계산한다. 가시 폭은 max(2cm, 원래 투영 폭의20%) 이상이어야 한다. 통과한 장애물 가시 조각만 최대16슬롯에 들어가며 완전 가림/너무 작은 조각은 mask0 및 나머지 정보0이다. 한 물체가 여러 조각으로 나뉠 수 있으므로 슬롯 수와 물리 장애물 수는 다를 수 있다. overflow는 가장 넓은16개 조각을 유지한다.

실제64환경 actor mask168개 valid slot과 버퍼가 일치했고 invalid slot 전체가0이었다. 별도 통제 장면에서 완전 가림은 제외, 부분 가림은 축소 OBB,5mm의 작은 가시 조각은 제외됨을 실제 observer로 확인했다.

이 조건은 **초기 물체끼리의 XY 기하 가림 모형**이다. 실제 RGB/depth 점군이나 완전한3D 가시성 판정이 아니며, 높이 차이·손/로봇·프레임의 렌더링 가림까지 검사하지 않는다. 가시성 마스크를 실행 중 다시 계산하지 않는다.

근거: [v6 observer](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_observer.py), [실제 가림 계산](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_obb_gpu.py).

## 6. 밀기 보상 접촉·각도·근거리 규칙

actual state=`ProfFinalGoalSpawnV6State`, reward=`precision_sweep_progress`, weight100이다. 양의 진행 보상은 아래 조건을 모두 사용한다.

- 타겟–손 접촉의 정상하중 합≥0.01N. 상쇄될 수 있는 합력 norm으로 접촉을 대체하지 않는다.
- 현재 제어step에서 유효 접촉이 있고 decimation의 센서 샘플이 모두 유효해야 한다. 현재 step의 두 substep 중 접촉은 OR, validity는 AND다.
- 최근3개 제어step 중2개 이상에서 유효 접촉이 있어야 한다.
- 정렬 계수 c는 목표 XY 단위 방향과 평균 접촉력XY의 내적을 **3D 접촉력 norm**으로 나누고0–1로 clip한다. 먼 구간 계수는 c의8제곱이다.
- 목표 잔여거리3cm 이상은 c⁸을 전부 적용,3→1cm는 smoothstep으로1까지 완화,1cm 이하는 각도 계수1이다. 가까워져도 위 접촉 조건은 유지한다.
- 별도 거리 민감도는6cm에서1배,0cm에서2배로 부드럽게 증가한다. step의 가중 이동량은 이 민감도의 적분 차이로 계산한다. 진행과 후퇴 거리 가중에 쓰이며 후퇴 감점은 접촉으로 차단하지 않는다.

실제 runtime 연결과 센서 집계 경로를 확인했고 native16step의 보상 유한값과 이전520step/학습 근거를 대조했다. CPU 검사는 각도·거리 경계, 현재 접촉/valid 차단,3D 힘 norm, 부분reset 등을 포함한다.

근거: [접촉 집계](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/stabilize_sweep_contact.py), [진행/거리 상태](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py), [runtime 연결](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/prof_final.py).

## 해석과 미검증 범위

확인한 범위에서 기능은 현재 코드의 계약대로 적용된다. 물성/크기의 startup 고정, 인증 손 자세 재사용, 초기 고정 시각, XY 가시성 근사는 현재 설계의 실제 제한이며 에피소드별 물성 재추첨이나 live3D camera 관측으로 해석하지 않는다. 물리적으로 긴 조작 궤적의 추종 성능이나 정책 성공률을 이번 짧은 점검으로 새로 평가한 것은 아니다.
