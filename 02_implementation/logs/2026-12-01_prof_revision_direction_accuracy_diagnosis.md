# v0_3_4 방향별 정확도 차이 진단

## 요청과 결론

사용자가 model37750의 4패널 평가에서 Q1~Q4의 sub-centimeter 오차 차이 원인을 요청했다. 같은 2,560episode의 원시 궤적과 현재 publication을 재분석했다. Q2가 가장 정밀하고 Q4가 낮으며 Q1과Q3의 중앙값은 비슷하다. 차이는 사분면보다 목표의 좌우 성분과 강하게 연결된다. 오른쪽(+shelf Y) 이동은 대체로 초반 push 후 접촉을 끊고 횡방향 오차를 남긴다. 왼쪽(−shelf Y)은 접촉을 유지하며 더 작은 오차에 도달한다.

이것은 관찰된 행동 차이다. 고정된 손 초기 방향·손/팔의 비대칭, 서로 다른 접촉 링크, 현재 타겟 시각 피드백의 부재가 유력한 기전이다. 이 중 어느 설계 요소를 바꾸면 개선되는지 확정하는 반사실적 실험은 수행하지 않았다. 환경·정책·학습·기존 출판 그림은 변경하지 않았다.

## 기준·코호트·전수 결과

원점은 초기 추적 visible OBB 중심, Q1=12/Q2=9/Q3=6/Q4=3시 중심이다. 오차는 같은 추적점의 shelf XY final−goal 노름이다. 현재 그림의 pooled upper Tukey 제외 기준으로 timeout2,517개 중208개를 제외한2,309개를 주 코호트로 썼다. 전체 timeout과 early failure 포함 전체 코호트도 병행 계산했다. 접촉은 위치 차분≥1mm/s 조건의 native contact_accepted로 이전 수정과 동일하다.

| 그룹 | 그림 표본수 | 최종 오차 중앙값 mm | 궤적 최소 오차 중앙값 mm | 최종 접촉 시각 중앙값 s | 한 번이라도3mm 이내 도달 % |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q1 | 616 | 1.731 | 0.960 | 10.00 | 64.12 |
| Q2 | 641 | 0.878 | 0.414 | 10.00 | 99.84 |
| Q3 | 524 | 1.678 | 0.800 | 10.00 | 72.71 |
| Q4 | 528 | 7.340 | 7.123 | 1.58 | 16.86 |

Q4는 episode별 최종−최소 오차 중앙값이0.030mm, 마지막 접촉 당시 오차 중앙값7.318mm, 접촉 종료 후 최종 위치까지 변위 중앙값0.140mm다. 끝의1초 변위 중앙값은0.018mm다. 즉 목표를 정밀하게 통과한 뒤 다시 멀어진 패턴이 주된 설명은 아니다. 초기 접근 중 목표를 빗겨난 뒤 정밀 보정을 하지 않는 양상이 강하다. Q4 오차의 목표 진행축 성분 중앙값은+2.067mm, 직교 성분은+6.675mm다. 직교축은 shelf XY에서 unit goal direction을 반시계90도 회전한 벡터다. 전역 shelf X 오차 중앙값은−6.359mm, Y는+1.253mm다. 단순한 이동 거리 부족보다 횡방향 잔차가 크다.

제외 전 timeout 최종 중앙값은 Q1 1.865/Q2 0.906/Q3 1.926/Q4 8.036mm로 같은 순서다. 그림의 모든 표본이1cm 미만이라는 뜻은 아니다. 위 수치는 중앙값이며 원본 timeout의 최대 오차는27.19cm다.

## 좌우 성분으로 나누면 나타나는 차이

| 현재 그림 그룹 | 왼쪽 목표 표본수·중앙값 mm | 오른쪽 목표 표본수·중앙값 mm |
| --- | ---: | ---: |
| Q1 | 329 · 1.215 | 287 · 6.652 |
| Q2 | 641 · 0.878 | 해당 없음 |
| Q3 | 298 · 1.126 | 226 · 4.320 |
| Q4 | 해당 없음 | 528 · 7.340 |

