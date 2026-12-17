# 2026-12-17 Final-Final-v0-High-Freq와 v1-Stablized 두 시점 녹화

## 요청 및 체크포인트 식별

`logs/TEMP/2026-12-17`에 추가된 두 실험에 [당일 일반 v1 녹화](2026-12-17_final_final_v1_two_views.md)와 같은 방향·물체·결과 선별과 환경별 180초 제한을 적용한다. 사용자 설명에 따라 v0는 [등록된 고주파 환경](../environments/AFTER_FINAL_FINAL_V0.md#high-freq-파생-환경)과 저장된 `params/env.yaml`을 대조했다. [Stablized](../environments/AFTER_FINAL_FINAL_V1.md#stablized-파생-환경)는 등록된 철자를 유지했다.

| Gym ID | 실행 폴더 | 체크포인트 | 물리 간격 | 제어당 물리 스텝 | 제어 주파수 |
| --- | --- | --- | ---: | ---: | ---: |
| Inspire-Sweep-After-Final-Final-v0-High-Freq | inspire_sweep_after_final_final_v0/2026-12-15_20-33-03 | model_21600.pt | 2.5 ms | 4 | 100 Hz |
| Inspire-Sweep-After-Final-Final-v1-Stablized | inspire_sweep_after_final_final_v1_stablized/2026-12-16_14-50-51 | model_9750.pt | 10 ms | 2 | 50 Hz |

같은 v0 폴더의 20-03-38 실행은 150회까지였고, 두 실행 모두 학습 당시 일반 v0 실험명과 고주파 물리 설정을 함께 저장했다. 최신 실행의 최대 회차를 선택했다. 원본 SHA-256은 아래와 같다.

- High-Freq `e309c68b7ce6d1e942e206a9ebc4648c09b76912e8d931cb4320c4a8c1d58610`
- Stablized `8e3aede1849687278e2c652454280b0c7f3ce25fe7982de4d64174986f9190de`

## 실행 방법

별도 작업 폴더 `outputs/dual_20261217_added`에서 이전 녹화 도구의 ID·체크포인트 탐색과 시간 검사를 두 환경에 맞췄다. 배치 번호는 High-Freq 0, Stablized 1이다. 환경별로 `capture.py --version_id <번호> --headless`에서 학습 회차를 복구하고, 각 1,536개 환경의 첫 에피소드를 한 번씩 실행한다. 시드는 각각 171218과 171219다. 물리 설정은 각 등록 환경을 따르며, 시점별 디버그 표시를 껐다. 실행 전후 물체·선반·로봇 자세를 25 Hz로 수집하고 자동 초기화 전에 종료 신호와 마지막 자세를 저장한다. Stablized의 출발 영역 태그를 사용하며 High-Freq의 영역 열 0은 일반 배치를 뜻한다.

`choose.py <번호>`는 선반 좌표 +X 및 −X의 ±15°를 각각 Pull과 Push로, 나머지 +Y 및 −Y를 각각 Right와 Left로 분류한다. 실제 접촉·이동이 있는 시도에서 네 방향과 물체 여덟 종류의 모든 조합을 한 번씩 선택한다. 성공은 10초 종료 시 XY 오차 30 mm 이하이고 실패 조건이 없는 경우다. `render.py --version_id <번호> --headless`는 저장한 자세를 두 카메라로 렌더링하며 정책을 다시 실행하지 않는다.

## 추가 배치와 최종 선별

첫 1,536건에서 High-Freq의 Push 성공은 4건이었으나 형상은 3종이었고 Stablized의 Push 성공 2건은 모두 원기둥이었다. 방향마다 서로 다른 여덟 물체와 성공 4건을 함께 담으려면 추가 표본이 필요했다. `extra_high.py`와 `extra.py`에서 동일 모델과 환경별 설정으로 1,024개 환경씩 초기화해 추가 실행했다. 배치 안의 실제 결과를 사용했으며 정책 입력 및 성공 판정은 유지했다.

- High-Freq는 181217 시드로 1회 더 실행했다. `pool.py 0 1`에서 최초 1,536건과 추가 Push 96건을 합친 1,632건을 후보로 썼다. 총 2,560건 중 최초 29건과 추가 3건이 영상에 들어갔다.
- Stablized는 181217~181220 시드로 4회 더 실행했다. 같은 1,024개 환경을 사용해 물체 형상·크기가 배치 간 반복될 수 있다. `pool.py 1 4`에서 최초 1,536건에 Push 95·95·96·79건을 추가했다. 총 5,632건 중 후보 1,901건이며 최초 24건과 추가 8건을 사용했다. 3회 뒤에도 균형은 가능했지만 이미 진행 중이던 4회까지 포함해 선반 실패도 확보했다. 중간 편집안 179.48초에서 최종 179.28초로 바뀌었다.
- `cases.csv`의 `env`는 합친 후보 배열 행, `batch`와 `source_env`는 원본 배치와 행, `scene_seed`는 해당 초기화 시드다. `metadata.json`의 `sources`에 배치별 파일과 사용량을 남겼다.

| 항목 | [High-Freq 목록](../../../../outputs/two_view_recordings/2026-12-17%20-%20Inspire-Sweep-After-Final-Final-v0-High-Freq/index.html) | [Stablized 목록](../../../../outputs/two_view_recordings/2026-12-17%20-%20Inspire-Sweep-After-Final-Final-v1-Stablized/index.html) |
| --- | ---: | ---: |
| 영상 | [합본](../../../../outputs/two_view_recordings/2026-12-17%20-%20Inspire-Sweep-After-Final-Final-v0-High-Freq/two_view.mp4) | [합본](../../../../outputs/two_view_recordings/2026-12-17%20-%20Inspire-Sweep-After-Final-Final-v1-Stablized/two_view.mp4) |
| 명령 거리 | 50.75~147.14 mm | 53.84~149.66 mm |
| 대상 최대 XY 변위 | 30.19~189.95 mm | 28.68~154.95 mm |
| 대상 접촉 제어 스텝 | 30~287 | 6~110 |
| 장애물 | 0~10개 | 0~9개 |
| 시뮬레이션 시간 합계 | 299.12초 | 301.94초 |
| 장면별 정상 속도 구간 | 최초 4.44초 | 최초 4.40초 |
| 편집 길이 | 179.44초 | 179.28초 |
| 파일별 프레임 | 4,486 | 4,482 |

두 환경 모두 방향별 성공 4건과 실패 4건, 대상별 성공 2건과 실패 2건이다. 실패 원인은 각각 목표 반경 밖 13건, 물체 낙하 또는 기울어짐 2건, 선반 조건 1건이다. 장면별 정상 속도 이후는 4배속이며 조기 종료와 마지막 자세를 보존했다. 이 구성은 사례를 보여 주기 위한 선별이다. 성공률 추정, 동일 배치에서의 두 모델 비교, 학습 성능 검증에는 사용하지 않는다.

## 검증 결과

- `check_sources.py`로 선택한 64개 사례의 원본 배치·시드·행과 후보 배열을 대조했다. 선반, 로봇, 모든 관절과 물체 자세 시계열, 추적 중심, 초기·목표 상태, 물체 종류·크기, 활성 마스크, 방향, 접촉과 종료값이 일치했다. 렌더링 중 17슬롯 형상 종류 및 경계도 검증했다. 학습 환경과 기본 녹화 스크립트를 변경하지 않았고 두 체크포인트의 SHA-256이 유지됐다.
- `package_videos.py`, `case_index.py`, `check_index.py`, `audit.py`, `compare_views.py`에 각각 배치 번호를 전달했다. 실행 시각·스텝, 학습 YAML과 실제 런타임 주기, 메타데이터, 모델 회차와 해시, 방향과 물체 조합, 종료 시점의 거리와 결과를 대조했다. 각 환경의 HTML 버튼 32개와 파일 링크, 자막 62개 구간 연속성을 확인했다. 브라우저별 재생은 시험하지 않았다.
- 환경마다 상단과 사선 각 1280×720, 합본 1920×672의 25 fps 영상 3개를 저장했다. 여섯 영상의 26,904프레임을 전부 디코딩하고 각 파일의 32개 챕터 경계와 길이를 확인했다. 각 사례의 시작·중간·끝에서 합본의 양쪽과 축소한 원본을 환경당 192회 비교했다. 8비트 색상값의 화면별 평균 절대 차이는 High-Freq 최대 3.15, Stablized 최대 3.16 미만이었다. 합본 예시도 육안 확인했다.
