# Inspire-Sweep-After-Final-Final-v3

[부모 v1-Object](AFTER_FINAL_FINAL_V1.md#object-파생-환경) · [구현과 검증](../logs/2026-12-18_final_final_v3.md) · [손 출발 영역과 반경 시각화](../../../../outputs/curriculum_review_20261218/index.html)

## 실행

작업공간 루트에서 Isaac Lab 환경을 사용한다. Gym ID는 `Inspire-Sweep-After-Final-Final-v3`, 학습 실험명은 `inspire_sweep_after_final_final_v3`다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v3 --num_envs 2048 --headless --seed 42
```

[등록](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/__init__.py)에서 [AfterFinalFinalV3EnvCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py)와 [AfterFinalFinalV3PPORunnerCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/after_final_final_ppo_cfg.py)를 연결한다. 각각 v1-Object를 직접 상속한다. [AfterFinalFinalV1Env](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/after_final_final.py) 런타임을 사용한다.

## 물체와 종료

타겟 1슬롯과 장애물 16슬롯에 부모의 10종을 사용한다. 환경 생성 시 타겟을 균등 추첨하며 장애물에는 10종을 하나씩 넣고 6종을 순환 중복한다. 리셋 때 0~10개를 요청하고 일부만 배치할 수 있다. 등방 배율 0.9~1.5와 질량, 마찰 분포를 유지한다.

텀블러와 타원형 병은 바닥 중심에 원점이 있고 초기 바닥을 선반 표면에 맞춘다. 이동과 목표 거리는 기존 가시 OBB 중심으로 추적한다. [낙하 판정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/termination_functions/prof_revision.py)은 두 물체의 타겟과 장애물 모두에서 [메시 단면](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/final_spawners.py)의 96개 꼭짓점 중 선반 법선 방향 최저점을 구한다. 나머지 8종은 기존 경계 상자 기준이다. 활성 물체가 표면보다 10 mm 초과 내려가거나 기울기가 0.9 rad 이상이면 실패한다. 타임아웃에서 실패 없이 목표 XY 거리 30 mm 이하일 때 성공한다.

## PPO와 커리큘럼

물리 100 Hz, 제어 50 Hz, 에피소드 10초, PPO rollout 36스텝을 유지한다. PPO는 감마만 0.995에서 0.98로 변경했다. 첫 회부터 Action Rate −0.03, 장애물 접촉 −0.12, 변위 −1.5를 고정한다. 세 가중치의 Curriculum 항목을 제거했다. 실제 비용은 기존 Episode_Reward 항목에서 확인한다.

[배치 일정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/curricula/after_final_final.py)은 절대 학습 회차를 기준으로 새 에피소드에 적용한다. 손 출발은 좌우 5,000회, Pull 6,000회, Push 7,000회부터 [기존 확장 곡선](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/curriculum_functions/after_final_final.py)을 따른다. 기존 일시 정지 구간을 포함해 21,000회에서 좌우 10.0, Pull 9.5, Push 9.0으로 멈춘다. [허용 경계](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_directions.py)는 좌우 W + 60 mm, Pull은 W + 20 mm와 W + 60 mm를 각각 창 끝으로 제한한 뒤 평균한 값, Push는 0.8A에 기존 하한 및 창 제한을 적용한 값이다.

| 학습 회차 | 0 | 5,000 | 9,000 | 13,000 | 17,000 | 23,000 | 27,000 | 31,000 이후 |
|---|---|---|---|---|---|---|---|---|
| 장애물 금지 반경 | 2.0r | 2.0r | 1.75r | 1.5r | 1.35r | 1.35r | 1.2r | 1.0r |

회차마다 선형 보간한다. 1.0r은 통로 등 금지 영역에서 장애물 반경만큼 중심을 이격하는 조건이다. 물체 간 분리와 초기 손 충돌 검사는 유지한다. Curriculum에는 forbidden_radius_scale, lateral_spawn_phase, pull_spawn_phase, push_spawn_phase가 남는다.

## 관측 제거 실험

네 환경은 v3를 직접 상속한다. 물체 10종, 제어, 센서 하드웨어, 물리 기반 보상, 종료, 커리큘럼과 감마 0.98은 동일하다. actor와 critic은 각각 policy와 obstacles 그룹을 사용한다. 아래 입력은 각 모델의 첫 번째 은닉층에 들어가는 차원이다.

| Gym ID | policy | 장애물 입력 | 첫 층 입력 | 실험명 접미사 |
|---|---:|---:|---:|---|
| `Inspire-Sweep-After-Final-Final-v3` | 108 | 16 | 124 | 없음 |
| `Inspire-Sweep-After-Final-Final-v3-wo_FT` | 102 | 16 | 118 | `_wo_ft` |
| `Inspire-Sweep-After-Final-Final-v3-wo_Tactile` | 91 | 16 | 107 | `_wo_tactile` |
| `Inspire-Sweep-After-Final-Final-v3-wo_Sensor` | 85 | 16 | 101 | `_wo_sensor` |
| `Inspire-Sweep-After-Final-Final-v3-wo_Encoder` | 108 | 176 | 284 | `_wo_encoder` |

실행 명령의 `--task`에 위 ID를 넣는다. 실험명은 `inspire_sweep_after_final_final_v3` 뒤에 표의 접미사를 붙인다. 센서 실험은 [기존 관측 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observations/prof_final.py)으로 손목 F/T 6개, 촉각 17개 또는 두 항목 23개를 제거한다. F/T가 관측에서 빠져도 손목 힘과 모멘트 변화 비용은 계속 계산한다.

모든 환경이 장애물 16슬롯에서 각각 유효 표시 1개와 OBB 10개를 읽는다. `wo_Encoder`는 [ProfFinalFlattenModel](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/prof_final_models.py)을 양쪽에 적용해 비활성 슬롯을 0으로 유지하고 176차원을 순서대로 연결한다. 정책 및 가치 함수의 256 → 128 → 64 은닉층은 유지한다. 입력 폭이 다르므로 각 실험은 해당 모델 구조의 체크포인트를 사용한다. [대조와 학습 검증](../logs/2026-12-18_final_final_v3_ablations.md)

## 장기 학습 시 확인할 항목

[설계 검토](../logs/2026-12-18_spawn_curriculum_review.md)의 1,000회 간격 고정 평가와 2,000회 연기 기준은 실험 운영 제안이다. v3 자체는 절대 회차를 사용하며 평가 결과로 자동 연기하지 않는다. 기본 출발과 반대편의 접촉률 및 성공률, 물체별 전도율, 장애물 이동량을 구분해 관찰한다.
