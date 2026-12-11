# GoalSpawn-v6 패드 방향 정렬 보상 CMA-ES 자세 탐색

2026-12-11, Asia/Seoul. 실행 환경은 Linux/RTX3090, Isaac Sim5.1, PyTorch2.7.0+cu126이다.

## 요청·범위·기준

사용자는 참고 저장소의 방향 정렬 보상을 GoalSpawn-v6에 일부 반영하기 전에 대표 직립 실린더와 실제 접촉하는 최고 점수 손 자세를 CMA-ES로 탐색하도록 요청했다. XYZ와 손6D 전체를 허용하고 물체를 고정하는 조건을 수락했다. 이 작업은 **별도 실험**이며 등록된 환경·보상·관측·행동·PPO·초기화·물성 코드는 변경하지 않았다.

기준 workspace HEAD는 `468e239802d1087facf3be9430dc2b07f3eb2a0c`, 문서 저장소 HEAD는 `8d7dcbab6d5ea83f01ec4d92e932511ffa4de8af`다. 시작 시 문서 저장소에 있던 다른 작업의 미추적 로그3개를 보존했다. 참고 함수는 `hoon001218/contact_rich_manipulation_task_learning`의 원격 최신 branch `rollback`, commit `a906821d2fc6bc1b36dd8207566b29c28924701d`다. 이를 활성 패키지의 런타임 의존성으로 추가하지 않았다.

대상 ID: `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6`. `ProfFinalGoalSpawnV6EnvCfg`와 실제 오른손 자산 `assets/data/wrench_right_hand/ur5e_inspire_right.usda`를 확인했다. 손만 분리한 실험 복사본을 만들었으며 원 자산을 변경하지 않았다.

## 변경 전후·의도

이전에는 해당 보상식의 V6 손에 대한 최대화 실험이 없었다. [실행 스크립트](../../../../src/inspire_sweep_baseline/scripts/optimize_pad_alignment_cma.py)를 추가하여 USD 기하 추출,8종 치수 측정,CMA-ES,PhysX 검증,HTML 보고서를 재현할 수 있도록 했다. 출력은 [실험 디렉터리](../../../../outputs/pad_alignment_cma_v6/report.html)에 격리했다. 기존 core Python348개와 오른손 USD/metadata2개,총350개 SHA256이 실험 전후 동일하다. 학습·체크포인트 실행 및 `logs/rsl_rl` 접근·변경은 없다.

## 대표 물체

V6의 실제 `_prototypes`를 Isaac Sim에서 구성하여 기준 치수를 얻었다. 종류별 기준 치수(mm)는 다음과 같다. 생성 시의 등방 scale은0.9–1.5이며 최소/최대 치수는 [치수 JSON](../../../../outputs/pad_alignment_cma_v6/dimensions.json)과 HTML에 모두 있다.

| 종류 | 기준 X × Y × Z(mm) |
| --- | --- |
| cylinder | 80.00 × 80.00 × 100.00 |
| cube | 60.00 × 80.00 × 100.00 |
| mug | 101.00 × 70.00 × 100.00 |
| bottle | 60.00 × 60.00 × 135.00 |
| 003_cracker_box | 98.94 × 43.31 × 128.73 |
| 004_sugar_box | 85.18 × 41.48 × 162.00 |
| 005_tomato_soup_can | 76.34 × 76.40 × 114.92 |
| 002_master_chef_can | 76.40 × 76.33 × 104.59 |

종류별 `sqrt(X*Y)`의 중앙값과 Z 중앙값에 배율 중앙값1.2를 곱하면 대표 지름87.3897mm·높이131.7019mm다. 이를 **지름90mm·높이130mm**로 반올림했다. 정확히 모든 종류를 대표하는 물체라는 의미는 아니다.

## 보상과 탐색 계약

참고 보상의 signed exponential 및 손끝 제외를 유지했다.

```math
q=\frac{1}{12}\sum_{i=1}^{12}\exp[-k(1-\cos\theta_i)],\qquad
k=\frac{\ln 2}{1-\cos(\pi/4)}=2.366552504588438.
```

