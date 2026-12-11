# GoalSpawn-v7 독립 CFG 구현과 학습 검증

[환경 계약](../environments/PROF_FINAL_GOAL_SPAWN_V7_ENVIRONMENT.md) · [사용자 지정 배치 HTML](../../../../outputs/visualizations/goal-spawn-v6-scene-init-standalone.html) · [직전 패드 실험](2026-12-11_v6_pad_alignment_cma.md)

## 요청·기준·작업 범위

사용자는 GoalSpawn 계열에4방향 배치 HTML,12개 non-tip pad의 관측 OBB 중심에 대한 cos² 보상,기존 수준의 보조 보상 weight,장애물 힘·변위 weight1.5배를 적용한 새 환경을 요청했다. 기존 CFG 상속을 끊고 `envs/`의 별도 Python 파일로 구분하며 실제 공식 학습으로 iteration10초 미만·권장7초 미만을 확인하도록 요청했다. 후속으로 V6-test-v2의 장애물 LeakyReLU 인코더 사용을 명시했다. 함수·runtime 재사용은 허용됐다.

workspace 기준 HEAD `468e239802d1087facf3be9430dc2b07f3eb2a0c`. 작업 시작 시 사용자의 `docs/SSH.md`,문서 저장소의 encoder log 변경·새 HTML/benchmark/USD/pad alignment 문서,이전 standalone 최적화 script가 존재했다. 이를 보존한다. 활성 패키지 Python348개의 [작업 전 SHA](../../../../outputs/prof_final_goal_spawn_v7_validation/source_before.json)를 저장했다.

## 구현 전후와 영향

새 task는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v7`,experiment name은 `inspire_sweep_prof_final_goal_spawn_v7`다. [별도 EnvCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_final_goal_spawn_envs.py)는 `ManagerBasedRLEnvCfg`만 상속하며 resolved V6 계약을 직접 선언한다. Events/Rewards/PPO도 직접 구성한다. 기존 runtime `ProfFinalGoalSpawnV6Env`와 Scene/관측/제어/종료·계산 함수를 재사용하며 runtime의 Python 상속을 제거했다는 의미는 아니다.

| 변경 항목 | 변경 전 | V7 |
| --- | --- | --- |
| −X 목표의 손 시작 | 반대 Y쪽 전체 손 간격 | Hₓ<Sₓ,Y 제한 없음,내부 시작 |
| 나머지 방향 | ΔY 반대쪽 손 | 동일;±15°/±165°는 X구간 |
| formation | 손끝5개 distance×cos² 합,0.1715 | non-tip pad12개 cos² 평균,0.85 |
| formation 기준 중심 | 현재 clean OBB 중심 | Actor와 같은 초기 frozen noisy OBB 중심 |
| 장애물 힘/변위 weight | −0.04/−0.5 | −0.06/−0.75 |
| 장애물 인코더 | V6-test-v2의 LeakyReLU(.01) | 동일 |
| packing 실행 | N×4096 Torch 거리 행렬 | 동일 후보·원/보호영역 규칙의 fused Warp kernel |

공통 helper의 새 동작은 `four_direction_hand_start=True` 또는 `formation_mode='pad_alignment_mean'`에만 활성화된다. 기존 V6와 다른 GoalSpawn 환경은 해당 옵션이 없으므로 기존 계산·난수 소비를 유지한다. 공유 손 은행은 완성 장면을 재생하지 않고 로봇 자세만 공유하며,현재 target yaw/size·경로·선반·방향 조건을 매번 재검사한다. −X 후보는 외부fallback으로 전환하지 않고 부족한 행의 명령을 다시 샘플링한다. 목표의 방향을25%씩 강제하지 않는다.

## 보상 weight 근거

[읽기 전용 TEMP 학습 집계](../../../../outputs/prof_final_goal_spawn_v7_validation/reference_training_metrics.json)는 다음 세 실제 run의 scalar 전체를 읽고 마지막1000개를 집계했다. V6-test-v2 event 파일은 사용자 학습에 따라 계속 커질 수 있어 여기서는 당시 읽은 iteration0–7686 snapshot을 사용했다.

| run·마지막 iteration | formation episode rate 평균 | raw formation 평균 | 진행 episode rate 평균 |
| --- | ---: | ---: | ---: |
| V5,10147 | 0.305308 | 1.832867 | 0.655130 |
| V6,37142 | 0.326784 | 1.956181 | 0.470578 |
| V6-test-v2,7686 | 0.337547 | 2.011969 | 0.310713 |

기존5개 합의 ceiling은5×0.1715=0.8575/s다. 단순히12개 합으로 바꾸지 않고 평균으로 정규화했다. 저장된 V6-test-v2 model7500을 새 환경64개에서520step 실행한 평균 raw cos²는0.367002601이다. 이 보정 실행에서는 임시 weight0.65를 썼으나 행동은 고정된 reference policy이므로,weight는 해당 관측·물리·raw alignment 측정을 바꾸지 않는다. 최종 weight0.85의 예상 rate0.311952211/s는 V6 실제 formation rate의 약95.5%이며 ceiling0.85/s도 이전보다 낮다. 최종 공식 학습은0.85로 실행한다. 보정 정책은 V7에서 학습된 정책으로 표시하지 않는다.

## 배치 실패 경로 검토

이전 [V5 최종 감사](2026-12-06_prof_final_goal_spawn_v5.md#후속--배치-실패-예외-경로-최종-감사)의 발견 원인과 실제 V7 호출 그래프를 대조했다.

| 경로 | V7 처리 |
| --- | --- |
| goal 최소 ray 수치 실패 | V6 sample_commands의 return_valid mask로 해당 행만 재추첨 |
| fresh IK 후보 없음 | select_hand_start incomplete 반환; 최종 sampler가 실패 행 재탐색 |
| 장애물 후보 소진 | 새 kernel이 done=false 반환; requested 수를 줄이지 않고 재탐색 |
| sampler의 정면 가림 | 동일 observer의 status1을 실패 행으로 반환 |
| 실제 쓴 pose의 최종 가림 | typed TargetOccludedError를 잡아 해당 env만 다시 배치 |
| 이전 finite-budget 예외 sampler | coupled scene_sampler 경로가 우회; reset recovery·prefetch off |
| 잘못된 shape·설정/자산/GPU 오류 | 정상 오류 검사는 유지; 무조건 catch/빈 장면 성공 처리 없음 |

CPU에서 손 후보40회 연속 실패와 packing40회 연속 실패를 각각 주입하고41번째에 성공하도록 했다. 정상 행은 첫 회에만 처리하고 실패 행만40회 재시도했으며 −X를 외부로 전환하지 않았다. 실패를 Exception으로 바꾸는 예산 제한이나 장애물 수 감소가 없음을 확인했다. 모든 조합의 유한시간 완료나 실제 GPU 오류까지 차단한다는 의미는 아니다.

## 실제 검사·실패·남은 작업

첫 CPU 실행은 환경에 설치된 ROS pytest plugin이 `lark`를 찾지 못해 수집 전에 실패했다. 의존성을 바꾸지 않고 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`로 저장소 테스트만 실행해 해결했다. 첫 native checker는 runner 설정의 새 직렬화 field `stochastic`을 모델 생성자에 넘겨 실패했으며,실제 모델 signature에 있는 인자만 전달하도록 검사 script를 수정했다. 환경 자체의 초기 reset·기하 검사는 해당 첫 시도에서도 통과했다.

