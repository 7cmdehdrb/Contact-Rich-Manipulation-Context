# Prof-Final GoalSpawn-v6

[활성 환경](../08_ACTIVE_ENVIRONMENTS.md) · [개발 명세와 수식](../../01_plan/2026-12-07_GOAL_SPAWN_V6_SPEC.md) · [구현·검증 기록](../logs/2026-12-07_goal_spawn_v6_implementation.md)

[물성·손 초기화·제어·관측·보상6항목 점검](../logs/2026-12-07_goal_spawn_v6_contract_audit.md): 실제64환경/16step·CPU87개 통과. 물성/크기는 생성 시 고정, 시각 정보는 초기 snapshot이며 EEF 변환만 갱신, 가시성은 정면 XY 기하 근사다. 코드 변경 없이 현재 계약을 확인했다.

[단계별 스폰 규칙 HTML](../../../../outputs/visualizations/goal-spawn-v6-rules.html)은 S → G → 손 → 장애물을 표시한다. S Y ±35cm 고정과 G의 외접원 경계만 적용하는 현재 규칙, Reaching10cm·손 진입 공간·장애물 보호영역을 비교할 수 있다. [최신 목표 경계 변경·검증](../logs/2026-12-07_goal_spawn_v6_goal_boundary.md) · [HTML 변경 이력](../logs/2026-12-07_goal_spawn_v6_spawn_rules_html.md).

[실제 초기 top-down + 규칙 오버레이30장](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/gallery/index.html)은 현재 v6 reset 직후 촬영했다. 타겟8종·내부20/외부10, 원본 사진도 함께 저장했다. 추가 물리step과 정책 동작은0회다.

2026-12-07 구현. task ID는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6`다. 다음3개 클래스가 각각 v5를 직접 상속한다.

| 역할 | 클래스/파일 |
| --- | --- |
| 환경 설정 | `envs/prof_final_envs.py::ProfFinalGoalSpawnV6EnvCfg` |
| 실행 환경 | `runtime/prof_final.py::ProfFinalGoalSpawnV6Env` |
| PPO | `agent/prof_final_ppo_cfg.py::ProfFinalGoalSpawnV6PPORunnerCfg` |

## v5와의 차이

- 시작·목표의 X는 선반 local ±20cm 안에 cooked XY OBB 외접원이 완전히 들어가는 중심 영역이다. X 별도 inset은 없다. 원점 offset을 회전하여 root 경계로 변환한다.
- **시작 S 중심의 Y만 ±35cm 고정**이다. 모든 종류·크기·yaw에 동일하며 좌우 프레임 쪽 손 진입 공간을 남긴다. 중심부터 프레임까지15cm이며 표면·손 간격은 별도로 검사한다.
- 목표 G는 외접원 전체가 선반 안에 들어가는 조건만 적용한다. 별도 G 중심 사각형이나 추가 Y 여유4cm는 없다. cooked XY 외접원 반지름 R에 대해 X 절댓값+R ≤20cm, Y 절댓값+R ≤50cm다. ±35cm 시작 제한은 G에 적용하지 않는다. 목표 거리는5–15cm를 유지한다.
- 목표까지 남은 거리3cm 이상에서는 힘 방향을 전부 반영하고, 3→1cm 구간에서 smoothstep으로 완화하며 1cm 이하에서는 방향만 무시한다. 현재 접촉/valid 및 접촉 이력 게이트는 계속 적용한다.
- 힘 정렬은 기존 clipped cosine의8제곱이다. 기존과 같이 XY 목표 방향에 대한 내적을 **3D 힘 norm**으로 나눈다. raw alignment 의미는 유지한다.
- PPO experiment_name은 `inspire_sweep_prof_final_goal_spawn_v6`다.
- GPU found/lost aggregate pair 버퍼 예약 용량만 v6에서 $2^{25}$→$2^{22}$로 줄였다. 물리 solver·계수는 유지한다. 동일seed12회 최종 모델이 원래 용량과 exact 동일함을 검증했다. 새 규모/자산에서 PhysX 버퍼 부족 경고가 나면 용량을 늘려 재검증한다.

## 보존하는 계약

Actor/Critic 직접 입력은108D, 별도 장애물 OBB는176D(16슬롯), 각각16D embedding을 합친 모델 입력은124D다. 초기 noisy OBB·현재 촉각/F/T 등 v5 관측 term과 순서·noise·frame을 그대로 사용한다. 행동은 실제 코드의 **12D(팔6+손6)**다. 계획 초기의8D 표기는 v5 실제 계약과 맞지 않아 바로잡았다. OSC·action scaling·물성·센서·종료·관측을 변경한 것은 아니다.

기본2,048환경, 물리dt=.01초/decimation2/정책주기=.02초, episode10초, 성공거리 $d\le0.03$m, 거리 민감도6cm/최대2배, 진행weight100·후퇴weight−100, 나머지 보상·curriculum(활성0개)을 유지한다. 타겟8종·크기·yaw/목표거리5–15cm, 장애물0–6개·내부0.5r/경계1.0r, 손 반대편 접근·IK·프레임 충돌/타겟 가림 검사·외부fallback·실패행 재추첨·안전한 손 자세 공유도 v5 경로를 재사용한다.

v5 및 기존 wo3종은 변경하지 않았다. 이번 추가에 v6 센서 ablation은 포함하지 않는다. 부모/자식 전체 resolved 설정 차이와 기존 코드 AST 보존 근거는 개발 기록에 연결된 JSON을 따른다.

## 실행

workspace root에서 Isaac Lab Python으로 실행한다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6 --num_envs 2048 --headless
```

