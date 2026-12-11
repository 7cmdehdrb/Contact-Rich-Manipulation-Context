# V6 미학습 물체4종·장애물 수별 평가

## 요청과 범위

사용자는 이전 신규 물체4종 평가 코드를 참조하여 같은 물체를V6 모델로 평가하고,1.0 기준 높이를 기존 물체 수준으로 맞춘 뒤0.9–1.5배 크기 및 기존과 같은 질량·마찰 범위를 적용하도록 요청했다. 최종 그림은x=장애물 수0–12개,성공률·XY 오차 평균·분산이다. 상세 원자료를 보존하여 후속 plot을 쉽게 한다.

이전 최종4종은 주전자 `019_pitcher_base`, 세정제 `021_bleach_cleanser`, `l_column`, 비틀림 없는 `triangular_prism`이다. [일반 삼각 기둥으로 갱신한 이전 평가](2026-12-08_prof_final_v0_straight_triangle_update.md)와 `outputs/prof_final_v0_generalization_straight_4000`의 실제 메시·스포너를 참조한다. 초기 비틀린 삼각 기둥으로 되돌리지 않는다.

현재 선택 정책은 GoalSpawn-v6 model37100이다. 체크포인트는 `logs/TEMP/2026-12-10/inspire_sweep_prof_final_goal_spawn_v6/2026-12-07_15-57-29/model_37100.pt`, SHA256은 `6c78c4611a3f15ec8cf42ccf538750a735c445470b7059b7ec57f42b97cd9b02`다. 평가 도구·메시·산출물은 `outputs/v6_unseen_obstacle_counts_20261210`에 두고 활성 학습 소스·기존 결과는 수정하지 않는다.

## 전후 차이·크기·물성

이전4종 메시를 등방으로 조정하여 종횡비·같은 형상·충돌 구성을 보존한다. 기존V6 8종의 실제 기준 높이를 이전 native batch에서 `target_dimensions_m[2]/target_scale`로 복원하고 종류별 중앙값을 구했다.8개 고유 높이의 중앙값0.109751613191155m를4종 모두의1.0 높이로 택했다. 기존 종류별 높이는100–162mm 범위이며 이 기준은약109.75mm다. 새1.0 치수는 다음과 같다.

| 타겟 | X(mm) | Y(mm) | 높이(mm) |
| --- | --- | --- | --- |
| 주전자 | 85.4052 | 60.2699 | 109.7516 |
| 세정제 | 44.8647 | 29.6515 | 109.7516 |
| L자 기둥 | 50.6546 | 42.2122 | 109.7516 |
| 일반 삼각 기둥 | 37.9909 | 43.8682 | 109.7516 |

이후 native startup의0.9–1.5 등방 배율을 적용하므로 높이는약98.776–164.627mm다. 형상·크기·물성은 native와 동일하게 startup pool에서 정해지며 reset에서는 배치를 재추첨한다. 각 종류별1,000개 pool에서13조건을 순환하고 geometry_cluster_id로 같은 형상의 반복을 구분한다.

질량0.345–0.750kg, 물체 정지마찰0.235–0.395, 운동마찰0.188–0.316의 native startup 초기화와 유한 마찰 버킷을 유지한다. 실제 PhysX 질량·충돌 조각 재질과 실제 치수를 로그에 저장하고 범위를 검사한다. 주전자/세정제는 NVIDIA 실제 메시 convex decomposition, L자는2개 convex box, 일반 삼각 기둥은6정점·8면의1개 convex hull이다. 기존 정책 입력은 noisy 초기 OBB 및 촉각/F/T이며 현재 타겟 pose를 추가 입력하지 않는다.

타겟만 kind8로 교체한다. 기존8종 선택 난수를 소비한 뒤 override하여 장애물의 native8종·크기 난수 흐름을 유지한다. 학습 물체 목록은 확장하지 않는다. 초기 OBB 및 placement bounds에는 새 메시의 실제 크기를 반영한다. 새 자산 출처·전후 정규화·SHA256은 `assets.json`과 `height_reference.json`에 기록한다.

