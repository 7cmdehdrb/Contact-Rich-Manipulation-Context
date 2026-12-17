# Inspire-Sweep-After-Final-Final-v1

2026-12-16 · [개발 명세](../../01_plan/environments/2026-12-16_FINAL_FINAL_V1_SPEC.md) · [영역 시각화](../../03_assets/final-final-v1-spawn.html) · [구현 및 검증 로그](../logs/2026-12-16_final_final_v1_implementation.md)

일반 [Final-Final-v0](AFTER_FINAL_FINAL_V0.md)의 물리 100 Hz, 제어 50 Hz, 에피소드 10초, PPO 36스텝, γ 0.995를 유지한다. 초기 관측·촉각·손목 F/T, 정책 108차원과 장애물 176차원, 팔 6축과 손 6축의 제어 방식은 부모와 같다. 타임아웃에서 목표까지 수평 거리가 30 mm 이하이고 실패 조건이 없으면 성공한다.

## 실행

Isaac Lab 환경을 활성화한 뒤 작업공간 루트에서 실행한다. 기본 실험 이름은 `inspire_sweep_after_final_final_v1`이다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v1 --num_envs 2048 --headless --seed 42
```

[환경 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py) · [런타임](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/after_final_final.py) · [PPO 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/after_final_final_ppo_cfg.py)

## Object 파생 환경

`Final-Final-v1-Object`는 일반 v1에서 물체 종류만 확장한다. `Inspire-Sweep-After-Final-Final-v1-Object`도 같은 설정에 등록했다. 학습 실험명은 `inspire_sweep_after_final_final_v1_object`다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Final-Final-v1-Object --num_envs 2048 --headless --seed 42
```

| 추가 물체 | 이름 | 최대 외형, mm | 바닥, mm | 충돌체 |
|---|---|---|---|---|
| A 좁은 굽 텀블러 | `tumbler` | Ø68 × 120 | Ø38 | 볼록 껍질 1개 |
| B 납작한 타원형 병 | `oval_bottle` | 74 × 38 × 120 | 56 × 26 | 몸체와 뚜껑 각각 1개, 단일 강체 |

기존 8종 뒤에 A와 B를 붙였다. 생성 시 각 환경의 타겟은 10종 중 균등 추첨한다. 장애물 16슬롯에는 10종을 하나씩 놓고 6종을 한 번씩 더 넣는다. 중복 6종은 환경 번호에 따라 순환한다. 실제 활성 장애물은 기존 배치 규칙에 따라 최대 10개이므로 한 에피소드에 A와 B가 모두 보인다는 보장은 없다.

v1의 등방 배율 0.9~1.5, 배율과 독립인 질량 0.345~0.750 kg, 정지 마찰계수 0.235~0.395, 운동 마찰계수 0.188~0.316을 적용한다. 마찰은 기존 4,096개 버킷에서 뽑는다. 리셋 시 슬롯별 종류·배율·물성은 고정하며 위치·방향·활성 집합은 부모 규칙을 따른다. 제어, 보상, 종료, 관측, 커리큘럼, PPO 설정은 일반 v1과 같다.

[2뷰 녹화](../../../../src/inspire_sweep_baseline/scripts/record_two_views.py)에서 이 환경을 지정하면 `--target-kind tumbler` 또는 `--target-kind oval_bottle`로 타겟만 고정할 수 있다. [후보 비교](../logs/2026-12-17_v1_object_candidates.md) · [구현 및 검증](../logs/2026-12-17_final_final_v1_object.md)

## Stablized 파생 환경

