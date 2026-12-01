# 2026-12-01 Prof Revision v0_3_4 최신 정책 사분면 평가

**현재 기준은 문서 마지막의45도 회전 정정이다: Q1=12시·Q2=9시·Q3=6시·Q4=3시 중심.** 아래 최초 작업·결과는 변경 전 이력이며, 후속 사용자 지시가 우선한다.

## 요청과 범위

사용자가 `logs/TEMP/2026-12-01/inspire_sweep_prof_revision_v0_3_4`의 최신 체크포인트로 기존 Finger 평가와 유사한 데이터·그림을 요청했다. 후속 답변으로 원점은 **초기 타겟 중심**, 배치는 **Q1=9–12시, Q2=6–9시, Q3=3–6시, Q4=12–3시**로 확정했다. 경계는12·3·6·9시이며 정확한 축은 시계 방향으로 이어지는 구역에 포함한다. Times New Roman 및 참조 그림 수준의 글자 크기를 요청했다.

환경 추가·수정이 아닌 읽기 전용 평가·플롯 작업이다. 대상 등록은 `Inspire-Sweep-Prof-Revision-v0_3_4`, EnvCfg는 `ProfRevisionV0_3_4EnvCfg`, runtime은 `ProfRevisionV0_3_4Env`다. Hard/IK 계열로 대체하지 않았다. 숫자 iteration 내림차순으로 확인한 최신 파일은 `2026-11-27_22-26-08/model_37750.pt`다.

- Workspace 기준 HEAD: `4ad39419c27b921472343cdac6324931441d52c5`.
- 문서 저장소 기준 HEAD: `8c4c20e0d0fc9ad357b03c744804bc13cd040ecb`.
- 시작 작업트리에는 IsaacLab 내부 사용자 미추적 변경이 있었다. 보존했다.
- 원본 checkpoint SHA256: `6648fa9d0934cb2c6cf8e8f314ee6fc085ecf0995072fc25d2934cb83eadeae0`.

## 변경 전후와 영향

| 대상 | 변경 전 | 변경 후·이유 | 영향 |
| --- | --- | --- | --- |
| `runtime/sweep_evaluation.py` | Simple/Finger와 과거 Prof의 접촉·root 위치만 지원 | Prof Revision 명시적 어댑터 추가. 기존 `_obb_live_pos_w`, `_stabilize_state.contact_recognized`, `_stabilize_contacts`를 읽음 | 평가기를 실행할 때만 hook 설치. 학습·play runtime 코드와 설정은 불변 |
| `scripts/collect_sweep_results.py` | 고정 buffer 및 root 위치 metadata | 선택적 PhysX buffer 크기 CLI와 Prof Revision OBB/접촉 의미 metadata | 기본 CLI 동작 유지. 이번 실행에서만 buffer 지정 |
| `scripts/plot_prof_revision_quadrants.py` | 없음 | 초기 타겟 기준 시계4분할·출판용 그림·CSV 생성 | 기존 Finger 플롯 기본 동작 유지 |
| `tests/test_sweep_evaluation.py` | 기존30개 검사 | 원점 이동·시계축·경계·비정상 방향10개 검사 추가 | 총40개 검사 통과 |

기존 Contact 어댑터의 수식은 `_legacy_contact`로 동일하게 분리했다. Prof Revision에서는 접촉 상태나 reward 함수를 재호출하지 않고 reward 계산 직후·자동 reset 이전의 이미 계산된 buffer를 복사한다. 초기/최종 위치는 native 성공 판정과 같은, 초기 관측에서 얻은 가시 OBB의 추적 중심이다. 속력은 기존 타겟 COM의3D 선속도다.

Prof Revision 접촉은 각 물리 substep의 normal load≥0.01N 중 하나라도 유효접촉이고 정책 step의 모든 substep이 유효할 때 그 정책 step을 접촉으로 적립한다. 최근3개 정책 step 중2개 이상이면 인정한다. 과거 Finger의 EEF 높이 gate를 추가하지 않았다. 물체3D속력≥0.001m/s인 구간에서 인정 step 수/움직임 step 수를 합산한다. 양의 보상을 접촉으로 간주하지 않는다.