## 장애물 수·표본 설계

이전 [V6 장애물 수 평가](2026-12-10_v6_obstacle_count_evaluation.md)의 검증된 count hook·100Hz 계측·episode/CSV/독립 검증을 재사용한다. 각 종류×장애물0–12개 조건1,000개,총52,000개 선택 표본을 목표로 한다. 각 종류별 기본13batch에서 env_id별 개수를 순환하며 모자라는 조건만 추가한다. 종류별 startup seed는51210/61210/71210/81210으로 episode_id가 서로 유일하다.

국소 밀도·특정 방향·거리·성공 여부를 강제하지 않는다. 타겟/손/명령/장애물은V6 초기화 규칙으로 무작위 생성한다.0–6개는 학습 범위,7–12개는 수량 확장이다. 고개수는 native coupled hand/goal search16round를 먼저 허용하고, 안전한 부분 배치를 수량 미달로 제외한다. 최대8회 새 장면 시도 후에도 수량이 맞지 않으면 해당 수 조건에 넣지 않고 부족분을 추가한다. 따라서 고개수 결과는 native 제약 아래 그 수를 배치할 수 있는 장면의 조건부 성능이다. 초기 수량·run/env 순서만 선택에 사용하며 실패도 보존한다.

## 계측·산출물 설계

전체 종료 표본의 tracked target–goal XY 오차 평균·모집단 분산(ddof=0)·표준편차·중앙값·분위수,성공만/실패만 통계, native 종료 원인·보상·접촉·목표 진입·경로를 저장한다. 단위는오차/변위mm,분산mm²다. 가려진 실제 active 장애물 전부의 OBB 중심으로100Hz 최대/최종 변위·누적 경로·수직 이동·회전·기울기·하중을 계측한다. 원시 자세·타겟/핸드/장애물5Hz+terminal 궤적과 초기 PT snapshot도 보존한다.

최종 그림은 물체별4개 선과4종 통합 점선을 가진3패널(성공률·오차 평균·분산)이다. 통합 분산은4,000개/조건의 직접 분산으로 종류 간 평균 차이를 포함하며 종류별 분산의 평균으로 대신하지 않는다. CSV에는 실제 target mass/static/dynamic/restitution·종류·배율·기준 높이·모든 충돌 조각 재질도 기록한다. 통합 CSV와 종류별 장애물 궤적 partition 및 join 키 목록을 함께 제공한다.

## 실행·검증 상태

주전자104환경 소규모 실행에서 정책108D/obstacles176D·native pack0–6 대조·새 높이/0.9–1.5배율·실제 질량/마찰 범위를 확인했다.104개 정책 에피소드 중 수량 적합98개였고 성공65개였다. 고개수 수량 미달6개는 본 평가에 합치지 않는다. 해당 예비 실행 전체를 본52,000개에서 제외한다. Python 문법 검사 통과 후4종 본 평가를 순차 시작했다.

본 수집과 통합 분석·그림·보존 검증을 모두 완료했다.4종 각각15개 배치,총60,000개 원시 정책 에피소드에서 수량 조건과 run/env 순서로52,000개를 선택했다.52개 cell은 모두 정확히1,000개다. 예비104개는 포함하지 않았다.

08:24 주전자 기본13+추가2batch를 완료하여 원시15,000개 중0–12개 각1,000개,13,000개를 선택했다. `analyze.py`와 `verify.py`가 전체 오차/수량/물성·초기 높이·소스/정책/계약 보존 및 장애물78,000개·궤적2,969,404행을 검증했다. 다음 세정제 수집과 주전자 offline 검증을 겹쳐 수행했다. 완료 결과는 다음 종류의 물리 실행과 별도 보존한다.

