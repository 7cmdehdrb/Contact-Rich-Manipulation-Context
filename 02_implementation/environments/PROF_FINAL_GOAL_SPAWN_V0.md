# Prof-Final GoalSpawn v0 / v1 / v2 / v3 / v4 / v5

2026-12-06 v5 reset 속도 개선: 로봇에서 검증한 손 자세를 동일 프레임의 병렬 환경이 공유하고, 실제 타겟 yaw·크기·장애물 높이·경로 충돌은 매 장면 다시 판정한다. 공유 불가 프레임은 기존 IK로 복귀한다. S/G 실패 재추첨 간격은 4→2회, 새 IK 탐색은 8회마다 수행한다. 공식2,048환경 학습에서 베이스12회 평균7.70초/iter(최대8.31초), wo3종 각3회 평균7.58/7.61/7.23초로 전부10초 미만. [자세한 원인·검증](../logs/2026-12-06_prof_final_goal_spawn_v5.md#후속--v5-초기화-병목-및-학습-반복-시간-개선).

## v5 — Revision 기반 스폰과 랜덤 타겟 yaw

목표점 각도 경계의 float32 오차도 해당 행의 yaw·S/G 재추첨으로 복구한다. 핸드/IK/장애물/최종 가림까지 실패 강제 주입 및 실제4,608reset·자동512episode reset을 통과했다. 기존 설정/자산 오류 검사는 유지한다. [최종 예외 경로 감사·누적 수정본](../logs/2026-12-06_prof_final_goal_spawn_v5.md#후속--배치-실패-예외-경로-최종-감사).

타겟 정면 가시성은 실제 observer로 검사한 뒤 배치를 수락한다. 가려진 후보와 실제 좌표 기록 후 관측 누락은 해당 행만 재샘플링하여 `Hard layout occluded its target`으로 학습을 종료하지 않는다. 가시성 임계값과 기하 보호규칙은 유지한다. [오류 재현·복구 검증](../logs/2026-12-06_prof_final_goal_spawn_v5.md#후속--타겟-가림에-따른-초기-reset-중단-수정).

관측 ablation `-GoalSpawn-woFT-v5` / `-GoalSpawn-woTactile-v5` / `-GoalSpawn-woFT-Tactile-v5`도 기본v5를 직접 상속한다. Actor/Critic 직접 입력만102/91/85D로 줄이며 실제 센서·OBB176D·배치·보상·제어는 유지한다. [전체 ID·학습 명령·검증](../logs/2026-12-06_prof_final_goal_spawn_v5.md#후속--v5-센서-관측-ablation-3종).

`Inspire-Sweep-Prof-Final-GoalSpawn-v5`는 v4의 EnvCfg/runtime/PPO 직접 자식이며 관측·보상·제어는 유지한다. 스폰은 승인된 Revision HTML 조건으로 교체했다. 타겟 yaw−180~180도 후보, 회전 footprint를 반영한 공통S/G 영역, 목표5–15cm, 장애물0–6개, 내부 보호0.5r·선반 경계1.0r를 적용한다. 손은 Revision의 목표 반대Y·전체 손3mm 간격·IK/FK/선반 검사를 사용한다. 최초외부20% 뒤 내부실패→외부fallback으로 최종외부비율은20% 고정이 아니다. v4 정렬·거리·혼합높이 sampler는 사용하지 않는다.

[전체 차이·실행·검증](../logs/2026-12-06_prof_final_goal_spawn_v5.md) · [실제 내부 Top-Down 50장](../../../../outputs/prof_final_goal_spawn_v5_validation/gallery/index.html). CPU27검사와 GPU128reset·16step·부분reset·동일seed exact·40회 실패주입 복구를 확인했다. 성공률·장기 학습은 미검증이다.

## v4 — 정렬 접근·초기 추가 여백·목표5–15cm

v4는 `goal_spawn_retry_until_found=True`로 장면 탐색 및 빈 손 후보 풀 생성 예산이 끝나도 새 후보를 계속 검사한다. 완료한 행은 보존하며 외부20%·기하/IK/충돌 조건을 유지한다. 긴 탐색에는 진행 로그와 추가 복구 지표를 남긴다. [중단 경로 재현·수정·검증](../logs/2026-12-06_prof_final_goal_spawn_v4.md#후속--탐색-예산-소진에-따른-학습-중단-경로-제거).

`Inspire-Sweep-Prof-Final-GoalSpawn-v4`는 v3의 EnvCfg/runtime/PPO 직접 자식이다. 목표5–15cm, 실제 타겟 초기 중심 추가 여백6cm(베이스 방향 +X만4cm), 비-Pull의 목표 반대 방향 접근각≤45도·횡거리≤10cm를 적용한다. Pull과 기존 손 거리10–30cm/손 전체 안전 띠/외부20%/장애물0–10개/혼합 높이/관측·보상·제어·PPO는 유지한다. 후속 베이스 방향2cm 완화 후 실제1,024reset에서 외부212회(20.703%), 손 전체 Y±43.5cm 위반0개를 확인했다. HTML과 기존100장 사진은 사방6cm였던 완화 전 자료다. 성공률 개선은 미검증이다. [계약·검증·학습 명령](../logs/2026-12-06_prof_final_goal_spawn_v4.md) · [완화 전 실제100장 갤러리](../../../../outputs/prof_final_goal_spawn_v4_validation/gallery/index.html).

## v3 — 혼합 손 높이와 장애물 최대10개

v3의 센서 관측 제외3종 `-GoalSpawn-woFT-v3` / `-GoalSpawn-woTactile-v3` / `-GoalSpawn-woFT-Tactile-v3`도 등록되어 있다. 각각 Actor/Critic 직접 관측102/91/85D이며 장애물 OBB176D, 센서 실체와 환경 동작은 기본v3를 유지한다. [정확한 계약·명령·검증](../logs/2026-12-05_prof_final_goal_spawn_v3.md#후속--v3-센서-관측-ablation-3종).

`Inspire-Sweep-Prof-Final-GoalSpawn-v3`는 v2의 EnvCfg/runtime/PPO를 각각 직접 상속한다. 목표7–15cm, 타겟 시작은v1, 손 배치·손–타겟10–30cm·외부20%·장애물 선분 금지 영역은v2를 유지한다. 요청 장애물은0–10개이며 공간 부족 시 일부만 배치한다. 손가락은Final-v0의 랜덤 굽힘을 복원한다. 높이는 실제 손 최하단–바닥1–2cm 후보와v0 기준 EEF 높이±2cm 후보를50:50 생성한 뒤IK/충돌로 필터링한다. 관측·보상·종료·제어·PPO는부모와 같다. [정확한 계약·전체 대조·검증·학습 명령](../logs/2026-12-05_prof_final_goal_spawn_v3.md) · [실제24장면/48장 오버레이](../../../../outputs/prof_final_goal_spawn_v3_validation/gallery/index.html).

## v2 — 선분 이동 영역을 반영한 장애물 배치

2026-12-05: v2는 일반32회 탐색 소진 시 남은 환경에만64명령×최대4회 복구를 수행한다. 실패한 첫 복구 이후에는 robot-only IK 후보도 보충한다. 저장소는 실제 손 전체 안전 띠 조건을 미리 검사하며 타겟/목표/장애물 장면은 저장하지 않는다. 외부 여부와 요청 장애물 수·모든 배치 조건은 유지한다. [학습 중단 원인과 검증](../logs/2026-12-04_prof_final_goal_spawn_v2.md#후속-2026-12-05--학습-중-외부-핸드-탐색-예산-소진-수정).

후속 요청으로 **현재 v2의 목표 이동 거리는7~15cm**, **타겟 중심 S–손 기준점 H의 XY 거리는10~30cm**다. 손가락·센서를 포함한 손 전체는 선반 안전 영역을±X로 무한 확장한 Y띠±43.5cm 안에 있어야 한다. 외부 시작의 좌우10~18cm 간격은 유지하면서 양쪽을 후보로 허용하여 가장자리 바깥으로 손을 강제하지 않는다. v1·v0·v1 센서 ablation은 보존한다.

[최신40장 갤러리](../../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/gallery/index.html) · [40장 모음](../../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/gallery/segment_sweep_sim_contact_sheet.png) · [PNG40장 ZIP](../../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/topdown_40_overlay_png.zip). 방향별10장·내부32/외부8장이며, 실제2,048reset의 S–H 거리10.035~29.989cm 및 손 전체의 안전 띠 준수를 확인했다. 아래100장은 이 손 제약 추가 전 사진이다.

[최신7~15cm Top-Down100장](../../../../outputs/prof_final_goal_spawn_v2_goal_7_15_topdown_100/gallery/index.html)은 각 방향25장에 이동 영역·정면 확장·정책 OBB를 표시한다. 실제5,632reset 검사에서 새 금지 영역 위반0건, 선별100장의 목표7.002~14.960cm·손 내부81/외부19장을 확인했다. [모음 PNG](../../../../outputs/prof_final_goal_spawn_v2_goal_7_15_topdown_100/gallery/segment_sweep_sim_contact_sheet.png) · [PNG100장 ZIP](../../../../outputs/prof_final_goal_spawn_v2_goal_7_15_topdown_100/topdown_100_overlay_png.zip).

`inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v2`는 **GoalSpawn-v1의 EnvCfg/runtime/PPO를 직접 상속**한다. 손10cm·타겟8cm의 선분을 각각 H→S/S→G 방향에 수직으로 두고 직선 이동한 면적을 선반 정면까지 확장하여 추가 장애물 금지 영역으로 사용한다. 외부 손은 먼저 정면 안쪽으로 clipping한다. 실제 장애물 OBB 전체와1cm 간격을 검사하며 기존 v1의 모든 형상/충돌 검사도 유지한다. 폭은 현재 명시적인 고정 설정이며 실제 메시 자동 추정 폭은 아니다.

현재 변경은 geometry Event 함수·두 폭 설정·최대 목표 거리.15m와 손 거리/안전 띠/외부 양쪽 후보 설정이다. 외부20% 추첨·장애물0~5개·실제 부분 배치·관측108+176D·보상·제어·센서·PPO를 유지한다. 초기7~20cm 구성에서는 같은 seed의512개 S/G/H·요청 수·외부 구분이 저장된 v1과 정확히 일치했다. 현재는 새 손 제약 때문에 수락되는 손/타겟/목표 분포가 달라진다. 초기 검증과 현재 검증은 개발 로그에 구분한다.

[전체 계약·구현·검증·학습 명령](../logs/2026-12-04_prof_final_goal_spawn_v2.md) · [실제 v2 사진](../../../../outputs/prof_final_goal_spawn_v2_validation/overlay/index.html).

2048환경·기존 PPO8회 학습은 평균6.920초·최대8.232초(첫 회), 이후7회 최대6.940초였다. 전체8회10초 미만·첫 회 이후7초 미만이며 로깅 wall time 최대는7.019초다. 장기 수렴·성공률은 미검증이다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v2 --num_envs 2048 --headless
```

2026-12-04. `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v0`는 [Prof-Final-v0](PROF_FINAL_V0.md)를 직접 상속하는 새 환경이다. EnvCfg는 `ProfFinalGoalSpawnEnvCfg`, runtime은 `ProfFinalGoalSpawnEnv`, runner는 `ProfFinalGoalSpawnPPORunnerCfg`다. 기존 환경의 설정·스폰 동작은 보존한다. [구현·대조·실행 결과](../logs/2026-12-04_prof_final_goal_spawn_v0.md).

## 학습용 v1 — 실제 배치 수를 고려한 장애물0~5개

`inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v1`을 추가했다. **v1은 기존 Final을 직접 상속**한다. EnvCfg는 `ProfFinalGoalSpawnV1EnvCfg(ProfFinalEnvCfg)`, runtime은 `ProfFinalGoalSpawnV1Env(ProfFinalEnv)`, PPO는 `ProfFinalGoalSpawnV1PPORunnerCfg(ProfFinalPPORunnerCfg)`다. 부모 실험명은 `inspire_sweep_prof_final_v0`, 새 실험명은 `inspire_sweep_prof_final_goal_spawn_v1`이다. 기존 Final·GoalSpawn-v0의 소스와 설정은 보존했다.

앞선0~16개 실측에서 고밀도 요청의 미달이 많았던 점과0~5개 권고를 반영하여 요청 장애물 수를0~5 균등 추첨한다. 타겟1개는 별도이며 실제 활성 물체는 총1~6개다. 공간이 부족하면 일부만 배치한다. **실제 배치 수를5개에 억지로 맞추거나 관측 슬롯 수로 대체하지 않는다.**17개 물리 풀·16개 장애물 관측 슬롯은 부모와 동일하고 나머지는 비활성 대기 상태다.

기존 GoalSpawn-v0와 전체 EnvCfg 대조에서 유일한 차이는 `max_obstacles`16→5다. 목표7~20cm·외부 시작20%·손끝−X/손바닥−Y/손 최하단 바닥 위1~2cm·목표 방향별 손 영역·H→S/S→G 투영 금지·물체 전체 기둥 안쪽 경계·OBB 인식·PPO를 유지한다. 아래 공통 스폰 계약은 두 환경에 적용한다.

[v1 사진](../../../../outputs/prof_final_goal_spawn_v1_validation/photos/index.html) · [실제 개수 요약](../../../../outputs/prof_final_goal_spawn_v1_validation/photos/population_summary.json) · [전체 검증](../../../../outputs/prof_final_goal_spawn_v1_validation/photos/summary.json) · [기존 소스 보존 대조](../../../../outputs/prof_final_goal_spawn_v1_validation/source_preservation.json).

64환경×16reset=1024장면에서 실제 장애물0/1/2/3/4/5개는 각각184/160/179/168/179/154회였다. 요청 평균2.542개, 실제 평균2.449개이며 요청 개수를 전부 배치한 비율은92.480%다.5개 요청 시 평균4.771개·전부5개인 비율81.915%였다. 실제 개수 상한·기하·관측·seed 재현·부분 reset·16step 검사와 CPU36검사를 통과했다. 외부212/1024=20.703%, 실제 목표7.003~19.936cm를 확인했고 방향별 내부4+외부1의20장면을 두 시점 원본/정책 OBB 주석80PNG로 저장했다. 장기 학습 수렴·성공률은 미검증이다.

RTX4070·2048환경·기존 PPO12회 검증은 completed·exit0·model_11.pt 저장을 완료했다. [v1 속도 실측](../../../../outputs/prof_final_goal_spawn_v1_validation/iteration_timing.json)은 전체 평균6.800초·최대7.823초(첫 회),12/12회10초 미만·11/12회7초 미만이다. 첫 회 이후 평균6.707초·최대6.902초로 모두7초 미만이며 로그 경계 wall time11개도 최대6.993초였다. 환경 수·PPO 설정은 축소하지 않았다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v1 --num_envs 2048 --headless
```

## v1 센서 관측 ablation

다음3개는 `ProfFinalGoalSpawnV1EnvCfg`와 `ProfFinalGoalSpawnV1PPORunnerCfg`를 직접 상속한다. runtime은 부모 `ProfFinalGoalSpawnV1Env`를 그대로 공유한다. Actor와 Critic 모두 같은 축소된 `policy`와 동일한 `obstacles` 그룹을 사용하며 별도 센서 입력을 Critic에 제공하지 않는다.

모든 task ID 앞에는 `inspire_sweep_baseline/`을 붙인다.

| Task | 제거 입력 | Actor/Critic 직접 관측 | 장애물 포함 원본 입력 | 인코딩 후 MLP 입력 |
| --- | --- | --- | --- | --- |
| `Inspire-Sweep-Prof-Final-GoalSpawn-v1` | 없음 | 108D | 284D | 124D |
| `Inspire-Sweep-Prof-Final-GoalSpawn-woFT-v1` | F/T6D | 102D | 278D | 118D |
| `Inspire-Sweep-Prof-Final-GoalSpawn-woTactile-v1` | Tactile17D | 91D | 267D | 107D |
| `Inspire-Sweep-Prof-Final-GoalSpawn-woFT-Tactile-v1` | 두 센서23D | 85D | 261D | 101D |

장애물 OBB176D→16D 인코더, 그 이후 hidden256/128/64·activation·출력·PPO는 유지한다. 관측 항을 None으로 제거하고 Actor/Critic의 `raw_observation_dim`만 각각102/91/85로 맞춘다. 첫 MLP 층의 입력 폭은 해당 차원에 맞춰 줄어든다. 실험명은 각각 `inspire_sweep_prof_final_goal_spawn_woft_v1`, `inspire_sweep_prof_final_goal_spawn_wotactile_v1`, `inspire_sweep_prof_final_goal_spawn_woft_tactile_v1`이다.

센서의 실제 Scene 구성·물리·보상·제어·종료·스폰은 부모와 같다. F/T 관측이 없어도 기존 보상의 물리 wrench reader를 유지하고, Tactile을 제거해도 접촉 기반 물리 보상 계산은 유지한다.0~5개 장애물·7~20cm 목표·외부20% 등 부모 스폰 규칙을 그대로 상속한다.

[4환경 GPU·모델 검증](../../../../outputs/prof_final_goal_spawn_v1_sensor_ablations/checks/result.json) · [기존 코드 보존 대조](../../../../outputs/prof_final_goal_spawn_v1_sensor_ablations/source_preservation.json).

부모 포함4환경의 전체 설정 대조에서 EnvCfg 차이는 제거한 관측 항뿐이고 PPO 차이는 실험명과 Actor/Critic 입력 차원뿐이었다. 각64환경 reset/16step/부분 reset·OBB frozen/noise 지원·실제 Actor/Critic 입력/출력 검사와 기존 PPO 모델 갱신 검사를 통과했다. 같은 seed의 초기 물체/관절/목표/active/outside 텐서는4환경 모두 절대 허용 오차1e−6 이내로 일치했고 모두50개 센서를 유지했다. 관련 CPU15검사도 통과했다. 장기 수렴·성공률은 미검증이다.

추가3개 각각2048환경·기존 PPO로4회 학습을 완료했다. 전체 평균은 woFT6.821초·woTactile6.381초·둘 다 제외6.060초이며 전체 최대는 각각7.547/7.060/7.086초(첫 회)다. 총12회 모두10초 미만, 각 첫 회 이후3회는 모두7초 미만이었다. [학습 상태·입력·PPO·실측](../../../../outputs/prof_final_goal_spawn_v1_sensor_ablations/training_summary.json).

학습은 위 v1 명령의 task를 표의 ablation task로 바꿔 실행한다. 기존 Final·GoalSpawn-v0/v1 및 그 센서 처리·모델 코드는 보존했다.

## 스폰 계약

선반 로컬 좌표에서 정면/베이스 방향은 +X, 선반 안쪽은 −X다. 시계방향 각도는12시=−X,3시=+Y,6시=+X,9시=−Y다. 로봇 베이스에서 선반을 바라보면 왼쪽은−Y다. 타겟 시작과 목표는 실제 물체 크기와 경계 여유를 반영한 선반 내부에서 결정한다. 추가 시작 inset6cm는 없으며 목표 이동 거리는 사용자 후속 요청에 따라7~20cm다. 이는 타겟 시작점→목표점의 XY 거리이며 핸드→목표점 거리가 아니다. IK/충돌로 불가능한 조합은 다시 추첨하므로 최종 수락 분포는 기하·도달 가능성에 조건부다.

- 공통 손 자세: 편 손의 손끝−X, 손바닥−Y(왼쪽), 손등+Y(오른쪽)의 수직 기준 자세다. 새 기준 주위 roll±10°/pitch±5°/선반 yaw±15°와 local roll/pitch 합성≤10°·초기 drive0을 유지한다. 실제 손/센서 충돌 형상의 최하단이 바닥 위1~2cm가 되도록 회전마다 EEF 높이를 계산한다. 부모의 기본 EEF 높이와 height_jitter/height_offset은 이 자식의 실제 손 높이에 더하지 않는다.
- Pull(+X±15°): 마진을 제외한 선반 전체에서 EEF 후보를 허용한다.
- Push(−X±15°), Right/Left: 타겟 시작점을 지나고 목표 벡터에 수직인 직선의 목표 반대쪽 반평면과 선반 후보 영역의 교집합을 사용한다.
- 각 reset은 외부 시작을 확률20%로 추첨하며, 명령 재추첨 중에도 내부/외부 구분을 유지한다. 외부는 손 전체의 정면 방향 최하단 X가 선반 정면 X=.20m보다5~25mm 밖에 오도록 회전별 EEF X를 계산한다. EEF 허용 창은 X=.30~.40m이고 실제 수락 X는 약.32~.35m다. Y는 참조 환경처럼 타겟 중심에서 목표 Y의 반대편으로10~18cm다. Pull/그 외 방향의 목표 반대 반평면 규칙과 공통 자세·높이·IK/충돌 검사는 외부에서도 유지한다. 참조 환경의 EEF X=.28~.30m를 그대로 적용하면 현재 안쪽을 향한 손끝이 내부에 남아 손 전체 외부 조건을 만족할 수 없으므로, 외부20% 확률·Y 규칙은 유지하면서 X만 실제 손 형상에 맞췄다.
- 모든 후보는 실제 IK 오차·관절 여유·condition·손/로봇/선반/타겟 충돌 검사를 통과해야 한다. 핸드 후보 영역이 모든 관절해를 보장한다는 뜻은 아니다.

손의 현재 형상이 타겟과 충돌하는지는 검사하지만, 현재 손이 타겟의 미래 S→G 경로에 있다는 이유로 제외하지 않는다. 따라서 초기 충돌이 없는 직선 Pull 배치를 허용한다. Push/Right/Left의 목표 반대쪽 반평면 규칙은 그대로 적용한다.

장애물 금지는 E(S,G)와 E(H,S)의 합집합이다. E는 선분을 +X 방향으로 선반 정면 X=.20m까지 평행 확장한 영역이다. S/G는 실제 타겟 bounds 중심 및 같은 이동량의 목표점, H는 EEF 기준점이다. 타겟 폭과 실제 초기 손/팔 점유공간도 추가로 보호한다. 장애물의 중심만 검사하지 않고 회전된 실제 bounds 전체의 SAT 분리와1cm 간격을 검사한다.

외부 H→S는 선반 정면과 만나는 지점부터 내부 선분을 평행 확장한다. 외부 구간을 정면으로 역방향 사영하여 내부의 불필요한 영역을 금지하지 않는다. 내부 H의 기존 투영은 그대로다. Torch와 fused Warp에 동일하게 적용한다.

요청 개수는v0에서0~16개, v1에서0~5개이며 기존17개 물리 풀을 사용한다. 물체의 크기·간격을 줄이지 않고 제한된 후보 탐색에서 들어가는 개수만 활성화한다. 큰 물체 하나가 실패해도 나머지 후보를 시도한다. 실제/요청 개수와 일부 배치 비율을 로그에 남기며, 이는 최대 충전 개수의 수학적 보장이 아니다.

활성 물체의 전체 회전 외곽은 기둥 안쪽 반폭(X=.20m,Y=.455m)에서2cm 여유를 두도록 한다. 따라서 장애물 전체 외곽은 X±.18m,Y±.435m 이내다. 타겟 시작·목표는 기존 workspace inset2cm와 edge clearance2cm를 모두 반영하여 이보다 더 안쪽이다. 스폰 및 목표 위치에 적용되는 규칙이며, 정책이 물체를 움직이는 동안의 상태를 고정하는 물리 벽을 추가하지 않는다.

장애물마다64개 후보를 검사하는 예산을 유지한다. float32 CUDA 입력은 자식 전용 Warp kernel에서 영역·초기 로봇 점유·장애물 상호 SAT와 최종 pose 작성을 함께 처리한다. CPU는 동일한 Torch 기하를 사용한다. 두 경로의 비교 결과와 단독 배치 시간은 개발 로그에 기록하며, 이 시간을 전체 학습 iteration 시간으로 해석하지 않는다.

IK 손 후보만 재검사하여 재사용한다. 로봇·선반의 상대 frame, 관절 기본값·limit가 같은 clone임을 확인한 뒤 내부/외부 각각의 공통 후보 reservoir를 사용한다. 각 reservoir는 최초16384개 broad XY/자세 후보에서 최소48개의 인증 자세를 찾도록 최대8batch를 검사하며, 일부라도 찾으면 그 후보군을 사용한다. 각각의 저장 상한은256개이고16번 선택마다4096개 새 후보를 더 검사한다. 타겟 시작·목표·장애물 전체 장면을 이전 reset에서 복구하지 않는다. 명시적 seed reset에서는 두 reservoir와 관련 RNG를 함께 초기화한다.

후보의 유효성은 현재 타겟/목표의 반평면과 실제 초기 충돌에 대해 다시 검사하고 무작위 선택한다. 리셋 행이256개 이하이면 손 후보를 최대256개씩 검사하고, 더 큰 배치는32개씩 검사하여 임시 GPU 메모리를 제한한다. 후보군·검사 조건·선택 확률은 줄이지 않는다. IK/FK의 실제 EEF 위치를 사용하며 유효 손이 없는 S/G만 최대32round 안에서 다시 추첨한다.

## 부모와 같은 학습 계약

관측108D+장애물176D, 장애물 encoder, action12D, 센서, 물성·scale0.9~1.5·타겟8종, 모든 보상·종료·성공 판정·빈 curriculum, dt.01/decimation2/episode10초는 부모를 사용한다. PPO rollout36/epoch8/minibatch4와 나머지 수치를 유지한다. 새 실험명은 `inspire_sweep_prof_final_goal_spawn_v0`다. 속도 측정을 위해 환경 수나 PPO 연산량을 축소하지 않는다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v0 --num_envs 2048 --headless
```

## 최신 검증 — 목표7~20cm

[새 사진 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_goal_7_20_obbs/index.html)는 방향별 내부4+외부1의20장면을 두 시점 원본/정책 OBB 주석80PNG로 제공한다. 실제1024reset의 타겟→목표 거리는7.003~19.936cm이고15cm 초과253장면이다. 외부 시작212회(20.703%)와 사진의 외부4/20장면을 유지한다. 물체 전체/목표 경계·금지 영역·겹침·손 방향/높이/목표 반평면·외부 위치 검사와 seed 재현·부분 reset·16step 유한값 검사를 통과했다. 사진의 타겟20개·유효 장애물 관측94개가 실제 actor 입력과 일치한다. [범위·설정 전후 대조](../../../../outputs/prof_final_goal_spawn_validation/photos_goal_7_20_obbs/goal_range_validation.json) · [전체 검증](../../../../outputs/prof_final_goal_spawn_validation/photos_goal_7_20_obbs/summary.json).

이번 설정 전후의 차이는 자식 Event 최소 목표 거리.05→.07m, 최대.15→.20m뿐이다. 자식 reset 함수의 기본 인자도 동일하게 맞췄다. 외부20%·자세·물체/장애물 규칙·부모 Manager·PPO는 보존했고 관련 CPU21검사와 기존 코드 보존 감사를 통과했다. 이전 사진과 속도 결과는 아래와 개발 로그에 보존한다.

RTX4070·2048환경·기존 PPO12회는 completed·exit0·model_11.pt 저장을 완료했다. [7~20cm 범위의 실측](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_goal_7_20.json)은 평균6.887초·최대7.952초(첫 회),12/12회10초 미만·10/12회7초 미만이다. 첫 회 이후 평균6.790초·최대7.035초이며 권장7초는 전체2회 초과했다. 로그 경계 wall time11개도 최대7.124초로 모두10초 미만이다. 장기 학습 수렴·성공률은 미검증이다.

## 이전 검증 — 외부 시작20%와 정책 OBB

[최종 사진 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_exterior_obbs_final/index.html)는 방향별 내부4+외부1, 총20장면을 두 시점 원본/OBB 주석80PNG로 제공한다. 사진 상단 OUTSIDE가 외부 시작이며 갤러리 위쪽에서 외부4장면으로 바로 이동할 수 있다. 주황색 T는 타겟, 초록색 O00~O15는 유효 장애물 관측이다. 가림 판정·인식 노이즈가 반영된 실제 정책 입력에서 복원하고 입력값·좌표·원본 물체 번호를 각 scene.json에 기록한다. 직교 탑뷰 가로1.8m·중심 X=.15m로 외부 손까지 보이도록 했다.

64환경×16reset=1024장면에서 외부212회(20.703%)를 확인했다. 손 전체 외부 여부·목표 반평면·Y offset·높이·각도·물체 경계·장애물 금지 영역 검사를 통과했다. S/G각각1024개, H932개로 다양하며 seed 재현·부분 reset 비대상 행 보존·16step 유한값·사진의 실제 정책 OBB 입력 일치 검사를 통과했다. 관련 CPU36검사와 부모 보존 감사도 통과했다. [사진 검증 결과](../../../../outputs/prof_final_goal_spawn_validation/photos_exterior_obbs_final/result.json).

RTX4070·2048환경·기존 PPO12회 학습은 exit0·model_11.pt 저장을 완료했다. 수집+PPO 시간은 평균6.984초·최대7.656초,12/12회10초 미만·8/12회7초 미만이다. 권장7초는4회 초과했다. 연속 로그 경계11개는 평균7.012초·최대7.631초로 모두10초 미만이다. [전체 iteration 실측](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_exterior.json). 장기 학습 수렴·성공률은 미검증이다.

## 이전 검증 — 손바닥 왼쪽·낮은 시작·5~15cm 목표

[최종 사진 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_side_low_final/index.html)는 방향별4개·총16장면을 두 시점 원본/주석64PNG로 제공한다. 탑뷰는 직교 투영하여 키가 큰 물체의 윗부분이 원근 때문에 선반 밖으로 확대되어 보이는 효과를 제거했다. 사선 카메라도 낮췄다. 촬영에서는 다른 환경·비활성 대기 물체·전역 목표 마커만 숨기며 실제 활성 물체·목표·로봇 상태는 옮기지 않는다.

실제512reset에서 손바닥 반대 방향0건, 손 최하단 바닥 간격9.973~19.826mm, 손끝 기준−X 각도 최대19.217°·손바닥 기준−Y 최대20.200°였다. 새 수직 기준에서는 local pitch와 선반 yaw가 같은 수평 회전 방향에 합산되므로 손끝 검사 한도는20.3°, 손바닥은22.6°다. 각 샘플의 원래 angular bounds는 유지한다. 실제 메시 정점으로 구한8종 외곽과 스폰 metadata의 최대 차이는1.49e−8m였다.

물체 전체 외곽·목표 외곽·겹침·금지 영역 위반은0건이다. 목표 거리는5.002~14.934cm,10cm 초과186/512장면이었다. S/G각각512개·H469개, 요청 최대16개·실제 최대12개·부분 배치271장면이다. seed 재현·부분 reset 보존·16step 유한값 검사와 관련 CPU49검사를 통과했다. [최종 사진 검사 요약](../../../../outputs/prof_final_goal_spawn_validation/photos_side_low_final/summary.json).

RTX4070·2048환경·동일 PPO12회 평균6.573초·최대7.442초(첫 회), 이후11회는6.361~6.637초로 모두7초 미만이다. 전체12회는10초 미만이며 연속 로그 경계 wall time11개도6.445~6.723초였다. [최신 실측 JSON](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_side_low.json). 부모와 관측·제어·보상·종료·PPO는 보존했고 장기 수렴·성공률은 미검증이다.

## 이전 검증 — 손끝 방향 정정·손바닥 위

사용자 정정은 손끝이 베이스에서 선반 안쪽으로 향해야 한다는 뜻이다. 새 환경 전용 기준 quaternion만 Z축180° 회전하여 −X로 바로잡았으며 손바닥 +Z·랜덤 범위·스폰 기하·PPO는 유지한다. [수정된 최종 사진](../../../../outputs/prof_final_goal_spawn_validation/photos_inward_final/index.html)은 방향별4개, 총16장면·64PNG다. 분홍 화살표는 실제 관절 상태의 손목→중지 방향이다.

실제512reset에서 손끝 방향이 모두 −X를 향했고 기준 −X와 각도는0.767~15.718°였다. 랜덤 yaw±15°·pitch±5°와 IK 허용 오차를 포함한18° 이내 검사에 모두 통과했다. S/G 각각512개, H458개로 다양하며 장애물 금지·겹침·경계·손 반평면 위반은0건이다. 요청 최대16개, 실제 최대15개, 부분 배치218장면이었다. seed·부분 reset·16step 유한값 검사와 손 자세 테스트7개도 통과했다. [최종 검증 요약](../../../../outputs/prof_final_goal_spawn_validation/photos_inward_final/summary.json).

방향 수정 후 속도 재측정에서 메모리 사용량과 일시적10초 초과를 확인하여 자식의 첫 CUDA reset 뒤 초기 IK 탐색의 미사용 allocator cache를 한 번 반환한다. 물리 상태·RNG·PPO는 바꾸지 않으며 cache 반환 전후512장면의 모든 기하 기록이 정확히 같다. 최종 RTX4070·2048환경·기존 PPO12회는 평균6.655초·최대7.167초,12회 모두10초 미만·10회가7초 미만이었다. 로깅을 포함한 연속 경계 wall time은 평균6.699초·최대7.250초였다. 권장7초는2회 소폭 초과했으며 초기 회차를 제외하여 감추지 않았다. [정정 후 최종 실측](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_inward_trim.json). 아래는 정정 전 상태의 기록이다.

## 초기 실행 검증 — 손끝 방향 정정 전

RTX4070·2048환경·seed137·기존 PPO 설정으로12iteration을 완료했다. 수집+PPO 시간은 전체 평균6.504초, 첫 회7.387초, 이후11회6.094~6.683초였다. 전체12회가10초 미만이며 첫 회 이후11회는 모두7초 미만이다. 로깅 등을 포함한 연속 TensorBoard 경계11개의 wall time도6.185~6.767초였다. [전체 실측 JSON](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_final.json).

[실제 초기 장면 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_reviewed/index.html)는 Pull/Push/Right/Left 각각4개, 총16장면을 두 시점의 원본·주석 사진64개로 제공한다. 사진의 S/G 위치와 방향은 모두 다르다. 실제 reset512장면의 S/G도 각각512개로 모두 다르며 금지 영역·물체 겹침·경계·손 반평면 검사 위반은0건이다. 요청 최대16개, 관측된 실제 최대12개이며 공간이 부족한299장면에서는 일부만 배치했다. seed 재현성·부분 reset 보존·16step 유한값 검사와 CPU47개 검사를 통과했다. [사진 검증 요약](../../../../outputs/prof_final_goal_spawn_validation/photos_reviewed/summary.json).

재현 명령과 상세 대조는 개발 로그에 기록한다. 장기 학습 수렴·성공률은 아직 검증하지 않았다.