주 코호트 전체로 합치면 왼쪽1,268개의 중앙값1.023mm, 오른쪽1,041개6.475mm다. 제외 전 timeout도 왼쪽1.048mm·오른쪽7.364mm로 같다. Q1·Q3에는 좌우가 함께 들어가 넓은 분포가 되고, Q2·Q4는 각각 왼쪽·오른쪽 이동을 대표한다. 방향별15도 bin과 시간별 오차/접촉률도 계산했다. [진단 그림 SVG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/direction_accuracy_diagnosis.svg) · [PNG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/direction_accuracy_diagnosis.png).

기존 접촉 막대는 **움직이는 동안**의 접촉 비율이다. Q4가 움직임을 빨리 멈추고 손도 떨어지면 이후 정지 구간은 이 비율의 분모에 들어가지 않는다. 따라서 Q4의92.9%와 낮은 최종 정확도는 모순되지 않는다. 진단 그림의 시간별 접촉률은 각 시각 전체 episode 중 접촉한 비율이며 기존 막대와 분모가 다르다.

## 거리·배치·환경 차이 확인

주 코호트 초기 목표 거리 중앙값은Q1 89.66/Q2 88.62/Q3 90.35/Q4 88.34mm로 유사하다. 목표 거리0–80/80–100/100–140mm bin마다 Q4 중앙값7.73/6.82/6.77mm, Q2 1.07/.87/.78mm로 차이가 남는다. 초기 OBB 중심과 목표를 기준으로 실제 거리를 계산했으므로 bin은 nominal reset 범위와 약간 달라질 수 있다.

각 환경 안에서 Q2와Q4 양쪽 표본이 있는127환경 중126환경(99.21%)에서 Q4 중앙값이 더 컸다. 같은 환경의 두 방향 중앙값 차이의 중앙값은6.437mm다. 128환경 단위 cluster bootstrap2,000회에서 그림 코호트의 Q4−Q2 중앙값 차이95% 구간은5.835–6.939mm다. Q1−Q3 차이 구간은−.155–.340mm로0을 포함한다. 이는 이 checkpoint·seed의 평가 표본에 대한 불확실성이고 여러 학습 seed의 변동을 추정한 것은 아니다.

보조적 기술 회귀(timeout의 log(error_mm+.01), 목표 거리·초기XY·env 고정효과)에서도 Q4/Q2 비율8.11배가 남는다. 관찰 공변량 조정이며 인과 효과 추정으로 해석하지 않는다. 장애물 배치·타겟 회전·접촉 부위 등 전체 episode의 추가 상태는 기존 raw에 없어 완전히 통제한 비교는 아니다.

## 같은 궤적을 재생한 손 접촉 확인

원래128환경·seed42·model37750·첫500step을 같은 설정으로 재생하고 reward 계산 후 읽기 전용으로 EEF, 손가락 gap, 관절/명령, 타겟 대 손30링크의 최종 substep normal force matrix를 기록했다. 최초 sandbox 실행은 Isaac Sim 기본 원격 USD를 읽지 못해 초기화에 실패했다. 필요한 자산 접근이 가능한 권한으로 별도 retry 폴더에 재실행했다. 실패 metadata는 보존했다. retry는46.26초 rollout으로 완료했다.

첫 episode의63,136행에서 초기/목표/현재 위치, 속도, 접촉 이력·순간 접촉, 최종 normal load가 원본과 bitwise 동일하다. 추가 진단 읽기가 궤적을 바꾸지 않았다. [재생 및 접촉 분석](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/hand_replay_analysis.json).

timeout을 마친 첫 episode는Q1 32/Q2 32/Q3 30/Q4 32개다. 이 표본에서 Q4의 최종1초 최소 virtual fingertip−OBB gap 중앙값은23.34mm, Q2는0mm다. gap은 손 전체의 물리 표면 간격이 아니라 기존 virtual fingertip 위치와 OBB 사이의 거리다. 물리 접촉은 별도 force matrix로 확인했다.