초기 CPU106개 통과 후 V7 강제 실패2검사를 추가하여 V7 단독18개를 통과했다. 실제64환경 reference policy520step에서64episode 자동reset·유한 관측/보상,−X의 양쪽 Y 시작,부분reset 나머지 물리 상태 exact 보존을 확인했다. 전체 CFG 대조는6경로,runner 대조는 experiment_name1경로뿐이다. [보정 native 결과](../../../../outputs/prof_final_goal_spawn_v7_validation/native/report.json)와 [console](../../../../outputs/prof_final_goal_spawn_v7_validation/native_console.log)을 보존한다.

최종 source·CPU/CUDA·실패 주입 native 및2,048환경 공식 학습 결과는 아래 후속 검증 절에 기록한다. 짧은 실행으로 수렴·장기 성공률·장애물 회피 개선을 주장하지 않는다.

## 최종 검증

### CPU/CUDA와 native 계약

- [최종 회귀 로그](../../../../outputs/prof_final_goal_spawn_v7_validation/final_cpu_cuda_tests.log): **109개 통과**,15.69초. V7의 각도 경계·cos² 정면/손등 대칭·직교/퇴화 방향·초기 perceived 중심/GT 분리·부분 행 갱신·실제 기하 제약을 검사했다. fused kernel은 동일 난수 후보를 사용하는 별도 Torch 거리식과 수락 mask/완료 여부/활성 중심이 CPU와 CUDA 모두 exact 일치했다.
- 명령 ray·손 후보·packing을 각각40회 연속 실패시켜41번째에 복구하는 CPU 검사를 통과했다. 정상 행은 재처리하지 않으며 −X에서 외부fallback이 활성화되지 않았다.
- [최종 native64 결과](../../../../outputs/prof_final_goal_spawn_v7_validation/native_final/report.json): 최종 weight0.85의 CFG에서 전체 대조 차이 **6개 경로**와 PPO experiment_name1경로를 확인했다. `ManagerBasedRLEnvCfg` 직접 상속,초기 OBB/센서 정책108D·장애물176D·행동12D를 확인했다.
- 같은 seed137 두 reset의 물리 상태와 관측이 exact 일치했다.8개 부분reset의 나머지 행 물리 상태도 exact 보존됐다.
- 실제 Warp IK solve의 valid를2회 강제로 false로 만들고,실제 packing 완료 mask를3회 강제로 false로 만들고,최종 snapshot의 typed target 가림을1회 강제 주입했다. **모두 실제 reset 호출에서 복구**했고 요청/실제 장애물 수가 일치했다. 과거 finite-budget sampler2개에 assertion trap을 설치했으며 호출은0회였다.
- 최종32step의 native pad quaternion/표면 중심과 실제 `_perceived_target_pos_w`로 방향 보상을 별도 재계산하여2e−6 허용 오차로 일치했다. 유한 보상·관측과0–1 raw 범위를 확인했다. 이32step 자체에서는 episode가 종료되지 않았으며,자동reset은 앞선 reference-policy520step의64episode 및 아래2,048환경 공식 학습으로 검증했다.