```powershell
python src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn_v6.py --num_envs 128 --steps 520 --headless
```

검증은 Windows11/RTX4070/Isaac Sim5.1에서 수행한다. 원래 원격 바닥·선반 자산 접근이 필요하다. 기하 계획 HTML과 실제 GPU reset/rollout은 다른 근거다. 실제 native128환경의8종·3seed 경계, 동일 seed 정확성, 부분reset 보존,520step/128episode 자동reset 및 유한 관측·보상은 통과했다. 학습 iteration 시간과 PPO 가중치 검증의 최종 결과는 [구현 기록](../logs/2026-12-07_goal_spawn_v6_implementation.md)을 따른다. 장기 성공률 개선을 이 짧은 검증으로 주장하지 않는다.

목표 경계 완화 후 같은2,048환경/36step/8epoch/4minibatch 공식 학습12회는 **평균7.7125초/최대8.32초**로 모두10초 미만이었다. 직전 평균7.7417초보다0.38% 짧아 큰 차이는 관측되지 않았다. Actor/Critic·양쪽 encoder 가중치가 실제 갱신됐고 loss는 유한했다. 단기 반복 시간 검증이며 장기 성공률 비교는 아니다.


## 장애물 인코더 실험: test-v1 / test-v2

2026-12-11 추가. 전체 ID는 기존 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6` 뒤에 `-test-v1` 또는 `-test-v2`를 붙인다. 각 EnvCfg/PPO는 v6를 직접 상속하며 runtime·모든 Manager·스폰·물성·보상·제어는 그대로다.

| 자식 | Actor/Critic 장애물 경로 | head 입력 |
| --- | --- | ---: |
| `-test-v1` | valid 마스킹 후 Flatten176, 압축 MLP 없음 | 108+176=284D |
| `-test-v2` | 부모와 같은176→128→64→32→16, 세 hidden ReLU를 LeakyReLU(.01)로 교체 | 108+16=124D |

원래 model37100의 마지막 hidden ReLU가 전부0이 되어 출력이 bias 상수로 남는 현상을 실제 native 관측에서 재현했다. 동일 가중치의 활성화 개입으로 입력 차이와 gradient가 복원됐고, 죽은 ReLU 뒤 readout 폭만 늘리는 개입은 복원하지 못했다. [원인·전체 계약 대조·GPU/PPO 검증·미검증 범위](../logs/2026-12-11_goal_spawn_v6_encoder_tests.md)를 따른다. 두 실험은 새 학습용이며 기존 checkpoint의 회피 성능 개선이나 장기 피처 보존을 검증한 것은 아니다.

```bash
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6-test-v1 --num_envs 2048 --headless
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6-test-v2 --num_envs 2048 --headless
```