## 실행과 설정 대조

128환경×각20개 완료 episode, seed42, 정책 dt0.02초, 물리 dt0.01초, horizon500step=10초다. 조기 실패도 quota에 포함하며 방향별 재추출은 없다. 출력은 [평가 폴더](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42)다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe src/inspire_sweep_baseline/scripts/collect_sweep_results.py --task Inspire-Sweep-Prof-Revision-v0_3_4 --checkpoint logs/TEMP/2026-12-01/inspire_sweep_prof_revision_v0_3_4/2026-11-27_22-26-08/model_37750.pt --num_envs 128 --episodes-per-env 20 --headless --gpu-found-lost-pairs-capacity 2097152 --output-dir outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42
```

최초 제한 환경의4환경 smoke는 기본 바닥 USD의 네트워크 로드에서 실패했다. 같은 자산을 사용하는 권한 확장 재실행은4환경×10step을 통과했다. 실패 기록과 성공한 smoke 기록은 outputs에 보존했다. 기본 Isaac Sim 5.1 Windows D3D12 호환 처리를 그대로 사용했다.

저장된 학습 `params/env.yaml`과 실제 평가 `env.yaml`의 전체 leaf 대조에서 차이는4개뿐이다: `log_dir`, `scene.num_envs`(2048→128), `scene.robot.spawn.usd_path`(Linux→동일 자산의 Windows 경로), `gpu_found_lost_aggregate_pairs_capacity`(2^25→2^21). Reward·Observation·Action·Command·Event/reset·Termination·Curriculum 구성 및 수치는 동일하다. [실제 대조](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/training_config_comparison.json).

## 그림·통계 계약

- 위쪽은 선반−X=12시, 오른쪽은 선반+Y=3시. 초기 OBB 중심→목표 벡터로 Q를 배정한다. Scatter는 같은 방향으로 가로+Y오차·세로−X오차를 그린다.
- Times New Roman 실제 파일 `C:/Windows/Fonts/times.ttf`. 독립 그림 및 종합 그림 큰 패널16pt, 종합 그림 작은 패널11pt. PNG220dpi와 폰트를 포함한 vector PDF를 저장한다.
- 목표 중심 scatter는 timeout별 Q에서200개까지 균등 무작위 비복원 추출(seed42), alpha0.65, ±5cm, 목표반경3cm다. 창 밖 표본 수·선택 episode ID를 metadata/CSV에 남긴다. 전체 timeout scatter도 별도로 저장한다.
- 주 박스플롯은 이전 그림과 같은 pooled upper Tukey fence(Q3+1.5IQR) 초과 오차를 제외한다. 상자25–75%, 중앙값선, 평균마름모, 실제 최소–최대 수염이다. **원본 전체 timeout 오차의 박스플롯·통계도 별도 보존**하며 성공률·접촉률·scatter에는 이상치 제외를 적용하지 않는다.
- Timeout 통계는 horizon 도달과 time_out이 모두 참인 episode다. 동시 물리 실패도 포함하므로 native 성공률과 별도다. Native 성공률은 전체 완료 episode를 분모로 실제 success term을 센다.
- 종합 그림 좌상단은 방향 분할을 설명하는 도식이며 실제 scene 촬영 또는 OBB 중심에 대한 목표 가능 영역의 정확한 재구성이 아니다. 실제 생성 목표 분포는 별도 그림으로 저장한다.

## 최초 결과 — 회전 전 이력

2026-12-01 **18:02:00–18:16:53 KST**, 약14분53초에 수집을 마쳤다. 정책10,000step, **2,560개 완료 episode**, timeout2,517개·조기 종료43개, 원시1,262,054행/79개NPZ다. 모든 환경이20개 quota를 채웠으며 부분 episode는0개다.

| 초기 타겟 기준 방향 | 완료 N | Timeout N | Native 성공률 | Timeout 오차 중앙값 cm | Timeout 오차 평균 cm | Moving Contact |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 전체 | 2,560 | 2,517 | 93.59% | 0.1781 | 0.7295 | 59.17% |
| Q1,9–12시 | 689 | 686 | 97.97% | 0.1033 | 0.2652 | 93.25% |
| Q2,6–9시 | 632 | 628 | 95.09% | 0.1076 | 0.4423 | 91.14% |
| Q3,3–6시 | 620 | 591 | 84.35% | 0.6680 | 1.3080 | 16.50% |
| Q4,12–3시 | 619 | 612 | 96.45% | 0.7917 | 0.9861 | 11.40% |

위 표는 이상치를 제외하지 않았다. Native 성공2,396/2,560, timeout3cm 이내2,396/2,517=95.19%다. Timeout 최대 오차는27.1865cm다. Moving Contact는653,074/1,103,736step이다. Q3·Q4의 낮은 접촉 비율 원인이나 특정 신체 부위 사용을 이번 평가만으로 단정하지 않는다.

주 박스플롯은 pooled Q1=0.098594cm, Q3=0.759849cm, 상단 fence=1.751732cm를 사용해208/2,517개를 제외한2,309개다. 개별 retained N은Q1 670/Q2 598/Q3 494/Q4 547이며 중앙값은각0.1006/0.1032/0.5655/0.7247cm다. Scatter는Q당200개, 총800개를 **이상치 제외 없이** 추출했고 ±5cm 창 밖은Q1 1/Q2 4/Q3 13/Q4 1개다.

- [종합 PNG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/evaluation_overview.png) · [종합 PDF](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/evaluation_overview.pdf).
- [이상치 제외 없는 박스플롯](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/error_boxplot_full.png) · [전체 timeout scatter](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/timeout_scatter_full.png).
- [사분면별 원본 통계](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/quadrant_summary.csv) · [episode CSV](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/episodes_with_quadrants.csv) · [그림 metadata](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/figure_metadata.json).

## 최종 검증·인계

기존30개 회귀 및 추가10개 시계 방향 경계 검사를 합쳐 **40개 통과**했다. 최초 pytest의 기존 Temp/cache 접근 오류는 workspace outputs에 새 basetemp/cache를 지정해 해결했다. 재현 명령은 다음과 같다. 평가 output은 기존 폴더를 덮어쓰지 않으므로 재수집에는 새 경로를 사용한다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -m pytest src/inspire_sweep_baseline/tests/test_sweep_evaluation.py -q --basetemp outputs/sweep_evaluation/pytest_20261201_final -o cache_dir=outputs/sweep_evaluation/pytest_cache_20261201
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe src/inspire_sweep_baseline/scripts/extract_sweep_results.py --input-dir outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe src/inspire_sweep_baseline/scripts/plot_prof_revision_quadrants.py --input-dir outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/verify_evaluation.py
```