패드 local+Z와 패드 표면점→실린더 중심 방향을 사용한다. 손끝5개를 제외한12개 점수의 평균이다. 참고 구현의 실제 triangle centroid 대신 **V6에서 이미 사용하는 pad-bounds 표면 중심 convention을17개 패드에 확장**했다. 따라서 같은 수식을 V6 자산에 적용한 실험이며 참고 저장소와 기하·로봇이 완전히 같은 실험은 아니다. 별도 거리 감쇠·접촉 게이트·힘·토크 항을 raw 점수에 추가하지 않았다. 보고 값은 weight/dt 이전0–1 raw 점수다.

CMA 좌표12D는 손 base XYZ3D,XYZ Euler3D,normalized hand drive6D다. X/Y는±0.22m,Z는0.01–0.31m,각 회전은±180°,손 명령은0–1을 탐색한다. 원점은 실린더 바닥 중심이고+Z가 위다. 실제 authored joint-frame FK와 기존6→12 mimic mapping·상한을 사용했다.12개 관절을 독립 최적화하지 않았다.

- CMA-ES4.6.0,seed42–49,8회,population24,각350세대,총67,200회 평가,약528.9초.
- 실제 손 collider convex hull의6mm 삼각 표면 net(71,450점)을 사용해 실린더 관통·바닥 침범을 제한했다. 비인접 손가락에는 V6 초기화와 같은 관절 인접/고정그룹 제외 원칙의15축 OBB SAT를 적용했다. 엄지 base 조립부의 palm–thumb2 예외도 유지했다.
- 기하 후보는 표면 gap±0.35mm,바닥≥0.35mm,비인접 OBB gap≥−0.2mm를 만족할 때만 feasible archive에 넣었다. raw q와 제약 penalty는 별도로 저장한다. 샘플링 근사이므로 이것만으로 실제 접촉을 인정하지 않았다.
- 최고 feasible 및 상위4개 restart optimum을 native PhysX에서 검증했다. 표면 법선 방향 preload0/0.4/0.6/1/2mm,총25조건이다. 물체 옆16cm에서3초 smoothstep 접근·손 제어,2초 hold,마지막1초100표본을 평가했다. **접촉력 최소>0.01N**을 지속 만족하는 후보만 최종 수락했다.
- 실린더는1000kg의 kinematic rigid body로 고정했다. 손은 UR5e를 제거한 fixed-root articulation의 base pose를 이동하며 중력을 끈다. 손 stiffness1.2,damping0.06,effort10Nm,velocity1rad/s,6채널 mimic targets와dt0.01s를 사용했다.

## 최종 결과

기하 archive 최고 raw q는 **0.794786674638**다. 물리 접촉을 유지한 최고 검증 후보는 다음과 같다.

| 항목 | 값 |
| --- | --- |
| 마지막1초 평균 raw q | 0.794693648815 |
| 평균/최소 접촉력 | 8.87254128/8.77448082N |
| 실제 충돌 링크 | `inspire_left_ring_1` |
| 표면 법선 preload | 0.600mm |
| 물체 위치 변화/회전 | 0.000000000mm / quaternion `[1,0,0,0]` |
| 실제 손 표면 net의 최소 바닥 높이 | 50.236645mm |
| 비인접 손 OBB 최소 gap | 2.590439mm |
| 표면 net의 최소 실린더 gap | -0.093246mm |

손 base XYZ는 `[0.11102828222342448, 0.030508976852365293, 0.24126267446087357]`m,XYZ Euler는 `[-143.39197408653365, -32.80944541131697, 172.08365041951558]`°다. 정규화 구동 명령은 다음과 같다.

| 구동 관절 | normalized command |
| --- | --- |
| `inspire_left_thumb_2_joint` | 0.00000400 |
| `inspire_left_index_1_joint` | 0.00475492 |
| `inspire_left_middle_1_joint` | 0.03081415 |
| `inspire_left_ring_1_joint` | 0.01368879 |
| `inspire_left_little_1_joint` | 0.00001263 |
| `inspire_left_thumb_1_joint` | 0.99999738 |

**네 손가락을 거의 펴고 엄지 대립을 크게 한 채,손 전체를 비스듬히 내려 실린더 위쪽 테두리와 접촉하는 자세**가 높은 점수를 받았다. 물체를 손가락으로 굽혀 감싸는 자세를 보상식이 강제하지 않았다. 한 링크의 실제 접촉을 유지하면서 접촉하지 않은 패드도 중심을 향하면 보상을 받는다. 충돌 링크 이름만으로 기존 V6 projected tactile channel의 활성 여부를 단정하지 않는다. 이번에는 해당 tactile classifier를 평가하지 않았다.