재현 명령은 workspace root에서 다음과 같다.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /home/min/miniconda3/envs/env_isaaclab/bin/python -m pytest -q src/inspire_sweep_baseline/tests/test_prof_final_spawn_v7.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v5.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v6.py src/inspire_sweep_baseline/tests/test_prof_revision_initial_pose.py src/inspire_sweep_baseline/tests/test_prof_final_perception.py
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn_v7.py --headless --num_envs 64 --steps 32 --stress-reset --output outputs/prof_final_goal_spawn_v7_validation/native_final
```

### 실제2,048환경 공식 학습

RTX3090/Isaac Sim5.1/Isaac Lab CUDA환경에서 **공식 `scripts/train.py`**,2048환경·36step·8epoch·4minibatch·seed42·16iteration을 실행했다. checkpoint 없이 새 학습으로 시작했으며 actor/critic에 별도 LeakyReLU(.01) hidden3개씩이 실제 구성됐다. 로그 파일에 해당6개 module을 확인했다. 정책 주기·환경 수·PPO 학습량·물리 solver는 속도 측정을 위해 줄이지 않았다.

workspace의 기존 학습 로그를 보존하려고 cwd만 `outputs/prof_final_goal_spawn_v7_validation/training_cwd`로 분리했다. 아래 명령의 출력·checkpoint·TensorBoard는 전부 이 outputs 하위에 있다. workspace root의 `logs/TEMP`와 `logs/rsl_rl`에는 쓰지 않았다.

```bash
mkdir -p outputs/prof_final_goal_spawn_v7_validation/training_cwd
cd outputs/prof_final_goal_spawn_v7_validation/training_cwd
/home/min/miniconda3/envs/env_isaaclab/bin/python -u /home/min/7cmdehdrb/grad/src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v7 --num_envs 2048 --max_iterations 16 --seed 42 --headless
```

| 측정 항목 | 실제 값 |
| --- | --- |
| 전체16회 평균/최대/최소 iteration 시간 | **7.345 / 7.87 / 6.53초** |
| 모든 iteration10초 미만 | **16/16** |
| 권장 평균7초 미만 | **미달**;7초 미만은2회 |
| TensorBoard collection/learning 평균 | 6.899338 / 0.445527초 |
| reset batch 평균/최대 | 40.852517 / 48.010914ms |
| 학습 중 최종 채택 손 자세 공유 비율 | 1.0 |
| 마지막 iteration formation episode rate | 0.310325086/s |
| 학습 완료·예외 | exit0,16회 완료,배치 예외 중단0 |

iteration별 시간은 `[7.66,6.88,6.53,7.26,7.09,7.06,7.03,7.29,7.56,7.70,7.14,7.87,7.73,7.56,7.45,7.71]`초다. 첫 회나 느린 회를 제외하지 않았다. RSL 전체 training time은121.46초이며 이 수치와 iteration 항목의 합을 같은 계측 구간으로 취급하지 않는다. scene 생성39.64초와 simulation startup 등 최초 초기화는 iteration 계측 밖이다. 필수10초 기준은 만족했으나 권장7초를 달성했다고 보고하지 않는다.

실제 학습의 마지막 formation rate0.310325는 TEMP V5/V6/V6-test-v2의0.305–0.338 범위 안이다. 이16회는 초기 학습이므로 장기 정책의 보상 비율 고정을 보장하지 않지만,패드 수 변경으로 보조 보상이 갑자기 수배 커지지 않는다는 단기 지급량 확인이다. 장애물 requested/actual 평균은 모든 iteration에서 동일했고,loss와 전체 scalar는 유한했다.

[공식 학습 console](../../../../outputs/prof_final_goal_spawn_v7_validation/training_console.log) · [시간 JSON](../../../../outputs/prof_final_goal_spawn_v7_validation/training_timing.json) · [실제 scalar 집계](../../../../outputs/prof_final_goal_spawn_v7_validation/training_metrics.json) · [checkpoint 검증](../../../../outputs/prof_final_goal_spawn_v7_validation/checkpoint_validation.json).

최종 checkpoint는 [model_15.pt](../../../../outputs/prof_final_goal_spawn_v7_validation/training_cwd/logs/rsl_rl/inspire_sweep_prof_final_goal_spawn_v7/2026-12-11_21-40-53/model_15.pt)다.16회가0–15번이므로 model16으로 표기하지 않는다. SHA256은 `cbb349491085ac30200f6b85fe98ab644987242b3695dc705ce74c06f9325eab`다. actor/critic 모든 floating tensor가 유한하며 model0 대비 양쪽 encoder 각각8개 tensor 및 두 head가 실제 갱신됐다. 단기 checkpoint를 성능 검증이 끝난 정책으로 배포하지 않는다.

### 최종 소스 보존과 미검증

[소스 감사](../../../../outputs/prof_final_goal_spawn_v7_validation/source_audit.json): 기존 활성 Python348개 중343개 byte 동일,변경5개는 registry·PPO 직접 CFG 추가와 새 옵션만 활성화되는 geometry/hand/shared sampler helper다. 신규 핵심 Python7개를 추가했다. 기존 모든 PPO source는 새 선언 앞의 prefix가 동일하며,새 Gym 등록을 제외한 기존 registry AST도 동일하다. 기존 EnvCfg/runtime/Scene/Observation/Action/Command/Termination·센서·자산 파일은 변경하지 않았다. 기존 V5/V6·perception·initial pose 회귀를 포함해 검사했다. [최종 source SHA](../../../../outputs/prof_final_goal_spawn_v7_validation/source_after.json).

변경 Markdown4개의 수식 검사와 workspace/문서 저장소 `git diff --check`를 통과했다. 새 환경 계약·이 로그2개 문서의 내부/외부 링크는 오류0개다. 인계/활성 환경까지4개 문서 전체를 검사하면 기존 과거 outputs 누락 링크20개가 남는다. 해당 URL들이 작업 전 HEAD에도 존재함을 [링크 감사](../../../../outputs/prof_final_goal_spawn_v7_validation/documentation_link_audit.json)로 확인했고,과거 산출물을 임의 생성하거나 사용자 기존 문서를 정리하지 않았다. 새 entry 링크의 누락은 없다.

장기 학습·안정 파지·손등 사용 빈도·밀기 성공률·기존 정책 대비 회피 개선·모든 조합의 유한시간 reset 완료는 미검증이다.7초 미만 평균은 미달이며,추가 성능 조정은 물리/관측/PPO 계약을 보존하여 별도로 계측해야 한다.

## 후속 — 제어관측GT 보상 감사와 장애물 비용 비중

사용자가 팔/손 제어·관측의 정확한 내용과 frame·손가락 보상의 노이즈 없는 visible-part GT 기준을 확인하고,기존 학습 로그로 강화한 장애물 비용의 전체 비중을 추정하도록 요청했다. 이번에는 관측을 재구성하지 않고 실제 차이를 보고한다. 명시적으로 금지한 noisy 보상 중심은 V7에 직접 수정한다. 기존 학습 로그와 앞선 구현·측정 결과는 보존한다.

### 제어와 관측의 코드 확인

실제 native Manager에서 팔 `SweepOnlyClippedOSCAction`6D·손 `NormalizedFingerJointPositionAction`6D를 확인했다. OSC의 `pose_rel`6축 명령은 offset EEF를 task frame으로 고정하며,policy step 안의 decimation substep에서는 그 명령 frame을 유지한다. 위치/회전 scale은0.03m/0.15rad다. 손은 raw6D를[0,1]로 clamp한 뒤 URDF drive 상한에 곱하는 절대 Joint Position이며12개 실제 관절의 mimic 목표로 확장한다.

| 실제 policy term 순서 | 차원 | 코드 확인 |
| --- | ---: | --- |
| joint_pos | 6 | 절대 팔 joint angle,radian,default 차감 없음 |
| joint_vel | 6 | 팔 joint velocity; 사용자 목록에 추가된 항목 |
| ee_pose | 7 | robot root/base 기준 offset EEF position+quaternion |
| hand_configuration | 6 | 독립 drive6개의 실제 절대 joint angle,radian; 관측은 정규화하지 않음 |
| finger_poses | 35 | virtual fingertip5개×EEF 기준 pose7D; 각 pad 표면 중심 |
| target_obs_state | 10 | 초기 noisy visible-part OBB의 center3+size3+quaternion4,현재 EEF 기준 |
| goal_pos | 3 | 고정된 목표의3D position,현재 EEF 기준 |
| actions | 12 | 직전 manager 명령을±π/2로 clip한 값; 손의 최종 물리 radian target과 구분 |
| tactile | 17 | none0/palm1/dorsal−1/both2의 paired17채널; threshold0.05N,원래 bit noise 유지 |
| wrist_wrench | 6 | downstream hand 질량·중력·선형/각 관성 support wrench를 제거하고 모멘트 기준점을 EEF로 이동; EEF axes,noise/scale/clip 유지 |

직접 입력108D와 별도 장애물176D를 사용한다. 장애물 row는mask1+center3+size3+quaternion4의11D,16슬롯이며 빈 row는0이다. Actor/Critic은 각각176→128→64→32→16의 독립 encoder와 hidden LeakyReLU(.01)를 사용하고108+16=124D를 head로 전달한다.

**사용자 조건과 다른 부분**: 장애물 BBOX의 현재 frame은 BASE가 아니라 `obstacle_obbs_in_eef`의 EEF다. 실제 슬롯도BASE의 좌우순 정렬이 없고,observer가 physical source slot별/각 visible fragment별로 출력한 순서다. 사용자가 요구한 BASE frame/좌우 정렬을 충족한다고 보고하지 않는다. 과거4D 위치 관측용 `pack_obstacle_rows`의 정렬·인접 swap과 실제 활성176D OBB 경로를 혼동하지 않았다. 이번 감사에서 이 관측 구조는 변경하지 않았다.

[실제 OBB fixture](../../../../outputs/prof_final_goal_spawn_v7_contract_audit/visible_obb_fixtures.json)에서 source1/2/3의 Y가 `[0.25,-0.25,0.12]`여도 source순서로 출력되어 Y 오름/내림 어느 정렬도 아님을 확인했다. 보이는 부분 OBB도 같은 observer로 확인했다. 타겟 전체 중심Y=0,폭20cm를 절반 가리면 선택된 visible OBB의 중심Y=5cm,폭10cm로 바뀐다. 따라서 clean visible-part OBB와 전체 물체 중심은 서로 다르다. 정면 XY 기하 observer의 근사이며 실제 렌더 segmentation이 아니다.

F/T는 [compensated_wrench.py](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/compensated_wrench.py)의 모델 기반 동적 보정이다. 단순 정적 tare가 아니며 손의 질량·COM·회전 관성·중력·최신 물리step 가속도를 사용한다. 보정된 값도 PhysX solver·이산 시간 잔차가 남을 수 있고,센서 parent-on-child 반력 부호를 유지한다. 정확한 외부 접촉력 GT와 동일하다고 해석하지 않는다.

### noisy 보상 중심 수정

수정 전 [pad alignment](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_pad_alignment.py)는 `_perceived_target_pos_w`를 사용해 관측 노이즈가 보상에 들어갔다. 직전 구현 시 초기 관측 중심이라는 해석으로 선택한 값이며,이번 사용자 명시 조건과 불일치했다. 다음과 같이 직접 바꿨다.

| 항목 | 수정 전 | 수정 후 |
| --- | --- | --- |
| 보상 중심 | `_perceived_target_pos_w` | `_obb_target_pos_w` |
| 의미 | 초기 noisy visible OBB | 초기 visible OBB의 noise-free GT |
| 시간 기준 | episode 초기 고정 | 동일 |
| Actor 입력 | noisy OBB | 동일 |
| 전체 물체 root/live 중심 사용 | 없음 | 없음 |
| 함수·weight | 12개 cos² 평균,0.85 | 동일 |

`_snapshot`→`observe_goal_spawn_batch`가 계산한 visible fragment를 world로 변환한 buffer가 `_obb_target_pos_w`다. 그 뒤 `cache_perceived_obbs`가 별도 noisy buffer를 만들기 때문에,보상용 참조를 clean buffer로 바꾸면 중심·size에 따른 Z·support noise가 보상으로 전달되지 않는다. 초기 GT snapshot을 현재 물체의 root/live 중심으로 바꾸지는 않았다.

검사부터 바꿔 기존 코드에서 clean GT를 향하는 기대 보상1 대신 noisy 중심 기준0이 나오는 실패를 재현했다. [수정 전 실패 로그](../../../../outputs/prof_final_goal_spawn_v7_contract_audit/reward_before_fix.log). 수정 뒤 V7/perception/initial pose의 [CPU/CUDA41검사](../../../../outputs/prof_final_goal_spawn_v7_contract_audit/cpu_tests.log)를 통과했다.

[실제 native64/32step](../../../../outputs/prof_final_goal_spawn_v7_contract_audit/native/report.json)에서 control/관측 term 차원,동일seed·부분reset 보존,유한 보상·관측을 다시 확인했다. 실제 `_perceived_target_pos_w`를 `[+0.3,−0.2,+0.4]`m 이동해도 formation은 exact 보존됐다. pad native pose와 clean visible 중심으로 독립 계산한 평균도2e−6 허용 오차로 일치했다. 이번 핵심 Python 변경은 pad alignment1개뿐이며 [범위 감사](../../../../outputs/prof_final_goal_spawn_v7_contract_audit/scope_audit.json)를 저장했다. checker·regression을 새 기준에 맞췄다. 앞선 공식16iteration은 noisy 중심 버전 결과이며,이번 수정 후 공식 학습/iteration 성능을 재측정하지 않았다.

### 장애물 페널티 비중의 추정

[이전 실제 TEMP 집계](../../../../outputs/prof_final_goal_spawn_v7_validation/reference_training_metrics.json)의 각 run 마지막1000iteration mean을 사용했다. V5 최종10147,V6 최종37142,V6-test-v2 최종7686의 당시 snapshot이다. 다른 단계·정책을 섞어 한 값으로 평균내지 않았다. **동일 궤적에서 장애물 weight 두 개만1.5배로 바꾸는 가정**이며,새 배치·보상·GT 중심으로 다시 학습한 V7의 실측 비중은 아니다.

양의 항목 합을P,음의 항목 절댓값 합을N,강화한 장애물 비용 절댓값 합을O로 정의한다. 비교용 전체 규모는P+N,순보상은P−N이다. 아래는 mean 항목을 합친 값의 비율이며 episode별 비율의 평균이 아니다. 단위는 `Episode_Reward`의 동일한 seconds-normalized rate다.

| 기준 정책 | 강화 force/변위 rate 절댓값 | O/(P+N) | O/N | O/P | O/(P−N) |
| --- | --- | ---: | ---: | ---: | ---: |
| V5 | 0.001047 / 0.060563 | 2.73% | 5.79% | 5.16% | 47.45% |
| V6 | 0.001010 / 0.063111 | 3.22% | 6.72% | 6.18% | 78.07% |
| V6-test-v2 | 0.000663 / 0.035292 | 2.10% | 4.36% | 4.05% | 57.63% |

따라서 강화 뒤에도 장애물 비용은 **전체 절댓값 규모의 약2.1–3.2%,전체 페널티의 약4.4–6.7%**로 예상한다. 순보상을 분모로 하면 약47–78%지만,양·음의 항이 크게 상쇄된 작은 분모에 대한 비율이다. 이를 전체 최적화에서 지배적인 항이라는 의미로 사용하지 않는다.

| 다른 페널티 | 전체 페널티 중 비중 범위 |
| --- | ---: |
| joint_velocity | 30.8–35.5% |
| action_rate | 25.8–27.0% |
| hand_action_limit | 12.6–13.6% |
| sweep_retreat | 11.9–13.2% |
| 강화한 obstacle_displacement | 4.28–6.61% |
| shelf_collision | 3.89–4.43% |
| arm_action_limit | 2.58–3.51% |
| object_tilt | 1.40–1.85% |
| 강화한 obstacle_contact | 0.080–0.106% |

강화한 장애물 비용의 약98.3–98.4%는 변위 항이다. 힘 항은1.5배로 올려도 기존 궤적에서는 다른 주요 페널티보다 매우 작다. 장애물 비용 전체는 joint_velocity/action_rate보다 훨씬 작고,shelf_collision과 비슷하거나 조금 크며,object_tilt보다 크다. 이 수치만으로 gradient 영향이나 회피 정책의 개선량을 판단하지 않는다. 상세 원값·분모·가정은 [계산 JSON](../../../../outputs/prof_final_goal_spawn_v7_contract_audit/penalty_projection.json)에 보존했다.


## 후속 — 장애물 슬롯 BASE Y 정렬과1% 변조

사용자는 장애물 BBOX의 좌표계 변경이 아니라 **인코더에 넣기 전 슬롯 순서**를 질문했음을 명확히 했다. V7의 기존 source/fragment 출력 순서를 BASE Y 오름차순(작은 Y,사용자 지정 왼쪽 우선)으로 바꾸고,슬롯 위치 교환과 감지 누락을 각각1%로 적용하도록 요청했다. 감지 누락 뒤의 MASK에 중간0이 남아서는 안 된다. 새 환경 추가가 아닌 V7 직접 수정이며 이전 감사의 BASE frame 불일치 표현은 이번 순서 요구와 구분한다. BBOX 좌표는 기존 EEF 기준이다.

### 과거 구현 확인과 최종 동작

[Revision 관측](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/revision.py)의 `pack_obstacle_rows`는 보고된 root Y 내림차순 정렬 뒤 유효 인접 pair를 독립 확률로 교환한다. 앞 pair의 교환 결과가 다음 pair에 반영된다. `make_obstacle_observation`은 실제 배치된 물체의 visibility bit 변조 후 다시 pack하여 빈 행을 suffix로 보낸다. 이4D 구현의 좌표 정렬 방향·기본10%를 V7의11D OBB에 그대로 적용하지 않고,요청한 Y 오름차순·1%로 구현했다. 감지된 fragment의 false negative만 허용하며,보이지 않는 물체를 새로 만들어내는 bit flip은 사용하지 않는다.

| 항목 | 수정 전 V7 | 수정 후 V7 |
| --- | --- | --- |
| 슬롯 기본 순서 | physical source와 fragment 출력 순서 | noisy visible OBB 중심의 base Y 오름차순; 동률 stable |
| 누락 | 활성 OBB 경로에서 확률 누락 없음 | 감지 fragment 슬롯별 독립1%; 누락 후 유효 행을 당겨 압축 |
| 순서 변조 | 활성 OBB 경로에서 인접 교환 없음 | 압축된 유효 인접 pair마다 독립1% 교환 |
| 빈 슬롯 | observer valid 기반0 | 변조 후에도 유효 prefix+0 suffix; 전체11값0 |
| 시간 | 초기 world snapshot 고정 | 정렬/누락/교환도 reset 때만 생성,episode 중 고정 |
| BBOX 좌표·encoder | EEF 기준176D→LeakyMLP16D | 동일 |
| GT·물리·보상 | clean visible OBB·source metadata | 동일; policy 슬롯 map/mask만 별도 보유 |

각1%는 에피소드 전체에 대한 확률이 아니라 각각 **유효 슬롯별 누락**,**유효 인접 pair별 교환**의 확률이다. 순서 교환이 일어난 pair는 의도적으로 Y 정렬에서 벗어난다. 같은 물리 객체의 여러 fragment는 각 슬롯 단위로 독립 처리한다. 기존3mm XY/size3%/yaw2°/support0.3mm noise는 계속 적용한다. Actor/Critic은 같은176D 변조 입력을 받으며 양쪽 독립 LeakyReLU(.01) encoder·16D 출력은 유지한다.

### 코드 범위·보존 대조

[관측 함수](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/prof_final.py)에 base Y 정렬/누락 압축/인접 교환과 reset-time map cache·EEF 출력 함수를 추가했다. [V7 EnvCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_final_goal_spawn_envs.py)에서 장애물 term만 새 함수로 연결한다. [V7 event](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/events/prof_final_goal_spawn.py)의 실제 확률은 `obstacle_slot_swap_probability=.01`, `obstacle_slot_dropout_probability=.01`이다. 기존 `observation_swap_probability=.1`은 OBB 경로에서 실행되지 않던 legacy 인자로 남기며,새 슬롯 교환의 확률로 사용하지 않는다.

공유 reset 함수는 두 새 인자가 기본None일 때 기존 경로를 그대로 수행한다. V7에서만 perception cache 뒤 새 슬롯 map을 만든다. 같은 reset 전용 perception generator를 사용해 seed 재설정·부분reset 수명을 기존 runtime에 맞추며,physics/배치 RNG는 소비하지 않는다. `_obb_valid`, `_obb_sources`,clean/기존 noisy OBB buffer를 재배열하지 않으므로 장애물 비용의 physical source 연결과 finger reward의 clean visible-part GT는 유지된다. 물체가 누락되어도 장애물 비용은 계속 적용된다.

[수정 범위 SHA 대조](../../../../outputs/prof_final_goal_spawn_v7_slot_update/source_audit.json): 활성 core355개 중4개만 변경,351개 보존,새 core 파일/삭제0개다. V7 수정 전후 CFG 차이는 장애물 observation callable1개와 확률 param2개뿐이다. Gym 등록·runtime·Scene/Command/Action·나머지 Observation·Reward14개/weight·Termination·Curriculum·PPO는 변경하지 않았다. V6-test-v2 대비 resolved CFG 차이는 기존6개+이번3개인9경로이고,runner는 experiment name1개만 다르다.

### 실제 검증·초기 실패

초기 native 실행에서는 ObservationManager가 첫 reset 전에 차원을 조회하여 noisy snapshot이 아직 없는 오류가 발생했다. [초기 실패](../../../../outputs/prof_final_goal_spawn_v7_slot_update/native_initial_failure/report.json)를 보존했다. slot map 생성 전에는 기존 clean 초기화 buffer로 차원만 조회하도록 보완하고,동일 startup 순서의 검사도 추가했다. 정상 reset 후에는 반드시 cached slot map을 사용한다.

[회귀163개](../../../../outputs/prof_final_goal_spawn_v7_slot_update/regression_tests_final.log)가 통과했다. 회전/이동된 robot base에서의 Y 오름차순,동률/중간 빈 행/빈 입력/전체 유효,강제 중간 누락+swap/전체 누락,4만 환경 표본의1% 확률,같은 seed,부분reset 보존,EEF 이동 시 슬롯 고정·난수 미소비,GT/source 보존,기존 V5/V6·observer·모델·인코더를 확인했다. 기존 ONNX export의 deprecation warning1개가 있으며 실패는 없다.

[native64환경520step](../../../../outputs/prof_final_goal_spawn_v7_slot_update/native/report.json)을 통과했고 자동64episode reset을 완료했다. 모든 step에서 mask prefix·빈 행 전체0·map에 맞는 OBB11D의 정확성·유한 관측/보상과 episode 중 slot map 고정을 확인했다. 동일 seed 입력 exact·부분reset 비선택 slot map/mask exact를 확인했다. IK2회·packing3회·최종 가림1회 실패 주입을 모두 복구했고 legacy 예산 sampler 호출0회다. noisy target 중심을 옮겨도 손가락 보상이 바뀌지 않는 GT 검사도 유지했다.

실행 명령(workspace root,기존 학습 로그 보존):

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /home/min/miniconda3/envs/env_isaaclab/bin/python -m pytest src/inspire_sweep_baseline/tests/test_prof_final_perception.py src/inspire_sweep_baseline/tests/test_prof_revision_perception.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v7.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v6.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v5.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_observer.py src/inspire_sweep_baseline/tests/test_prof_final_models.py src/inspire_sweep_baseline/tests/test_prof_final_encoder_variants.py src/inspire_sweep_baseline/tests/test_prof_revision.py src/inspire_sweep_baseline/tests/test_revision_observations.py -q
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn_v7.py --headless --num_envs 64 --steps 520 --stress-reset --output outputs/prof_final_goal_spawn_v7_slot_update/native
```

