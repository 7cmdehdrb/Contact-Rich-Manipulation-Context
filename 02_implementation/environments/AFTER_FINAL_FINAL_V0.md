# Inspire-Sweep-After-Final-Final-v0

2026-12-15 기준 · 일반 v0, High-Freq, All, Stablized 공통 손목 종료 높이 30 mm 및 선반 실패 비용 −75 반영

이 환경에서 UR5e와 Inspire 오른손은 선반 위의 타겟을 주어진 수평 목표까지 옮긴다. 목표 방향은 전 방향이다. **정책은 시작할 때 본 물체 배치를 기억하고, 이후에는 로봇의 상태와 촉각, 손목 힘·모멘트를 받는다.** 시뮬레이터는 물체가 실제로 움직인 결과를 별도로 추적해 보상과 성공을 계산한다. 10초가 끝나는 순간 수평 오차가 30 mm 이하이고 실패 조건이 없어야 성공한다.

| 빠른 탐색 | 확인할 내용 |
|---|---|
| [관측 벡터](#관측-벡터) · [좌표계](#좌표계) | 108개 입력의 순서, 장애물 176개 값, 단위와 회전 순서 |
| [초기 시각 정보](#초기-시각-정보) · [접촉 센서](#접촉-센서) | 가려짐, OBB 추정과 오차, 촉각, 손목 F/T 보정 |
| [정책과 제어](#정책과-제어) | 장애물 압축, 팔 OSC, 손 관절, 행동 이력 |
| [장면과 초기화](#장면과-초기화) | 물성, 방향별 손 시작 조건, 장애물 금지 영역, 재시도 |
| [보상 계산](#보상-계산) · [보상 계산 예시](#보상-계산-예시) | 14개 항의 식, 적용 조건, 상한과 수치 예 |
| [종료와 성공](#종료와-성공) · [커리큘럼](#커리큘럼) | 경계값, 시간 만료, 회차별 가중치와 배치 |
| [학습과 평가](#학습과-평가) · [구현과 검증](#구현과-검증) | PPO, 실행, 로그 해석, 성능 측정 범위와 소스 |

## Stablized 파생 환경

`Inspire-Sweep-After-Final-Final-v0-Stablized`는 일반 v0에 [소형 박스 실험](../experiments/2026-12-14_contact_box_tight.md)의 `final_ex0` 설정을 적용한다. 60초에 정지한 뒤 120초까지 운동 기준을 다시 넘은 물체가 `ex0`에서 4개, `p64d2`에서 21개여서 재발이 적은 조건을 선택했다. 실험명은 `inspire_sweep_after_final_final_v0_stablized`다.

| 적용 대상 | 항목 | 일반 v0 | Stablized |
|---|---|---:|---:|
| 장면 전체 | TGS 반복마다 외력 적용 | 끔 | 켬 |
| 장면 전체 | 속도 반복 허용 범위 | 0~255 | 0~0 |
| 타겟 및 장애물 | 침투 해소 속도 상한 | 5 m/s | 1 m/s |
| 타겟 및 장애물 | 접촉 오프셋 | 1 mm | 5 mm |

접촉 오프셋이 커지면 물체가 더 멀리 있을 때부터 접촉 후보를 만든다. 정지 오프셋은 0 mm로 유지한다. 물체의 위치·속도 반복 요청은 16·1이며 속도 반복은 장면 상한 0을 적용받는다. 로봇과 선반의 개별 물성은 그대로지만 장면 설정은 로봇의 접촉 응답에도 영향을 줄 수 있다.

물리 100 Hz, 정책 50 Hz, 전 방향 배치, 관측, 보상, 종료, 커리큘럼, Fast와 PPO는 일반 v0와 같다. 실행 검증 범위는 [개발 기록](../logs/2026-12-15_final_v0_stablized.md)에 정리했다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v0-Stablized --num_envs 2048 --headless
```

## All 파생 환경

`Inspire-Sweep-After-Final-Final-v0-All`은 일반 v0의 물리 100 Hz·정책 50 Hz, Fast와 PPO를 사용한다. 실험명은 `inspire_sweep_after_final_final_v0_all`이다. [시작 위치 시각화](../../03_assets/final-v0-all-spawn.html) · [설계 계획](../../01_plan/environments/2026-12-15_FINAL_V0_ALL_SPAWN_PLAN.md) · [개발 및 검증 기록](../logs/2026-12-15_final_v0_all_implementation.md)

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v0-All --num_envs 2048 --headless
```

일반 v0의 [목표와 손의 시작 자세](#목표와-손의-시작-자세)에서 **좌우 목표에 대한 손 출발 쪽**만 바꾼다. 선반 +X에서 목표까지의 각도 절댓값이 15° 초과, 165° 미만인 에피소드가 대상이다. ±15° 이내의 Pull과 ±165° 바깥의 −X는 경계까지 부모 규칙을 유지한다. +Y 목표의 같은 쪽은 타겟의 +Y 쪽, −Y 목표의 같은 쪽은 타겟의 −Y 쪽이다. 기존에는 좌우 모두 반대쪽에서만 시작했다.

| 시작 회차 | 같은 쪽 추첨률 | 같은 쪽의 내부 EEF Y 거리 상한 | 같은 쪽의 외부 Y 거리 |
|---:|---:|---:|---:|
| 0 | 0% | 비활성 | 비활성 |
| 5,000 | 3% | 120 mm | 100~120 mm |
| 7,500 | 6% | 150 mm | 100~150 mm |
| 10,000 | 10% | 180 mm | 100~180 mm |
| 12,500 | 15% | 240 mm | 100~180 mm |
| 15,000 | 20% | 320 mm | 100~180 mm |
| 17,500 | 25% | 450 mm | 100~180 mm |
| 20,000 이후 | 30% | 전체 허용 범위 | 100~180 mm |

상한은 회전된 타겟 전체 경계 중심과 EEF 사이의 선반 Y 거리다. 내부 EEF의 Y 절댓값 최대 449 mm와 타겟 중심 최대 350 mm를 더해도 799 mm이므로 마지막 0.8 m는 실질적으로 제한이 없다. 내부 선반 경계와 외부 시작 구간은 유지한다. 같은 쪽도 손 전체와 물체의 Y 간격이 3 mm 이상이어야 하며 원래 목표를 향한 이동 통로, 선반, 로봇, 손 자체 간섭과 IK 검사를 통과해야 한다. 외부 후보는 선반 앞쪽에 위치하며 좌우 어느 쪽으로도 시작할 수 있다.

새 커리큘럼은 리셋에만 영향을 준다. 첫 5,000회에는 쪽 선택 난수를 쓰지 않는다. 이후 목표마다 한 번 추첨하고, 같은 쪽 후보가 없으면 같은 목표에서 내부와 외부 창을 번갈아 두 라운드 검사한다. 공유 가능한 자세가 없을 때는 새 IK 자세도 시도한다. 두 라운드 모두 실패하면 목표·타겟 위치와 yaw를 유지하고 반대쪽으로 전환한다. 그쪽에서도 배치가 되지 않으면 미완료 행만 기존 명령 재추첨 경로로 돌린다. 장애물 부분 배치와 가림 재시도를 유지한다. 새 명령에는 새 방향을 적용한다.

| 추가 TensorBoard 항목 | 의미 |
|---|---|
| `Curriculum/same_side_probability` | 좌우 목표에서 같은 쪽을 요청할 확률 |
| `Curriculum/same_side_limit_m` | 같은 쪽 EEF Y 거리 상한, m |
| `Reset/lateral_requested_fraction` | 승인된 좌우 목표 중 같은 쪽을 요청한 비율 |
| `Reset/lateral_same_side_fraction` | 승인된 좌우 목표 중 실제로 손 전체가 같은 쪽에서 시작한 비율 |
| `Reset/same_side_fallback_fraction` | 승인된 좌우 목표의 같은 쪽 요청 중 반대쪽에 배치된 비율 |

세 비율은 해당 단계에서 리셋된 행 수로 누적하고 분모가 0이면 0을 반환한다. 새 단계 또는 시드 지정 리셋에서 누적치를 초기화한다. 폐기하고 재추첨한 이전 목표는 분모에 들어가지 않는다. TensorBoard는 다시 로그 표본을 평균하므로 한 회차의 마지막 누적값과 다를 수 있다. 30%는 조건부 추첨 확률이다. 유한한 표본에서는 실제 비율이 30%를 넘을 수도 있고, 대체가 많으면 낮아질 수 있다.

우회 보상이나 관측 채널은 추가하지 않는다. 평가 시 리셋 직전 `_lateral_start`, `_same_side_requested`, `_same_side_start`로 그룹을 나눌 수 있다. 같은 쪽에서 반대편까지 손이 간 뒤 전진 보상이 나왔는지와 최종 성공을 따로 확인한다.

## High-Freq 파생 환경

`Inspire-Sweep-After-Final-Final-v0-High-Freq`는 [AfterFinalFinalV0HighFreqEnvCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py)에서 v0를 직접 상속한다. 아래 본문의 시간과 스텝 예시는 기본 v0 기준이다. 파생 환경은 두 설정값만 변경한다.

| 항목 | 기본 v0 | High-Freq |
|---|---:|---:|
| `sim.dt` | 0.01 s | 0.0025 s |
| `decimation` | 2 | 4 |
| 물리 / 정책 | 100 / 50 Hz | 400 / 100 Hz |
| 제어 간격 | 0.02 s | 0.01 s |
| 10초 만료 | 500스텝 | 1,000스텝 |
| PPO 36스텝 수집 구간 | 0.72초 | 0.36초 |

High-Freq에서는 보상식의 시간 간격을 0.01초로 읽는다. 타겟 접촉과 장애물 하중을 제어 스텝당 물리 표본 4개로 집계한다. 접촉 인정은 기존처럼 최근 3개 제어 스텝 중 2개 이상이며 현재 스텝도 유효해야 전진 보상이 나온다. 행동 스케일, γ 0.995, 보상 가중치와 커리큘럼 회차는 유지한다. 렌더 간격은 2로 유지해 렌더링 활성 시 제어 스텝당 두 번 렌더링할 수 있다.

기본 실험명은 `inspire_sweep_after_final_final_v0_high_freq`다. 아래 명령은 `logs/rsl_rl/inspire_sweep_after_final_final_v0_high_freq/`에 실행 시각별 폴더를 만든다. 변경 전에 일반 v0 폴더에 저장한 체크포인트는 기존 경로에 남아 있다. [주파수 검증](../logs/2026-12-15_after_final_final_v0.md#high-freq-파생-환경) · [실험명 변경](../logs/2026-12-16_high_freq_experiment_name.md)

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v0-High-Freq --num_envs 2048 --headless
```

## 관측 벡터

배치 크기를 $N$이라 한다. `policy`는 $(N,108)$, `obstacles`는 $(N,176)$이다. Actor와 Critic은 두 그룹을 똑같이 받는다. 별도의 실시간 물체 정답, 접촉 상대 ID, 목표까지 남은 거리, Pull 분류, 남은 시간, 커리큘럼 단계는 입력에 없다. 아래 표는 정책이 다음 행동을 선택할 때 읽는 **한 환경의 한 시점**이다. 인덱스는 0부터 시작하며 `[시작:끝]`에서 끝은 제외한다.

| `policy` 슬라이스 | 수 | 이름 | 원천과 변환 | 기준 및 단위 |
|---|---:|---|---|---|
| `[0:6]` | 6 | `joint_pos` | 로봇의 현재 `joint_pos`를 지정 순서로 선택. 기본 자세를 빼지 않는다 | 각 관절, rad |
| `[6:12]` | 6 | `joint_vel` | 같은 관절의 `joint_vel` 직접 측정 | 각 관절, rad/s |
| `[12:19]` | 7 | `ee_pose` | `ee_frame`의 월드 자세를 로봇 루트에 상대 변환. 위치 3개 뒤 `quat_unique` 회전 4개 | B, m + **wxyz** |
| `[19:25]` | 6 | `hand_configuration` | 구동 관절 6개의 실제 각도. 명령의 정규화 범위와 다르다 | 각 관절, rad |
| `[25:60]` | 35 | `finger_poses` | 손끝 5개의 패드 표면 중심과 센서 링크 회전. 손가락마다 7개 | E, m + **xyzw** |
| `[60:70]` | 10 | `target_obs_state` | 초기 추정 OBB 중심 3, 각 변의 전체 길이 3, 회전 4 | E, m · m · **xyzw** |
| `[70:73]` | 3 | `goal_pos` | 에피소드 고정 명령 `target_goal_pos`의 월드 위치를 현재 E로 변환 | E, m |
| `[73:85]` | 12 | `actions` | 직전 원시 행동 12개를 모두 $[-\pi/2,\pi/2]$로 제한. 팔 6개 뒤 손 6개 | 스케일 적용 전 명령 |
| `[85:102]` | 17 | `tactile` | 17개 부위의 앞·뒤 접촉 비트를 짝지어 부호화 | 부위별 −1, 0, 1, 2 |
| `[102:108]` | 6 | `wrist_wrench` | 중력·관성을 보정한 힘 XYZ, 모멘트 XYZ에 잡음, 포화, 스케일 적용 | E 원점과 E축, 각 값 −1~1 |

- 팔 순서는 `shoulder_pan → shoulder_lift → elbow → wrist_1 → wrist_2 → wrist_3`이다. 관절명에 `_joint`가 붙는다.
- 손 순서는 엄지 굽힘, 검지, 중지, 약지, 소지 굽힘, 엄지 대립이다. 자산의 `inspire_left_` 접두사는 오른손에 남아 있는 관절명이다. 순서대로 `thumb_2, index_1, middle_1, ring_1, little_1, thumb_1`을 읽는다.
- 손끝은 엄지 `[25:32]`, 검지 `[32:39]`, 중지 `[39:46]`, 약지 `[46:53]`, 소지 `[53:60]`이다. 엄지는 `force_sensor_4`, 나머지는 각 `force_sensor_3` 링크를 쓴다. [패드 형상](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/data/wrench_right_hand/tactile_regions.json)의 로컬 경계에서 X·Y 중점과 Z 최댓값으로 표면점을 만든 뒤 링크 자세로 월드에 옮긴다.
- 관절·손끝·EEF는 시뮬레이터의 현재 운동학 값이다. 프레임을 바꿔도 OBB의 변 길이 순서는 상자 자체의 X, Y, Z를 따른다. 전체 입력에 별도 이동평균 정규화는 없다.

### 장애물 그룹의 16개 슬롯

`obstacles`에서 슬롯 $j=0,\ldots,15$가 차지하는 구간은 `[11*j:11*j+11]`이다. 직접 관측 뒤에 이어 붙여 내보낼 때에는 여기에 108을 더한다.

| 슬롯 내부 | 내용 |
|---|---|
| `[0]` | 유효하면 1, 비어 있으면 0 |
| `[1:4]` | 현재 E에서 본 초기 추정 중심 XYZ, m |
| `[4:7]` | OBB 자체의 세 축을 따른 전체 길이, m |
| `[7:11]` | 현재 E에 대한 OBB 회전, xyzw |

빈 슬롯은 마스크를 포함한 11개 값이 모두 0이다. 유효 슬롯이 앞에 모인다. 물리 장애물은 최대 10개지만 한 물체가 여러 조각으로 보일 수 있어 관측은 16슬롯을 쓴다. 슬롯 번호는 물리 객체 ID가 아니다.

## 좌표계

| 기호 | 정의 | 사용처 |
|---|---|---|
| W | 시뮬레이션 월드. 환경별 원점 오프셋을 포함한다 | 물리 상태, 초기 관측 저장, 실시간 보상 |
| B | 로봇 루트. 환경 원점 기준 위치 $(0,0,0.79505)$ m, 초기 wxyz $(0,0,0,1)$ | EEF 자세, 인식 잡음, 장애물 순서 |
| S | 선반 루트. 초기 위치 $(-0.7,0,0)$ m, 초기 wxyz $(1,0,0,0)$ | 배치 및 방향 판정. +X는 로봇 쪽, +Y는 이 환경의 오른쪽 우회 방향 |
| E | `axia80_link`에 로컬 이동 $(0,0,0.1427)$ m와 wxyz $(0.5,-0.5,-0.5,-0.5)$ 적용 | OSC 제어점, 손끝·목표·OBB 관측, F/T 기준점 |
| O | 타겟의 물리 링크 원점과 축 | 고정 목표 생성, 초기 가시 조각을 물체에 붙여 추적 |
| L | 타겟의 가시 조각 OBB 중심과 자체 축 | 손끝과 면의 거리, 후면 영역 |

로봇과 선반은 초기 Z축이 같고 수평축은 서로 반대다. 따라서 선반 +Y와 로봇 베이스 +Y를 혼용하면 우회 방향을 거꾸로 읽게 된다. E는 매 스텝 움직인다. 종료용 손목과 TCP는 E와 별개다.

월드에서 본 프레임 $A$의 위치와 회전을 $p_A^W,R_A^W$라 하면, 점과 자세를 $A$ 기준으로 바꾸는 식은 다음과 같다.

```math
p_X^A=(R_A^W)^\top(p_X^W-p_A^W),\qquad
R_X^A=(R_A^W)^\top R_X^W .
```

예를 들어 E의 축이 변하지 않은 채 E의 +X 방향으로 20 mm 움직이면, 월드에 고정해 둔 타겟의 관측 X는 20 mm 줄어든다. 반대로 E가 고정된 동안 실제 물체만 움직이면 초기 타겟 관측은 그대로이고 보상에 쓰이는 거리만 달라진다. 내부 쿼터니언 연산은 wxyz다. 손끝·OBB는 정규화 후 w부터 첫 0이 아닌 성분이 양수가 되게 부호를 정하고, 관측 직전에 xyzw로 재배열한다.

## 초기 시각 정보

### 물리 형상에서 가시 영역까지

1. 리셋에서 물체별 충돌 형상의 로컬 경계를 읽는다. 경계 중점을 실제 yaw로 회전해 링크 위치에 더하고, 변 길이와 yaw를 붙여 선반 기준 상자를 구성한다. 비활성 물체는 제외한다.
2. 정면을 선반 +X에서 −X로 보는 직교 투영으로 모델링한다. XY 사각형을 가로축 $Y$, 깊이 $-X$로 바꾼 뒤 꼭짓점과 변 교차점에서 구간을 나누고 구간마다 깊이가 가장 작은 물체를 선택한다. 높이별 가림이나 RGB 영상 처리는 이 계산에 포함되지 않는다.
3. 같은 물체의 연속 가시 구간을 묶는다. 가로폭이 `max(20 mm, 전체 투영폭 × 0.20)` 이상인 조각을 채택한다. 부분 가림이면 원래 사각형을 가시 구간으로 잘라 최소 면적의 회전 사각형을 맞춘다. 원래 Z 중심과 높이를 보존한다.
4. 타겟은 가로폭이 가장 넓은 유효 조각 하나를 선택한다. 없으면 해당 환경을 재시도한다. 장애물은 16조각이 넘으면 **잡음을 넣기 전의 가시 OBB 부피**가 큰 16개를 남긴다. 잘려 나간 조각의 물리 물체도 장면에 남는다.

### 초기 오차와 장애물 순서

깨끗한 가시 OBB를 B로 변환한다. 아래의 각 $\xi$는 독립 표준정규 표본을 $[-3,3]$으로 제한한 값이다. 각 환경이 리셋될 때 한 번 뽑는다. 인식 난수 생성기는 기본적으로 설정 시드에 31031을 더해 초기화한다.

```math
\begin{aligned}
\hat p_{xy}&=p_{xy}+0.003\,\xi_{xy},&
\hat s_i&=s_i(1+0.03\,\xi_i),\\
\hat p_z&=p_z-s_z/2+\hat s_z/2+0.0003\,\xi_z,&
\hat\psi&=\psi+(2\pi/180)\xi_\psi .
\end{aligned}
```

높이 오차의 절반을 중심 높이에 반영해 바닥면이 크게 뜨지 않게 한다. B에서 roll과 pitch는 0으로 두고 yaw만 남긴다. 추정한 상자를 W에 다시 저장한다. 장애물은 잡음이 들어간 B의 중심 Y 오름차순으로 정렬하고 조각마다 독립적으로 1%를 누락시킨 뒤 빈칸을 당긴다. 이어 유효한 인접 쌍마다 1% 확률로 앞에서부터 순서대로 교환한다. 순서와 오차는 다음 리셋까지 유지된다. 정책용 누락이 물리 상태나 보상용 원본을 지우지는 않는다.

### 목표와 추적 중심의 차이

선반에서 뽑은 시작·목표 루트의 XY 변위를 $\Delta^S$라 하면 명령의 월드 위치는 $g=p_{O,0}^W+R_S^W(\Delta_x^S,\Delta_y^S,0)^\top$이다. 명령에는 타겟 초기 회전도 들어 있지만 정책은 위치 3개만 사용한다. 명령 갱신 간격은 $10^6$초로 에피소드 동안 고정된다. 목표 Z는 초기 링크 높이이며 성공과 진행은 XY만 본다.

| 데이터 | 생성 및 갱신 | 사용 |
|---|---|---|
| `_obb_target_pos_w` | 초기 가시 조각의 깨끗한 월드 중심 | 물체 로컬 기준점 계산 |
| `_perceived_target_pos_w` | 초기 가시 조각에 인식 오차 추가, W에 고정 | Actor·Critic이 현재 E에서 보는 타겟 |
| `_obb_live_pos_w` | 같은 깨끗한 가시 조각을 물체 링크의 현재 자세로 이동 | Reaching, 진행·후퇴, 손끝 거리, 성공 |
| `target_goal_pos` | 초기 링크 원점에 명령 변위 추가 | 목표 관측과 오차의 종점 |

깨끗한 초기 가시 조각을 물체 링크 좌표로 바꿔 저장한 뒤 $T_L^W(t)=T_O^W(t)(T_O^W(0))^{-1}T_L^W(0)$로 추적한다. 이 중심을 이후 $c_t$라 쓴다. 가려짐이나 자산 원점 때문에 가시 중심이 링크 원점에서 벗어나 있을 수 있다. 이 경우 시작 오차 $\lVert g_{xy}-c_{0,xy}\rVert$와 배치 때 뽑은 명령 길이가 정확히 같지 않다.

## 접촉 센서

### 촉각 17개

| 인덱스 | 부위 | 각 부위 내부 순서 |
|---|---|---|
| 85 | 손바닥 | 1개 |
| 86~89 | 엄지 | 센서 1~4 |
| 90~92 | 검지 | 센서 1~3 |
| 93~95 | 중지 | 센서 1~3 |
| 96~98 | 약지 | 센서 1~3 |
| 99~101 | 소지 | 센서 1~3 |

직접 패드에서 읽은 힘의 크기를 앞면에 넣는다. 여기에 손의 부모 링크와 물체 사이의 PhysX 접촉점을 현재 센서 좌표로 옮겨 해당 영역에 더한다. 패드의 평면 경계 안이고 표면과 거리 1.5 mm 이하, 접촉 법선의 로컬 Z 성분 절댓값 0.2 이상인 점을 쓴다. 앞·뒷면 중 가까운 쪽에만 배정하고, 여러 영역이 겹치면 정규화한 중심 거리가 가장 작은 영역을 택한다. 누적 힘 크기가 **0.05 N 이상**이면 그 면이 켜진다.

앞면 비트 $p$, 뒷면 비트 $b$에 대해 각 비트를 독립적으로 1% 확률로 뒤집고 $p-b+2pb$를 전달한다. 접촉 없음은 0, 앞면만 1, 뒷면만 −1, 양면은 2다. 접촉 물체의 종류나 힘의 크기는 이 17개 값만으로 확정할 수 없다. 진행 보상은 아래에서 설명하는 타겟 전용 접촉 집계를 따로 쓴다.

### 손목의 힘과 모멘트 6개

`axia80_measurement_joint`에서 부모가 자식에 가하는 반력을 읽는다. PhysX의 기준은 자식 관절 프레임인 `inspire_base_link`다. 이를 W로 회전하고 힘의 작용 기준점을 E로 옮긴다. 측정점 $J$에서 읽은 힘과 모멘트를 월드축으로 표현하면 다음과 같다.

```math
F_{\rm raw}=F_J,\qquad M_{\rm raw}=M_J+(p_J-p_E)\times F_J .
```

센서 아래에 달린 손의 각 강체 $i$에 대해 질량 $m_i$, 월드 관성 $I_i$, 질량중심 위치와 가속도 $p_i,a_i$, 각속도와 각가속도 $\omega_i,\alpha_i$를 사용한다. 가속도는 마지막 물리 스텝의 값이다.

```math
\begin{aligned}
f_i&=m_i(a_i-g_{\rm grav}),\\
\tau_i&=I_i\alpha_i+\omega_i\times(I_i\omega_i)+(p_i-p_E)\times f_i,\\
F_E&=(R_E^W)^\top(F_{\rm raw}-\sum_i f_i),\\
M_E&=(R_E^W)^\top(M_{\rm raw}-\sum_i \tau_i).
\end{aligned}
```

손 자체의 중력과 관성에 필요한 지지 하중을 뺀 **반력 추정치**다. 외부에서 손에 가한 힘과 센서에 나타나는 반력은 부호가 반대다. 물체 ID를 이용한 하중 분리나 리셋 시 영점 학습은 없다. 수치 적분과 동역학 모델의 잔차가 남을 수 있다.

| 순서 | 힘 XYZ | 모멘트 XYZ |
|---|---|---|
| 1. 물리 표본 | N | N·m |
| 2. 축별 독립 가우시안 잡음의 표준편차 | 0.05 N | 0.005 N·m |
| 3. 포화 | ±150 N | ±8 N·m |
| 4. 정책 입력 | 150으로 나눔 | 8로 나눔 |

리셋 직후 아직 새 물리 표본이 없는 행은 촉각과 F/T의 원시값을 0으로 마스킹한다. 관측 잡음은 이후 적용되므로 최종 입력까지 반드시 0인 것은 아니다. `wrench_change`는 잡음·포화·나눗셈 전의 중력·관성을 보정한 물리 표본을 읽는다.

## 정책과 제어

### 신경망

`ProfFinalModel`은 Actor와 Critic 각각에 별도 장애물 인코더와 본체를 둔다. 같은 입력을 쓰지만 양쪽의 학습 파라미터는 독립적이다.

```text
obstacles (16 × 11) → mask > 0.5 → flatten 176 → 128 → 64 → 32 → 16
                                                                  │
policy (108) ─────────────────────────────────────────────────────┘
                       concat 124 → 256 → 128 → 64 → Actor 평균 12
                                                   또는 Critic 가치 1
```

장애물 인코더의 세 은닉층은 `LeakyReLU(negative_slope=0.01)`, 본체의 세 은닉층은 ELU다. 마스크가 꺼진 행 전체를 0으로 바꾸고 슬롯 순서대로 연결한다. 따라서 순서가 달라지면 같은 물체 집합도 다른 출력이 나올 수 있다. Actor는 가우시안 분포를 사용하며 상태와 독립적인 표준편차의 초기값은 1.0이다. 시간 이력을 처리하는 순환층은 없다.

### 팔의 6개 명령

PPO가 낸 행동을 $a=(a^A,a^H)$로 나눈다. Runner의 전체 행동 클립은 꺼져 있다. 팔의 각 성분을 $[-\pi/2,\pi/2]$로 자른 값을 $u^A$라 한다. 명령 수신 시점의 E를 기준으로 상대 이동 XYZ와 상대 회전 RPY 명령을 만든다. 한 제어 구간의 두 물리 스텝 동안 명령 기준 프레임을 고정한다.

```math
\Delta p^E=0.03\,u^A_{0:3}\ \mathrm{m},\qquad
\Delta\theta^E=0.15\,u^A_{3:6}\ \mathrm{rad}.
```

회전 세 성분은 [OSC 전처리](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/action_functions/contact_sweep_clutter_fusion_holding_osc.py)에서 XYZ 오일러각으로 해석하고 쿼터니언을 거쳐 축각 벡터로 바꾼다. 축별 최대 명령은 약 47.1 mm와 0.236 rad다. 실제 변위는 동역학, 접촉 및 구동 한계에 따라 달라진다. OSC는 E로 이동한 자코비안과 링크 원점 속도에 레버암 효과를 반영한다. 6축 자세 제어, 고정 임피던스, 관성 분리와 중력 보상을 쓰며 접촉력 제어와 영공간 제어는 꺼져 있다. 병진 강성은 축마다 100, 회전 강성은 50, 감쇠비는 1이다. 팔 구동기의 자체 강성과 감쇠는 0이고 관절 속도 한계는 3.14 rad/s, 토크 한계는 앞 세 관절 150 N·m, 손목 세 관절 28 N·m다.

### 손의 6개 명령과 12개 관절

손의 구동 목표는 $u_i^H=\min(1,\max(0,a_i^H)) q_i^{\max}$이다. 초기 명령 범위는 리셋 후보를 뽑는 구간이다.

| 행동 인덱스 | 구동 관절 | 상한 rad | 초기 정규화 명령 | 연동 관절 목표 |
|---|---|---:|---|---|
| 6 | 엄지 2 | 0.5864 | 0~0.30 | 엄지 3은 0.8024배, 엄지 4는 0.8024 × 0.9487배 |
| 7 | 검지 1 | 1.4381 | 0~0.55 | 검지 2는 1.0843배 |
| 8 | 중지 1 | 1.4381 | 0~0.55 | 중지 2는 1.0843배 |
| 9 | 약지 1 | 1.4381 | 0~0.55 | 약지 2는 1.0843배 |
| 10 | 소지 1 | 1.4381 | 0~0.50 | 소지 2는 1.0843배 |
| 11 | 엄지 1 | 1.1641 | 0~0.15 | 대립 관절에 직접 적용 |

손의 0은 열림, 1은 구동 관절 상한이다. 손은 위치 목표를 쓰는 implicit PD 방식이다. 강성 1.2, 감쇠 0.06, armature 0.0001, 속도 한계 1 rad/s, 구동 한계 10 N·m다. 리셋 시 선택한 손 명령으로 유지 목표와 현재·직전 행동 이력을 함께 초기화한다.

**관측, 실행, 벌점에서 쓰는 행동값은 서로 다르다.** 예를 들어 손의 원시 명령이 1.3이면 이전 행동 관측에는 1.3이 남고 실제 구동에는 1.0이 쓰인다. 범위 초과 비용에는 0.3의 초과량이 들어가고 명령 변화 비용은 원시 1.3과 이전 원시 명령을 비교한다.

## 장면과 초기화

### 물리와 자산

| 항목 | 기본 설정 |
|---|---|
| 시뮬레이션 | Isaac Lab Manager 기반, 기본 2,048환경, 환경 간격 2.5 m, `replicate_physics=False` |
| 시간 | 물리 0.01초, decimation 2, 제어 0.02초, 500회 제어 = 10초, 렌더 간격 2 |
| 중력과 선반 | 중력 $(0,0,-9.81)$ m/s², 선반 질량 30 kg, 상면 기준은 루트 Z + 1.05 m |
| 로봇 | `ur5e_inspire_right.usda`, 손목 센서 질량 0.28 kg |
| 물리 슬롯 | 0번 `mass_cylinder`가 타겟, 나머지 16개는 장애물 후보. 쓰지 않는 물체는 격리하고 중력을 끈다 |
| 형상 | `cylinder`, `cube`, `mug`, `bottle`, `003_cracker_box`, `004_sugar_box`, `005_tomato_soup_can`, `002_master_chef_can` |
| PhysX | 반발 속도 임계 0.2, 마찰 상관 거리 0.00625 m, 기본 재질 정지·동마찰 0.5, 반발계수 0 |

타겟은 자산 이름과 무관하게 생성 시 8종 중 균등 선택한다. 장애물 후보는 종류별 2개다. 물체마다 생성 시 0.9~1.5배의 균일 스케일을 뽑는다. 시작 이벤트에서 물체별 질량을 $1.5 U(0.230,0.500)$ kg, 즉 0.345~0.750 kg으로 정하고 관성을 질량비에 맞춘다. 형상·물성은 같은 환경의 매 에피소드마다 새로 뽑지 않는다.

마찰은 역할별로 평균 ± 표준편차 2배 구간을 4,096개로 나누고 중점을 사용한다. 동마찰 순서를 섞어 정지마찰과 짝지은 뒤 임의의 쌍을 선택한다. 아래 값은 구간 경계다.

| 적용 대상 | 정지마찰 | 동마찰 | 선택 단위 |
|---|---|---|---|
| 선반 | 0.213~0.417 | 0.170~0.334 | 환경별 |
| 물체 | 0.235~0.395 | 0.188~0.316 | 물체별 |
| 손 | 0.295~0.875 | 0.236~0.700 | 환경별 |

### 목표와 손의 시작 자세

선반 XY 영역은 $[-0.20,0.20]\times[-0.50,0.50]$ m다. 물체 전체의 충돌 경계를 감싸는 수평 직사각형의 반대각선을 $r_T$, 초기 중심과 목표 중심을 각각 $S_0,G$라 한다. 링크 기준점과 경계 중심의 차이는 yaw를 적용해 보정한다. 여기서 쓰는 경계는 가시성 계산 전의 전체 형상이다.

```math
\begin{aligned}
|S_{0x}|+r_T&\le0.20,& |S_{0y}|&\le0.35,\\
|G_x|+r_T&\le0.20,& |G_y|+r_T&\le0.50,\\
0.05&\le\lVert G-S_0\rVert\le0.15 .
\end{aligned}
```

타겟 yaw는 $[-\pi,\pi)$에서 뽑는다. 시작 위치를 정하고 5 cm 이상 갈 수 있는 각도 구간의 길이에 비례해 방향을 뽑는다. 그 방향에서 5 cm부터 경계까지의 거리와 15 cm 중 작은 값까지 균등하게 거리를 선택한다. 손과 가시성 검사도 통과해야 한다. **네 방향을 각각 25%로 배정하지 않는다.**

$\theta$는 선반 +X에서 $G-S_0$까지의 부호 있는 각도다. Pull 여부는 최종 승인된 초기 변위로 한 번 정한다. 실제 구현은 $\Delta_x>0$이고 $|\Delta_y|\le\Delta_x\tan(15^\circ)+10^{-7}\lVert\Delta\rVert$인지 검사한다. 목표를 지나치거나 타겟이 회전해도 리셋 전까지 분류는 유지된다.

| 방향 | 각도 | 손 시작 조건 |
|---|---|---|
| +X, Pull | −15° 이상 15° 이하 | 목표가 +Y 성분을 가지면 손 전체를 −Y 쪽, 그 외에는 +Y 쪽에 둔다. 타겟과 Y 간격 3 mm 이상 |
| −X | 165° 이상 또는 −165° 이하 | 내부 후보만 허용. EEF의 X가 타겟 중심 X보다 작아야 하며 Y 부호 제한은 없다 |
| +Y | 15° 초과 165° 미만 | 손 전체가 타겟 −Y 쪽, Y 간격 3 mm 이상 |
| −Y | −165° 초과 −15° 미만 | 손 전체가 타겟 +Y 쪽, Y 간격 3 mm 이상 |

내부 후보는 대략 X ±199 mm, Y ±449 mm 범위다. 외부 후보의 최초 선택 확률은 20%이며 −X는 제외한다. 외부 후보는 선반 전면 X 약 281~299 mm, 타겟의 반대쪽 Y 오프셋 100~180 mm를 쓴다. 재시도에 따라 실제 비율은 달라진다. 새 EEF 후보의 Z는 기본 FK 높이에 10 mm를 더하고 ±20 mm 범위에서 흔든다. 자세 후보 각도 범위는 축별 ±10°, ±5°, ±15°, 기울기 한계는 10°, 손 자체 여유는 2 mm, 초기 IK 조건수 한계는 80이고 관절 한계 여유는 0.05 rad다. Warp 기반 FK·IK, 관절과 간섭 검사, 초기 손·팔과 목표 경로의 충돌 검사를 통과한 후보를 쓴다. 공유된 자세 후보도 해당 배치 조건을 다시 검사한다.

### 장애물과 오른쪽 부채꼴

장애물 수를 0~10 정수에서 균등 요청하고, 16개 후보를 무작위로 섞어 중복 없이 선택한다. 장애물 yaw도 $[-\pi,\pi)$에서 뽑는다. Warp가 선반 위의 무작위 XY 후보 4,096개를 순서대로 검사한다. 장애물의 실제 외접반경을 $r$, 금지 영역 검사 배수를 $k$라 한다.

| 검사 대상 | 통과 조건 |
|---|---|
| 선반 테두리 | 실제 반경 $r$ 원 전체가 내부에 있어야 한다 |
| 타겟 이동 통로 | 장애물 중심과 선분 $S_0G$의 거리 ≥ $r_T+0.010+kr$ |
| 초기 손과 이동할 공간 | 손 외피의 긴 축을 3등분해 각 조각을 원으로 덮는다. 초기 위치, 타겟, 목표에 대응하는 세 점의 삼각형까지 거리가 조각 반경 + 3 mm + $kr$ 이상 |
| 팔 | 활성 팔 경계 상자까지 거리 ≥ 3 mm + $kr$ |
| 타겟과 이미 놓인 물체 | 중심 간 거리 ≥ $(r_i+0.010)+(r_j+0.010)+0.005/\sqrt{2}+10^{-6}$ m |
| **Pull만** | 장애물 중심에서 아래 닫힌 부채꼴까지의 최단거리 ≥ $kr$ |

부채꼴은 $S_0$ 중심, **선반 +Y에서 양쪽 60°씩 총 120°**, 반경 $r_T+0.12$ m다. 각도 바깥도 두 반지름 선분과 끝점까지의 거리를 검사한다. 왼쪽 장애물을 따로 넣지 않는다. 이 제약은 오른쪽으로 돌아갈 공간을 만들지만 실제 궤적에 오른쪽 우회를 강제하거나 우회 자체에 점수를 주지 않는다.

### 배치에 실패했을 때

1. 장애물 하나를 더 넣지 못하면 그 직전까지 유효하게 놓인 물체를 유지한다. 실제 수가 요청보다 적을 수 있다.
2. 배치 후 타겟이 보이지 않으면 해당 행의 장애물 예산을 정수 절반으로 낮춘다. 예를 들어 10 → 5 → 2 → 1 → 0이다. 이미 통과한 행은 유지한다.
3. 손 후보가 실패하면 가능한 방향에서는 외부 자세도 시도한다. 남은 행은 두 라운드마다 명령과 yaw를 다시 뽑는다. 시뮬레이터에 쓴 상태에서 최종 가시성 검사를 다시 하고, 가려진 행만 재시도한다.
4. 재시도 경로에 고정된 최종 시도 횟수는 없다. 32라운드마다 진행 메시지가 나올 수 있다. 불가능한 제약은 장시간 대기를 유발할 수 있으며, 잘못된 설정·잘못된 센서 구성·관측기 수용량 위반에는 별도의 예외가 있다.

## 보상 계산

아래 식은 **이미 가중치와 시간 간격을 적용한 한 제어 스텝의 기여량**이다. 길이는 m, 힘은 N, 시간 간격은 $h=0.02$ s다. $[x]_+=\max(x,0)$, $C(x)=\min(1,\max(0,x))$, $\mathbf{1}[A]$는 조건이 참일 때 1이다. $R_t$는 표의 모든 기여량의 합이다.

Isaac Lab의 `RewardManager`는 함수 반환값에 가중치와 $h$를 곱한다. 거리 차분이나 일회성 실패 항은 함수 내부에서 $h$로 나누므로 아래 식에서 시간이 상쇄된다. 속도·힘·자세 등 지속 비용은 $h$가 남는다. 종료를 일으킨 마지막 스텝도 보상을 계산한다.

| 등록 이름 | 가중치 | 집계 방식 | 핵심 조건 |
|---|---:|---|---|
| `sweep_progress` | +100 | 가중 거리 감소 | 현재 및 최근 접촉, 힘 정렬, 지문 정렬 |
| `sweep_retreat` | −200 | 가중 거리 증가 | 접촉 무관 |
| `reaching` | +9.8 | 초과 거리의 부호 있는 감소 | Pull에서 반환값 0.5배 |
| `finger_reaching` | +15 | 최단 거리 기록 개선 | Pull만 |
| `shelf_collision` | −0.5 | 지속 | 선반 움직임, 가상 손가락·손목 근접 |
| `shelf_failure` | −75 | 사건 | 손목 높이, 선반 속도 또는 변위로 인한 선반 실패 종료 |
| `obstacle_contact` | −0.012 → −0.12 | 지속 | 활성 장애물의 초과 하중 |
| `obstacle_displacement` | −0.15 → −1.5 | 최대 변위 비용 증가분 | 초기 유효 장애물 조각 |
| `wrench_change` | −0.1 | 지속 | 중력·관성 보정 후 힘·모멘트 크기의 변화 |
| `object_tilt` | −30 | 지속 | 활성 물체 각각 5° 초과 |
| `arm_action_limit` | −3 | 지속 | 팔 원시 명령 범위 초과 |
| `hand_action_limit` | −3 | 지속 | 손 원시 명령 범위 초과 |
| `action_rate` | −0.005 → −0.03 | 지속 | 원시 명령 변화의 제곱합 |
| `joint_velocity` | −0.03 | 지속 | 팔·손 관절 속도의 제곱합 |

별도 `hook_formation`, `contact_formation`, 목표 유지 보상, 성공 일시금은 없다. 지문 정렬은 전진 보상을 증폭한다. 후면으로 손끝을 보내는 것만으로 접촉이나 당김에 성공했다고 판단할 수 없다.

### 1. EEF 접근과 Pull 손끝 접근

$e_t$는 E의 현재 월드 위치, $P$는 리셋에서 정한 Pull이면 1인 고정값이다.

```math
b_t=[\lVert e_t-c_t\rVert_2-0.10]_+,\qquad
R_{\rm reach}=9.8(1-0.5P)(b_{t-1}-b_t).
```

3차원 거리의 10 cm 초과분만 본다. 목표점은 현재 타겟의 가시 OBB 추적 중심이다. 특정 시계 방향 오프셋은 없다. 범위 밖으로 멀어지면 음수가 되고 두 시점 모두 범위 안이면 0이다. 타겟 자체가 움직여도 값이 바뀐다. 리셋 시 실제 초기 거리로 이력을 채운다.

Pull에서는 아래 방식으로 후면의 거리를 구한다.

1. 월드 수평 벡터 $(c_{t,x}-g_x,c_{t,y}-g_y,0)$를 현재 OBB 로컬 L로 역회전하고 로컬 XY 성분을 정규화한다. 이 방향이 목표의 반대쪽이다.
2. L의 네 옆면을 이 방향에서 ±60° 안으로 자른다. 수직으로는 바닥부터 전체 높이의 20~80%만 남긴다. 윗면·밑면은 제외한다.
3. 각 손끝 표면점에서 각 유효 옆면 조각까지의 3차원 유클리드 거리 중 최솟값을 $d_t^{\rm rear}$로 둔다. 방향이 퇴화하거나 유효 조각이 없으면 0.15 m를 쓴다.

```math
\begin{aligned}
q_t&=\min(0.150,\max(0.005,d_t^{\rm rear})),\qquad m_0=q_0,\\
R_{\rm finger}&=15P[m_{t-1}-q_t]_+,\qquad
m_t=\min(m_{t-1},q_t).
\end{aligned}
```

어느 한 손가락만 기록을 갱신해도 된다. 멀어지는 동안 이 항의 비용은 없고 같은 거리까지 돌아와도 다시 주지 않는다. 에피소드 전체 비할인 합의 상한은 $15(0.150-0.005)=2.175$다. **Pull 여부는 고정되지만 후면의 방향은 현재 타겟에서 매번 다시 계산한다.** 초기 배치의 오른쪽 부채꼴과 이 후면 영역은 서로 다른 영역이다.

### 2. 목표 오차와 정밀 구간

보상과 성공에 쓰는 수평 오차는 $d_t=\lVert g_{xy}-c_{t,xy}\rVert_2$다. 같은 거리라도 목표에 가까울수록 민감하게 반영하기 위해 거리 자체를 다음과 같이 변환한다.

```math
\begin{aligned}
s(u)&=u^2(3-2u),\qquad u=C(d/0.06),\\
H(d)&=d+0.06(u-u^3+0.5u^4),\\
\delta_t&=H(d_{t-1})-H(d_t).
\end{aligned}
```

미분하면 $H'(d)=2-s(u)$다. 목표에서 기울기는 2, 60 mm 이상에서는 1이다. 60 mm 경계를 가로지르는 스텝에도 양 끝의 $H$ 차이를 쓴다. 30 mm 성공 반경에 들어와도 전진·후퇴 계산은 계속된다.

### 3. 접촉 인정과 힘 방향

`ContactSamples`가 타겟과 손 사이의 접촉만 읽는다. 매 물리 스텝에서 각 법선력 벡터를 합하고 마찰력 벡터 합을 더한다. 두 물리 스텝에 걸친 평균 합력을 $F_t$라 한다. 임계값 검사에는 서로 상쇄될 수 있는 합력의 크기 대신 법선력 각각의 크기를 더한 하중을 쓴다.

- $I_t=1$이려면 두 표본의 법선·마찰 데이터가 모두 유효하고 그중 한 번 이상 법선 하중이 0.01 N 이상이어야 한다.
- $B_t=I_t\mathbf{1}[I_t+I_{t-1}+I_{t-2}\ge2]$이다. 리셋 이력은 0이다. 첫 접촉 한 번만으로는 진행 보상이 나오지 않는다. 과거 두 번 접촉했어도 현재 접촉이 없으면 0이다. 공유 접촉 버퍼가 가득 차서 잘렸을 가능성이 있으면 유효 접촉으로 인정하지 않는다.
- 현재 수평 목표 단위벡터를 $\hat v_t=(g_{xy}-c_{t,xy})/d_t$라 한다. 유효 접촉이 없거나 $d_t\le10^{-12}$이면 정렬도 $a_t$는 0이다. 그 외에는 아래 식을 쓴다.

```math
\begin{aligned}
a_t&=C\left(\frac{F_{t,xy}\cdot\hat v_t}{\max(\lVert F_t\rVert_2,10^{-12})}\right),\\
\lambda_t&=s\left(C\left(\frac{d_t-0.01}{0.02}\right)\right),\\
A_t&=1-\lambda_t+\lambda_t a_t^8 .
\end{aligned}
```

분모는 **수직 성분까지 포함한 3차원 합력의 크기**다. 같은 수평 힘에 수직 힘이 더해지면 정렬도가 낮아진다. 오차 30 mm 이상에서는 $a_t^8$, 20 mm에서는 $(1+a_t^8)/2$, 10 mm 이하에서는 1이다. 마지막 구간에서도 접촉 조건 $B_t$는 필요하다.

### 4. 지문 정렬과 전진·후퇴

손끝 표면점 $p_i$를 L로 변환한 좌표를 $x_i$, OBB 전체 변 길이를 $\ell$이라 둔다. $n_i$는 각 손끝 직전 지문 패드의 로컬 +Z를 월드로 돌린 법선이다. 엄지는 센서 3, 나머지는 센서 2를 쓴다. 거리와 방향의 시작점은 관측에 쓰는 손끝 표면점이다.

```math
\begin{aligned}
z_i&=\left\lVert[|x_i|-\ell/2]_+\right\rVert_2,\\
D_t&=\frac{1}{5}\sum_{i=1}^{5}
\frac{0.05}{0.05+z_i}
\left(\frac{n_i\cdot(c_t-p_i)}{\lVert n_i\rVert_2\lVert c_t-p_i\rVert_2}\right)^2,\\
R_{\rm progress}&=100[\delta_t]_+ B_t A_t(1+C(D_t)),\\
R_{\rm retreat}&=-200[-\delta_t]_+ .
\end{aligned}
```

$z_i$는 OBB 전체까지의 거리다. 내부에서는 0이다. 법선이나 방향이 퇴화하면 해당 기여는 0이다. 제곱 코사인을 쓰므로 0°와 180°의 값이 같고 90°는 0이다. 지문 정렬의 전진 배율은 1~2다. **후퇴에는 접촉·힘·지문 조건이 없다.** 접촉 후 관성으로만 움직이면 목표에 가까워져도 전진 보상을 못 받을 수 있고, 멀어진 만큼은 후퇴 비용이 생긴다.

### 5. 장애물 힘과 변위

**접촉 하중.** 각 활성 물리 장애물 $j$에 대해 로봇과 물체에 대한 접촉별 법선력 크기의 합, 마찰력 크기의 합, 전체 법선 합력에서 필터로 집계한 법선 합력을 뺀 잔차의 크기를 더해 $L_j$를 만든다. 잔차는 선반 등 필터 밖 접촉의 근사치다. 자중과 추가 허용량 5 N을 뺀다.

```math
\begin{aligned}
x_j&=[L_j-m_j\lVert g_{\rm grav}\rVert-5]_+,\\
K&=\min\left(100,\sum_j \tfrac12\big(\exp(2\min(x_j,\tfrac12\ln201))-1\big)\right),\\
R_{\rm obsF}&=h\,w_F(K_1+K_2)/2 .
\end{aligned}
```

$K_1,K_2$는 두 물리 스텝의 값이다. 센서 집계가 유효하지 않으면 해당 표본 비용을 100으로 둔다. 손으로 직접 건드리지 않은 연쇄 충돌도 포함될 수 있다. 최종 가중치에서 스텝당 하한은 −0.24다.

**변위.** 리셋에서 깨끗한 유효 장애물 조각의 중심을 원본 물체 링크 좌표로 저장한다. 이 중심의 월드 초기점에서 현재점까지의 3차원 거리를 매 물리 스텝 측정하고, 조각별 에피소드 최대값 $M_{j,t}$를 갱신한다.

```math
V_t=\min\left(100,\sum_j(M_{j,t}/0.01)^2\right),\qquad
R_{\rm obsD}=w_D[V_t-V_{t-1}]_+ .
```

허용 변위는 0 m다. 이전 최대 거리에서 더 움직인 만큼만 비용이 늘고 원위치에 돌아와도 환급하지 않는다. 한 제어 구간 안에서 밀렸다 돌아온 경우도 최대 기록에 남는다. 회전만 해도 링크 중심에서 벗어난 조각은 움직인다. 같은 물체의 여러 조각은 따로 합산된다. 관측용 1% 누락 이전의 원본 슬롯을 사용한다. 비정상 추적 거리는 상한까지 소진되도록 처리한다.

### 6. 선반 근접 비용과 실패 비용

선반의 기본 위치에서 월드 변위 크기를 $D_s$, 선반 루트의 선속도와 각속도를 연결한 6차원 벡터의 노름을 $V_s$라 한다. 서로 다른 단위가 섞인 구현상 지표다. `shelf_collision`은 실제 접촉력 대신 다음 움직임과 근접 조건을 사용한다.

- 근접 기준점 $u=p_{\rm shelf}^W+(0,0,1.06)$ m는 종료용 상면보다 10 mm 위다.
- 가상 손가락 두 점은 `inspire_base_link` 로컬 $(\pm0.07,0,0.13)$ m다. 실제 다섯 손끝과 구분한다.
- 손목은 같은 링크의 $(0,0,-0.17)$ m에 있는 `wrist_frame`이다. $h_1,h_2,h_w$는 각 점의 월드 Z에서 $u_z$를 뺀 높이다.

```math
\begin{aligned}
K_s&=\mathbf{1}[D_s+V_s>0.005]\\
&\quad+\mathbf{1}[\lVert e_t-u\rVert_2<0.2]
\left(\sum_{i=1}^{2}C(1-h_i/0.02)+C(1-h_w/0.08)\right),\\
R_{\rm shelf}&=-0.5hK_s,\\
R_{\rm fail}&=-75\,\mathbf{1}[H_w<0.030\ \lor\ V_s>0.1\ \lor\ D_s>0.050].
\end{aligned}
```

실패 비용의 $H_w$는 손목 Z에서 **현재 선반 루트 Z + 1.05 m**를 뺀 높이다. 보상 함수는 [선반 종료](#종료와-성공) 결과를 제어 시간 간격으로 나눠 반환한다. 보상 관리자가 같은 간격을 곱하므로 일반 v0와 High-Freq에서 모두 선반 실패 한 건당 −75가 부과된다. 조건이 여러 개 겹쳐도 한 번만 부과한다.

### 7. 손목 힘 변화와 물체 기울기

중력·관성을 보정한 F/T의 물리 표본에서 $\Delta F=|\lVert F_{E,t}\rVert-\lVert F_{E,t-1}\rVert|$를 구한다. $\Delta M$도 같은 방식이다. 벡터가 회전하기만 하고 크기가 같으면 이 항은 0이다.

```math
x=C\left(\max\left(\frac{\Delta F-5}{7.5},\frac{\Delta M-0.3}{0.45}\right)\right),\qquad
R_{\rm wrench}=-0.1h\,\frac{\exp(3x)-1}{\exp(3)-1}.
```

5 N과 0.3 N·m까지 허용하고 12.5 N 또는 0.75 N·m에서 포화한다. 리셋 후 이전 유효 표본이 없으면 0이다. 양의 보상 누적량에 연동하는 제한은 꺼져 있다.

활성 타겟과 장애물 각각의 로컬 +Z와 현재 선반 +Z가 이루는 각을 $\beta_j$라 한다. 내적을 $[-1,1]$로 자른 다음 역코사인을 취한다.

```math
R_{\rm tilt}=-30h\sum_{j\in{\rm active}}
 C\left(\frac{\beta_j-\pi/36}{0.9-\pi/36}\right)^2 .
```

5°까지 무료이며 0.9 rad에서 물체당 비용이 포화되고 종료도 발생한다. 비활성 물체는 제외한다.

### 8. 명령 범위와 움직임 비용

그룹 $G$는 팔 또는 손이다. 원시 행동 $a^G$를 허용 구간으로 제한한 값을 $\bar a^G$라 한다. 팔 허용 구간은 $[-\pi/2,\pi/2]$, 폭 $W_A=\pi$이고 손은 $[0,1]$, 폭 $W_H=1$이다.

```math
\begin{aligned}
R_{{\rm limit},G}&=-3h\min\left(10,\frac16\sum_{i=1}^{6}
\left(\frac{a_i^G-\bar a_i^G}{W_G}\right)^2\right),\\
R_{\rm rate}&=h\,w_A\sum_{G\in\{A,H\}}
\min\left(100,\lVert a_t^G-a_{t-1}^G\rVert_2^2\right),\\
R_{\rm vel}&=-0.03h\sum_{G\in\{A,H\}}
\min\left(100,\lVert\dot q_t^G\rVert_2^2\right).
\end{aligned}
```

범위 항은 그룹별 평균, 나머지 두 항은 그룹별 제곱합이다. `action_rate`는 시간으로 나누지 않으며 팔과 손의 계수가 같다. 손 0.5배가 적용된 Pull 전용 환경과 다르다. `joint_velocity`에는 팔 6개와 연동 관절까지 포함한 손 12개의 실제 속도가 들어간다.

## 보상 계산 예시

아래는 한 항씩 분리한 계산이다. 실제 스텝에서는 나머지 모든 항도 합산한다.

| 상황 | 결과 |
|---|---|
| EEF 거리 14 → 11 cm | 초과분 0.03 m 개선. Pull +0.147, 그 외 +0.294 |
| EEF 거리 9 → 6 cm | 두 거리 모두 10 cm 안이므로 `reaching`은 0 |
| Pull 후면 최단 기록 80 → 40 mm | +0.6. 이후 60 mm로 벌어졌다가 다시 40 mm에 와도 추가점 0 |
| 목표 오차 90 → 80 mm, 접촉 인정, 완전 정렬, 지문 점수 0.5 | $100\times0.01\times1.5=1.5$ |
| 같은 이동, 힘이 수평 목표에서 60° 빗나감 | 정렬도 0.5의 8제곱을 곱해 약 +0.00586 |
| 목표 오차 80 → 90 mm | 접촉 여부와 무관하게 −2 |
| 장애물 조각 하나의 최대 변위 0 → 10 → 20 mm | $V$는 0 → 1 → 4. 최종 가중치에서 각각 −1.5, −4.5 |
| 원시 명령 변화 제곱합이 팔 2, 손 3 | 초기 −0.0005, 최종 −0.003 |

## 종료와 성공

종료를 계산한 뒤 보상을 계산하고, 끝난 행만 새 장면으로 교체한다. 같은 스텝에 여러 종료 플래그가 참일 수 있다.

| 종료 항 | 현재 스텝의 조건 | 분류 |
|---|---|---|
| `object_fall_or_tilt` | 활성 물체 중 하나라도 선반 좌표에서 최하점이 비유한 값이거나 1.05 − 0.01 m 미만, 또는 기울기 ≥ 0.9 rad | 실패 |
| `shelf_failure` | $H_w<0.030$ m 또는 $V_s>0.1$ 또는 $D_s>0.050$ m | 실패 |
| `tcp_linear_velocity` | `wrist_3_link` 링크 원점의 월드 선속도 크기 ≥ 4 m/s | 실패 |
| `timeout` | 에피소드 길이 카운터 ≥ 500 | 시간 만료 |
| `success` | 시간 만료이고 $d_t\le0.030$ m이며 위 세 실패 조건이 모두 거짓 | 성공한 시간 만료 |

낙하는 물체 경계의 모서리 8개를 선반 좌표로 변환한 뒤 최저 Z로 판정한다. TCP 속도는 OSC 제어점 E의 속도와 다르다. 선반 높이는 월드 Z로 검사하며 손가락 자체의 종료 검사는 꺼져 있다. 성공 검사에서는 등록 순서상 뒤에 있는 TCP 조건까지 해당 스텝 값으로 재평가한다.

**처음 30 mm 안으로 들어온 시각은 성공 시각이 아니다.** 300스텝에 5 mm까지 접근해도 500스텝에 31 mm라면 실패다. 마지막 스텝에 정확히 30 mm이고 다른 실패가 없으면 `timeout`과 `success`가 모두 참이다. 최소 유지 시간이나 속도 기반 정지 조건은 없다.

### 손목 30 mm와 선반 실패 비용

다른 조건이 없을 때의 결과다. 근접 비용 `shelf_collision`은 별도로 계산된다.

| 손목과 실제 상면 사이의 높이 | 선반 종료 | `shelf_failure`의 스텝 기여 |
|---|---|---:|
| 30 mm 이상 | 아니요 | 0 |
| 30 mm 미만 | 예 | −75 |
| 높이와 무관하게 선반 속도 지표가 0.1 초과 | 예 | −75 |
| 변위만 50 mm 초과 | 예 | −75 |

이전 40 mm 기준보다 손목이 10 mm 더 내려갈 수 있다. [과거 접촉 실험](../logs/2026-12-14_pull_shelf_update.md)에서 손바닥 위와 엄지 위 옆면 자세의 최초 선반 접촉 높이 중앙값은 각각 35 mm와 45 mm였다. 손목이 30 mm에 이르기 전에도 손이 선반에 닿을 수 있다. 손가락 접촉 자체로는 종료하지 않는다.

## 커리큘럼

절대 PPO 회차 $i$에 대해 단계 $j=\min(7,\max(0,\lfloor i/2500\rfloor-1))$를 구한다. 각 값은 $v_0+(v_7-v_0)j/7$이다. 4,999회까지 초기값이며 5,000회부터 2,500회마다 바뀐다. 표는 소수점 이하 여섯 자리까지 표시한다.

| 적용 시작 회차 | 명령 변화 $w_A$ | 검사 반경 배수 $k$ | 장애물 힘 $w_F$ | 장애물 변위 $w_D$ |
|---:|---:|---:|---:|---:|
| 0 | −0.005000 | 2.000000 | −0.012000 | −0.150000 |
| 5,000 | −0.008571 | 1.785714 | −0.027429 | −0.342857 |
| 7,500 | −0.012143 | 1.571429 | −0.042857 | −0.535714 |
| 10,000 | −0.015714 | 1.357143 | −0.058286 | −0.728571 |
| 12,500 | −0.019286 | 1.142857 | −0.073714 | −0.921429 |
| 15,000 | −0.022857 | 0.928571 | −0.089143 | −1.114286 |
| 17,500 | −0.026429 | 0.714286 | −0.104571 | −1.307143 |
| 20,000 | −0.030000 | 0.500000 | −0.120000 | −1.500000 |

세 가지 학습 난이도 조정 중 장애물 간섭은 두 가중치로 나뉜다. TensorBoard에는 아래 네 개가 올라간다.

| 로그 | 반영 시점 |
|---|---|
| `Curriculum/action_rate_weight` | 해당 회차부터 실행 중인 모든 환경의 원시 행동 변화 |
| `Curriculum/forbidden_radius_scale` | 다음 장면 배치부터 통로·손·팔 및 Pull 부채꼴의 검사 반경 |
| `Curriculum/obstacle_contact_weight` | 해당 회차부터 활성 장애물 하중 비용 |
| `Curriculum/obstacle_displacement_weight` | 해당 회차부터 새로 늘어난 최대 변위 비용 |

예를 들어 반경 40 mm의 장애물은 초기 80 mm, 최종 20 mm 원으로 금지 영역과의 겹침을 검사한다. 실제 물체 크기와 물체 사이 최소 간격은 유지된다. $k<1$이면 물체 일부가 금지 영역 안에 들어올 수 있다. 회차가 바뀌어도 이미 배치한 장애물을 옮기지 않는다.

`CurriculumOnPolicyRunner`는 학습 시작 회차와 실제로 수집한 36스텝 단위를 기준으로 다음 회차를 알린다. 리셋이 없어도 회차 경계에서 가중치가 바뀐다. 체크포인트 로드 시 저장된 회차를 복원하고 재생 중에는 그 단계를 유지한다. 로드 전에 이미 만들어진 장면은 다음 리셋부터 복원 단계의 배치 조건을 따른다.

## 학습과 평가

### 실행

| 구분 | 지정값 |
|---|---|
| Gym ID | `Inspire-Sweep-After-Final-Final-v0` |
| 실험명 | `inspire_sweep_after_final_final_v0` |
| 환경 설정 | `AfterFinalFinalV0EnvCfg` |
| 런타임 | `AfterFinalFinalV0Env` |
| 학습 설정 | `AfterFinalFinalV0PPORunnerCfg` |

작업 공간 루트에서 Isaac Lab이 설치된 Python을 사용한다. 아래는 기본 설정 학습과 재생을 각각 실행하는 예다. 재생 시 `$checkpoint`에는 실제 모델 파일 경로를 지정한다.

```powershell
$task = 'Inspire-Sweep-After-Final-Final-v0'
python src/inspire_sweep_baseline/scripts/train.py --task $task --num_envs 2048 --headless --seed 42
```

```powershell
$checkpoint = 'C:\path\to\model_20000.pt'
python src/inspire_sweep_baseline/scripts/play.py --task Inspire-Sweep-After-Final-Final-v0 --num_envs 16 --checkpoint $checkpoint
```

### PPO와 실행 주기

| 설정 | 기본값 |
|---|---|
| 시드와 장치 | 42, `cuda:0` |
| 회차 | 최대 90,000회, 50회 간격 저장 |
| 수집 | 환경당 36스텝 = 0.72초, 2,048환경에서 회차당 73,728개 전이 |
| 업데이트 | 8 epoch, 4 minibatch, 기본 배치당 18,432개 전이, 회차당 32회 갱신 |
| 할인과 GAE | γ 0.995, λ 0.95 |
| 최적화 | Adam, 초기 학습률 0.001, adaptive, 목표 KL 0.02 |
| 목적함수 | PPO clip 0.2, 가치 손실 계수 1, 가치 클리핑 사용, 엔트로피 계수 0.005 |
| 기타 | 최대 gradient norm 1.0, 미니배치별 advantage 재정규화 꺼짐, RND·대칭 증강 없음 |

`train.py`는 `init_at_random_ep_len=True`로 학습을 시작하므로 처음 진행 중인 에피소드의 길이 카운터는 서로 다를 수 있다. 첫 만료가 실제 500개 전이를 수집하기 전에 올 수 있다. 새로 리셋된 정상 에피소드는 최대 500스텝이다.

설정의 PPO는 Runner에서 `NumericalPPO`로 감싼다. 기본 수치 검사 한계는 관측·가치·리턴의 절댓값과 가치 손실에 각각 $10^6$이며 표준편차 하한은 $10^{-4}$이다. 비정상 수치가 검출되면 진단 정보를 보존하고 오류를 낼 수 있다. 이 처리는 장면 재배치 실패의 재시도 경로와 독립이다.

### 한 제어 스텝의 순서

1. 정책이 직전 관측으로 명령 12개를 낸다. 접촉 합과 장애물 하중을 초기화하고 직전 최대 변위를 기억한다.
2. E의 상대 자세와 손 목표를 설정한다. 0.01초 물리를 두 번 진행한다. 매번 장면을 갱신하고 장애물과 타겟 접촉을 읽는다.
3. 두 번째 물리 갱신 후 현재 손끝, 추적 OBB, 후면 거리, 지문 점수, 접촉 이력과 가중 거리 차분을 확정한다.
4. 종료·성공 여부와 현재 목표 오차를 기록하고 14개 항을 합산한다. 끝난 행의 통계와 종료 결과를 보관한다.
5. 끝난 행만 재배치하고 목표·초기 OBB·Pull 판정·거리 이력·센서 유효성·손 유지 명령을 초기화한다. 관측을 생성해 반환한다. 자동 리셋 행의 반환 관측은 다음 에피소드의 시작 상태이므로 이전 에피소드의 끝을 분석할 때는 리셋 전 값을 사용한다.

### TensorBoard 해석

| 이름 | 무엇을 뜻하는가 |
|---|---|
| `Episode_Reward/<항 이름>` | 리셋된 행들의 해당 항 누적 기여 평균을 최대 에피소드 시간 10초로 나눈 값. 조기 종료도 분모는 10이다 |
| `Episode_Termination/<종료 이름>` | 종료 항별 통계. 성공은 시간 만료에 포함되므로 각 항의 합이 100%일 필요가 없다 |
| `Metrics/timeout_success_rate` | 최근 종료 10,000건 중 시간 만료에 도달한 건수를 분모로 한 성공 비율. 분모 0일 때 0 |
| `Metrics/target_goal_distance_xy_m_final` | 리셋 직전 마지막 수평 오차의 평균, m |
| `Metrics/target_goal_distance_xy_m_min` | 각 에피소드에서 관측한 최소 수평 오차의 평균, m |
| `Reset/actual_obstacles` | 리셋된 환경에 실제로 활성화한 물리 장애물 수의 평균 |
| `Curriculum/...` | 위의 네 현재 단계 값 |
| `Perf/collection_time`, `Perf/learning_time` | 회차별 수집 시간과 학습 시간 |

예를 들어 종료 100건 중 조기 종료가 40건이고 시간 만료 60건 중 30건이 성공이면 시간 만료 성공률은 50%, 전체 종료 대비 성공률은 30%다. 최소 오차가 작고 최종 오차가 크면 가까이 갔다가 다시 멀어진 사례가 있는지 확인한다. **기본 지표는 전 방향을 합산한다.** Pull만 평가하려면 리셋 직전의 `_pull_episode`로 행을 나누고 최초 후면 접근, 접촉 인정, 진행·후퇴 합, 최종 오차와 종료 사유를 같은 에피소드에서 대조한다. 우회 방향이나 실제 걸기는 손끝 궤적과 접촉 상대를 함께 봐야 한다.

## 구현과 검증

### 코드 위치

[독립 EnvCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py)는 `ManagerBasedRLEnvCfg`를 직접 상속한다. [공통 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_final_goal_spawn_envs.py)의 `ProfFinalGoalSpawnV7EnvCfg.__post_init__`을 호출한 뒤 자체 종료 기준과 초기 가중치를 지정한다. [After-Final-v1과 Fast Pull 계보](PROF_FINAL_GOAL_SPAWN_V7_ENVIRONMENT.md)의 설정을 비교할 때에는 이 최종 적용 순서가 중요하다.

| 확인할 구현 | 진입점 |
|---|---|
| 실행 수명 주기 | [신규 환경의 분기와 지표](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/after_final_final.py) · [상위 런타임의 스텝과 리셋](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/prof_final.py) |
| 관측과 좌표 | [그룹 순서](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observations/prof_revision.py) · [초기 오차와 슬롯](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/prof_final.py) · [손끝·추적 OBB·후면](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_geometry.py) · [목표 명령](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/command_functions/revision.py) |
| 시각 | [정면 투영](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_obb_gpu.py) · [17개 물체와 부피 선별](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_observer.py) · [초기 기준점](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/prof_revision.py) |
| 촉각과 F/T | [접촉점과 부호화](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/wrench_refactor.py) · [반력 보정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/compensated_wrench.py) · [잡음](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/final.py) |
| 이전 명령과 제어 | [관측 클립](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/stabilize_sweep.py) · [OSC](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/action_functions/wrench_refactor.py) · [손 동작](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/action_functions/sweep_simple.py) · [관절 연동](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/hand_kinematics.py) |
| 장면과 물성 | [센서 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/scenes/prof_revision.py) · [형상](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/revision_spawners.py) · [질량·마찰](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/wrench_refactor.py) |
| 리셋 | [이벤트](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/prof_final.py) · [방향](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_directions.py) · [손과 배치 재시도](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_revision_spawn.py) · [금지 영역](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_goal_spawn_layout.py) |
| 보상 구성 | [기본 항과 재정의](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/rewards/after_final_final.py) · [Pull 분기](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/after_final_final.py) · [스텝 기여](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/prof_revision.py) |
| 진행과 간섭 | [정밀 거리와 힘 정렬](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py) · [손과 타겟 접촉](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/stabilize_sweep_contact.py) · [장애물](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_obstacle_protection.py) |
| 나머지 비용 | [선반 근접](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/sweep.py) · [실패](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/wrench_refactor_relative_ik_test.py) · [F/T와 기울기](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/contact_sweep_clutter_fusion.py) · [명령 한계](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/stabilize_sweep.py) |
| 종료 | [낙하·기울기](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/termination_functions/revision.py) · [선반](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/termination_functions/final.py) · [TCP·성공](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/termination_functions/prof_revision.py) |
| 학습 | [모델](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/prof_final_models.py) · [PPO 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/after_final_final_ppo_cfg.py) · [커리큘럼 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/curricula/after_final_final.py) · [회차 복원](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/curriculum_runner.py) · [수치 검사](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/numerical_ppo.py) |

### Fast 적용과 측정 범위

`fast_drl_cost=True`다. Warp 기반 배치·IK, 초기 충돌 FK, 앞뒤 촉각 투영, 접촉 센서 일괄 초기화, 관측용 작업 버퍼 재사용, 한 스텝 안의 공통 계산 캐시를 쓴다. 부분 리셋 시 관련 캐시를 무효화한다. 장애물 최대 변위는 매 물리 스텝 갱신하되 비용 차분은 마지막 물리 스텝에만 계산한다. GUI·RTX 센서·렌더 모드가 모두 없으면 센서 디버그 표시를 끈다. 초기 장면 선생성 큐는 꺼져 있다. 보상·종료·커리큘럼 및 위의 주요 지표를 남기고 세부 손끝별 디버그 출력을 줄였다.

- [기존 2,048환경 측정](../logs/2026-12-15_after_final_final_v0.md)은 **40 mm 변경 전**의 RTX 4070, headless, 시드 42, 12회 결과다. 수집과 학습 시간 합은 평균 6.828초, 최대 7.541초였다. 장면 생성과 물리 시작 시간은 제외했다.
- [40 mm 적용 후 검사](../../../../outputs/after_final_final_v0_20261215/shelf40.log)는 설정 대조, Actor·Critic 활성화, 종료 경계, GPU 16환경 6스텝과 강제 시간 만료 8건을 포함한다. [설정 스냅샷](../../../../outputs/after_final_final_v0_20261215/shelf40.json)에서는 맨 위의 Gym ID로 해당 항목을 고른다.
- [30 mm 및 −75 적용 검사](../logs/2026-12-15_final_final_shelf30.md)는 네 환경의 선반 종료 경계와 스텝별 보상 기여를 확인했다. 현재 구성의 2,048환경 장기 속도, 수렴 성공률, Pull 우회·걸기 빈도는 별도 검증이 필요하다.
