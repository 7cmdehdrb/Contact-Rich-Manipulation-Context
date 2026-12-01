# v0_3_4 장애물 간섭 평가

## 요청과 기준

사용자가 기존 model37750 평가에 대해 방향을 무시하고 장애물이 밀린 거리와 발생한 힘을 평균·p95 수준의 최대값으로 집계하도록 요청했다. 기존 raw에는 타겟 위치·접촉만 있어 장애물 수치를 복원할 수 없다. 같은 checkpoint·seed42·128환경×20episode를 재생하며 장애물 전용 읽기 계측을 추가했다. 원본 평가와 출판 그림을 덮어쓰지 않는다.

대상은 `Inspire-Sweep-Prof-Revision-v0_3_4`, `ProfRevisionV0_3_4EnvCfg`/`ProfRevisionV0_3_4Env`, `logs/TEMP/2026-12-01/inspire_sweep_prof_revision_v0_3_4/2026-11-27_22-26-08/model_37750.pt`다. checkpoint SHA256은 `6648fa9d0934cb2c6cf8e8f314ee6fc085ecf0995072fc25d2934cb83eadeae0`이다. 코드 HEAD는 `4ad39419c27b921472343cdac6324931441d52c5`이며 앞선 평가용 수정과 사용자 submodule 변경을 보존했다.

## 측정 정의

- 모집단은 각 episode에서 실제 배치된 active non-target 장애물 전부다. 비활성 주차 슬롯과 타겟은 제외하고, 접촉하지 않은 장애물은 포함한다. 방향별 분할과 이상치 제외는 하지 않는다.
- 위치는 전체 물리 geometry의 local bounds 중심을 현재 link pose로 변환한 점이다. 초기 snapshot을 기준으로 shelf XY 최종 변위·episode 중 최대 변위(mm)를 계산하고 3D 변위도 보조 저장한다. 가시성에 따라 잘린 관측 OBB 중심과 구분한다.
- 변위에는 직접 손 접촉뿐 아니라 타겟·다른 물체를 통한 간접 이동 및 초기 대비 settling도 포함된다. 모두 로봇이 직접 밀어서 발생했다고 인과 해석하지 않는다.
- 힘은 기존 object-hand sensor의 **손–장애물 정상접촉력**이다. hand30개 body pair의 normal resultant 각각의 크기를 합한 contact load를 주 지표로 한다. 개별 장애물에 대한 전체 normal vector resultant도 별도 저장한다. 반대 방향 접촉을 body 간에 상쇄하지 않도록 분리한다. 같은 body pair 안의 여러 point는 force matrix에서 합산될 수 있다.
- 이 힘에는 접선 마찰·팔·타겟/다른 장애물·선반과의 접촉력이 포함되지 않는다. 기존 v0_3_4 reward의 net-hand force와 합산·상쇄 방식이 다르므로 free_force5N 또는 cost와 직접 동일시하지 않는다. 보상 cap이나 free-force 공제를 적용하지 않은 물리 N값이다.
- 두 physics substep(.01s)을 모두 읽고 policy step(.02s)마다 mean/peak를 저장한다. 최대 변위도 두 substep의 최대다. 순간 peak는100Hz 표본의 최대이며 substep보다 짧은 충돌 peak까지 복원한다는 뜻은 아니다.
- 장애물×episode 단위의 평균·p95·실제 최대값과, episode마다 가장 크게 영향을 받은 장애물의 최대값에 대한 평균·p95·실제 최대값을 별도로 계산한다. p95는 empirical95th percentile, NumPy linear interpolation이다. 실제 최대와 혼동하지 않는다.
- 접촉한 장애물(peak load≥.01N)과1mm 초과 이동한 장애물의 조건부 통계도 보조 제공한다. 장애물0개 episode는 episode 단위 집계에서0으로 포함한다.

## 구현과 보존

추가 코드는 기존 run의 `obstacle_evaluation` output 폴더에만 배치했다. 패키지 EnvCfg·runtime·Manager·reset·정책 입력·보상·종료·센서를 변경하지 않았다. 기존 ContactSamples.capture 호출 뒤 read-only physics view를 읽고 reward 계산 뒤 reset 전 원시 표본을 저장한다. RNG를 추가로 사용하거나 observation/reward를 다시 계산하지 않는다.