관측 의미가 바뀌므로 기존 V7 checkpoint가 shape상 load 가능해도 같은 관측 분포에서 평가한 모델로 간주하지 않는다. 장기 학습의 회피/성공 성능은 이번 검증으로 입증하지 않는다. 공식 학습 속도 재측정은 아래에 별도로 남긴다.


### 슬롯 수정 후 공식 학습 속도

최종 슬롯 변경과 clean GT 보상 기준을 모두 적용한 상태로 공식 `train.py`를2048환경·seed42·4iteration 실행하여 exit0을 확인했다. policy108D+obstacles176D→Leaky16D,36step·8epoch·4minibatch 및 기본 reward/control/reset을 유지했다. 작업 디렉터리만 [검증 전용 training_cwd](../../../../outputs/prof_final_goal_spawn_v7_slot_update/training_cwd/)로 지정하여 workspace 기존 학습 로그를 건드리지 않았다.

```bash
cd /home/min/7cmdehdrb/grad/outputs/prof_final_goal_spawn_v7_slot_update/training_cwd
/home/min/miniconda3/envs/env_isaaclab/bin/python -u /home/min/7cmdehdrb/grad/src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v7 --num_envs 2048 --max_iterations 4 --seed 42 --headless
```

각 iteration 시간은 **8.10/7.43/7.12/7.51초**,평균 **7.54초**,최대 **8.10초**다.4회 모두10초 미만이며 **권장 평균7초 미만은 미달**이다. 장면 생성43.90초와 이후 물리 엔진 초기화 시간은 iteration 시간에 포함하지 않는다. [전체 console](../../../../outputs/prof_final_goal_spawn_v7_slot_update/training_console.log) · [시간·checkpoint 검증 JSON](../../../../outputs/prof_final_goal_spawn_v7_slot_update/training_timing.json) · [전체 scalar](../../../../outputs/prof_final_goal_spawn_v7_slot_update/training_metrics.json).