08:47 세정제도 원시15,000개 중13,000개 선택을 완료했으며 동일한 독립 검증을 통과했다. 장애물78,000개와 궤적2,726,629행을 확인했다. 이후 L자 기둥을 수집 중이다. `status.py`에서 전체/종류별 실제 선택 수·최소 cell 수·검증 완료 여부를 확인한다. 시뮬레이터 버전은Isaac Sim5.1.0.0,IsaacLab0.54.4,RSL-RL5.0.1,PyTorch2.7.0+cu128,CUDA12.8이며 `runtime_versions.json`에Python/OS/GPU/driver/IsaacLab commit도 저장했다.

후속 재사용을 위해 타겟 높이/폭/깊이mm 별칭과 크기·질량·마찰의 조건별 분포 요약을 offline 집계에 추가했다. 실행 중인 simulator 코드·설정·원자료는 변경하지 않았다. 통합 그림의 각 plotted point는4종 통합 점선까지 `plot_data.csv`에 포함하며,7–12개가 학습 수량 범위를 넘는다는 설명을 그림에 표시한다. 준비 스크립트는 이미 시작한 평가 디렉터리를 덮어쓰지 않도록 guard를 넣었다.

과거V0 결과와 이번V6 결과는 정책뿐 아니라 요청된 높이 정규화·장애물 수 조건도 다르므로 단순한 정책만의 개선량으로 해석하지 않는다. 실제 로봇 및 다른 정책/학습 seed로의 재현성은 이번 평가 범위 밖이다.

## 최종 결과와 산출물

아래는 각 물체의 장애물13조건을 동일하게1,000개씩 합친 결과다. native 자연 장애물 수 분포 평균을 뜻하지 않는다. 오차는 성공·실패·조기 종료를 모두 포함한다. 물체별0–12개 곡선과4종 통합 곡선은 그림/52행 조건 통계에 별도로 저장한다.

| 타겟 | 선택 n | 성공 수 | 성공률(%) | XY 평균(mm) | XY 분산(mm²) |
| --- | --- | --- | --- | --- | --- |
| 주전자 | 13,000 | 7,124 | 54.8000 | 31.0571 | 819.4342 |
| 세정제 | 13,000 | 6,186 | 47.5846 | 31.3537 | 820.8111 |
| L자 기둥 | 13,000 | 7,947 | 61.1308 | 28.9088 | 789.2834 |
| 일반 삼각 기둥 | 13,000 | 4,672 | 35.9385 | 35.7564 | 859.1946 |

통합 episode CSV는52,000행·367열, 조건 통계는52행·559열이다. 장애물312,000개 기록·타겟/핸드 궤적1,902,111행·장애물 궤적11,341,446행을 저장했다. 장애물 궤적은 종류별 CSV.GZ partition으로 보존하여 중복 대용량 복사를 피하고 `data_catalog.csv`에 행 단위·episode/object 결합 키를 명시했다. 그림 입력195행은4종과통합선의3지표×13개수 점을 모두 포함한다. 원시60개 batch JSON/PT/GZ와 실행 로그는 각 종류 폴더에 별도 보존한다.

세 패널은 성공률(%),전체 최종 XY 오차 평균(mm),모집단 분산(mm²)이다.4종 선과통합 점선을 표시하고,7–12개 구간의 수량 일반화 조건을 회색으로 표시한다. PNG300dpi/SVG/PDF를 생성하고 PNG에서 범례·0–12축·단위·제목·잘림/겹침이 없음을 시각 확인했다. 높이·질량·마찰·배율·방향·거리·가시성·종료·보상·경로 등 추가 지표는 CSV에서 재사용한다.

## 최종 독립 검증과 보존

4종 각각 CSV 원자료의 유일 episode_id·초기 실제/요청/active 수 일치·유한값·오차 재계산·native 성공 조건·실제 PhysX 질량/마찰·0.9–1.5배율·실제 기준 높이를 검사했다. 조건별 평균·모집단 분산·성공 수를 Python statistics로 독립 재계산했다. 모든 장애물 행의 초기/최종 quaternion norm·최대≥최종 변위·경로≥최대 변위,5Hz+terminal 궤적의 단조 step·정확한 terminal·기대 행 수·100Hz 최대와의 관계를 대조했다.

