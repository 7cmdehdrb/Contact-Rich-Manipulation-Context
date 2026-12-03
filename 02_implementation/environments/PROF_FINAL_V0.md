# Prof-Final v0

2026-12-03. 사용자 지정 기준은 `inspire_sweep_prof_revision_hard_v0_3_4_ik-v3-1`이다. 기존 환경 상속을 끊고, 최종 적용 구성과 runtime을 독립 선언했다. 공통 MDP·Scene·센서·배치·IK 함수는 재사용한다. EnvCfg와 runtime의 직접 부모는 각각 Isaac Lab의 `ManagerBasedRLEnvCfg`, `ManagerBasedRLEnv`이며, 기존 project 환경 클래스가 MRO에 없다.

## 등록과 학습

모든 ID 앞에는 `inspire_sweep_baseline/`을 붙인다.

| Task ID 뒤쪽 | EnvCfg | 정책 직접 입력 | 제거 관측 | 실험 폴더 이름 |
| --- | --- | --- | --- | --- |
| `Inspire-Sweep-Prof-Final-v0` | `ProfFinalEnvCfg` | 108D | 없음 | `inspire_sweep_prof_final_v0` |
| `Inspire-Sweep-Prof-Final-woFT-v0` | `ProfFinalWoFTEnvCfg` | 102D | F/T 6D | `inspire_sweep_prof_final_woft_v0` |
| `Inspire-Sweep-Prof-Final-woTactile-v0` | `ProfFinalWoTactileEnvCfg` | 91D | Tactile 17D | `inspire_sweep_prof_final_wotactile_v0` |
| `Inspire-Sweep-Prof-Final-woFT-Tactile-v0` | `ProfFinalWoFTTactileEnvCfg` | 85D | 두 센서 23D | `inspire_sweep_prof_final_woft_tactile_v0` |

Ablation EnvCfg 3종은 `ProfFinalEnvCfg`를 직접 상속한다. 동일한 `ProfFinalEnv` runtime과 센서 구현·보상·종료를 사용하며, `policy.wrist_wrench`와 `policy.tactile` 중 해당 항을 `None`으로 설정한다. Actor와 Critic이 동일한 `policy` 그룹을 사용하므로 두 입력에서 함께 제거된다. 센서 자체나 보상용 F/T·접촉 계산은 제거하지 않는다.

F/T 관측이 없을 때도 기존 F/T 변화 비용이 동일하게 작동하도록, 보상 내부에서 같은 compensated F/T reader를 사용한다. 관측 term을 다시 활성화하지 않으며 보상 수식·계수·history는 유지한다.

```powershell
conda activate env_isaaclab
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-v0 --num_envs 2048 --headless
```

위 명령의 task를 표의 ablation 전체 ID로 교체하면 된다. 입력 차원이 다른 checkpoint는 서로 직접 호환되지 않는다.

## OBB 인식 노이즈

타겟과 유효 장애물의 초기 가시 OBB에 reset별 한 번 적용한다. step마다 다시 뽑지 않고, 기존처럼 frozen world snapshot을 현재 EEF frame으로 변환하여 제공한다. 크기는 OBB 자체 축의 w/d/h이고, 정책 quaternion은 기존과 동일한 xyzw 순서다. 아래의 upright/yaw 제약은 **로봇 base frame** 기준이다. EEF가 기울어지면 EEF 상대 quaternion의 roll/pitch 성분이 존재할 수 있다.

| 항목 | 적용 |
| --- | --- |
| base X/Y | σ3mm Gaussian, ±3σ clamp |
| w/d/h | 각 크기에 상대 σ3% Gaussian, ±3σ clamp |
| quaternion | clean base yaw + σ2° Gaussian, ±3σ clamp; base roll/pitch는 0 |
| base Z | clean bottom + noisy h/2 + support residual |
| support residual | σ0.3mm Gaussian, ±0.9mm clamp |

clean bottom은 초기 clean OBB의 `base_z - clean_h/2`다. 높이 노이즈만큼 중심 Z를 함께 움직여 크기가 바뀌어도 밑면이 선반에서 떠오르지 않도록 한다. 최대 0.9mm의 밑면 잔차만 허용한다. clean OBB·물리 형상·목표·보상/성공 추적점은 바꾸지 않는다. RNG는 `cfg.seed + 31031`에서 시작하고 부분 reset에서는 해당 행만 새로 추출한다.

## 보존한 학습 계약과 속도 설정

기준 v3-1의 실제 설정을 보존한다: 타겟 8종, 물체 scale 0.9–1.5, 물리 pool 17개/활성 장애물 최대 6개, 목표 5–10cm와 선반 경계 교집합, 내부/외부 손 시작 및 밀기 반대편 검사, 초기화 복구 budget 2 scene rounds/1 hand batch. 물리 dt 0.01초·decimation 2·episode 10초·성공 XY 거리 ≤3cm·Reach 10cm를 유지한다.