최종 `model_3.pt`의 모든 tensor와 로그 scalar가 finite이며 model0 대비 actor state17개/critic state16개 tensor가 갱신됐다. 단기 실행4회로 장기 속도 분포·학습 성공률/회피 개선을 주장하지 않는다. 기준16iteration 평균7.345초와 이번4iteration 평균7.54초는 표본 수와 코드 기준이 다르므로 슬롯 처리의 인과적 지연량으로 해석하지 않는다.

변경 Markdown5개의 math 검사와 새 canonical 계약/개발 로그의 외부 링크·anchor49개,root/docs `git diff --check`가 통과했다. README/인계/활성 전체 링크 검사는 기존 누락26개를 보고하며,모두HEAD에 이미 있던 링크임을 [대조 JSON](../../../../outputs/prof_final_goal_spawn_v7_slot_update/preexisting_link_errors.json)으로 확인했다. 신규 링크 오류는 없다.


## 후속 — After-Final-v0 ID와 부피 우선 슬롯 및 비용 추가2배

사용자는 조각난 장애물 때문에16개 관측 슬롯을 초과할 때 작은 BBOX부터 누락하고,직전 두 장애물 페널티를 추가2배로 강화하도록 요청했다. 최종 학습 ID는 `inspire-sweep-after-final-v0`(대소문자 선택 허용)이며 GPU 짧은 공식 학습과 iteration10초 미만·권장7초 미만을 확인한다. 새 과업을 복제하지 않고 지금까지 구현한 V7을 직접 수정·이름 변경한다.