4평가 모두 같은V6 체크포인트 SHA256과 같은 활성 Python591개 소스 해시를 사용했으며 actions/observations/rewards/terminations/curriculum 및 모델 입력 차원을 유지했다. 원래4종 메시 NPZ는 `source_npz_sha256` 대조로 보존을 확인했다. 전역 episode ID52,000개의 유일성·52개 cell 각1,000개·통합4,000개/개수의 평균·분산을 다시 확인했다. 통합 분산에는 종류 간 평균 차이가 포함되며 종류별 분산을 단순 평균하지 않았다. `protocol.json`이 최종 타겟 교체/크기/수량/선택/단위 조건을 명시한다.

재사용 ZIP1,282,399,244bytes의 CRC 및 manifest의 모든 압축 멤버 SHA256을 통과했다. ZIP SHA256은 `4cc510b7bd343b69a43618f7e4008b19d4c832aa2d9cf40efb7af35ef7fd40f1`이다. 검증 결과·파일별 checksum·실행 환경 버전을 별도 저장했다. 기존 학습 소스·체크포인트·과거 평가·사용자 변경·학습 로그를 보존하며 실제 로봇 및 별도 학습 seed는 미검증이다.

- [3패널 그림 PNG](../../../../outputs/v6_unseen_obstacle_counts_20261210/unseen_obstacle_count_performance.png) · [SVG](../../../../outputs/v6_unseen_obstacle_counts_20261210/unseen_obstacle_count_performance.svg) · [PDF](../../../../outputs/v6_unseen_obstacle_counts_20261210/unseen_obstacle_count_performance.pdf).
- [물체별 조건 통계](../../../../outputs/v6_unseen_obstacle_counts_20261210/count_statistics.csv) · [4종 통합 조건 통계](../../../../outputs/v6_unseen_obstacle_counts_20261210/pooled_count_statistics.csv) · [물체별 균등 조건 요약](../../../../outputs/v6_unseen_obstacle_counts_20261210/shape_statistics.csv) · [그림 입력](../../../../outputs/v6_unseen_obstacle_counts_20261210/plot_data.csv).
- [52,000행 상세 CSV](../../../../outputs/v6_unseen_obstacle_counts_20261210/episodes.csv) · [열 정의](../../../../outputs/v6_unseen_obstacle_counts_20261210/column_dictionary.csv) · [데이터 파일/결합 키](../../../../outputs/v6_unseen_obstacle_counts_20261210/data_catalog.csv) · [프로토콜](../../../../outputs/v6_unseen_obstacle_counts_20261210/protocol.json) · [README](../../../../outputs/v6_unseen_obstacle_counts_20261210/README.md).
- [재사용 ZIP](../../../../outputs/v6_unseen_obstacle_counts_20261210/v6_unseen_obstacle_count_results_20261210.zip) · [검증](../../../../outputs/v6_unseen_obstacle_counts_20261210/verification.json) · [ZIP 검증](../../../../outputs/v6_unseen_obstacle_counts_20261210/archive_verification.json) · [SHA256 manifest](../../../../outputs/v6_unseen_obstacle_counts_20261210/manifest.csv) · [실행 환경](../../../../outputs/v6_unseen_obstacle_counts_20261210/runtime_versions.json).

## 도구·원자료

[배치 실행](../../../../outputs/v6_unseen_obstacle_counts_20261210/run.py) · [평가 자산](../../../../outputs/v6_unseen_obstacle_counts_20261210/assets.json) · [기준 높이](../../../../outputs/v6_unseen_obstacle_counts_20261210/height_reference.json) · [타겟 스포너/물성 검사](../../../../outputs/v6_unseen_obstacle_counts_20261210/asset_hooks.py) · [통합 분석/그림/보존 도구](../../../../outputs/v6_unseen_obstacle_counts_20261210/analyze_all.py) · [주전자 수집](../../../../outputs/v6_unseen_obstacle_counts_20261210/019_pitcher_base/collect.py)
