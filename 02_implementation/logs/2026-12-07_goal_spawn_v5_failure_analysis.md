# GoalSpawn-v5 단일 실행 실패 상황 분석

[현재 인계](../../01_plan/00_HANDOFF_BRIEF.md)

## 요청과 보존 범위

사용자는 연속 격자 시연에서 벗어나 단일 정책 실행으로 돌아가, TensorBoard 성공률 약 0.6·평균 거리 약 4cm가 어떤 상황의 실패를 반영하는지 조사하도록 요청했다. 기존 격자 녹화는 이 평가에 사용하지 않았다. 환경·보상·관측·정책·학습 설정을 수정하지 않았으며 학습 로그도 보존했다. 추가한 코드는 workspace `outputs/goal_spawn_v5_failure_analysis`의 진단·분석 도구뿐이다.

체크포인트는 `logs/TEMP/2026-12-07/inspire_sweep_prof_final_goal_spawn_v5/2026-12-06_22-46-38/model_10100.pt`이다. 원본과 평가용 사본의 SHA256은 모두 `e530a64b37dd13d24f8b88707e4a8062835353ba8046513fe80e0b8abd0ff3e2`이다.

## 방법과 지표 정의

- 네이티브 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v5`, full sensor 정책을 deterministic inference로 평가했다. 관측 노이즈와 네이티브 무작위 물체·목표·손 초기화를 유지했다.
- seed 1711·1912에서 각각 512개 병렬 환경의 첫 완료 에피소드만 수집했다. 물리 실패도 포함하고, 이미 완료한 환경의 후속 reset 에피소드는 제외했다. 총 1,024개이다.
- 격자 배치·연속 정책 전환·3초 정지 판정은 사용하지 않았다. 원래 최대 10초/500 step과 timeout 성공 조건을 사용했다.
- `success_at_timeout_tcp`: timeout 시 초기 가시 OBB를 추적한 XY 목표 거리 3cm 이하이며, 같은 step의 물체 낙하/기울기·선반·TCP 속도 실패가 없어야 한다. 단순히 한 번 3cm 안에 들어가는 것과 다르다.
- `record_goal_accuracy_metrics`와 `_reset_idx`의 원래 호출을 유지하며 reset 직전 최종 상태를 수집했다. debug drawing 비활성화·GPU buffer 확장·출력 경로 외에 환경 동작을 변경하지 않았다.
- TensorBoard `Metrics/target_goal_distance_xy_m_mean`은 에피소드 동안의 시간 평균 거리이다. 최종 거리는 `_final`이다. iteration 10100 이하 최근 50개 scalar의 평균은 각각 3.780cm·3.086cm이고, `Episode_Termination/success`는 63.106%였다. 학습 runner의 평활 집계와 결정론 평가의 원시 비율은 동일한 통계가 아니다.

## 결과

| 평가 | 성공/전체 | 성공률 | 최종 거리 평균 |
| --- | --- | --- | --- |
| seed 1711 | 316/512 | 61.7% | 3.02cm |
| seed 1912 | 333/512 | 65.0% | 2.96cm |
| 합계 | 649/1,024 | 63.4% | 2.99cm |

합계 성공률 Wilson 95% 구간은 60.4–66.3%이다. 실패 375개의 최종 거리 평균은 5.36cm다.

### 가장 큰 관련 조건: 초기 손이 목표 방향 쪽에 있는가

초기 손 H, 타겟 중심 S, 목표 G의 XY에 대해 `(H-S)·(G-S)>0`이면 목표 방향 쪽, 그 외는 목표 반대편이다. 물체 기하 중심과 추적 OBB 중심을 각각 사용한 2,048회 독립 대조에서 분류가 모두 같았다. 이는 손이 목표점 그 자체에 있다는 뜻이 아니라 목표 진행 방향의 반평면에 있다는 뜻이다.

| 초기 손 위치 | 성공/전체 | 성공률 | seed 1711 / 1912 |
| --- | --- | --- | --- |
| 목표 반대편 | 564/777 | 72.6% | 70.5% / 74.7% |
| 목표 방향 쪽 | 85/247 | 34.4% | 33.6% / 35.2% |

목표 방향 쪽 사례는 전체의 24.1%지만 실패의 43.2%(162/375)를 차지했다. Pull을 제외해도 반대편 562/769=73.1%, 목표 쪽 67/171=39.2%다. 넓은 Right 방향군 안에서도 각각 81.9%·31.0%로 차이가 남는다. 따라서 Pull 방향의 영향만으로 생긴 구분은 아니다. 다만 초기 손 배치를 통제해 같은 장면을 재평가한 인과 실험은 아니다.

### 이동 방향

로봇 쪽 +X에서 ±15도인 Pull은 20/84=23.8%, 로봇 반대쪽 -X에서 ±15도인 Push는 43/90=47.8%였다. Pull은 각 seed에서도 26.3%·21.7%로 낮았다. 나머지를 Y 부호로 나눈 넓은 Left/Right군은 66.0%·71.8%다. 비교 그림은 동일 폭 45도씩의 별도 8방향 분할을 사용하므로, 그림의 Pull 34/127=26.8%와 이 표본 수를 혼동하지 않는다.

### 실패 양상

상호 배타적 분류 순서는 조기 물리 실패 → 3cm 진입 후 이탈 → 접촉 인식 없음 → 최대 이동 2cm 미만 → 이동했지만 미도달이다. 접촉은 네이티브 판정이며, 접촉 인식 없음이 물리적 접촉의 완전한 부재를 입증하지는 않는다.

| 양상 | 실패 중 개수 | 실패 중 비율 |
| --- | --- | --- |
| 이동했지만 3cm 안에 한 번도 진입하지 못함 | 245 | 65.3% |
| 3cm 진입 후 최종 시점에 이탈 | 90 | 24.0% |
| 조기 물리 실패 | 30 | 8.0% |
| 접촉은 인식했지만 최대 이동 2cm 미만 | 9 | 2.4% |
| 접촉 인식 없음 | 1 | 0.3% |

조기 물리 실패는 낙하/기울기 28개·선반 실패 2개다. 실패 219/375=58.4%는 최종 3–5cm에 머물렀다. 이동 후 미도달 245개 중 157개(64.1%)는 목표 이동축 방향의 절대 오차보다 옆 방향 오차가 컸다. 따라서 이 표본의 주된 문제는 전혀 물체를 찾거나 움직이지 못하는 것보다 접근 방향·밀기 방향·마지막 정밀 보정 및 유지와 관련된 양상이다. 각 기전의 인과관계는 아직 확정하지 않았다.

장애물 개수 0–6개에 따른 성공률은 단조 감소하지 않았다. 긴 목표 거리 12.5–15cm는 55.6%, 7.5cm 미만은 66.9%였으며, 물체 종류별 성공률은 크래커 상자 53.4%에서 병 71.1%까지였다. 이 부차적인 분할은 초기 배치·방향과 혼재하므로 독립 원인으로 단정하지 않는다.

## 산출물과 재실행

- [평가 스크립트](../../../../outputs/goal_spawn_v5_failure_analysis/evaluate.py), [분석](../../../../outputs/goal_spawn_v5_failure_analysis/analyze.py), [검증](../../../../outputs/goal_spawn_v5_failure_analysis/verify.py)
- [전체 집계](../../../../outputs/goal_spawn_v5_failure_analysis/summary.json), [에피소드 CSV](../../../../outputs/goal_spawn_v5_failure_analysis/episodes.csv), [TensorBoard 집계](../../../../outputs/goal_spawn_v5_failure_analysis/tensorboard_summary.json)
- [실패 비교 그림](../../../../outputs/goal_spawn_v5_failure_analysis/figures/failure_summary.png), [대표 장면 도식](../../../../outputs/goal_spawn_v5_failure_analysis/figures/example_scenes.png), [장면 식별자](../../../../outputs/goal_spawn_v5_failure_analysis/selected_cases.json)
- [최종 검증 결과](../../../../outputs/goal_spawn_v5_failure_analysis/validation.json)

workspace root에서 평가 명령을 실행한다. 두 번째 seed는 `--seed 1912` 및 출력 파일명을 바꾼다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u outputs/goal_spawn_v5_failure_analysis/evaluate.py --headless --policy-id goalspawn --env-version goalspawn --checkpoint outputs/goal_spawn_v5_failure_analysis/pinned/model_10100.pt --num_envs 512 --seed 1711 --output outputs/goal_spawn_v5_failure_analysis/v5_seed1711.json
```