### ID와 최종 차이

| 항목 | 변경 전 | 변경 후 |
| --- | --- | --- |
| Gym task ID | `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v7` | `Inspire-Sweep-After-Final-v0` |
| PPO experiment name | `inspire_sweep_prof_final_goal_spawn_v7` | `inspire_sweep_after_final_v0` |
| overflow 선별 | 관측 투영 폭 상위16개 | clean visible-fragment OBB 부피 상위16개 |
| obstacle_contact weight | −0.06 | −0.12 |
| obstacle_displacement weight | −0.75 | −1.5 |

기존 V7 등록을 최종 ID로 이름 변경했으며 alias를 추가하지 않았다. 내부 `ProfFinalGoalSpawnV7EnvCfg`·Events/Rewards/PPO 클래스명과 파일은 유지한다. EnvCfg는 여전히 프로젝트 부모 없이 `ManagerBasedRLEnvCfg`를 직접 상속한다. 최종 task로 바로 공식 `train.py --task Inspire-Sweep-After-Final-v0`를 실행한다. V6 및 이전 task의 등록/CFG/weight는 유지한다.

[부피 observer](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_observer.py)는 `result[3]*result[4]*result[5]`,즉 관측된 조각의 GT OBB 크기를 비교한다. 기존 width filter·target의 widest-fragment 선택은 유지하고,장애물만16개 top-K reservoir로 선별한다. 새 조각의 부피가 현재 최소 retained volume보다 크면 작은 retained 조각을 대체한다. 임계값 동률은 신규 조각이 기존 동률을 밀어내지 않으며,상위16개 경계의 동률 선택 순서는 의미를 부여하지 않는다. 실제 물리 객체는 제거·재배치하지 않는다.