검증 후보 중 평균 접촉력5N 이하를 골라 비교한 별도 후보도 raw q **0.793077633381**,평균 힘 **0.09904988N**을 얻었다. 이는 힘 제약을 추가해 독립 재최적화한 결과가 아니라25개 측정 후보 중 보조 비교다. 해당 자세는 엄지 대립도 거의0이며 네 손가락이 거의 펴져 있다. 점수 차이 약0.001616에도 접촉력이 크게 달라진다. 방향 보상 자체에는 접촉 강도·다중 접촉·안정적인 밀기를 구분하는 항이 없다.

## 검증·실패와 보완

- 참고 저장소의 정확한 pure helper를 복사한 [독립 수식 대조](../../../../outputs/pad_alignment_cma_v6/verify_reference.py)에서8개 restart optimum과 NumPy 계산의 최대차이는5.56e−16 이하였다.0°/45°/90°/180° 및 같은 방향 거리 배율 불변성도 확인했다.
- native body pose와 FK의 무접촉 패드 위치 차이는1µm 미만이었다. 접촉 시에는 native PD 변형을 실제 body pose로 읽어 q를 다시 계산했다.
- 최고/작은 힘 후보를 각각 추가 재생하여 실제 접촉 유지와 영상 기록을 확인했다. 재생 마지막 raw 점수는 각각0.794693648815/0.793077945709이며 측정 최종값과차이1e−5 미만이다. 재생 최종 힘은 각각8.40597439/0.09893741N이다. 접촉 힘은 초기 측정의 평균값과 완전히 같다고 주장하지 않는다.
- 최초 radial XY push는 위쪽 rim의 실제 접촉 법선과 달라 접촉을 만들지 못했다. 이 시도를 수락하지 않고 표면 최근접 법선 방향으로 preload를 바꿨다. 이후에도 gap 근접만으로는 힘이0인 조건이 있었으므로 모두 제외했다.
- 초기3개 preload의 [15조건 coarse 결과](../../../../outputs/pad_alignment_cma_v6/validation_coarse.json)에서 일부 높은 점수 후보에 큰 하중이 나타나0.4/0.6mm를 추가했다. 최종25조건은 [검증 JSON](../../../../outputs/pad_alignment_cma_v6/validation.json)과[시계열 CSV](../../../../outputs/pad_alignment_cma_v6/physical_trace.csv)를 따른다.
- 완료된 renderer 프로세스가 shutdown에 남아 GPU를 점유해,산출물을 모두 저장한 해당 실험 프로세스만 종료했다. 최종 스크립트는 replicator 종료 대기를 끄지만 이 머신에서는 마지막 framework shutdown 대기도 남아,최종 JSON·영상·사진·CSV 저장과 passed 상태를 확인한 뒤 완료된 해당 실험 프로세스만 종료했다. 재현 시 산출물 저장 완료와 프로세스 종료를 구분한다. 사용자 프로세스·학습 로그는 변경하지 않았다.

## 재현과 산출물

```bash
/home/min/miniconda3/envs/env_isaaclab/bin/python -m pip install --no-deps --target outputs/pad_alignment_cma_v6/deps cma usd-core
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/optimize_pad_alignment_cma.py extract
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/optimize_pad_alignment_cma.py dimensions --headless
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/optimize_pad_alignment_cma.py optimize --restarts 8 --generations 350
/home/min/miniconda3/envs/env_isaaclab/bin/python outputs/pad_alignment_cma_v6/verify_reference.py
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/optimize_pad_alignment_cma.py validate --headless
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/optimize_pad_alignment_cma.py summarize
```

[전체 HTML 보고서](../../../../outputs/pad_alignment_cma_v6/report.html) · [최고 자세 사진](../../../../outputs/pad_alignment_cma_v6/optimal_high.png) · [접촉부 측면](../../../../outputs/pad_alignment_cma_v6/optimal_side.png) · [접근·접촉 영상](../../../../outputs/pad_alignment_cma_v6/approach_and_contact.mp4) · [작은 힘 후보 사진](../../../../outputs/pad_alignment_cma_v6/gentle_high.png) · [작은 힘 후보 영상](../../../../outputs/pad_alignment_cma_v6/gentle_approach_and_contact.mp4) · [패드별 CSV](../../../../outputs/pad_alignment_cma_v6/per_pad.csv) · [CMA 원시 결과](../../../../outputs/pad_alignment_cma_v6/search.json) · [요약 JSON](../../../../outputs/pad_alignment_cma_v6/summary.json).

