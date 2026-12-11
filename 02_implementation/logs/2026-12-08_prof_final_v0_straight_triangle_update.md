# 미학습 물체: 비틀린 삼각 기둥을 직선 삼각 기둥으로 교체

## 요청과 전후 차이

사용자 요청으로 비틀린 삼각 기둥을 일반 삼각 기둥으로 교체하고 데이터와 영상을 재생성한다. [기존 4,000개 평가](2026-12-08_prof_final_v0_unseen_shapes_evaluation.md)와 [20환경 영상](2026-12-08_prof_final_v0_unseen_shapes_recordings.md)은 보존한다. 새 평가 도구/데이터는 `outputs/prof_final_v0_generalization_straight_4000/`, 녹화 도구는 `outputs/prof_final_v0_generalization_straight_videos/`에 둔다. 활성 패키지·학습 로그·기존 원자료는 수정하지 않는다.

기존 `twisted_triangle`은 높이에 따라 총 45도 회전하는 24개의 convex 조각이었다. 새 `triangular_prism`은 위아래 XY 꼭짓점이 일치하는 6정점·8삼각형의 닫힌 메시이며 단일 convexHull이다. 원래 외접 반지름 3cm·높이 13cm와 기존 정규화 `fit_scale(..., .9)` 및 추가 배율 0.9–1.5를 유지한다. 정규화 배율은 기존과 같은 1.246153846이고 기준 외곽 크기는 약 5.608×6.475×16.2cm다. 비틀림 제거로 XY 외접 크기는 자연스럽게 감소한다. 질량·마찰·관측·정책·행동·보상·종료·장애물/목표/손 배치 알고리즘은 유지한다.

기존 Final-v0 model12850으로 새 삼각 기둥 1,000환경을 seed 8914(이전 삼각 기둥과 동일)로 재평가한다. 물체 기하가 달라 native 초기 배치의 유효성·재시도 결과도 달라질 수 있으므로 동일 seed를 완전히 짝지어진 장면이라고 해석하지 않는다. 주전자·세정제·L자 각 1,000개 결과는 해시를 보존해 재사용하고, 새 삼각 기둥과 합쳐 전체 4,000개 통계를 다시 계산한다. 재사용 원본 경로와 해시는 `reuse_manifest.json`에 명시한다.

영상은 seed 8217의 새 혼합 20환경(종류당5)을 같은 카메라·10초/장면·25fps·1280×720로 다시 실행한다. high/top 각200초이며 텍스트/합성 없이 저장한다. 성공·실패를 선별하지 않고 native 조기 종료가 있으면 그 자세를 슬롯 끝까지 유지한다. 세 종류의 기존 통계를 재사용하는 것과 달리 영상은 20환경 전체를 재실행한다.

## 실행

```powershell
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u outputs/prof_final_v0_generalization_straight_4000/run.py
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_v0_generalization_straight_4000/analyze.py
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_v0_generalization_straight_4000/verify.py
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u outputs/prof_final_v0_generalization_straight_videos/run.py
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_v0_generalization_straight_videos/verify.py
```

새 삼각 기둥 평가와 전체 통계 재계산·독립 검증을 완료했다. 생성 시 닫힌 메시·양의 부피·위아래 단면 일치·기준 높이16.2cm를 검사했다. 원래 정책/환경의 변경이나 실제 로봇 일반화 검증은 수행하지 않는다.

## 데이터 결과

| 타겟 | 에피소드 | 성공 | 성공률 | 평균 cm | 중앙값 cm | 모집단 분산 cm² | P90 cm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 주전자(재사용) | 1,000 | 447 | 44.7% | 3.820594 | 2.871247 | 7.319839 | 7.995289 |
| 세정제(재사용) | 1,000 | 728 | 72.8% | 2.240783 | 1.623402 | 3.522675 | 4.918162 |
| L자(재사용) | 1,000 | 595 | 59.5% | 2.994035 | 2.426473 | 4.536401 | 5.880801 |
| 직선 삼각 기둥(재실행) | 1,000 | 623 | 62.3% | 2.712917 | 2.224190 | 3.966304 | 5.395870 |
| 전체 | 4,000 | 2,393 | 59.825% | 2.942082 | 2.230569 | 5.166010 | 6.371958 |