[독립 raw 대조](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/validation.json)는1,262,054행 전체를 검사했다. 접촉2-of-3 이력·순간접촉·native success·초기위치/목표 고정·step 누락/중복·비정상 위치/속력·episode CSV 불일치가 모두0건이다. 추출 XY 거리와 native 거리의 최대 차이는0m다. Q 분류는 삼각함수 플롯 코드와 독립적인 부호 판정으로 재대조했다. 접촉 분자/분모, native 성공 수, 원본 중앙값, 제외 목록, 박스의 모든 통계, scatter의800개 고유 timeout 표본을 검증했다.

최종 checkpoint 해시는 동일하며 평가 시작 후329개 패키지 Python 파일 해시가 모두 유지됐다. [소스 manifest](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/source_manifest.json)와 수집·추출·플롯·회귀검사 source snapshot을 output에 보존했다. 전체 실행 로그에서 Error/overflow/buffer 부족 메시지는 검출되지 않았다.

최종8종 PNG 및 PDF 렌더링을 확인했다. Poppler `pdffonts`로 TimesNewRomanPSMT와 TimesNewRomanPS-BoldMT가 embedding/subset/Unicode 모두yes임을 확인했다. 종합 그림은Poppler,8종 PDF contact sheet는PyMuPDF로 렌더링해 검사했다. 전체 오차 박스의 범례가Q1의 긴 최대 수염과 겹친 문제를 우상단 배치로 수정한 뒤 해당 PDF를 재렌더링했고 수치 대조도 재통과했다.

