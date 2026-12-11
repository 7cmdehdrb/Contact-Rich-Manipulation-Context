# Final-v0 미학습 물체 20환경 녹화

## 요청과 구현

미학습 세로형 네 물체를 각 5환경, 총 20환경에서 영상화한다. [직전 4,000환경 평가](2026-12-08_prof_final_v0_unseen_shapes_evaluation.md)의 Final-v0 model12850, 정규화 메시 `.npz`, 크기 배율 0.9–1.5, 기존 질량·마찰·장애물 0–6개·목표/손 초기화·정책·보상·종료를 유지한다. 요청하지 않은 텍스트나 합성 화면을 추가하지 않는다.

기존 장애물 수별 녹화 도구를 `outputs/prof_final_v0_generalization_videos/`에 복사하여 타겟을 네 종류로 변경했다. 원래 활성 소스와 평가 원자료는 수정하지 않는다. 네 자산의 prototype은 새 종류 8–11번이며 기존 장애물 0–7번 목록 및 난수 추첨은 유지한다. env 0–4는 주전자, 5–9는 세정제, 10–14는 L자 기둥, 15–19는 비틀린 삼각 기둥이다. 원래 종류 선택 난수를 소비한 뒤 이 인덱스로 교체한다. 새 자산 물리 구성은 평가의 동일 `.npz`에서 읽으며 NVIDIA 2개는 실제 메시 convex decomposition, L자는 2개 convex 조각, 삼각 기둥은 24개 convex 조각이다.

seed 8217의 새 20장면이며, 앞선 4,000개 평가 에피소드의 정확한 재생은 아니다. 성공·거리·장애물 수로 결과를 선별하지 않는다. 네 종류 각각 다섯 환경의 첫 에피소드를 사용한다. 초기 메시 색상은 평가 때와 같은 단색이며 NVIDIA 원본 텍스처는 별도로 추가하지 않았다.

20환경을 병렬로 500제어 step 실행하고 실제 robot root/joint, object collection, shelf 상태를 25fps로 저장한다. 이 실제 궤적을 물리 재시뮬레이션 없이 두 카메라로 렌더링한다. native 조기 종료가 있으면 종료 직전 자세를 나머지 10초 슬롯에 유지하여 다음 reset 장면이 섞이지 않도록 한다.

카메라는 기존 `scripts/record_two_views.py` 계열과 동일하다. high는 eye `(0,-0.95,1.95)`, target `(-0.78,0.03,1.08)`, focal 18mm이며 env origin을 더한다. top은 shelf frame `(0,0,1.48)`에서 shelf quaternion과 roll quaternion `(sqrt(.5),0,0,-sqrt(.5))`를 적용하고 focal 7.5mm다. aperture 24mm, clipping 0.01–100, 1280×720·25fps다. high/top은 독립 MP4이며 overlay·canvas는 없다.

## 실행과 최종 결과

```powershell
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u outputs/prof_final_v0_generalization_videos/run.py
```

완료했다. 시뮬레이터는 한 번 시작했으며 실행·렌더링 구간은 약 195초다(AppLauncher 초기화 제외). 두 영상은 각각 20×10초=200초, 5,000프레임·1280×720·25fps다. 순서는 주전자 0–50초, 세정제 50–100초, L자 100–150초, 비틀린 삼각 기둥 150–200초다.

- [High view](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/unseen_shapes_20_model12850/high_view.mp4): 23,283,987 bytes.
- [Top-down view](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/unseen_shapes_20_model12850/top_down_view.mp4): 21,197,299 bytes.
- [장면별 결과와 시간 CSV](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/unseen_shapes_20_model12850/clips.csv).
- [검증 JSON](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/unseen_shapes_20_model12850/verification.json), 같은 폴더의 metadata·config·trajectories.pt·샘플 PNG.

17번 장면은 26step(0.52초), 20번은 68step(1.36초)에 native 조기 종료되어 해당 자세를 슬롯 끝까지 유지했다. 나머지 18장면은 500step까지 실행했다. 성공/실패를 재선별하지 않았으며 5개라는 소표본의 성공률을 앞선 1,000개 통계와 같은 추정치로 해석하지 않는다.

## 최종 대조와 검증 범위

`verify.py`에서 종류별 정확히 5개·유일 env ID·0–6개 장애물·타임라인을 대조하고, 저장 궤적 250×20의 유한값과 조기 종료 뒤 자세 고정을 확인했다. 두 MP4 모두 ffmpeg로 전체 디코드하여 각각 정확히 5,000프레임, 200.0초, 오류 없음으로 확인했다. 첫 주전자 high/top, 첫 세정제 top, 완성본 4/54/104/154초 중 여러 high/top 샘플을 열어 실제 물체·로봇 동작과 텍스트 미추가를 확인했다. high view는 기존 구도 그대로라 선반 기둥·상단 선반의 자연 가림이 있다. 전체 영상을 실시간으로 시청한 검증은 아니다.

활성 패키지 Python 590개 및 model12850 SHA256을 대조했다. 자산 `.npz`는 앞선 4,000개 평가 audit의 해시와 일치하며, 해당 평가 원본 JSON 네 개의 해시도 유지됐다. 기존 환경·정책·평가 원자료는 변경하지 않고 기록 전용 파일만 추가했다. 새 녹화 스크립트 py_compile, 변경 문서 수식·링크 검사 및 root/submodule diff 검사를 완료했다. 원래 4,000개의 정확한 물리 재현이나 실제 로봇 동작을 입증하는 영상은 아니다.
