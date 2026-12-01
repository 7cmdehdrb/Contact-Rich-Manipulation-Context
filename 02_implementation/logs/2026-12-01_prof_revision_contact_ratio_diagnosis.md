# 2026-12-01 Prof Revision 접촉 유지 비율 진단

## 요청과 결론

사용자가 model37750 평가 그림의 낮은 접촉 유지 비율이 육안 관찰과 다르다고 지적하고 실제 확인을 요청했다. [기존 평가·분류·그림](2026-12-01_prof_revision_v0_3_4_quadrant_evaluation.md)의 원시1,262,054행을 분석하고 같은128환경의 첫500step을 카메라와 함께 재생했다.

주원인은 **순간 COM 속력≥0.001m/s를 실제 이동 구간으로 해석한 분모**다. 거의 정지한 타겟에서도 순간 속력1–5mm/s가 기록돼 비접촉 정지 시간을 움직임으로 세었다. 기존 집계 산술·접촉2-of-3 복사 오류는 발견되지 않았다. 추적점의 실제 위치 변화량/0.02초로 동일1mm/s 경계를 적용하면 전체98.13%,Q4 92.85%다. 이 수치는 기존 지표와 움직임 정의가 다르며, 원래 COM의 순간 속력과 추적 가시 OBB 중심의 시간 평균 이동 속력이라는 차이를 구분해야 한다.

기존 `analysis/publication` 그림·CSV·평가 코드와 학습 환경은 변경하지 않았다. 새로운 정의의 검증용 비교 자료는 별도 [진단 폴더](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis)에 저장했다. 기존59.17%·Q4 11.58%를 “실제로 물체를 이동시키는 동안의 접촉 비율”로 인용하는 것은 부적절하다. 접촉률 정의를 바꾼 최종 출판용 그림의 교체는 이번 진단 범위에서 수행하지 않았다.

## 기준·보존

- 대상은 `Inspire-Sweep-Prof-Revision-v0_3_4`, 지정TEMP의 `2026-11-27_22-26-08/model_37750.pt`,seed42다. Hard/IK 계열이 아니다.
- 기준 Workspace HEAD는 `4ad39419c27b921472343cdac6324931441d52c5`, 문서HEAD는 `8c4c20e0d0fc9ad357b03c744804bc13cd040ecb`다. 이전 평가·SVG·패널 표기 작업의 미커밋 수정과 IsaacLab 사용자 변경을 보존했다.
- 원시79개NPZ 및 metadata·환경/agent 설정·episode/timeout CSV·summary를 포함한 기존85개 입력의SHA256이 모두 동일하다.
- 새 파일은 output의 `contact_diagnosis` 아래 읽기 전용 진단·재현·그림 스크립트와 산출물이다. 환경 등록·EnvCfg·runtime·PPO·Manager·보상·학습로그에 변경이 없다.

## 재현 루프와 가설 점검