대표 장면은 조건별 최종 오차 중앙값에 가까운 사례를 고정 규칙으로 골랐다. 실제 초기 형상·손/목표/타겟 위치와 10 step 간격의 경로를 표시한 도식이며 카메라 사진이나 녹화는 아니다. terminal 거리·성공 판정은 이 간격으로 근사하지 않고 실제 terminal 값을 사용했다. 그림 두 개를 열어 가독성을 확인했다.

## 최종 대조와 미검증

`verify.py` 통과: 평가 전후 기반 패키지 Python 588개와 원본/사본 checkpoint hash 불변, seed별 고유 에피소드 수, 네이티브 성공 판정, 손 위치 분류, 분류 합계 및 CSV 행 수 일치. 저장된 학습 config와 평가 config의 action·observation·reward·termination·curriculum 비교는 slice의 YAML/JSON 표현 차이 24개를 제외하면 의미상 차이가 없다. 이는 모든 OS별 asset 경로나 GPU 런타임까지 동일하다는 의미는 아니다.

단일 체크포인트·두 평가 seed·결정론 추론의 결과이며 다른 학습 seed·장기 재학습·동일 장면의 손 배치 교차 실험·세부 접촉력 인과 분석·실제 로봇·새 격자 연속 시연 성능은 미검증이다. 환경이나 보상을 수정하는 작업은 수행하지 않았다.

