# 2026-12-17 Final-Final-v1 전도 취약 물체 후보

## 목적과 범위

[일반 v1](../environments/AFTER_FINAL_FINAL_V1.md)의 타겟과 장애물에 추가할 두 종류를 고르기 위한 사전 검토다. 사용자가 이번에는 후보와 이미지, 선정 이유를 요청했다. 8종 구성, 환경 및 스포너 코드, 학습 로그, 기존 일반화 실험 자료는 그대로 두었다. [비교표](../../../../outputs/v1_object_candidates_20261217/index.html)와 [이미지](../../../../outputs/v1_object_candidates_20261217/output/playwright/overview.png), [치수와 출처](../../../../outputs/v1_object_candidates_20261217/measurements.json)를 별도 출력 폴더에 만들었다.

[이전 V6 평가](2026-12-10_v6_unseen_obstacle_count_evaluation.md)의 [종료 분석](../../../../outputs/v6_unseen_failure_analysis_20261210/analysis_report.md)은 학습 8종 201/13,000건, 일반화 4종 17,289/52,000건에서 낙하 또는 기울어짐 종료를 보고했다. 대상과 활성 장애물이 함께 포함된다. 이 수치는 v1 실측이나 타겟 전도율로 해석할 수 없다. 일반화 평가에 쓴 주전자·세정제·L자·삼각 기둥은 새 후보에서 제외했다.

## 크기와 물성

당일 일반 v1의 `outputs/dual_20261217/raw0.npz`에서 17슬롯의 bounds 차이를 scale로 나눈 형상별 중앙값을 구했다. 높이는 100~162 mm다. 크기 비교용 실제 기준으로 원기둥은 Ø80 × 100 mm, 물병은 60 × 60 × 135 mm, 설탕 상자는 85.18 × 41.48 × 162 mm다.

- [기본 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_final_goal_spawn_envs.py)과 [스포너](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/revision_spawners.py)에 따라 향후 적용 시 생성 단계의 등방 균등 배율 0.9~1.5를 제안한다.
- [시작 이벤트](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/events/prof_final_goal_spawn.py), [초기화](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/wrench_refactor.py), [물성 상수](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/realistic_physics.py)를 대조했다. 질량은 배율과 독립적으로 0.230~0.500 kg 균등값에 1.5를 곱한다. 물체 정지 마찰계수 0.235~0.395, 운동 마찰계수 0.188~0.316 구간의 4,096개 버킷을 사용한다. 매 리셋에서 다시 뽑지 않는다.

## 선정 근거와 대안

1. [A 좁은 굽 텀블러](../../../../outputs/v1_object_candidates_20261217/A.png)는 최대 Ø68 mm, 원형 밑면 Ø38 mm, 높이 120 mm다. 같은 높이의 밀기에서 수평 방향이 달라져도 지지 거리가 약 19 mm다. 위가 넓어지며 균일 밀도 무게중심 높이는 70.48 mm다.
2. [B 납작한 타원형 병](../../../../outputs/v1_object_candidates_20261217/B.png)은 74 × 38 × 120 mm, 바닥 56 × 26 mm다. 무게중심 높이는 56.99 mm이며 지지 폭이 밀기 방향에 따라 달라진다. A와 다른 위험 요인을 연습하기에 적합하다.
3. [C 머스터드 병](../../../../outputs/v1_object_candidates_20261217/C.png)은 NVIDIA YCB 006, 60.23 × 36.54 × 120 mm다. 잘록한 허리와 어깨가 장점이나 현재 비상자 YCB의 캔 충돌체로는 표현이 불충분하다.
4. [D 푸딩 상자](../../../../outputs/v1_object_candidates_20261217/D.png)는 NVIDIA YCB 008의 긴 변을 세워 86.93 × 37.23 × 110 mm로 맞췄다. 상자 충돌체 적용이 용이하지만 기존 설탕 상자와 학습 특성이 겹칠 수 있다.

## 대조 및 한계

`read_mesh.py`로 [NVIDIA Isaac Sim 5.1 YCB](https://docs.isaacsim.omniverse.nvidia.com/5.1.0/replicator_tutorials/tutorial_replicator_object_based_sdg.html) USD의 시각 형상을 읽고 `geometry.py`에서 등방 정규화 및 A·B 단면 모델링을 수행했다. `draw.py`로 카메라와 축척을 고정해 Blender에서 렌더링했다. `board.py`로 생성한 독립 HTML의 내장 PNG 4개 일치와 Playwright의 0.9·1.0·1.5배 표시를 확인했다. A·B의 검토용 OBJ를 다시 열어 수밀성·치수·질량중심을 확인했다. 길이 단위는 mm다.

바닥 피벗에서 중심까지 수평 거리와 질량중심 높이의 비에 역탄젠트를 적용했다. 균일한 고체 가정하에 A 약 15.1°, B 단축 12.8° 및 장축 26.2°다. C·D에는 외형으로 지지 폭을 추정하지 않았다. 실제 충돌체와 접촉 오프셋, 손과의 동적 마찰, 전도 및 미끄러짐 빈도, 배치 성공률과 정책 일반화 효과는 미검증이다. 새 환경 구현 및 학습은 수행하지 않았다.
