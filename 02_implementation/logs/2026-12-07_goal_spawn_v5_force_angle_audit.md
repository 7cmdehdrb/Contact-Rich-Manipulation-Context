# GoalSpawn-v5 / model10100 힘 각도 보상 감사

## 요청과 판정

사용자는 오차가 작은 성공과 물체를 옮겼으나 크게 빗나간 실패에서 미는 각도(힘 각도) 보상이 제대로 동작하는지 확인하도록 요청했다. 보상 변경·재학습 요청으로 확대하지 않고 원래 v5 코드와 정책을 계측했다.

결론: 계산·접촉 전달·RewardManager 적용이 누락되는 오류는 관측하지 않았다. 각도는 실제 실패 집단의 거리 개선 보상을 더 많이 삭감했다. 다만 v5의 선형 cosine은 30도에서 86.6%, 45도에서 70.7%, 60도에서 50%를 남기는 완만한 곡선이며 독립적인 각도 벌점은 없다. 목표 3–6cm에서 각도 영향이 완화되고 3cm 이내에서는 사라지는 것도 실제 동작이지만, 이번 큰 옆 오차 65개는 모두 3cm 미진입이므로 이를 주된 설명으로 삼지 않는다. 설계 감점을 강화하면 성능이 개선되는지는 재학습 대조 실험이 필요하다.

## 대상·권위 있는 근거

- 정책: `logs/TEMP/2026-12-07/inspire_sweep_prof_final_goal_spawn_v5/2026-12-06_22-46-38/model_10100.pt`의 기존 pinned 사본. SHA256 `e530a64b37dd13d24f8b88707e4a8062835353ba8046513fe80e0b8abd0ff3e2`.
- 환경: `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v5`. v6의 cosine 8제곱 상태를 사용하지 않았다. 실제 상태 클래스는 `ProfRevisionContactAlignedState`.
- 학습 저장 설정 `params/env.yaml`의 fade 3/6cm, 정밀 반경 6cm·배수 2, Sweep 가중치 +100/-100을 확인했다.
- [실제 상태 계산](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py), [runtime 호출](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/prof_final.py), [힘 수집](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/stabilize_sweep_contact.py), [보상 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/rewards/prof_revision.py), [보상 함수](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/prof_revision.py)를 추적했다.
- `sweep_simple.py`의 별도 force_direction term은 v5의 활성 항이 아니다. 코드 이름만 보고 해당 별도 항의 1N 문턱·near_radius를 v5에 적용하지 않았다.

## 실제 수식과 적용 범위

F는 타겟 센서가 hand 필터로 수집한 normal+friction 합력이다. 물체 쪽 힘이며 선반/장애물 힘이나 손목 F/T를 직접 사용하지 않는다. 0.01초 물리 step 2개의 힘을 평균해 0.02초 정책 step마다 계산한다. u는 현재 추적 물체 위치에서 현재 목표로 향하는 world XY 단위벡터이며 Z=0이다.

```math
a=\mathrm{clip}\left(\frac{F_xu_x+F_yu_y}{\|F_{xyz}\|},0,1\right)
```

평면 방향을 3D 힘 크기로 나누므로 수직 힘도 cosine을 낮춘다. 반대 방향 cosine은 음의 보상이 되는 대신 0으로 잘린다. 현재 유효 접촉이 있고 목표 거리가 양수인 경우 계산하며, v5는 추가적인 1N 합력 문턱을 적용하지 않는다. 접촉 load 문턱은 normal load 0.01N이다.

```math
x=\mathrm{clip}\left(\frac{d-0.03}{0.03},0,1\right),\quad
\alpha=x^2(3-2x),\quad A=1-\alpha+\alpha a
```

거리 d는 step 종료 시점의 live 물체-목표 world XY 거리다. 6cm 이상에서 A=a, 4.5cm에서 A=0.5+0.5a, 3cm 이내에서 A=1이다. 예를 들어 4.5cm에서는 힘이 목표와 90도 이상이어도 각도 계수 0.5가 남는다. 이는 같은 step의 거리 감소가 있어야 지급되며, 정지 자체로 Sweep 보상을 주는 것은 아니다. 반대 힘으로 제동하면서 목표에 접근하는 경우도 허용하므로 이 동작만으로 버그라고 판정하지 않는다.

```math
v=\mathrm{clip}(d/0.06,0,1),\quad
H(d)=d+0.06(v-v^3+0.5v^4)
```