새 observer를 V7 전용 packing의 가시성 확인과 최종 snapshot event의 `scene_observer` 인자에 연결했다. 공유 reset의 기본값None은 기존 observer를 사용한다. 기존 `_GOAL_SPAWN_OBSERVER_CODE`와 `_HARD_OBSERVER_CODE`의 width 선택은 유지하고 별도 부피 kernel을 추가해 이전 환경의 결과·난수 소비를 보존한다. 실제 overflow의 status2는 기존 hard snapshot에서 허용하고 `Reset/slot_overflow_truncations`에 기록하며,Exception·전체 장면 재추첨·실물 삭제를 수행하지 않는다. sampler도 status2를 허용한다.

부피 선별은 noise를 넣기 전 clean snapshot에서 수행한다. 이후 기존 noise·BASE Y 오름차순·슬롯별1% 누락·유효 인접 pair별1% 교환·유효 prefix와 빈11D row 전체0을 그대로 적용한다. 보이는 부분 GT 기반 finger reward0.85,팔/손 제어,108D+176D→Leaky16D,성공/실패/시간·PPO 학습량은 유지한다. 두 장애물 cost의 free threshold·raw cap·dt 적용도 유지하고 weight만 바꿨다.

### 예상 페널티 비중

앞선 TEMP snapshot 각마지막1000iteration 평균을 그대로 사용해 장애물 두 항만 기존 V6 대비3배(직전1.5배의2배)로 계산했다. 직전 전체 음의 항 절댓값 합을N,그 안의 장애물 비용을O라고 하면 새 비율은 `2O/(N+O)`다. 단순히 기존 백분율에2를 곱하면 분모 증가를 누락한다.

| 이전 정책 기준 | 추가2배 뒤 장애물 / 전체 페널티 |
| --- | ---: |
| V5,iteration10147 | 10.94% |
| V6,iteration37142 | 12.59% |
| V6-test-v2,iteration7686 | 8.35% |

따라서 기존 궤적을 유지하는 가정에서 **약8.4–12.6%,대략10% 안팎**이다. 새 과업/학습 정책의 실제 비중을 고정하는 보장은 아니며 raw reward 크기를 맞추려고 다른 항을 바꾸지 않았다. [가정·원값·계산 JSON](../../../../outputs/inspire_sweep_after_final_v0_validation/penalty_projection.json).

### CPU/CUDA와 native 검증