다음 명령은 기존 원시 데이터만 읽고 약1초에 재현된다. 기존 CSV의 분자·분모와 원시 재집계를 비교하고, 같은 episode 안의 연속 위치 차분을 계산한다. episode 첫 step은 초기 snapshot을 사용하므로 reset 점프가 움직임으로 들어가지 않는다. env15/episode0의5–10초 구간에서 위치 범위<0.1mm·기존 움직임>150step·접촉0을 assertion으로 고정해 육안 불일치의 구체적 사례를 검증한다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/audit_contact_ratio.py
```

가설은 미세한 순간 속도의 분모 영향, 목표 도달 후 정지 시간의 영향, 센서 누락/유효성, 접촉 이력/집계 오류 순서로 점검했다.

| 가설 | 예측 | 확인 |
| --- | --- | --- |
| 순간 속력이 정지 시간을 움직임으로 포함 | 실제 위치 변화로 움직임을 분류하면 비율 상승 | 전체59.17→98.13%,Q4 11.58→92.85% |
| 목표 도달 후 구간만 문제 | 도달 전에는 낮은 비율이 사라짐 | 도달 전도 초기 접근/정지의 순간속도 영향을 받음. 단순 목표 gate 변경은 해결책이 아님 |
| 센서 invalid/순간 접촉 누락 | invalid가 많거나 센서 matrix에는 하중이 있으나 판정0 | 원시 유효성100%,대표재생 matrix≥.01N/instant 불일치0 |
| 2-of-3 이력/집계 오류 | 순간 접촉과 인정률이 크게 다르거나 재집계 불일치 | 전체 순간59.42/인정59.17%,Q4 순간11.78/인정11.58%;기존 분자·분모 정확히 일치 |

진단 중 최초 정지 사례의 범위를2–10초로 둔 assertion은 분리 구간의 각 범위와 전체 범위를 혼동해 실패했다. 명시적으로 검사한5–10초 구간으로 수정했다. 이는 구현 결함 재현 테스트가 아니라 실제 측정값의 범위를 확인하는 진단 assertion이며, 임계값을 바꿔 성능 수치를 맞춘 작업이 아니다.

## 전체 원시 데이터 결과

접촉 인정은 native 상태의 최근3개 정책 step 중2개 이상 접촉을 그대로 사용한다. 움직임의 경계도1mm/s를 유지한다. 접촉률은 모든 완료 episode의 step을 합산하며 조기 실패도 포함한다. 이상치 제외는 없다.

| 그룹·중심 | 기존 순간 COM 속력 기준 | 실제 추적점 위치 차분 기준 |
| --- | ---: | ---: |
| 전체 | 59.1694% | 98.1268% |
| Q1,12시 | 58.4184% | 98.4299% |
| Q2,9시 | 92.6176% | 98.8700% |
| Q3,6시 | 61.0358% | 97.5615% |
| Q4,3시 | 11.5787% | 92.8537% |

기존 전체653,074/1,103,736step, 위치 차분397,502/405,090step이다. 기존 움직임 중701,438step(63.55%)은 위치 차분 속력이1mm/s 미만이었다. Q4에서는210,427/230,604step(91.25%)이 이 조건이다. 같은 순간 COM 속력을 유지하고5mm/s 이상만 본 별도 민감도 점검은 전체98.29%,10mm/s 이상은97.77%다. 원인 해석이 특정 차분 방식만의 결과는 아니다.

[비교 CSV](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/metric_comparison.csv) · [전체 진단 JSON](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/audit_summary.json) · [비교 SVG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/contact_metric_comparison.svg).

## 실제 재생·대표 사례

128환경·seed42·같은checkpoint·원래정책/관측노이즈/보상/종료/reset을 유지하고 첫500step을 다시 실행했다. 원래 평가와 같은 PhysX buffer2^21을 사용했고 camera resolution만960×720으로 지정했다. 원본 probe와 reward 계산 뒤의 읽기 전용 진단을 사용했으며 물리 state를 쓰거나 reward/observation을 재실행하지 않았다. 대표 env15를25fps의10초 영상으로 저장했다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/replay_contact_check.py --headless --enable_cameras --device cuda:0 --view-env 15 --output-dir outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/replay128_seed42_retry
```

처음 실행은 output 위치의 스크립트에서 로컬 패키지 검색 경로가 빠져 실패했다. 패키지 root를sys.path에 추가한 뒤 새 output 폴더로 재시도해 완료했다. 최초 실패 metadata도 보존했다. 실행 폴더를 덮어쓰지 않으므로 다시 실행할 때는 새 이름을 사용한다.

첫 에피소드의 **63,136행 전체**에서 초기위치·목표·현재위치·속도·순간/이력접촉·최종 normal load가 기존 raw와 **bitwise 동일**했다. 카메라·추가 읽기로 기존 궤적이 바뀌지 않았음을 확인했다. 대표 env15에서 독립 normal force matrix에 .01N 이상 하중이 있는데 순간접촉0인 표본은0개다. [재생 대조 결과](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/replay128_seed42_retry/replay_comparison.json).

env15/episode0은 약1.0–1.4초에 약8cm를 밀고 이후 거의 정지한다.5–10초의 위치 범위는X0.02289/Y0.07939/Z0.00203mm이며, 순간 속력 중앙값1.7277mm/s·위치차분 속력 중앙값0.1453mm/s다. 이250step 중 기존 정의는194step을 움직임으로 세었고 접촉은0이다. 이 episode 전체는 기존21/405=5.19%, 위치 변화 기준22/24=91.67%다. 영상 표본에서도 밀기 후 타겟이 제자리에 머무르는 것을 확인했다. 손이 물체 가까이에 보이는 것과 .01N 이상 물리 접촉 하중이 발생하는 것은 별도다.