```math
r_{\mathrm{progress}}=100[H(d_{t-1})-H(d_t)]_+ C A
```

```math
r_{\mathrm{retreat}}=-100[H(d_t)-H(d_{t-1})]_+
```

C는 최근 3개 중 2개 이상 접촉 인식 AND 현재 접촉 AND 현재 데이터 유효성이다. 함수의 `/step_dt`와 RewardManager의 `*step_dt`가 상쇄되므로 dt 중복 곱은 없다. 양의 거리 개선에 각도 계수가 곱해지며, 옆 방향 성분이나 나쁜 힘 각도 자체에 독립적인 벌점은 없다. 목표에서 멀어지는 운동에는 별도 retreat 벌점이 적용된다.

별도 contact_formation 항의 cos²는 손가락 pad 법선과 물체 중심 방향 사이 정렬로, 목표 방향과 힘 방향 사이 각도가 아니다. 따라서 이 항이 높은 것만으로 정확한 목표 방향 밀기를 뜻하지 않는다.

## 재현 루프와 가설

[실제 상태 직접 호출 probe](../../../../outputs/goal_spawn_v5_failure_analysis/probe_force_angle.py)를 실행했다. 동일한 1mm 거리 개선·접촉 조건에서 거리 3/4.5/8cm와 힘 각도 0–180도를 바꿨다. 90도 이상 힘에도 양의 보상이 생기는 근거리 조합 18개를 확인했고, [수치](../../../../outputs/goal_spawn_v5_failure_analysis/force_angle_probe.json)를 저장했다. 이는 설계 특성을 검출하는 결정적 재현 루프이며, 물리적으로 반대 힘과 전진 이동이 동시에 가능한지는 실제 로그와 구분한다.

이후 아래 가설을 사용자에게 제시하고 실제 계측으로 대조했다.

| 가설 | 관측 판정 |
| --- | --- |
| 완만한 cosine이 비스듬한 힘에도 보상을 남김 | 수식과 실제 지급에서 확인. 성공률 저하의 인과 효과는 미검증 |
| 근거리 각도 완화가 큰 옆 오차의 주된 원인 | 65개 모두 3cm 미진입·보상 88.4%가 6cm 이상이므로 주된 설명을 지지하지 않음 |
| 힘 방향 신호가 물체 이동과 전반적으로 반대이거나 무관함 | 움직이는 접촉 step에서 XY 힘-이동 각도 중앙값의 episode 중앙값 7.10/8.75도로 전반적 역전은 관측하지 않음. 정밀한 힘 센서 교정 실험은 아님 |
| 접촉/유효성 gate가 실패 집단에서 보상을 대부분 누락함 | invalid step 0개. 양의 가중 거리 개선 중 gate 탈락 비중 8.25/9.86%로 대규모 누락을 지지하지 않음 |

## 실행과 보존

원래 `evaluate.py`를 outputs 안의 파생 평가 스크립트로 생성했다. native state.finish 후와 RewardManager.compute 후에 읽기 전용 tensor clone을 수집했으며 자동 reset 전 terminal step을 포함했다. seed1711/1912 각각 512clone, clone별 첫 native episode, deterministic inference, 원래 10초 종료 기준을 유지했다. 생성형 영상이나 렌더링은 사용하지 않았다.

- [실행 driver](../../../../outputs/goal_spawn_v5_failure_analysis/run_force_angle_audit.py), [계측 hook](../../../../outputs/goal_spawn_v5_failure_analysis/force_angle_telemetry.py), [파생 평가 스크립트](../../../../outputs/goal_spawn_v5_failure_analysis/evaluate_force_angle.py).
- 원래 초기 물리 hash와 checkpoint hash 일치. 원래 1,024개 전체 episode record(성공·종료·최종 위치 등)가 exact 일치. 성공 316+333=649개.
- 유효 첫 episode step 합계 499,472개, invalid force step 0개. 기록된 각도 계수와 RewardManager 지급 값 오차 최대 1.49e-7.
- 별도 float64 H·fade·2-of-3 gate 계산으로 지급 보상을 재구성한 최대 오차 1.16e-6, 허용치 6e-6 이내.
- Reward·Action·Observation·Command·Termination·Event 설정은 원래 평가 설정과 동일. 패키지 전체 Python 590개 hash를 작업 시작/종료 대조해 보존했다.
- 환경 코드·정책·보상 계수·학습 로그를 수정하지 않았다. 추가한 것은 outputs의 감사 스크립트·원시 계측·집계·그림과 문서다.
- 첫 시도는 기본 원격 ground USD 읽기 실패로 장면 생성 이전 중단됐다. 네트워크 접근 가능한 실행으로 재시도했다. 계측용 hook에서 7D command와 3D center의 shape 처리 오류를 수정한 뒤 두 seed를 완주했다. native 코드는 수정하지 않았다.