## 미검증·해석 경계

유한한 다중 초기값 CMA 탐색의 **발견한 최선 후보**이며 전역 최대의 수학적 증명이 아니다.8종 전부나 크기 양끝에 대해 각각 최적화하지 않았다. 원통을 kinematic으로 고정했으므로 일반 질량의 비전도·잡기·밀기·당기기 안정성은 입증하지 않는다. 손 base를 독립 제어했으며 UR5e IK·도달성·팔 충돌·OSC wrench 실행·손 중력을 평가하지 않았다. 기존 V6 촉각 observation classifier 및 RL 학습 성능도 평가하지 않았다. 활성 환경 보상에 이 항을 반영한 상태가 아니므로 채택 여부·가중치·게이트는 후속 설계 대상이다.

문서 수식·외부 workspace 링크16개 검사와 `git diff --check`를 통과했다. HTML의 모든 로컬 asset 링크가 존재하며 PNG8개(1024×768)와 MP4두 개(1024×768,25fps,각125frame)를 검사했다. 패드 점수·수렴 그림과 대표 실제 자세 사진을 시각 확인했다. 측면 사진은 접촉부 확대이며 손목 일부가 화면 밖이다.

## 후속: 회전 없이 XYZ와 손6D만 사용하는 측면 잡기 빠른 실험

사용자가 완전 최적화 대신 빠른 결과를 요청했다. 회전은 손바닥 수직·손가락 수평인 XYZ Euler `[0,90,0]`°로 고정했다. 손 XYZ3D와 normalized drive6D의9차원만 CMA에 주었으며 회전 변수를 최적화하거나 실행 중 변경하지 않았다. 같은90×130mm 고정 실린더·손 mimic/보상식을 사용했다. XYZ 범위는 X −0.18~−0.06m,Y −0.11~−0.03m,Z0.04~0.09m다. 각 조건은seed241,pop18,160세대,2,880평가의1회 탐색으로 약24–29초였다.

[느슨한 측면 감싸기](../../../../outputs/pad_alignment_cma_v6/side_fixed/optimal_high.png)는 엄지 및 적어도 두 손가락 pad surface point가 물체에서12mm 이내에 모이도록 했다. 실제 접촉 유지 q=0.744103692,평균 힘0.192568N이며 실제 최종 충돌은 엄지 link3 한 곳이다. 손가락들이 시각적으로 감싸는 모양과 실제 다중 접촉은 구분한다.

[더 오므린 후보](../../../../outputs/pad_alignment_cma_v6/side_grasp/optimal_high.png)는 위 근접 거리를2mm로 줄였다. 짧은 탐색은 기하 제약을 완전히 충족하지 못했다:엄지2.203mm,두 손가락1.990/2.369mm,최소 표면net gap−0.435mm로 strict archive feasible=false다. 이를 전역 최적/엄밀 제약해로 부르지 않고 낮은 비용의 근사 후보를 PhysX로 검증했다. 1mm preload에서 **엄지 sensor3와 약지 link2가 실제 동시 접촉**,q=0.697424874,평균/최소 힘0.142133/0.111554N이었다. 같은 명령의3mm preload에서는 q=0.701760628,평균 힘0.679553N,최종 약지·소지 link2 접촉이다. 사진·영상은3mm 조건이고 엄지·약지 접촉 사례의 그림이라고 혼동하지 않는다.

더 오므린 명령은 channel 순서대로 `[0.00023718698788227632, 0.13339062852179873, 0.13789908723615074, 0.30581642547143706, 0.30535719124006266, 0.5258597507799572]`다. source348 Python+오른손 자산2개의SHA 보존을 재확인했다. helper에 `--quick-side`만 추가해2개 preload 검증·1개 녹화로 시간을 줄였고 기본 탐색/검증 동작은 보존했다. 기존 원 실험 JSON/영상/사진을 덮어쓰지 않고 `side_fixed/`와 `side_grasp/`에 분리했다. 두 후보 모두 녹화 재생에서 접촉을 확인했다. 완료 renderer의 framework shutdown 대기는 저장 완료 확인 뒤 해당 실험 프로세스만 종료한다.