Observation 순서, 176D 장애물 입력과 176→128→64→32→16 encoder, 12D action, 모든 reward/termination/curriculum callable·params·weight·순서를 유지한다. Curriculum은 빈 설정이다. Runtime의 기존 `ProfRevision/` 및 `ProfRevisionPrecision/` metric 키도 유지한다. 새 runner/model은 독립 선언이며 PPO는 rollout 36 step, epoch 8, minibatch 4와 기존 나머지 수치를 그대로 쓴다.

`-Fast`의 `fast_initial_collision_fk`, `fast_paired_tactile_projection`, `fast_contact_sensor_reset`, `prefetch_reset_scenes`를 활성화한다. RTX4070/2048환경/rollout36/기존PPO/seed137의 8iteration은 **5.62–6.65초, 평균6.17초**였다. 희망 <5초에는 미달했고 차선 <7–8초는 충족했다. iteration 시간은 rollout 수집과 PPO update의 합으로 측정하며, 최초 scene 생성·reset·컴파일 시간과 구분한다. 실제 수치와 미검증 범위는 [개발 로그](../logs/2026-12-03_prof_final_v0_implementation.md)에 기록한다.

## 문서 범위와 읽는 기준

이 문서는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-v0`의 **2026-12-03 실제 구현**을 설명한다. 아래 수치는 공통 구성 클래스의 최초 선언값이 아니라 `ProfFinalEnvCfg.__post_init__`까지 적용한 값이다. 환경 이름에 `Final`이 포함된 다른 계통과 구분한다. 기본 환경의 상세 계약이 중심이며 센서 ablation 차이는 위 등록 표를 따른다.

연구 과제는 선반 위 타겟을 손으로 밀어 지정한 XY 목표에 도달시키는 것이다. 정책은 초기 시각 추정과 현재 로봇·접촉 관측으로 행동한다. 시뮬레이터는 실제 물체 상태를 이용하여 진행도, 접촉, 장애물 보호, 실패 및 성공을 판정한다. 초기 시각 정보만 유지한다는 조건은 정책 입력에 관한 조건이며 물리 상태 추적을 중단한다는 뜻이 아니다.

## 1. 환경과 물리 구성

| 항목 | 적용값과 의미 |
| --- | --- |
| 로봇 | UR5e 6관절 + Inspire 오른손; 손의 6개 독립 구동 명령이 12개 물리 관절의 mimic 목표로 변환됨 |
| F/T 부착부 | `axia80_link`, 센서 질량 0.28kg |
| EEF | `axia80_link`에 부착한 가상 프레임, 로컬 Z 오프셋 `0.13 + sensor_height/2`m |
| 선반 | `Shelf`, 초기 위치 `(-0.7, 0, 0)`; spawner 질량 설정 30kg |
| 병렬 환경 | 기본 2048개, 환경 간격 2.5m, `replicate_physics=False` |
| 물리 시간 간격 | 0.01초, 100Hz |
| 정책 시간 간격 | decimation 2 → 0.02초, 50Hz |
| 에피소드 | 최대 10초 = 500 policy step = 1000 physics step |
| 물체 pool | 타겟 슬롯 1개 + 장애물 슬롯 16개 = 17개 물리 강체 |
| 활성 장애물 | 최대 6개; 사용하지 않는 pool 물체는 별도 위치에 보관하고 중력 마스크 적용 |
| 팔 actuator | OSC 토크 제어를 위해 stiffness/damping 0, 속도 제한 3.14rad/s, 토크 제한 `(150,150,150,28,28,28)`Nm |
| 손 actuator | effort limit 10, velocity limit 1rad/s; 절대 관절 위치 목표 제어 |
| startup 물성 | `initialize_physics(mass_scale=1.5)` 호출; 질량·관성 초기화는 reset마다 재추출하지 않음 |
| Curriculum | 빈 설정 `{}`; iteration에 따른 목표·보상·난도 변경 없음 |

타겟 형상 후보는 `cylinder`, `cube`, `mug`, `bottle`, `003_cracker_box`, `004_sugar_box`, `005_tomato_soup_can`, `002_master_chef_can`의 8종이다. 타겟의 내부 이름은 `mass_cylinder`지만 원통으로 제한되지 않는다. 장애물 pool에는 각 형상에 해당하는 슬롯이 2개씩 있다. 실제 형상과 uniform scale 0.9–1.5는 자산 생성/PhysX cooking 단계에서 결정되며, 이후 reset은 위치·방향·활성 여부를 바꾼다. 매 에피소드에 타겟 메시를 다시 생성하는 방식이 아니다.

물체가 처음에 선반 위로 똑바로 서 있는 것과 noisy OBB가 upright인 것은 별도 조건이다. 시뮬레이션 중 물체는 실제 접촉으로 이동하거나 기울 수 있으며, 그때도 정책의 초기 OBB snapshot은 움직이지 않는다.

## 2. 초기화, 목표와 가시 형상

1. 초기화 단계에서 실제 자산 bounds와 scale에 맞는 배치·충돌·IK 정보를 준비한다.
2. reset 시 타겟, 목표, 활성 장애물과 손 시작 자세를 함께 결정한다. 기본 배치 clearance는 1cm, grid cell은 5mm, geometry epsilon은 `1e-6`이다.
3. 목표는 초기 타겟에서 5–10cm 떨어진 후보 중 선반의 유효 영역과 교차하는 범위에서 뽑는다. 가능한 각도 구간에서 각도를 뽑고 해당 방향의 허용 거리에서 거리를 뽑으므로 XY 면적 균일분포와는 다르다. `excluded_x_half_angle=0`이다.
4. 타겟 workspace inset은 2cm, 초기 spawn 추가 inset은 6cm이다. 물체의 실제 footprint와 손·접근·밀기 경로의 예약 영역도 배치에 반영한다.
5. Warp IK와 실제 충돌 검사를 통과한 손 자세 및 장면을 적용한다. 내부 후보 실패 시 외부 시작과 검증된 scene 복구 경로를 사용한다.
6. 초기 정면 가시 영역으로 clean OBB를 만들고 물체 로컬 좌표의 추적점을 저장한다. 그 뒤 Prof-Final의 upright noise를 적용하여 정책용 OBB를 별도 저장한다.
7. 목표·접촉 이력·보상 이력·손 위치 유지 명령을 초기화한다. 부분 reset은 선택한 환경 행만 갱신한다.

손 시작 설정은 내부 X `(-0.2,0.3)`m, front Y `(-0.45,0.45)`m의 후보 범위를 사용한다. 외부 시작은 target-relative 기준 X `(0.28,0.30)`m와 lateral offset `(0.10,0.18)`m를 사용하고, 밀기 방향의 반대편에 손이 놓이도록 검사한다. `outside_fraction=0.2`는 최초 샘플링 비율이며 내부 실패 후 외부 전환이 있어 최종 외부 시작 비율을 20%로 보장하지 않는다.

초기 orientation 범위는 `(10°,5°,15°)`, 최대 tilt는 10°, 손 자체 clearance는 2mm, initial condition 상한은 80이다. 손 6개 normalized drive 초기 범위는 순서대로 `(0,0.30)`, `(0,0.55)`, `(0,0.55)`, `(0,0.55)`, `(0,0.50)`, `(0,0.15)`이다. 복구 호출 budget은 scene 2 rounds / hand 1 batch이며 장면 사전 준비 큐를 사용한다.

가시 OBB는 물체의 full mesh/질량중심과 구별한다. 최소 폭 2cm 및 최소 비율 0.20의 observer 조건을 적용한다. 관측 슬롯은 물리 장애물 수와 같다고 가정하지 않으며 source mapping으로 실제 물체에 연결한다. 타겟 가시 영역 누락이나 일반 observer overflow 시 장애물을 비활성화한 target-only fallback 경로가 있다. 이때 실제 활성 개수와 관측 개수는 reset 진단에 남는다.

reset 함수 인자에 남아 있는 `observation_noise=0.01`, `visibility_threshold=0.35`, flip/swap 인자를 Prof-Final OBB의 추가 노이즈로 해석하면 안 된다. 이 경로는 `populate_legacy_observation=False`이며 최종 입력은 별도의 가시 OBB 생성과 위의 Prof-Final noise를 따른다.

## 3. 좌표계와 상태의 구분

| 표현 | 사용처와 갱신 |
| --- | --- |
| world | 물리 장면, 목표, 초기 snapshot 저장 |
| robot base/root | EEF pose 관측, upright OBB noise의 yaw/Z 정의 |
| 현재 EEF | 타겟·장애물 OBB 관측, 목표 위치, 손가락 pose, 보상용 보정 F/T |
| shelf | 물체 배치, 실제 bounds 기반 낙하·기울기 검사 |
| clean 초기 OBB | noise 전 가시 형상, 현재 물체에 부착해 추적할 기준 |
| perceived 초기 OBB | noise 후 정책용 형상; reset 사이 world 좌표 고정 |
| live clean OBB | 초기 clean OBB의 로컬 중심·회전을 현재 물체 pose로 변환; 보상·성공 판정에 사용 |

OBB와 손가락 pose의 출력 quaternion은 **xyzw**다. 반면 `ee_pose`는 Isaac Lab `quat_unique`의 **wxyz**를 그대로 반환한다. 하나의 관측 벡터 안에서도 quaternion 순서가 다르므로 분석·배포 시 항목별로 해석해야 한다. 내부 Isaac Lab quaternion 연산은 wxyz다.

## 4. 관측의 전체 구성

Actor와 Critic 모두 `policy`와 `obstacles` 두 그룹을 받는다. 별도의 현재 물체 GT를 받는 privileged critic 그룹은 없다. 정책 직접 입력은 108D, 장애물 입력은 176D로 전체 raw 입력은 284D다. 장애물 encoder 출력 16D와 직접 입력 108D를 합친 124D가 각 모델의 본체 MLP에 들어간다.

아래 slice는 Python의 0-based, 끝 인덱스 제외 표기다.

| `policy` 항목 | Slice | 차원 | 값·단위·기준 |
| --- | --- | --- | --- |
| `joint_pos` | `[0:6]` | 6 | 현재 팔 관절 각도 rad; 초기 자세를 빼지 않음 |
| `joint_vel` | `[6:12]` | 6 | 현재 팔 관절 속도 rad/s |
| `ee_pose` | `[12:19]` | 7 | base 기준 EEF xyz(m) + quaternion(wxyz) |
| `hand_configuration` | `[19:25]` | 6 | 실제 손 구동 관절 각도 rad; normalized action과 구별 |
| `finger_poses` | `[25:60]` | 35 | 엄지·검지·중지·약지·소지 순, 각 가상 지문면 프레임의 EEF 상대 xyz + xyzw |
| `target_obs_state` | `[60:70]` | 10 | 초기 noisy OBB의 현재 EEF 상대 xyz + 자체 축 w/d/h + xyzw |
| `goal_pos` | `[70:73]` | 3 | 고정된 world 목표의 현재 EEF 상대 xyz(m) |
| `actions` | `[73:85]` | 12 | 직전 실행에 사용한 policy 명령을 각 성분 ±π/2로 제한한 피드백 |
| `tactile` | `[85:102]` | 17 | 아래의 손바닥/손등 paired 접촉 상태 |
| `wrist_wrench` | `[102:108]` | 6 | EEF 기준 보정 외력/모멘트, noise·clip·scale 후 값 |

`obstacles`는 16행을 펼친 176D다. 각 행은 `[valid, x,y,z, w,d,h, qx,qy,qz,qw]`의 11D이고 invalid 행은 전부 0이다. 위치/방향은 현재 EEF 기준이며 크기는 OBB 자체 축에 남는다. 별도 group corruption은 꺼져 있지만 reset 단계에서 이미 OBB noise가 적용되어 있으므로 clean 관측이라는 뜻은 아니다.

EEF가 움직이면 OBB 관측 숫자는 바뀐다. 이것은 초기 고정 snapshot을 새 EEF 좌표로 변환한 결과이며 현재 물체의 이동을 시각으로 갱신한 결과가 아니다. Actor와 Critic의 OBB 모두 이 규칙을 따른다.

### 4.1 촉각

손의 17개 대응 위치마다 손바닥 측과 손등 측의 접촉 bit를 결합한다. 접촉 임계값은 0.05N이며 출력은 `0=둘 다 없음`, `1=손바닥만`, `-1=손등만`, `2=양쪽`이다. observation corruption은 결합 전 각 bit에 독립적으로 1% flip을 적용한다. 힘 크기나 3축 힘 벡터를 출력하지 않는다.

보상의 target contact gate는 별도의 target-hand 물리 접촉점 데이터를 사용한다. 따라서 noisy tactile bit와 보상 접촉 판정은 같은 값이 아니며 임계값도 다르다.

### 4.2 F/T

`PureWristWrench`는 손 모델과 운동학에 의한 보정을 거쳐 외부 반력을 EEF 원점·EEF 축으로 표현한다. 관측 순서는 Fx/Fy/Fz/Mx/My/Mz이며 원 단위는 N/Nm다. 물체의 상태나 접촉 identity를 이용하여 보정하지 않는다.

관측 처리 순서는 물리 reader → 독립 Gaussian noise(힘 σ0.05N, 모멘트 σ0.005Nm) → clip(힘 ±150N, 모멘트 ±8Nm) → 각각 150/8로 나누는 scale이다. 최종 입력은 각 채널 `[-1,1]` 범위다. 보상용 reader 호출은 이 관측 noise·clip·scale 이전의 물리값을 사용한다.

### 4.3 OBB 노이즈 수식과 한계

clean base 중심을 `(x,y,z)`, 크기를 `(w,d,h)`라 할 때 다음을 사용한다. 각 표준정규 샘플은 먼저 ±3으로 clamp한다.

```math
x'=x+0.003\epsilon_x,\qquad y'=y+0.003\epsilon_y
```

```math
(w',d',h')=(w,d,h)\odot(1+0.03\boldsymbol{\epsilon}_s)
```

```math
\psi'=\psi+\frac{2\pi}{180}\epsilon_\psi,\qquad
q'_b=(\cos(\psi'/2),0,0,\sin(\psi'/2))
```

```math
z'=z+\frac{h'-h}{2}+0.0003\epsilon_z
```

따라서 재구성 밑면 `z'-h'/2`는 clean 밑면 `z-h/2`와 최대 0.9mm만 차이 난다. Z는 독립 σ3mm 잡음이 아니라 height noise와 연동된 변수다. 실제 선반 메시 높이를 다시 측정해서 밑면을 붙이는 방식은 아니므로 clean 초기 OBB 밑면이 support라는 가정에 의존한다. residual은 양·음 모두 가능해 최대 0.9mm의 들뜸 또는 아래쪽 오차를 허용한다. yaw-only 제약은 base에서만 적용된다.

## 5. 행동과 제어

행동은 12D다. 앞 6D는 EEF 상대 이동·회전 명령, 뒤 6D는 손의 절대 구동 명령이다. Runner의 `clip_actions=None`이므로 원 명령은 보존하며 실행 경로에서 별도로 제한한다.

| 부분 | 실행 처리 |
| --- | --- |
| Arm `[0:3]` | 각 성분 ±π/2 clip 후 position scale 0.03m 적용 |
| Arm `[3:6]` | 각 성분 ±π/2 clip 후 orientation scale 0.15rad 적용 |
| Hand `[6:12]` | 각 성분 `[0,1]` clip 후 drive별 URDF 상한을 곱함; 0=open, 1=해당 drive 상한 |

손 구동 순서는 thumb/index/middle/ring/little/엄지 opposition이다. 손 action은 관절 속도나 증분이 아닌 절대 목표이며 follower 관절에 mimic 비율을 적용한다. reset 직후에는 선택된 초기 손 자세를 유지하는 목표와 history를 맞춘다.

팔은 `pose_rel` fixed-impedance OSC를 사용한다. 명령 시작의 EEF task frame을 두 physics substep 동안 고정하고, 위치/회전 6축을 모두 제어한다. stiffness는 `(100,100,100,50,50,50)`, damping ratio는 모두 1, inertial dynamics decoupling과 gravity compensation은 활성화, nullspace 제어와 contact wrench 목표 제어는 비활성화다. 정책이 F/T를 관측하지만 직접 wrench target을 출력하지는 않는다.

action rate와 action limit 비용은 원 policy 명령을 본다. 특히 last-action 관측의 ±π/2 clip, 손 실행의 `[0,1]` clip, 손 원 명령의 초과 비용은 서로 다른 처리다.

## 6. 보상 전체 목록과 시간 적분

RewardManager는 각 함수 반환값에 weight와 policy dt=0.02초를 곱한다. 아래에서 **증분**은 함수 내부에서 dt로 나누어 반환하므로 manager 적용 후 시간 간격이 상쇄된다. **율**은 매 step에 weight×0.02가 적용된다. 가중치 자체를 매 step의 최종 보상으로 해석하지 않는다.

| 활성 term | Weight | 종류 | 계산과 주요 파라미터 |
| --- | ---: | --- | --- |
| `sweep_progress` | +100 | 증분 | 가중 목표 거리 감소 × 접촉 gate × 유효 방향 정렬 |
| `sweep_retreat` | -100 | 증분 | 가중 목표 거리 증가; 접촉 없이 멀어져도 비용 |
| `reaching` | +9.8 | 증분 | EEF와 live clean OBB 중심의 3D 거리 중 10cm 초과분의 감소 |
| `shelf_collision` | -0.5 | 율 | 선반 이동/속도 및 가상 손가락·손목의 선반 근접 비용 |
| `shelf_failure` | -3 | 사건 | 아래 선반 collision 실패 predicate가 참이면 -3 |
| `obstacle_contact` | -0.04 | 율 | 모든 활성 장애물의 전체 접촉 load 비용; free 5N, raw 합 cap100 |
| `wrench_change` | -0.1 | 율 | F/T 벡터 크기의 step 간 변화; 힘 free5N, 모멘트 free0.3Nm, raw cap1 |
| `object_tilt` | -30 | 율 | 활성 타겟·장애물 tilt 비용 합; free5°, fail0.9rad |
| `obstacle_displacement` | -0.5 | 증분 | 초기 유효 가시 OBB 중심의 에피소드 최대 3D 변위 potential 증가 |
| `arm_action_limit` | -3 | 율 | 원 Arm 명령의 ±π/2 범위 초과 제곱평균; raw cap10 |
| `hand_action_limit` | -3 | 율 | 원 Hand 명령의 `[0,1]` 범위 초과 제곱평균; raw cap10 |
| `contact_formation` | +0.1715 | 율 | 손가락 5개의 OBB 근접도 × 지문면 방향 정렬의 합 |
| `action_rate` | -0.03 | 율 | 원 명령의 연속 step 차이 제곱합; arm/hand 각각 cap100 후 합 |
| `joint_velocity` | -0.03 | 율 | 실제 관절속도 제곱합; 팔 6개/손 12개 각각 cap100 후 합 |

활성 보상은 14개다. 별도 success bonus, goal-hold reward, tactile ON 유지 보상, arm joint failure 보상은 이 구성에 없다. 네 개의 arm/hand action-rate·joint-velocity 개별 항은 비활성이고 합산 2개 항을 사용한다.

### 6.1 Sweep 진행과 후퇴

`d`는 live clean OBB 중심과 목표의 XY 거리다. `S(u)=u²(3−2u)`를 사용한다. force influence는 `a=S(clamp((d−0.03)/0.03,0,1))`이고, alignment `A`는 target에 작용한 평균 힘의 XY 목표 방향 성분을 전체 3D 힘 norm으로 나누어 `[0,1]`로 제한한다. 분모에 Z 성분도 포함한다. 유효 정렬은 `A_eff=1−a+aA`다.

따라서 3cm 안쪽에서는 방향 힘 계수 영향이 사라지고, 3–6cm에서 부드럽게 전환하며, 6cm 이상에서는 방향 정렬이 그대로 적용된다. 근거리에서도 실제 접촉 gate는 필요하다.

거리 민감도를 적분한 함수는 다음과 같다.

```math
u=\min(1,\max(0,d/0.06)),\qquad
H(d)=d+0.06(u-u^3+0.5u^4)
```

```math
\Delta H=H(d_{t-1})-H(d_t)
```

```math
r_{\mathrm{progress}}=100\max(\Delta H,0)G A_{\mathrm{eff}},\qquad
r_{\mathrm{retreat}}=-100\max(-\Delta H,0)
```

`H`의 미분 민감도는 목표 근처 최대 2배, 6cm 밖 1배다. 접촉 `G`는 현재 유효 contact와 최근 3 policy step 중 2회 이상 인식된 contact를 함께 요구한다. 각 physics substep의 target-hand normal load 합이 0.01N 이상이면 현재 step contact 후보가 되며, substep 유효성도 확인한다. 힘은 두 physics substep에서 normal+tangential 성분을 합산해 평균한다. 별도의 1N XY 힘 gate는 없다.

정방향 보상은 gate/alignment로 줄어들지만 후퇴 비용은 그대로이므로 +100/−100이 왕복 운동의 순보상 0을 보장하지 않는다.

### 6.2 Reach와 Contact Formation

Reach는 `e=max(||p_EEF−p_live_OBB||−0.10,0)`에 대해 `9.8(e_previous−e_current)`다. 접근하면 양수, 멀어지면 음수이고 10cm 내부에서는 더 접근해도 Reach 증가가 없다.

Formation은 각 손가락 지문면 가상 점과 현재 clean OBB 사이의 거리 `g_i` 및 지문면 법선과 중심 방향의 각도 `θ_i`로 계산한다.

```math
F=\sum_{i=1}^{5}\frac{0.05}{0.05+g_i}\cos^2\theta_i,\qquad
r_{\mathrm{formation}}=0.1715\times0.02\times F
```

점이 OBB 안에 있으면 거리항의 gap은 0이다. `cos²`이므로 법선의 앞·뒤를 모두 인정하며, 실제 접촉 bit를 요구하지 않는다. raw 합 최대는 5, 최종 policy-step 최대 기여는 0.01715다. degenerate normal/direction은 정렬 기여 0이다.

### 6.3 장애물 접촉과 변위

전체 접촉 load는 robot 및 물체 간 normal/tangential 접촉점의 힘 크기를 합산한다. 선반 triangle mesh 접촉은 GPU point filter 제약 때문에 전체 normal resultant에서 이미 집계한 normal을 뺀 잔차 크기로 보완한다. 따라서 정적 선반의 개별 접촉점·마찰까지 완전히 복원한 측정은 아니다.

장애물 j의 load에서 자기 무게와 5N 여유를 뺀 `e_j=max(load_j−m_j g−5,0)`에 대해 `0.5(exp(2e_j)−1)`를 사용하고, 장애물별 수치 상한과 합 cap100을 적용한다. 두 substep 평균이 raw rate이며 최종 한 policy-step 비용 하한은 −0.08이다. 접촉 데이터가 잘리거나 invalid이면 보수적으로 raw100을 적용한다.

변위는 초기 유효 가시 OBB 중심을 해당 물체의 로컬 좌표에 고정한 뒤 현재 물체 pose로 추적한다. 각 슬롯의 reset 이후 **최대 3D 변위**를 D_j로 두고 `P=min(Σ(D_j/0.01)²,100)`을 만든다. free displacement는 0m다. `obstacle_displacement` 최종 보상은 `−0.5(P_t−P_previous)`다. 1cm는 무료 허용폭이 아니라 정규화 척도이며, 원위치로 돌아와도 이미 증가한 최대 변위 비용을 환급하지 않는다. 이 항의 에피소드 총비용 상한은 50이다. 접촉 비용은 활성 물리 장애물, 변위 비용은 초기 유효 가시 OBB mapping을 대상으로 하므로 적용 집합도 구별한다.

### 6.4 F/T 변화와 기타 비용

F/T 변화는 `abs(||F_t||−||F_previous||)` 및 모멘트의 같은 식이다. 벡터 차이 norm이나 시간미분이 아니므로 방향만 회전하고 크기가 같으면 비용이 없다. free5N/0.3Nm를 넘은 부분을 각각 7.5N/0.45Nm로 나눈 뒤 큰 쪽을 severity로 선택하고 `[0,1]`로 제한한다. raw 비용은 `(exp(3×severity)−1)/(exp(3)−1)`이다. 12.5N 또는 0.75Nm 변화에서 포화하며 reset 후 첫 유효 비교에는 비용이 없다. `max_positive_fraction=None`이므로 양의 누적 보상에 연동한 budget 제한이 없다. 최종 step 비용 범위는 `[−0.002,0]`이다.

Tilt는 각 활성 물체에 대해 `clamp((angle−5°)/(0.9rad−5°),0,1)²`를 합산한다. 선반 collision 연속 비용은 선반 변위 norm+6D root velocity norm이 0.005를 넘는지, EEF가 선반 기준점 20cm 안쪽인지, 두 가상 finger probe의 2cm 및 wrist probe의 8cm 근접도를 사용한다. 이 보상의 가상 surface는 shelf root Z+1.06m이며 종료 predicate의 +1.05m와 다르다. 손가락 pose 관측에 쓰는 5개 가상 지문면과도 별도 probe다.

`shelf_failure` 보상은 shelf collision predicate만 따른다. 선반 5cm 변위만으로 종료되는 경우는 이 사건 비용을 자동으로 추가하지 않는다. Arm limit 비용은 clip 초과량을 π로 나누고 제곱평균하며, Hand는 폭1로 나눈다. 각 cap10이므로 각 term의 policy-step 최저 기여는 −0.6이다.

## 7. 종료와 성공 정의

| 활성 term | 조건 |
| --- | --- |
| `object_fall_or_tilt` | 활성 타겟 또는 장애물의 실제 bounds 밑면이 shelf surface−1cm보다 낮거나, 밑면이 nonfinite이거나, tilt ≥0.9rad(약51.57°) |
| `shelf_failure` | 선반 6D root velocity norm >0.1, wrist clearance <3cm, 또는 선반 기준 위치에서 변위 >5cm; finger termination 검사는 꺼짐 |
| `tcp_linear_velocity` | `wrist_3_link` 원점의 world 선속도 norm ≥4m/s |
| `timeout` | 시간 한도 도달; `time_out=True` |
| `success` | 시간 한도 도달 + live clean OBB 중심의 목표 XY 거리 ≤3cm + 같은 step의 물체/선반/TCP 실패 없음; `time_out=True` |

목표 반경에 조기 진입해도 종료하지 않는다. 별도 연속 유지시간이나 타겟 정지 속도 조건은 없다. 예를 들어 8초에 목표에 들어왔다가 10초에 3cm 밖이면 실패한 timeout이다. 10초에 반경 안에 있어도 동시에 안전 실패가 있으면 성공이 아니다. TCP 종료 이름은 EEF offset 지점의 속도를 뜻하지 않고 실제 설정된 `wrist_3_link` 원점을 뜻한다. 팔 관절속도 종료 항은 비활성이다.

## 8. 정책 모델과 PPO

| 항목 | 값 |
| --- | --- |
| Runner | `CurriculumOnPolicyRunner`; iteration hook에서 scene queue 준비, 환경 curriculum 자체는 비어 있음 |
| Actor/Critic | 각각 `ProfFinalModel`, 입력 그룹 `policy` + `obstacles` |
| 장애물 encoder | 176 → 128 → 64 → 32 → 16, ReLU |
| 본체 MLP | 124 → 256 → 128 → 64 → 출력, ELU |
| 출력 | Actor Gaussian action 12D, Critic value 1D |
| 관측 정규화 | `obs_normalization=False`; F/T의 명시적 scale과 구별 |
| 초기 action std | 1.0 |
| rollout | 환경당 36 step; 2048개면 iteration당 73,728 transition |
| PPO update | epoch8, minibatch4; rollout을 8회 학습 |
| learning rate | 초기0.001, adaptive schedule, desired KL0.02 |
| discount/GAE | gamma0.98, lambda0.95 |
| PPO clip | 0.2 |
| value loss | coefficient1.0, clipped value loss 활성화 |
| entropy coefficient | 0.005 |
| max gradient norm | 1.0 |
| 최대 iteration / 저장 | 90,000 / 50 iteration마다 |
| 실험 폴더 | `logs/rsl_rl/inspire_sweep_prof_final_v0` 아래 실행별 폴더 |

기본 학습 명령은 위의 등록과 학습 절을 따른다. 비교 실험에 seed를 명시하려면 동일 명령 뒤에 `--seed 137`처럼 추가한다. 이 문서 작성 과정에서는 학습을 시작하지 않았다.

## 9. Runtime, 성능과 확인 범위

매 policy step은 장애물 보호 이력 시작 → target contact 이력 시작 → 각 physics substep의 scene update/장애물 load capture/target contact capture → 최종 substep의 live geometry와 진행도 계산 → manager의 종료·보상·관측 처리 순서로 연결된다. terminal step 통계는 자동 reset 전에 포착한다.

Fast 최적화는 초기 충돌 FK, paired tactile projection, contact sensor reset batch, reset scene prefetch 네 경로다. dt·decimation·rollout 길이·PPO epoch를 줄여 얻은 속도가 아니다. 기존 물리·보상 계약을 유지하면서 계산 경로를 바꾼 것이다.

모니터링 키는 호환성을 위해 `ProfRevision/`, `ProfRevisionPrecision/`, `ObstacleProtection/`, `Reset/` 접두사를 유지한다. 목표 거리, Reach 초과 거리, 지문면 gap, contact gate, force alignment, 가중 거리 증분, 장애물 load·변위 및 초기화 진단을 기록한다. timeout 결과 window는 최근 10,000 episode 설정이며 성공률 지표는 해당 분모 정의를 확인하여 해석한다.

기존 구현 검증 기록은 CPU89개, 4종×CUDA64 환경 smoke, 기본 환경의 2048환경·8iteration benchmark다. 이는 장기 학습 수렴이나 실제 하드웨어 센서 정확도를 입증하지 않는다. 속도 측정은 RTX4070 12GB/Windows/Isaac Sim5.1에서 collection+learning 시간 평균6.17초, 범위5.62–6.65초다. 최초 scene 생성·컴파일·초기 reset은 별도이며 다른 GPU·장기 학습·세 ablation의 iteration 성능은 이 수치로 보장하지 않는다. 상세 실행 근거는 [구현 로그](../logs/2026-12-03_prof_final_v0_implementation.md)를 따른다.

## 코드와 검증

다음 링크는 문서 submodule을 포함한 현재 workspace checkout 기준이다. 공통 파일에서는 이 문서에서 명시한 callable과 최종 override를 함께 확인한다.

| 책임 | 실제 코드 |
| --- | --- |
| 최종 환경 구성 | [prof_final_envs.py](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_final_envs.py) |
| 독립 runtime | [prof_final.py](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/prof_final.py) |
| Scene·센서 | [Scene 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/scenes/prof_revision.py) |
| 관측 순서 | [공통 관측](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observations/prof_revision.py) |
| OBB noise | [Prof-Final noise](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/prof_final.py) |
| 행동 | [OSC·손 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/actions/prof_revision.py) |
| 보상 가중치 | [Reward 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/rewards/prof_revision.py) |
| Sweep·Reach 상태 | [진행도 계산](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py) |
| Formation·OBB 추적 | [기하 계산](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_geometry.py) |
| 장애물 보호 | [load·변위 계산](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_obstacle_protection.py) |
| 성공·TCP 종료 | [종료 함수](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/termination_functions/prof_revision.py) |
| 모델·학습 | [모델](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/prof_final_models.py) · [PPO](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/prof_final_ppo_cfg.py) |

- EnvCfg: `src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_final_envs.py`
- Runtime: `runtime/prof_final.py`
- 새 노이즈: `mdp/observation_functions/prof_final.py`, `mdp/event_functions/prof_final.py`
- 관측/이벤트 구성: `mdp/observations/prof_final.py`, `mdp/events/prof_final.py`
- 모델/PPO: `agent/prof_final_models.py`, `agent/prof_final_ppo_cfg.py`
- 실제 설정 전체 대조·GPU smoke: `scripts/check_prof_final.py`
- CPU 노이즈/모델/보상 검증: `tests/test_prof_final_perception.py`, `tests/test_prof_final_models.py`, `tests/test_prof_final_wrench_ablation.py`

최종 검증은 CPU89개와 4종×CUDA64환경 reset/4step/부분 reset을 통과했다. 실제 설정 전체 대조에서 v3-1-Fast와의 차이는 새 reset noise callable과 support 표준편차뿐이며, ablation 환경 차이는 해당 관측 term 제거뿐이었다.

질문 없이 결정한 해석, 기존 작업트리 보존, 전체 대조 결과 및 재현 명령은 [개발 로그](../logs/2026-12-03_prof_final_v0_implementation.md)를 따른다.