[회귀167개](../../../../outputs/inspire_sweep_after_final_v0_validation/regression_tests.log)가 통과했다. 새 overflow 검사는17개 physical-source 합성 장면에서 background 물체를 두 조각으로 만들어 **장애물 fragment17개**를 생성하며,기본 minimum width0.02m/ratio0.20를 통과시켰다. 독립 NumPy observer가 반환한 전체 조각의 부피를 정렬해 top16과 비교했다. CPU와 CUDA 모두 큰16개 부피가 일치했고,기존 width 방식이 작은 부피의 넓은 조각2개를 남기던 차이도 재현했다. source 연결·target·입력 active/box 보존,초과 없는0–16개에서는 구 observer와 tensor exact를 확인했다. 합성 장면 일부 lateral 위치는 선반 밖까지 넓힌 순수 observer fixture로,기본0–6개 배치의 자연 발생 빈도/실제 충돌 장면을 의미하지 않는다.

실제 [native64환경·64step](../../../../outputs/inspire_sweep_after_final_v0_validation/native/report.json)은 최종 ID·experiment·weight,부모대비 resolved CFG10경로·runner experiment1경로,유한 관측/보상,동일 seed·부분reset·slot mask/빈 행,GT reward 독립성을 통과했다. IK2회·packing3회·최종 target 가림1회 실패 주입도 복구했다. 추가로 최종 observer의 정상 출력에 기록용 status2를 주입해 실제 hard snapshot/reset이 중단되지 않으며 truncation 지표1.0·실물 요청 수를 보존하는 것을 확인했다. 실제부피overflow kernel은 앞선 CUDA fixture에서 따로 검사했다.

최초 native checker의 강제 overflow 주입은 `raw.cfg` 사본의 params만 수정해 실제 EventManager에 주입되지 않았고,기대 통계1.0 검사가 실패했다. [검사기 실패 로그](../../../../outputs/inspire_sweep_after_final_v0_validation/native_checker_failure/report.json)를 보존하고 `event_manager.get_term_cfg`의 실행 중 params를 수정/복원하도록 고쳤다. 환경 구현 오류나 기존학습 중단으로 기록하지 않는다. 수정 뒤 위 native 검사가 통과했다.

[core SHA 대조](../../../../outputs/inspire_sweep_after_final_v0_validation/source_audit.json): 이번 작업 시작의355개 중8개만 변경,347개 보존,새 파일/삭제0개다. 변경은 task 등록·experiment·두 weight·부피 observer와 그 연결에 대응한다. 슬롯 변조/GT pad alignment/제어/나머지 보상/종료/커리큘럼·기존환경 CFG는 변경하지 않았다. tests/checker·문서는 최신 ID/정책을 반영했다. 이전 사용자의 SSH 문서·다른 문서 변경과 기존 학습 로그는 보존했다.

공식 GPU 학습은 다음 절에 결과를 기록한다. native64/64step에서 자동 episode 종료는0회이며,이번 결과만으로10초 완주나 장기 학습 성공을 주장하지 않는다. 앞선520step/자동64episode 검증 기록은 이전 변경 단계의 결과로 보존한다.


### 최종 GPU 공식 학습8회

최종 ID/부피 우선 observer/장애물 weight−0.12·−1.5를 모두 반영한 상태로 RTX3090에서 공식 `train.py`,2048환경,seed42,8iteration을 실행하여 exit0을 확인했다. 기존36step·8epoch·4minibatch,108D+176D→Leaky16D 및 episode/reset을 유지했다. 작업 디렉터리만 검증용 output 내부로 지정했으며 workspace 기존 `logs/TEMP`와 `logs/rsl_rl`은 수정하지 않았다.

```bash
cd /home/min/7cmdehdrb/grad/outputs/inspire_sweep_after_final_v0_validation/training_cwd
/home/min/miniconda3/envs/env_isaaclab/bin/python -u /home/min/7cmdehdrb/grad/src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v0 --num_envs 2048 --max_iterations 8 --seed 42 --headless
```

시간은 **8.50/7.23/6.99/7.41/7.55/7.59/7.48/7.42초**,평균 **7.52125초**,최대 **8.50초**다. **8회 모두10초 미만이며 권장 평균7초 미만은 미달**이다. 장면 생성43.13초와 이어진 물리 엔진 초기화는 iteration 시간에서 제외한다. 초기화 시간이 짧다고 보고하지 않는다. [전체 console](../../../../outputs/inspire_sweep_after_final_v0_validation/training_console.log) · [시간·모델·실측 보상 비중](../../../../outputs/inspire_sweep_after_final_v0_validation/training_timing.json) · [전체 scalar](../../../../outputs/inspire_sweep_after_final_v0_validation/training_metrics.json).

최종 run은 `inspire_sweep_after_final_v0/2026-12-11_22-18-06`,checkpoint는 [model_7.pt](../../../../outputs/inspire_sweep_after_final_v0_validation/training_cwd/logs/rsl_rl/inspire_sweep_after_final_v0/2026-12-11_22-18-06/model_7.pt)다. SHA256은 `32a46d5733a21f8f32005356aa31eca9f07df21bbe01f5968270c96196511e3c`. 모든 checkpoint tensor/로그 scalar가 finite이며 model0 대비 actor17개·critic16개 state tensor,양쪽 encoder 각8개 tensor가 갱신됐다. 이 검사로 정책 수렴·회피/성공률은 입증하지 않는다.

**비중 해석의 한계**: 이번8회 `Episode_Reward` 항별 mean을 평균낸 뒤 음의 항 절댓값 합을 분모로 계산한 장애물 비중은 **1.41171%**다. 초기 정책은 hand_action_limit이 전체 페널티의 **55.71%**로 크다. 기존 장기 학습 로그의 동작 분포와 달라 앞선8.35–12.59% 환산 가정이 그대로 적용되지 않는다. 실제 수렴 후10%를 보장하거나,초기8회에서10%를 달성했다고 보고하지 않는다. 사용자 요청의 추가2배를 유지하며 이 초기 비중만으로 weight를 임의로 더 높이지 않았다.

최종 Markdown5개의 math 검사와 canonical 계약/개발 로그의 새 링크·anchor,root/docs `git diff --check`를 통과했다. 기존 인계/README의 과거 산출물 누락은 이전 작업의26개 기록과 구분하며 요청 외 정리를 수행하지 않는다. 최종 대조에서 public ID·experiment·observer 선별·두 cost weight 외 과업 계약을 유지했다.