원래 target probe도 함께 실행해 기존 모든 raw 필드와 전수 비교한다. 원본 2^21 PhysX buffer, episode quota, seed, checkpoint, actor reset 순서를 유지한다. 새 replay의 env.yaml9,686 scalar/tag 대조에서 log_dir만 달라지고 agent.yaml150개 항목은 모두 동일했다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/collect_obstacles.py --headless --device cuda:0 --output-dir outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/replay_2560
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/verify_replay.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/summarize_obstacles.py
```

collector는 기존 output을 덮어쓰지 않는다. 재실행 시 새 output 이름을 사용하고 분석/검증의 replay 경로도 맞춘다. Isaac Sim 기본 USD 접근과 초기화를 위해 필요한 권한으로 실행했다. 학습과 `logs/rsl_rl` 정리는 수행하지 않는다.

## 결과와 검증

총2,560episode를928.56초 rollout으로 완료했다. 실제 배치 장애물×episode 표본은7,647개, 장애물 raw는3,748,444행/79chunk, 대조용 타겟 raw는1,262,054행/79chunk다. 장애물0개 episode355개도 전체 episode 집계에는0으로 포함했다. 목표 성공 수는 원본과 같은2,396개다.

장애물 하나당 최종XY 변위 평균은1.5223mm, 중앙값.2301mm, p95 .5282mm, 관측 최대273.9589mm다. 이 단위에서는 대부분의 장애물이 거의 움직이지 않아 극소수 큰 변위가 평균을 p95보다 크게 만든다. 실제 접촉한 장애물은309개(4.04%)이므로 모든 장애물의 정상접촉 하중 p95는0N이다. 이를 배치당 영향의 상한으로 오해하지 않도록 episode별 최대값을 주 tail 지표로 쓴다.

| episode별 측정값 | 2,560회 평균 | p95 | 관측 최대 |
| --- | ---: | ---: | ---: |
| 장애물들의 평균 최종XY 변위 mm | 1.2757 | 6.9403 | 88.4461 |
| 가장 큰 최종XY 변위 mm | 3.9334 | 27.1433 | 273.9589 |
| 진행 중 가장 큰XY 변위 mm | 4.0340 | 28.3845 | 273.9854 |
| 시간평균 전체 장애물 정상접촉 하중 N | .019664 | .037422 | 18.514473 |
| 단일 장애물의 최대 정상접촉 하중 N | 1.6180 | 8.5238 | 517.0128 |

손–장애물 접촉이 발생한 episode는298개(11.64%),1mm 초과 이동한 장애물이 있었던 episode는279개(10.90%)다.1mm 초과 이동한 장애물 표본은311개다. 접촉한 장애물309개로 한정하면 최종XY 변위 평균29.6270mm·p95 88.7076mm, 최대 하중 평균13.6681N·p95 31.8644N이다. 전체 배치와 접촉 조건부 통계를 섞지 않는다. 하중 관측 최대517.0128N 사례는env13/episode16/slot9이며 이 장애물의 최종변위는38.5016mm였다.

[주요 요약 CSV](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/analysis/overall_summary.csv) · [전체33개 통계 CSV](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/analysis/summary.csv) · [정의와 전체 요약 JSON](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/analysis/summary.json).

[장애물×episode 데이터](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/analysis/obstacle_episodes.csv) · [episode 데이터](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/analysis/episodes.csv) · [장애물 수별 집계](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/analysis/by_obstacle_count.csv) · [초기 배치](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/replay_2560/layouts.json).

모든 타겟 raw 필드를79chunk/1,262,054행에서 원본과 bitwise 대조해 불일치0건을 확인했다. 기존85개 입력 해시와 합본SVG 해시가 동일하다. env.yaml의 log_dir 외 차이0건, agent.yaml 차이0건을 확인했다. [재생 대조 결과](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/replay_validation.json).

장애물 raw 전체의 유한값·초기 중심과 변위 재계산·정상접촉 하중 mean≤peak·resultant≤load·중복/누락 step·episode 길이·초기 배치 일치를 검사했다. 전체 episode의 최악값·장애물 개수·평균 집계와33개 summary의 평균/p95/최대값을 export CSV에서 독립 재계산했다. p95는 정렬 후 선형 보간으로 다시 확인했다. 주요 CSV7행도 전체 summary와 대조했다. 최대 힘·최대 변위를 포함한10개 장애물 episode를 원시 궤적과 독립 대조했다. [통계 검증 결과](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/obstacle_evaluation/analysis/validation.json).

별도의 신규 학습·환경 변경·영상 재생·회전각 평가·접선 마찰력이나 팔/물체 간 힘 계측은 수행하지 않았다. 이번 결과는 기존 환경에서 실제 위치 변화와 기존 손 접촉 센서가 측정하는 정상 하중의 기술 통계다. 문서 수식·링크·diff 검사도 통과했다.