오차는 실패를 포함한 전체 종료 직전 tracked point–goal XY 거리이며 기존 성공3cm 조건을 유지한다. 직선 삼각 기둥의 timeout은 823회, 조기 종료177회다. 성공만623개의 평균1.672037cm·중앙값1.692183cm·분산0.540299cm²·P90 2.648851cm다. 전체 timeout은3,490회다.

새 삼각 기둥의 장애물 전도 실패는5/1,000=0.5%, 장애물 최대 기울기57.382830도, 최대 XY 변위14.348868cm, 장애물별 peak XY 변위 평균0.081886cm다. 전체는 전도8/4,000=0.2%, 최대 기울기57.476677도, 최대 변위16.103423cm, 장애물별 peak 변위 평균0.078646cm다. 정의와 집계 방식은 이전 평가와 동일하며 성공만/timeout만·Q1/Q3·추가 장애물 변위 통계도 함께 저장했다.

이전 비틀린 삼각 기둥의 성공326/1,000·오차 평균4.727323cm와 비교하여 직선 삼각 기둥은623/1,000·2.712917cm였다. 비틀림 제거와 함께 충돌 조각 수 및 외접 크기·관성도 달라지므로 비틀림만의 독립적인 인과 효과를 입증하지 않는다.

- [갱신 요약 CSV](../../../../outputs/prof_final_v0_generalization_straight_4000/summary.csv).
- [갱신 상세 JSON](../../../../outputs/prof_final_v0_generalization_straight_4000/summary.json).
- [갱신 4,000행 원자료](../../../../outputs/prof_final_v0_generalization_straight_4000/episodes.csv).
- [재사용 원본 명세](../../../../outputs/prof_final_v0_generalization_straight_4000/reuse_manifest.json).
- [독립 검증 결과](../../../../outputs/prof_final_v0_generalization_straight_4000/verification.json).

`verify.py`가 독립 통계 재계산, 실제 질량·마찰·배율, 종료 좌표–오차, 원래 Manager 설정, 소스590개·체크포인트·자산 해시, 재사용3개 원본과 복사본 JSON 해시, 새 삼각 기둥의 6정점/8삼각형·닫힌 형상·위아래 XY 일치를 검증했다. 평가 드라이버 약183초는 재사용3개 확인과 새1,000환경 실행만의 시간이다.

## 재생성 영상과 최종 검증

한 시뮬레이터에서20환경을 병렬 실행한 뒤 두 카메라 영상 생성을 완료했다. 실행·렌더링 구간은 약235초이며 AppLauncher 초기화는 제외한다. 각 영상은200.0초·5,000프레임·1280×720·25fps이고 텍스트/화면 합성을 넣지 않았다.

- [High view](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/unseen_shapes_straight_20_model12850/high_view.mp4): 23,303,293 bytes.
- [Top-down view](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/unseen_shapes_straight_20_model12850/top_down_view.mp4): 21,208,920 bytes.
- [장면별 명세](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/unseen_shapes_straight_20_model12850/clips.csv).
- [전체 영상 검증](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/unseen_shapes_straight_20_model12850/verification.json).

순서는 주전자0–50초, 세정제50–100초, L자100–150초, 일반 삼각 기둥150–200초이며 종류별5개 장면이다. 13번(L자)은108step=2.16초, 17번(삼각)은26step=0.52초에 native 종료되어 해당 자세를10초 슬롯 끝까지 유지했다. 20개를 모두 새로 실행했으므로 이전 녹화의 세 종류와 정확히 동일한 결과를 재사용한 영상은 아니다.

두 영상 전체를 ffmpeg로 디코드하여 오류 없이 각각5,000프레임임을 확인했다. 저장된250×20 궤적의 유한값·정확한 종류/순서·장애물 수·조기 종료 뒤 자세 고정·모델/소스/평가용 메시 해시를 검증했다. 일반 삼각 기둥의 첫 high/top 프레임과 완성본154초 top 프레임을 실제로 열어 비틀림 없는 형상과 로봇의 다른 시점 동작을 확인했다. high는 기존 카메라의 자연적인 선반 가림을 유지한다. 전체 영상을 실시간으로 시청한 검증은 아니다.

이전 평가 원본JSON4개와 이전 high/top MP42개의 해시도 기존 audit/verification과 동일함을 확인하여 보존 검증을 `preservation_verification.json`에 남겼다. 새 실행 도구 py_compile, 변경 Markdown 수식·링크 검사, root/submodule diff 검사를 완료했다. 활성 소스와 정책·보상·종료를 변경하지 않았으며 실제 로봇·여러 독립 seed에서의 재현성은 미검증이다.