`Inspire-Sweep-After-Final-Final-v1-Stablized`는 위 일반 v1에서 [핸드를 포함한 접촉 실험](../logs/2026-12-15_contact_box_hand.md)의 CEM 선정 후보 `g1_03`을 적용한다. [검증 및 변경 대조](../logs/2026-12-16_final_final_v1_stablized.md)

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v1-Stablized --num_envs 2048 --headless --seed 42
```

실험명은 `inspire_sweep_after_final_final_v1_stablized`다. v1의 4스텝 실이동 방향, 시작 영역 커리큘럼, 제어, 보상, 종료, PPO를 상속한다. v0-Stablized의 `final_ex0`와는 적용값이 다르다.

- 장면은 TGS와 10 ms를 유지한다. 위치 반복은 16회, 속도 반복은 0회로 제한하고 매 반복 외력을 적용한다. 마찰 상관 거리 4 mm, 마찰 적용 거리 20 mm, 반발 속도 임계값 0.5 m/s를 쓴다.
- 타겟과 장애물 17개 슬롯, [핸드의 손바닥·손가락·센서 패드 30개 링크](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/revision_spawners.py)에 접촉 오프셋 5 mm, 정지 오프셋 0, 분리 속도 상한 3 m/s, 선·각 감쇠 0.25와 0.05, 선·각속도 상한 1000 m/s와 120 °/s를 적용한다. 자이로 힘은 끄고 수면 임계값은 0으로 둔다.
- 손의 관절과 구동기는 v1을 유지한다. 반복 횟수와 수면 설정은 로봇 관절계 전체에 적용되며 팔과 Axia80의 개별 강체·충돌 속성은 유지한다. 물체 질량·마찰 난수화와 비활성 물체의 중력 관리는 부모와 같다.
- GPU 용량은 녹화에서 접촉 누락을 피한 중간 묶음을 사용한다. `gpu_found_lost_pairs_capacity`만 2,097,152로 유지한다. 박스 실험의 결과를 이 환경의 안정화나 정책 성능 측정치로 간주하지 않는다.

## 전진 방향과 거리

[이동 상태](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py)는 각 행의 실제 추적 OBB 중심을 고정 월드 좌표계에 저장한다. 기본 `sweep_motion_steps=4`는 80 ms에 해당한다. 1스텝 비교 실험에서는 1을 넣는다. 두 벡터는 같은 시점의 중심에서 출발한다. 초기 구간에는 reset 직후의 중심을 쓴다.

```math
\begin{aligned}
j &= \max(0,t-4),\
v&=P_t-P_j,\
u&=G-P_j,\
A&=\max(0,\min(1,\cos(v,u)))^8,\
D&=H(d_{t-1})-H(d_t).
\end{aligned}
```

벡터 하나라도 길이가 1 µm 이하이면 방향 배율은 0이다. 60 mm 안에서 최대 2배로 커지는 거리 민감도와 한 스텝의 거리 차분은 유지한다. 전진액은 유효한 현재 접촉과 최근 3스텝 중 2회 이상 접촉을 만족할 때 양의 거리 차분에 방향 배율, 손가락 정렬 가산, 100을 곱한다. 거리가 늘어난 양에는 200배 비용을 부과한다. 접촉력 방향과 남은 거리에 따른 각도 완화를 사용하지 않는다. Pull 접근 4.9, 일반 접근 9.8, Pull 손끝 접근 15 등 14개 보상의 구성과 순서는 그대로다.

## 출발 영역

[스폰 경계](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_directions.py)와 [일정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/curriculum_functions/after_final_final.py)은 선반 좌표와 절대 학습 회차를 쓴다. 변경은 이후 초기화되는 행부터 반영한다.

| 명령 | 기본 출발 | 최종 확장 쪽 | 첫 변경 | 전체 개방 |
|---|---|---|---:|---:|
| Right | 물체 왼쪽 | 오른쪽 | 5,000 | 23,000 |
| Left | 물체 오른쪽 | 왼쪽 | 5,000 | 23,000 |
| Pull | 오른쪽에서 손바닥이 물체를 향함 | 왼쪽에서 손등이 물체를 향함 | 6,000 | 24,000 |
| Push | EEF가 로봇 쪽 +X | 선반 안쪽 −X | 7,000 | 25,000 |

초기 3,000회는 100회 간격으로 누적 5·10·20 mm까지 늘린다. 이후 10회 간격으로 각 손과 물체의 폭 또는 실제 창의 길이를 반영한다. 비용 변경 전후 100회는 양 끝을 포함해 동결한다. 행동 비용은 7,500~25,500회, 장애물 접촉·변위 비용은 8,500~26,500회, 장애물 금지 반경은 9,500~27,500회에 각각 3,000회 간격으로 7번 변경한다.

XY 후보는 내부와 외부 창 면적에 비례해 뽑고 GPU IK·FK로 검증한다. Push는 내부만 사용한다. 좌우·Pull 중간 구간에서는 X 간격 10 mm, Push에서 X 간격이 3 mm 미만이면 Y 간격 10 mm를 요구한다. 충돌·통로·가림 제약은 전 구간에 유지한다. 자세 캐시에서 좌표를 가져오거나 추가 영역에 별도 비율을 할당하지 않는다. 승인된 분포에는 안전 검사와 가시성의 영향이 남는다.

[배치 루프](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_revision_spawn.py)는 한 행당 최대 64개 자세를 검사한 뒤 실패한 행만 다시 뽑는다. 두 라운드마다 미해결 행의 명령과 yaw를 바꾼다. 가림이 발생하면 해당 행의 장애물 수 상한을 절반으로 줄이고 실제 기록 후 최종 가림은 다시 배치한다. 정상 자산에서 확률적 실패를 이유로 재시도 횟수 상한에서 중단하지 않는다. 영구적으로 불가능한 제약을 외부에서 설정하면 재시도가 길어질 수 있다.

## 학습 지표 해석

- `Curriculum/*_spawn_phase`는 명세 표의 구간 번호와 보간 비율이다. `Reset/{방향}/limit_mm`는 승인된 행에 실제로 적용한 확장 폭의 평균이다. `depth_mm`는 경계를 넘은 양의 평균이며 기본 영역은 0으로 포함한다.
- `candidate_*`는 전체 직사각형에서 뽑은 필터 전 후보 수다. `ik_rejected`는 IK·관절 한계·기울기·자체 충돌, `route_rejected`는 그 뒤의 통로와 충돌, `boundary_rejected`는 마지막 확장 경계 검사에서 탈락한 수다. `retry`에는 가림 재시도도 포함한다.
- `base`, `middle`, `opposite`는 최종 승인 행 수다. Push의 `opposite`는 EEF가 물체 중심을 지나 선반 안쪽에 있는 경우다. `expanded_fraction`은 승인 건수로 가중한다. `palm_dot`는 Pull 손바닥 +Z와 타겟을 향하는 단위 벡터의 내적이다.
- `Motion/{방향}/{구간}`은 종료 직전까지 측정한다. `episodes`와 `timeouts`를 분모로 전체·만료 성공률을 구분한다. `angle20_deg`는 실제로 20 mm를 이동한 행의 첫 방향 오차다. `missed20`은 미도달 건수다. `cross_mm`는 최종 횡오차 절댓값, `shortfall_mm`는 목표 축에서 부족한 거리다. 분모가 0이면 표시값은 0이므로 건수를 함께 확인한다.
- Pull은 후면 10 mm 이내 손끝 접근, 손가락 접촉 이후 보상 전진, 손등을 향한 자세에서 얻은 전진 보상 비중을 별도로 집계한다. 손등 자세는 접촉한 피부 부위를 특정하지 않는다. 나머지는 5 mm 이동 전에 기본 쪽으로 들어간 뒤 전진 보상이 있었는지 측정한다. 기본 영역에서 시작한 행도 동일한 판정을 받는다. 이 정보는 정책 입력이나 추가 보상에 쓰지 않는다.