[빠른 비교 HTML](../../../../outputs/pad_alignment_cma_v6/side_comparison.html) · [비교 JSON](../../../../outputs/pad_alignment_cma_v6/side_comparison.json) · [느슨한 검색 코드](../../../../outputs/pad_alignment_cma_v6/side_fixed/search_side.py) · [더 오므린 검색 코드](../../../../outputs/pad_alignment_cma_v6/side_grasp/search_side.py) · [측면 잡기 영상](../../../../outputs/pad_alignment_cma_v6/side_grasp/approach_and_contact.mp4). 파지 안정성/힘 닫힘·일반 물체 전도·UR5e IK·원 환경 학습 성능은 검증하지 않았다.

## 후속: 각도 제곱 보상과 손등 방향 접근

사용자는 각도의 제곱을 사용하여 손등 방향으로 접근하는 빠른 결과를 요청했다. 처음에 이를 cosine 제곱으로 잘못 해석해 `backhand_cos2/`에서 탐색했으나, 사용자 문구에 맞게 각도 자체의 제곱으로 바로잡았다고 알리고 최종 실험을 다시 수행했다. 최종 결과는 `backhand_theta2/`만을 따른다. 초기 cosine 제곱 후보는 실제 지속 접촉 검증을 통과하지 못했으며 최종 결과에 사용하지 않는다.

원 보상의 방향 오차항 `1-cos(theta)`를 각도 제곱으로 바꾸고, 원래와 동일하게45°에서0.5점이 되도록 계수를 다시 정했다. 각도는 radian이며12개 non-tip pad의 평균이다.

$$
R = \frac{1}{12}\sum_{i=1}^{12}\exp\left[-k_\theta\theta_i^2\right],\qquad k_\theta=\frac{\ln 2}{(\pi/4)^2}=1.123687884363.
$$

0°/45°/90°/180°에서 각각1/0.5/0.0625/0.000015258789이다. cosine 제곱 보상과 달리 반대 방향180°가 낮은 점수를 받는다. 거리·접촉 게이트는 보상식에 추가하지 않고 실제 물체 접촉을 별도 수락 조건으로 검사했다.

### 탐색·물리 조건 변경

손 회전은 XYZ Euler `[0,90,180]`°로 고정했다. 손등이 물체 쪽을 향하며, 최적화 변수는 XYZ3D+손 구동6D의9차원이다. 위치 범위는 X0.06~0.18m,Y−0.11~−0.03m,Z0.04~0.09m다. 같은90×130mm 실린더, 오른손 자산·mimic·native PD·12개 패드를 사용했다. seed541,pop18,160세대,2,880평가1회,32.78초다. 기하 archive의 raw 최고 점수는0.372321633872이며 gap−0.231590mm,바닥33.087848mm,비인접 self OBB gap−0.168012mm로 기존 근사 허용범위를 만족한다.

이 자세에서 실제 접촉하는 손등 하우징은 fixed-root의 base link다. 초기 fixed-root 손과 kinematic 물체 조합은 측정 접촉력을 만들지 못했다. 1000kg dynamic 물체의 pose를 매 step 강제로 되돌리는 시도도 지속 접촉 수락 기준을 충족하지 못했다. 이를 그대로 성공으로 인정하지 않았다. 최종은1000kg dynamic 실린더를 위치·회전 spring으로 지지한다. 위치 stiffness100000N/m,damping20000Ns/m,회전 stiffness 약1000Nm/rad,damping40Nms/rad,중력 off,최대 depenetration 속도0.01m/s,sleep off다. 각 조건 시작에만 pose/velocity를 초기화하고 매 step에는 외력을 적용한다.

중간 spring 설정의 회전 stiffness10000Nm/rad·damping400Nms/rad는 dt0.01s에서 회전 진동과 간헐 접촉을 만들었다. [실패한 중간 검증](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/validation_spring_trial.json)을 보존하고, 회전 spring·damping을 위 최종값으로 낮춰 두 preload 모두 지속 접촉을 확인했다. 임의의 물리 진동을 안정적 접촉으로 해석하지 않는다. helper의 기본 kinematic 검증 경로는 그대로이며 새 `--dynamic-heavy-target` 옵션에서만 spring 지지를 사용한다.

### 최종 결과와 의미