## 후속: 기존 물체와 미학습 물체 비교 plot

사용자가 제공한 요약 표를 바탕으로 성공률과 오차를 비교하는 정적 그림을 요청했다. `plot_comparison.py`를 추가하고 표의 반올림된 값을 그대로 `comparison_plot_data.csv`에 저장했다. 원본 평가 JSON과 반올림 허용 오차 내 일치함을 검사했고, 기준 성공률에서 각 성공률을 뺀 양의 감소폭이 제공된 값과 일치함을 확인했다. 원자료·통계 정의는 바꾸지 않았다.

왼쪽 패널은 성공률, 오른쪽은 전체 XY 오차의 평균(원)과 P90(삼각형)이다. 범주6개를 동일 행으로 맞추고 기준 물체 및 미학습 전체 합계 행을 점선으로 구분했다. 오른쪽 연결선은 두 통계값을 잇는 선으로, 신뢰구간·IQR·오차 막대가 아니다. 중앙값·분산·성공률 감소폭은 표에는 남기되 그림에서는 생략했다. 제목 없이 실제 Times New Roman을 사용했으며 PNG300dpi·PDF·SVG로 저장했다.

- [비교 그림 PNG](../../../../outputs/prof_final_v0_generalization_straight_4000/generalization_comparison.png).
- [비교 그림 SVG](../../../../outputs/prof_final_v0_generalization_straight_4000/generalization_comparison.svg).
- [그림 입력 CSV](../../../../outputs/prof_final_v0_generalization_straight_4000/comparison_plot_data.csv).

최종 PNG를 열어 여섯 범주·축 단위·Mean/P90 범례·값 표시·겹침/잘림 없음을 확인했다. baseline/미학습 요약 원본 해시와 선택 지표·구간 정의는 `comparison_plot_metadata.json`에 기록했다. 스크립트 재실행과 문서 수식·링크·diff 검사를 완료했다. 새 시뮬레이션이나 추가 성능 추정은 수행하지 않았다.

## 후속: XY 패널을 중앙값·IQR로 변경

사용자 요청에 따라 성공률 패널은 유지하고 XY 패널을 중앙값 점과 Q1–Q3 capped interval로 바꿨다. 기존 평균/P90 그림은 보존하고 `plot_comparison_iqr.py`, `generalization_comparison_iqr.png/pdf/svg`, `comparison_iqr_plot_data.csv`, `comparison_iqr_plot_metadata.json`을 추가했다. 원자료 `prof_final_v0_evaluation_4000/episodes.csv`의4,000개와 `prof_final_v0_generalization_straight_4000/episodes.csv`의4,000개에서 실패 포함 전체 에피소드의25/50/75백분위수를 선형 보간으로 계산했다. 기존 요약 표의 평균·P90으로 IQR을 추정하지 않았다.

각 범주의 에피소드 수·중앙값 반올림 일치·기존 JSON 사분위수 일치를 확인하고, 정렬된 값으로 독립 선형 보간을 계산하여 numpy 결과와 대조했다. 마지막 미학습 전체 행도 네 범주의 원시4,000개 값을 합쳐 계산했으며 사분위수들을 평균하지 않았다. 구간은 가운데50% 분포이며 신뢰구간·표준편차·분산이 아니다. 제목 없음·Times New Roman·300dpi·기존 범주 순서를 유지했다. 초기 렌더링에서 범례 구분 기호가 물음표로 변환되어 ASCII 하이픈으로 수정했다. PNG의 구간·중앙값·축·범례 배치와 잘림 없음을 확인했다.

- [중앙값·IQR PNG](../../../../outputs/prof_final_v0_generalization_straight_4000/generalization_comparison_iqr.png).
- [중앙값·IQR SVG](../../../../outputs/prof_final_v0_generalization_straight_4000/generalization_comparison_iqr.svg).
- [실제 사분위수 CSV](../../../../outputs/prof_final_v0_generalization_straight_4000/comparison_iqr_plot_data.csv).

원자료·평가 결과·정책·환경은 수정하지 않았다. 생성 스크립트 실행과 문서 수식·링크·diff 검사를 완료했다.