[동일 재생 영상](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/replay128_seed42_retry/env15_contact_check.mp4) · [시간축 비교 PNG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/env15_contact_timeline.png) · [영상 표본](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/replay128_seed42_retry/visual_contact_check.png).

## 검증 범위와 인계

원시 전수 재집계·episode 경계 처리·기존 집계 대조·85개 입력 해시·동일128환경 첫 episode 재생 대조를 수행했다. 비교 그림·시간축 그림은Times New Roman으로PNG/SVG/PDF 저장 후 시각 검사를 마쳤다. 영상은 대표 env15의 표본 시점을 시각 확인했고, 모든2560episode의 영상을 검사한 것은 아니다. 모든 방향에서 센서 geometry가 완벽하다는 검증이나 PhysX 순간 속력과 시간 평균 위치 변화가 다른 내부 solver 원인의 분석까지 수행하지 않았다.

이번 작업은 기존 지표가 사용자 관찰과 어긋나는 원인을 확인하는 진단이다. 환경·학습·기존 출판 산출물은 보존했다. 향후 실제 이동 중 접촉률을 표시하려면 움직임 판정을 동일 episode 내 추적점 위치 차분으로 명시하고 기존 결과와 정의 변경을 함께 기록해야 한다.

## 후속 요청: 위치 차분 기준 4패널 SVG 재출력

사용자가 진단에서 확인한 접촉 유지 기준으로 4개 그림을 합친 SVG 재출력을 요청했다. `plot_prof_revision_quadrants.py`에 명시적 `--contact-speed-source position-delta` 옵션을 추가했다. 기본 옵션은 기존 native velocity이며, 이번 출판 산출물에는 위치 차분 옵션을 적용했다. 동일 episode의 추적 OBB 중심 3D 위치 차분을 control dt .02s로 나눈 속력이 .001m/s 이상이면 움직임으로 센다. 첫 step은 해당 episode 초기 위치를 사용하고 연속 step과 episode 길이를 검사한다. 접촉 인식 자체와 전체 2,560episode 코호트는 동일하다.

막대는 Q1 98.4%, Q2 98.9%, Q3 97.6%, Q4 92.9%로 바뀌었다. 전체 값은 397,502/405,090=98.1268%다. Q1=12/Q2=9/Q3=6/Q4=3시 중심, Times New Roman16pt·작은 패널11pt, (a)~(d) 배치를 유지했다. 해당 옵션으로 파생 episode CSV의 이동·접촉 집계를 함께 갱신하고 기존 값은 `native_velocity_` 접두 필드에 보존했다. 원본 analysis CSV와 raw는 변경하지 않았다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe src/inspire_sweep_baseline/scripts/plot_prof_revision_quadrants.py --input-dir outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis --contact-speed-source position-delta
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/audit_contact_ratio.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/contact_diagnosis/validate_position_delta_publication.py
```

[현재 4패널 SVG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/evaluation_overview.svg) · [PNG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/evaluation_overview.png) · [정의 metadata](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/figure_metadata.json) · [새 검증 결과](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/position_delta_validation.json).

변경 전 publication 전체와 기존 validation.json은 [백업 폴더](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/plot_history/before_position_delta_contact_20261201)에 보존했다. 기존 analysis/validation.json은 과거 native velocity 집계 검증 기록이며 새 결과의 검증은 position_delta_validation.json이다. 진단 스크립트의 기존 집계 대조는 원본 episodes.csv를 참조하도록 바꿔 새 publication에서도 재실행 가능하게 했다.

원시 전수 진단을 다시 실행하고 새 집계의 방향별 분모·분자가 독립 진단과 정확히 일치함을 확인했다. 원본85개 입력 해시, 전체 episode의 비접촉 필드, native 값 보존, 오차 box 통계, 산점도 표본·위치·방향이 이전과 동일하다. SVG XML과4개 패널 문자·4개 비율 표기, Times New Roman 설정을 검사했으며 PDF를 Poppler로 렌더링해 4패널 배치와 글자 겹침을 시각 검사했다. 환경·정책 재실행 없이 저장된 raw의 재집계·그림 생성만 수행했다.