설정 최종 대조는YAML scalar 값뿐 아니라 callable/object tag도 포함한9,686개 node 항목을 비교해 차이4개를 재확인했다. 변경Markdown3개 수식 검사·상대/외부 링크275개 검사 오류0건 및 코드/문서 저장소의 `git diff --check`를 통과했다.

환경 등록·EnvCfg·runtime·PPO·Scene·Manager·학습 코드에는 변경이 없다. 실제 설정 차이는 앞 절의4개만이며 모든 요청한 표시 변경이 사분면 원점/경계·폰트/크기·도식/그림에 대응한다. 학습 실행·checkpoint 저장·학습 로그 정리는 수행하지 않았다. 단일 checkpoint·seed이며 다중 seed 일반화, 실제 로봇, 다른 OS와의 궤적 동등성, hook 없는 native 실행과의 전체 궤적 일치 검사는 범위 밖이다. 접촉률을 과거 Finger와 비교할 때는 접촉 수식과 추적 위치 정의가 다름에 주의한다.

## 후속 정정 — Q1을12시 중심으로45도 회전

사용자가 “12시가Q1이 되는 구조, 기존 대비45도 회전”이라고 정정했다. 최초에는 cardinal 방향을 구역 경계로 해석했으나, 현재는 cardinal 방향을 구역 중심으로 사용한다. 기존 Q 번호의 순서를 보존해 **Q1=12시, Q2=9시, Q3=6시, Q4=3시 중심**이다. 초기 타겟 OBB 중심과 선반 축 정의는 유지한다.

| 그룹 | 현재 구역 | 현재 중심 |
| --- | --- | --- |
| Q1 | 10:30–1:30,12시를지남 | 12시 |
| Q2 | 7:30–10:30 | 9시 |
| Q3 | 4:30–7:30 | 6시 |
| Q4 | 1:30–4:30 | 3시 |

정확한 대각 경계는 시계 방향으로 이어지는 구역에 포함한다:1:30→Q4,4:30→Q3,7:30→Q2,10:30→Q1. 플롯 분류는 clockwise angle+45도 후90도 bin을 사용하고 독립 검증은 절대값/대각 부등식으로 계산했다. `plot_prof_revision_quadrants.py`의 분류·도식 wedge/라벨·metadata, 회귀검사의 중심/경계 사례, output의 독립 검증 분류를 변경했다. 원본85개 입력의SHA256을 고정하고 기존2,560episode를 재집계했다. 시뮬레이션 재수집은 필요하지 않았으며 환경·정책·raw·episode 추출 결과는 그대로다.

기존8종 PNG/PDF·CSV·그림 metadata와 검증 결과 및 기존 플롯/검증 코드는 [회전 전 보존 폴더](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/plot_history/before_cardinal_centers_20261201)에 복사했다. 위 최초 결과의 그룹별 수치는 이 폴더에 대응하며, 공통 `analysis/publication` 링크는 아래 최신 결과로 갱신됐다.

### 회전 후 최종 결과

| 중심 방향 | 완료 N | Timeout N | Native 성공률 | Timeout 오차 중앙값 cm | Timeout 오차 평균 cm | Moving Contact |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 전체 | 2,560 | 2,517 | 93.59% | 0.1781 | 0.7295 | 59.17% |
| Q1,12시 | 656 | 650 | 97.71% | 0.1865 | 0.5655 | 58.42% |
| Q2,9시 | 660 | 659 | 97.73% | 0.0906 | 0.2503 | 92.62% |
| Q3,6시 | 631 | 611 | 86.37% | 0.1926 | 1.0386 | 61.04% |
| Q4,3시 | 613 | 597 | 92.17% | 0.8036 | 1.1208 | 11.58% |

위 표는 이상치 제외 전 모집단이다.1,292/2,560episode의 그룹이 변경됐다. 전체 집계·상단Tukey 임계값1.751732cm·제외208개는 동일하다. 주 박스플롯 retained N은Q1 616/Q2 641/Q3 524/Q4 528, 중앙값cm는0.1731/0.0878/0.1678/0.7340이다. Scatter는 새 그룹에서 각200개를 재추출(seed42)했고,±5cm 창 밖은Q1 1/Q2 4/Q3 14/Q4 5개다.