## 후속 — 실패 중 초기·최종 순이동 거리 3cm 미만

사용자는 전체 실패 중 물체를 사실상 옮기지 못한 비중을 초기 XY와 마지막 XY의 차이로 확인하도록 요청했다. 선정된 Pull 영상24개가 아닌 원래 단일 실행 평가1,024개 전체를 사용했다. 새 시뮬레이션이나 환경 수정 없이 저장된 초기·terminal 데이터를 재집계했다.

판정은 `실패 AND norm(최종 XY - 초기 XY) < 0.03m`이다. 목표까지 남은 거리의 변화량이나 누적 이동 경로 길이가 아니다. 두 시점에 동일한 기준점을 사용하기 위해 초기 `anchor_xyz`와 종료 `final_target_xyz`, 즉 네이티브에서 추적하는 OBB 중심을 사용했다. 종료값은 자동 reset 전이다. 초기 실제 기하 중심과 추적 중심의 차이는 전체 표본에서 최대1.99mm였다. 이 분석은 추적 중심의 이동을 평가하며, 회전과 무관한 물체 root 위치의 이동을 별도로 측정한 결과는 아니다.

| 구분 | 개수 | 전체1,024개 대비 |
| --- | --- | --- |
| 성공 | 649 | 63.38% |
| 실패·순이동3cm 이상 | 358 | 34.96% |
| 실패·순이동3cm 미만 | 17 | 1.66% |

실패375개 중 순이동3cm 미만은17개로4.53%다. seed1711은6/512=1.17%(실패196개 중3.06%), seed1912는11/512=2.15%(실패179개 중6.15%)였다.

17개 중16개는 에피소드 진행 중 초기 위치로부터의 최대 변위도3cm 미만이었다. 나머지1개는3cm 이상 움직였다가 최종 위치가 초기3cm 이내로 돌아왔다. 16개는timeout,1개는선반 실패로 조기 종료됐다. 접촉 인식이 전혀 없었던 것은17개 중1개뿐이다. 따라서 이 기준으로 확인한 것은 실제 이동이 작은 실패의 비중이며,17개 전부를 정책이 접촉·이동을 전혀 시도하지 않은 사례로 단정할 수는 없다.

[재집계 코드](../../../../outputs/goal_spawn_v5_failure_analysis/analyze_low_motion.py) · [집계와 입력 hash](../../../../outputs/goal_spawn_v5_failure_analysis/low_motion_summary.json) · [해당17개 목록](../../../../outputs/goal_spawn_v5_failure_analysis/low_motion_failures.csv) · [전체 순이동 CSV](../../../../outputs/goal_spawn_v5_failure_analysis/net_displacement_all.csv).

검증: seed/환경ID1,024개 고유성, 성공/실패 합계, 별도 NumPy 벡터 norm 계산의 일치를 확인했다. 입력 평가 JSON 두 개의 hash를 결과에 저장했다. TensorBoard 학습 전체에서 직접 집계한 비율이 아니라 동일 체크포인트의 두 seed 평가 비율이다. 원본 평가·영상·체크포인트·환경·학습 로그는 변경하지 않았다.