| 항목 | 1mm preload·최종 채택 | 3mm preload·보조 검증 |
| --- | --- | --- |
| 마지막1초 평균 보상 | 0.372429199815 | 0.372199159861 |
| 접촉력 평균/최소 | 71.447543/67.459732N | 270.132367/259.343658N |
| 물체 최대 위치 변화 | 0.714722mm | 2.773850mm |

채택 자세의 최종 접촉은 **`inspire_base_link` 손등·손목 하우징** 한 곳이며, 보상 대상12개 패드의 직접 충돌 접촉은 없다. 최종 실린더 수직축 기울기는0.007658°다. 네 손가락을 약59~63% 굽혀 일부 패드를 물체 중심으로 향하게 한다. 높은 점수를 받는 네 패드는 약18~22°를 이루지만, 나머지 패드에는 약95~99°와145° 방향도 남아 전체 평균이 낮아진다. 손등으로 실제 접촉하더라도 **접촉하지 않은 손가락 패드의 방향을 바꿔 점수를 얻을 수 있다**는 것이 이 실험의 핵심이다.

구동 명령 순서(엄지 굽힘/검지/중지/약지/소지/엄지 대립)의 정규화 값은 `[0.49630498,0.62875204,0.62276181,0.62466216,0.58681568,0.67570446]`다. preload 적용 후 손 base XYZ는 `[0.06036127,-0.07469669,0.07773563]`m다. 동일한 native 자세에 원 signed exponential을 계산하면0.386138074107이다.

이전 두 손바닥 측면 후보를 **이번 theta 제곱 식으로 재계산만** 하면 느슨한 후보0.746942562992,더 오므린 후보0.703394118227이다. 이번 손등 후보보다 높지만,새 보상에 따른 재최적화·같은 지지조건의 재실행 대조군은 아니다. 보상값 비교와 실험조건 차이를 함께 표시했다.

3초 접근·2초 유지,마지막1초100표본의 모든 접촉력이0.01N을 넘는지 검사했다. 선택 후보를 다시 재생한 영상에서도 마지막 보상0.372429192066,접촉력75.636139N으로 실제 접촉을 확인했다. 큰 힘은1000kg·인공 spring 지지에 따른 값이며 일반 물체의 안전한 파지 하중으로 해석하지 않는다. 기존 `sampled_min_object_gap_m` 필드는 원래 고정 중심 실린더에 대한 표면 net gap이므로,이번처럼 물체가 조금 이동하는 조건의 실제 관통 깊이로 해석하지 않는다.

### 산출물·검증·미검증

[HTML 보고서](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/report.html) · [요약 JSON](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/summary.json) · [대표 사진](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/optimal_high.png) · [반대쪽 사진](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/optimal_back.png) · [접근 영상](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/approach_and_contact.mp4) · [CMA 결과](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/search.json) · [물리 검증 JSON](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/validation.json) · [물리 시계열](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/physical_trace.csv) · [패드별 CSV](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/per_pad.csv) · [탐색 코드](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/search_backhand.py) · [보고서 생성 코드](../../../../outputs/pad_alignment_cma_v6/backhand_theta2/build_report.py).

```bash
/home/min/miniconda3/envs/env_isaaclab/bin/python outputs/pad_alignment_cma_v6/backhand_theta2/search_backhand.py
/home/min/miniconda3/envs/env_isaaclab/bin/python src/inspire_sweep_baseline/scripts/optimize_pad_alignment_cma.py validate --output outputs/pad_alignment_cma_v6/backhand_theta2 --headless --candidate-limit 1 --quick-side --dynamic-heavy-target
/home/min/miniconda3/envs/env_isaaclab/bin/python outputs/pad_alignment_cma_v6/backhand_theta2/build_report.py
```

독립 helper에 theta 제곱 native 점수 계산과 dynamic target spring 옵션을 추가했다. 활성 환경·보상은 수정하지 않았고 핵심 Python348개+오른손 자산2개의 SHA 보존을 재확인했다. 기하 수식과 저장된 최고 점수의 일치 오차1e−12 미만,native 패드별 cosine 재계산과 평균 최종 점수 차이1e−6 미만을 확인했다. 사진4장과5초 MP4125frame/25fps,HTML asset 링크,문서 링크·수식·diff 검사를 수행했다. 저장 완료 후 shutdown에 남은 해당 실험 renderer만 종료했다. 일반 질량 물체의 비전도·파지 안정성·전역 최대·UR5e IK·촉각 분류·학습 성능은 미검증이다.