## 비교 집단과 결과

두 집단 모두 정상 10초 종료·초기/최종 XY 순이동 3cm 이상을 요구했다. 정확한 집단은 native 성공 AND 최종 오차 1cm 이하 140개, 빗나간 집단은 native 실패 AND 최종 오차 5cm 초과 AND 옆 오차가 이동축 절대 오차보다 큰 65개다. 큰 오차 집단에 단순 미달·지나침·조기 물리 실패를 섞지 않았다. 초기 정렬 조건은 이 주 비교의 필터가 아니다.

보상 유지율은 `실제 양의 Sweep 보상 합 / (100 × 접촉 gate를 통과한 양의 H 거리 감소 합)`이다. 모든 episode 보상의 비율이나 성공률이 아니라, 동일한 실제 개선·접촉 조건에서 각도 계수가 남긴 양을 집계한다.

| 지표 | 정확 140개 | 크게 빗나감 65개 |
| --- | ---: | ---: |
| 평균 초기 목표 거리 | 8.89cm | 10.38cm |
| 평균 최종 오차 | 0.65cm | 7.61cm |
| 각도 적용 후 보상 유지율 | 96.53% | 63.12% |
| 목표 거리 6cm 이상에서 유지율 | 91.60% | 64.15% |
| 목표 거리 3–6cm에서 유지율 | 95.99% | 56.27% |
| 목표 거리 3cm 이하에서 유지율 | 100% | 해당 step의 보상 없음 |
| episode 평균 양의 Sweep 보상 | +9.83 | +2.36 |
| episode 평균 retreat 벌점 | -0.51 | -1.37 |
| episode 평균 contact_formation 보상 | +3.63 | +2.48 |
| episode 평균 전체 보상 | +13.21 | +3.30 |
| 양의 Sweep 보상 중 힘 각도 30도 초과에서 지급된 비중 | 24.79% | 77.08% |
| 양의 Sweep 보상 중 힘 각도 60도 초과에서 지급된 비중 | 3.73% | 15.81% |
| 양의 Sweep 보상 중 목표 거리 6cm 이상에서 지급된 비중 | 24.90% | 88.42% |

위 각도 집계는 native alignment를 acos로 변환한 보상 기준 각도이며, v5가 음의 cosine을 0으로 자르므로 90도 이상은 모두 90도로 표시한다. 각도 30도/60도 초과 집계는 서로 겹친다. 유효 접촉·물체 XY 이동 0.2mm 이상 step의 힘-이동 비교는 별도다. 이는 초기 손 배치 각도와 다르다.

정확 집단은 목표에 도달하므로 근거리 step이 많아 보상 유지율이 커지는 구성 차이가 있다. 6cm 이상만 비교해도 91.60/64.15% 차이가 남는다. seed별 전체 유지율은 정확 96.63/96.42%, 빗나감 63.04/63.25%로 반복됐다. 빗나감 65개는 전부 도중 목표 3cm 진입이 없었다.

3D 힘 중 수직 성분 비율의 접촉·개선량 가중 평균은 정확 25.23%, 빗나감 22.65%다. 실패에서 수직 성분이 더 커져 angle 항이 무너졌다는 증거는 없다. 움직이는 접촉 step의 XY 힘과 XY 이동이 반대인 비중은 정확 1.39%, 빗나감 1.28%다. 작은 순간 합력·관성·마찰 차이 가능성은 남으므로 이를 정밀한 force calibration 검증으로 확대하지 않는다.

직전 대화의 초기 정렬 30도 이내 조건도 별도 집계했다. 정확 51개는 보상 유지율 97.55%, 크게 빗나감 5개는 68.53%다. 후자는 표본이 작으므로 독립적인 일반 성능 추정으로 제시하지 않는다.

## 사례와 그림