- [수정된 종합 PNG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/evaluation_overview.png) · [수정된 종합 PDF](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/evaluation_overview.pdf).
- [수정된 사분면 통계 CSV](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/quadrant_summary.csv) · [재분류·입력 해시 대조](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/replot_validation.json).

### 후속 검증

원시·추출85개 입력 해시 변경0개. 원시1,262,054행 전체에 대해 변경된 사분면·접촉 이력·native 성공·오차·분자/분모·박스 통계·제외 목록·800개 고유 timeout scatter 표본을 다시 대조해 불일치0건이다. 변경한 경계/중심 사례17개와 기존30개 회귀, 합계 **47개 통과**했다. Times New Roman/글자크기·필터·다른 시각화 설정을 유지했고8종 PNG/PDF를 재생성했다. 새 종합 PDF의Poppler 렌더링 및8종 PDF의PyMuPDF contact sheet로 Q1이12시에 오는 도식과 전체 레이아웃을 확인했다. 폰트 embedding/subset/Unicode도 재확인했다. 단일seed 일반화 등 기존 미검증 범위는 동일하다.

## 후속 — SVG 저장

사용자의 SVG 저장 요청으로 `plot_prof_revision_quadrants.py`의 저장 확장자를PNG/PDF에서PNG/PDF/SVG로 추가했다. 현재45도 회전 기준의8종 그림을 동일 `analysis/publication` 폴더에 저장했다. Times New Roman 외형을 유지하도록 `svg.fonttype='path'`로 글자를 벡터 윤곽선으로 저장했으며 글자 크기·색상·통계·필터는 유지했다. 텍스트는 윤곽선으로 표현되어 문자가 아닌 path로 편집된다.

[종합 SVG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/evaluation_overview.svg) · [박스플롯 SVG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/error_boxplot.svg) · [Scatter SVG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/timeout_scatter_zoom.svg) · [접촉 비율 SVG](../../../../outputs/sweep_evaluation/prof_revision_v0_3_4_37750_seed42/analysis/publication/moving_contact_ratio.svg).

8개 SVG를XML로 파싱해 SVG root·벡터 path의 존재와 raster image 요소0개를 확인했다. PyMuPDF의SVG 렌더링에서 clip/dash가 적용되지 않는 표시 한계를 발견해 원본SVG는 유지하고 Edge headless로 실제 브라우저 렌더링을 확인했다. 브라우저에서는 산점도의 clip·점선 원·분할 방향·폰트 외형·레이아웃이 정상이다. 검증 스크린샷은 workspace의 `output/playwright/svg-check.png`에 저장했다. 원시·추출85개 입력 해시는 모두 동일하며 평가 수집·환경·학습로그에 변경이 없다. source snapshot도 갱신했다. 수치 로직 변경이 없는 형식 추가이므로 회귀검사를 새로 추가하지 않았다.

## 후속 — 패널 아래 (a)–(d) 표기

사용자의 요청에 따라 종합 그림의 각 패널 아래에 설명 없이 `(a)`, `(b)`, `(c)`, `(d)`를 추가했다. 순서는 사분면 도식·scatter·접촉 비율·박스플롯이다. `plot_prof_revision_quadrants.py`의 종합 그림만 표기용 행을 추가하고 높이를7.2→7.8inch로 늘려 축 라벨과 겹치지 않게 했다. 표기는Times New Roman16pt이며 하단(b)/(c)/(d)의 기준선을 맞췄다. 독립 그림·통계·분류·필터는 유지했다.

종합 PNG/PDF/SVG를 갱신하고 PDF의 각 표기가 정확히1개씩 존재함을 확인했다. Poppler 렌더링으로 네 표기의 위치와 잘림/겹침 없음을 확인했고 SVG XML도 정상이다. 원시·추출85개 입력 해시 불변 및 source snapshot 갱신을 확인했다. 시각적 표기만 추가한 작업으로 별도 회귀검사를 추가하지 않았다.