각 정책 step 최종 physics substep normal force의 링크별 노름을 .02s 간격으로 합친 하중 누적 표본에서 Q4는약지 링크 `inspire_left_ring_2`가81.29%, Q2는검지 `inspire_left_index_2`39.47%와엄지 `inspire_left_thumb_4`27.06%·`inspire_thumb_force_sensor_3`20.97%가 주를 이룬다. 최종 substep 표본이므로 두 physics substep 전체의 정확한 impulse가 아니고 마찰력은 포함하지 않는다. 링크 이름만으로 pad 앞/뒤 접촉 위치나 tactile 채널의 감지 실패를 확정할 수 없다.

코드상 `sample_initial_eef()`는 목표Y 성분의 반대쪽에 손을 놓지만 손 회전은 바꾸지 않는다. 재생 초기 EEF quaternion 차이는 최대0.0074도다. 손은 선반 앞 +X .28–.30m에 있고 Y 부호만 목표 반대로 바뀌므로 좌우 대칭 손/팔 조건이 아니다. 물리 접촉 부위가 실제로 달라지는 것도 확인했다. [초기 손 위치 코드](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/wrench_refactor_ik.py) · [reset에서 동일 default quaternion 사용](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/wrench_refactor_relative_ik_test.py).

Actor의 target OBB 관측은 초기 snapshot을 현재 EEF frame으로 표현하며 live target pose가 아니다. 촉각·F/T·고유감각에 의존한 추정/보정은 가능하지만 실제 타겟 잔차를 직접 보는 시각 폐루프는 아니다. 따라서 접촉 방식에 따른 미끄러짐/이탈 잔차를 방향마다 다르게 남길 수 있다. 이 연결은 코드와 궤적에 부합하는 기전 해석이며 live pose를 입력한 대조 실험으로 검증한 인과 결론은 아니다. [관측 함수](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/prof_revision.py).

성공 조건3cm가7mm 잔차를 허용하지만 보상이3cm 안에서0이 되는 구조는 아니다. precision sweep의 거리에 대한 보상 민감도는 오히려 근거리에서 최대2배이고 접촉 gate는 남는다. 따라서 단순한3cm dead zone으로 설명하지 않는다. [precision state](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py) · [종료 조건](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/termination_functions/prof_revision.py).

## 재현·검증·후속 범위

계산·CSV·그림·raw 손 진단은 `outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis`에 있다. [전체 계산 요약](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/analysis.json) · [episode별 파생값](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/episode_features.csv) · [좌우 분할](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/hemisphere_cuts.csv).

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/analyze_directions.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/plot_directions.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/replay_hand_diagnostics.py --headless --device cuda:0 --output-dir outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/replay128_hand_retry
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/direction_diagnosis/analyze_hand_replay.py
```

재실행 시 기존 replay output을 덮어쓰지 않으므로 새 output 이름을 사용하고 분석 스크립트의 replay 경로도 맞춘다.

전체1,262,054raw 표본의 episode 길이·최종 오차·수정된 이동/접촉 분자분모를 CSV와 대조하고 원본85개 입력 해시 불변을 확인했다. 그림은PNG를 시각 검사했다. 저장된 현재4패널SVG도 이전SHA256과 일치했다. 환경·학습로그를 변경하지 않았으며 코드 추가는 output 안의 분석 스크립트뿐이다. 초기 손 방향만 바꿔 평가하는 대조 실험, 전체20episode 손 상태 재생, 여러 학습seed, 장애물/회전을 완전히 일치시킨 비교는 미수행이다. 다음 원인 분리에는 동일scene·거리·목표에서 초기 손 자세/접촉 측만 통제하는 비교가 필요하지만 이번에 새 환경이나 학습 변경을 수행하지 않았다.