[보상 곡선·집단 비교 그림](../../../../outputs/goal_spawn_v5_failure_analysis/figures/force_angle_mechanism.png), [실제 시계열 그림](../../../../outputs/goal_spawn_v5_failure_analysis/figures/force_angle_example_traces.png)을 생성하고 직접 렌더링해 확인했다. 없는 근거리 표본을 0%로 해석하지 않도록 ‘해당 없음’을 표시했다.

예시는 같은 bottle·PushLeft·목표 거리 12.5–15cm 구간이며 둘 다 초기 정렬 30도 이내다. 모든 초기 상태가 동일한 대조 실험은 아니다. 크기도 정확 사례 scale1.089, 실패 사례1.399로 다르다.

| 항목 | 정확 사례 | 빗나감 사례 |
| --- | --- | --- |
| ID | seed1711/env45 | seed1711/env87 |
| 초기 정렬 | 13.59도 | 10.27도 |
| 초기 목표 거리 | 14.56cm | 12.96cm |
| 최종 오차 | 0.70cm | 9.05cm |
| 양의 Sweep 보상 | +14.27 | +3.64 |
| retreat 벌점 | -0.30 | -2.88 |
| 두 Sweep 항의 합 | +13.98 | +0.76 |

실패 사례는 초기에 거리가 줄어 양의 Sweep 보상을 받지만 힘·실제 이동이 목표에서 어긋나며 이후 멀어짐에 retreat 벌점이 붙는다. 코드가 이 실패에 정확 사례와 같은 보상을 지급하는 것은 아니다. 정확 사례에서는 목표 접근을 마친 뒤 거리·누적 보상이 안정된다. 시계열은 0.02초 기록이며 실제 이동 방향은 step 시작 목표 벡터, force alignment는 step 종료 목표 벡터 기준임을 표시했다.

## 해석·권장 검증·미검증

확인된 사실은 angle 항이 실패를 실제로 감점하며, 부정확한 사례의 총 보상도 낮다는 것이다. 반면 선형 cosine은 큰 각도에도 양의 부분 보상을 남기고, 정지·접촉 유지 자체의 contact_formation 보상은 목표 방향 오류를 직접 교정하지 않는다. 이 두 사실은 함께 유지해야 한다.

우선 검증할 설계 가설은 먼 거리에서 cosine 감점을 더 날카롭게 했을 때 비스듬한 전진의 학습 유인이 줄어드는지다. 목표 근거리의 반대 힘은 제동일 수 있으므로 모든 반대 힘을 일괄 벌점화하는 제안으로 확대하지 않는다. 동일 초기 배치 평가 세트와 같은 학습 seed/예산으로 angle 곡선만 바꾼 재학습 대조가 필요하다. 고정된 정책의 reward만 재계산하는 것으로 성공률 개선을 주장할 수 없다.

실행한 검증: 관련 기존 CPU 테스트 33개 통과(캐시 쓰기 권한 경고 1개), 실제 2seed·1,024episode 계측, 초기/종료 결과 exact 대조, 독립 수식·gate·dt 검증, 590파일 hash 보존. 미검증: force의 외력 주입 교정, 토크·접촉 위치 개입, 각도 보상 곡선 변경 후 재학습·성공률 개선, 다른 checkpoint/v6 정책으로 일반화.

## 재현 산출물

- [분석 코드](../../../../outputs/goal_spawn_v5_failure_analysis/analyze_force_angle.py), [독립 검증 코드](../../../../outputs/goal_spawn_v5_failure_analysis/verify_force_angle.py), [그림 코드](../../../../outputs/goal_spawn_v5_failure_analysis/plot_force_angle.py).
- [정량 집계](../../../../outputs/goal_spawn_v5_failure_analysis/force_angle_summary.json), [episode별 계측 집계](../../../../outputs/goal_spawn_v5_failure_analysis/force_angle_episodes.json), [검증 결과](../../../../outputs/goal_spawn_v5_failure_analysis/force_angle_validation.json).
- 원시 계측 `outputs/goal_spawn_v5_failure_analysis/force_seed1711.force.pt` 및 `force_seed1912.force.pt`는 `[500,512,26]` 상태 값과 모든 활성 reward term의 실제 step 지급 값을 포함한다. 첫 episode의 active mask로 재배치 이후 행을 제외한다.
- 초기 실패 분석과의 연결: [정밀 오차 분석](2026-12-07_goal_spawn_v5_precision_error_analysis.md).
