# V6 장애물 수0–12개 조건별 평가

## 요청·의도·변경 범위

사용자는 장애물 스폰 수를 혼잡도의 간접 지표로 사용하여0–12개 조건마다 약1,000episode를 평가하고, 성공률·최종 XY 오차·주변 장애물을 밀어낸 정도를 풍부한 CSV로 보존하도록 요청했다. 타겟 주변의 국소 밀도나 특정 방향·거리를 강제하지 않는다.

대상은 GoalSpawn-v6 model37100이다. 실제 Task는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6`이며, 체크포인트는 지정된 `logs/TEMP/2026-12-10`의 기존 선택 모델이다. 학습 스폰 수는0–6개이므로7–12개는 수량 확장 일반화 조건으로 표시한다. 물리 슬롯은 이미 타겟1+장애물16개이며 관측도108D/176D를 지원한다.

추가 전에는 V6의0–12개 균형 조건별100Hz 실제 장애물 계측 데이터가 없었다. 추가 후에는 outputs 전용 수량 조건화·계측·집계·그림·검증·포장 도구를 둔다. 학습 환경 파일·구성·관측·제어·보상·종료 term·정책 파일은 수정하지 않는다. 사용자 수정과 학습 로그는 보존한다.

## 최종 수집 프로토콜

- 최종 결과의 기준 폴더는 `outputs/v6_obstacle_counts_native_20261210`이다. 이름이 비슷한 `outputs/v6_obstacle_counts_20261210`은 초기 진단이며 최종 집계에 섞지 않는다.
- native `sample_revision_spawn_scene`과 `RevisionRandomYawSpawnLayout.pack`의 평가용 복제본만 사용한다. 요청 수를0–12개로 조건화하고, 선택 후보와 yaw 내부 배열·반복을 기존16개 물리 장애물 슬롯까지 확장한다. V6의17-source observer는 원래 코드 그대로 사용한다.
- 목표5–15cm·전체 방향·타겟 yaw·기존 형상/스케일 분포·shelf 경계·물체 간 여유·핸드 IK/충돌/가시성 규칙을 유지한다. 국소 밀도·초기 타겟 주변 장애물 거리로 표본을 선별하지 않는다. 근처 물체 수/거리 지표는 관측만 한다.
- 고개수에서도 native inside→outside fallback과 fresh-hand 재탐색을 먼저 수행한다.16round 이후에도 전체 수를 배치하지 못하면 가시성이 유효한 안전한 부분 배치를 반환하고, 외부 wrapper가 실제 수 미달로 제외·재추첨한다. 최대8회 새 장면 시도 후에도 미달이면 그 조건의 최종 표본으로 쓰지 않는다. 물체 축소·여유 완화·수량 감소로 조건을 통과시키지 않는다.
- 기본13batch×1,000환경에서 env_id별 조건을 순환한다. 같은 startup 형상/질량/마찰 pool에 모든 개수 조건이 한 번씩 적용되지만 타겟·목표·장애물 위치·yaw·핸드 자세는 매 reset 무작위로 생성된다. 부족한 조건은 추가 batch에서 보충한다. 조건별 목표1,000·최소950을 종료 기준으로 사용한다.
- 선택은 초기 실제 수=요청 수, run 순서와 env_id 순서뿐이다. 성공·실패·오차·장애물 이동량으로 교체하지 않는다. 원시 미달/초과 표본도 별도로 보존한다.
- 결정적 정책으로 첫 episode만 수행한다. 자동 reset을 억제하고 종료 직전 값을 저장한다. 최대10초, 성공 반경30mm와 기존 물리 종료를 유지한다.

## 장애물 이동량·재사용 정의

가려진 물체를 포함한 모든 실제 active 장애물의 true physical OBB 중심을 추적하며 타겟은 제외한다. 초기 중심 대비 XY/3D 최대·최종 변위,100Hz 누적 경로,최대 수직 이동·회전·기울기,기존 센서의 최대 load/초과 load/크기 적분을 물체별로 저장한다. 위치·방향·상태 원자료와 episode 보상/접촉/목표 진입/경로/종료도 보존한다.

`obstacle_max_peak_xy_mm`는 episode 내 모든 시간·모든 장애물 중 최대 XY 변위다. 이를 episode 사이에서 평균한 값과 전체 조건의 단일 최대값을 구분한다. 최종 변위와 최대 변위를 함께 저장하여 움직였다 돌아온 경우도 구별한다. 물체별 평균의0개 조건은 blank이고 episode max/sum·움직인 물체 수는0이다. 주요 오차·이동량은mm,분산은mm²,표준편차는mm다.

최대값/누적값 계측은100Hz이고 재사용 궤적은5Hz+정확한 terminal frame이다.5Hz 궤적으로100Hz 최대값을 그대로 재구성할 수 있다는 뜻은 아니다. 센서 load는 바닥 하중·마찰과 간접 접촉도 포함하며 직접 로봇 접촉력이나 벡터 충격량과 구별한다.

## 구현 중 확인·수정과 제외 자료

- 함수 복제 초기 시도에서 Torch decorator의 globals 선택 및 method source dedent의 들여쓰기 오류가 있었다. `inspect.unwrap` 이후 globals를 복제하고 들여쓰기를 수정했다. 해당 오류는 환경 생성 전 발생했다.
- 첫104개 파일럿은 수량과100Hz 계측을 확인했으나, 고개수 부분 배치를 너무 일찍 반환하면 native의 outside/fresh-hand fallback을 건너뛴다는 문제를 확인했다. 초기 진단 수집4batch를 보존하고 `superseded_diagnostic`으로 표시했다. 최종 결과에는 사용하지 않는다.
- 최종 방식은 native coupled hand search16round를 우선 보존한다.104개 재검증에서96개 초기 수량 적합 표본을 얻었으며0–10개 각8개,11개6개,12개2개였다. 정책 수행·100Hz 계측·원시 저장·소스 보존을 확인했다. 파일럿은 본 실험에 합치지 않는다.
- native0–6개와 확장 pack을 같은 형상·요청 수·핸드 예약·난수로 비교하여 활성 물체 pose/yaw/mask/배치 판정이7장면에서 exact 동일함을 assert했다. 이는 pack 단계 대조이며 전체 reset의 난수 소비까지 동일하다는 주장은 아니다.
- 본 실험 첫947개 선택 표본에서 XY 오차 재계산, 초기 active 수 대조,100Hz 최대≥50Hz 기준값,최대 변위≥최종 변위,누적 경로≥최대 변위,유일 episode ID·유한 수치 검사를 통과했다.

## 한계와 진행 상태

고개수 조건은 native 제약을 만족해 실제 그 수를 배치할 수 있는 장면의 조건부 평가다. 배치 가능성이 낮은 물체/명령/손 자세 조합은 기하적 재탐색으로 제외될 수 있다. 따라서 조건별 배치 재시도·실제 수·손 외부 비율·목표 거리/방향·물체 종류·초기 근접 지표와 geometry_cluster_id를 함께 제공한다. 에피소드 수가 같아도 독립 형상 수가 같다는 뜻은 아니며 Wilson 구간은 군집 보정 추론 구간이 아니다.

본 수집을 완료했다. 기본13batch와 부족분2batch에서 총15,000개 정책 에피소드를 수행하고, 요청 수와 실제 수가 맞는 장면을 순서대로 선택하여0–12개 각1,000개, 총13,000개를 확보했다. 성공·오차를 기준으로 표본을 교체하지 않았다.

## 최종 집계 및 검증

`episodes.csv`는13,000행·298열, `obstacles.csv`는78,000행·44열이다. 타겟·핸드 궤적652,292행, 장애물 궤적3,915,105행을 저장했다. `count_statistics.csv`는13조건·452열이며 방향10도·거리1cm·종류·중앙 시작·Pull160–190도별 추가 집계와 열 정의도 제공한다. 오차·변위는mm,분산은mm²다.

조건0–12개 순서의 성공률은80.3/77.8/77.2/79.3/76.9/75.4/76.3/77.2/76.5/79.4/77.2/77.0/78.9%다. 최종 XY 오차 평균은22.56–26.18mm 범위다. episode별 최대 장애물 XY 변위의 평균은0개0mm,1개1.05mm,6개4.49mm,12개7.28mm다. 전체 평균과 단일 극단 사례를 구분한다. 상세13조건 표·분산·분위수는 결과 README/CSV에 있다.

독립 검증은 실제 수/초기 active mask·유일 ID·유한 수치·XY 오차 재계산·성공 반경·100Hz 최대≥50Hz 기준·최대≥최종 변위·누적 경로≥최대 변위·CSV 물체/episode 결합·수량 및 집계 평균/분산을 대조했다. 장애물/타겟 궤적의 step 단조성·정확한 terminal·각 에피소드별 기대 행 수도 전부 확인했다. 활성 Python591개·체크포인트 SHA256·평가 hook·actions/observations/rewards/terminations/curriculum 보존을 확인했다.

성공률/최종 오차/최대 장애물 이동과 최대·최종 이동 비교의PNG/SVG/PDF 총6개를 생성하고 PNG2개를 시각 확인했다. 재사용 ZIP418,701,089bytes의 CRC 및 manifest 내부 SHA256 대조를 통과했다. 원시15개 batch JSON/PT/GZ는 별도 보존한다. ZIP SHA256은 `8b77193abffb5fe6c9cc7e5fe03a1efc418a173e5f0b742053b48e4b03b2b2d9`다.

## 시스템 중단 후 재개 및 녹화 요청

사용자는 수집 완료 후 장애물0–12개 각각에 대해 성공하면서 장애물 이동량이 큰 사례를 두 시점으로 녹화하도록 요청했다. 수집을 먼저 완료하고 녹화한다는 순서를 명시했다.13개 장면의 Top Down/High Angle을 각각720×480으로 기록하고, 동일 프레임을 나란히 배치한13개 비교 영상도 저장하도록 평가 폴더에 `record.py`를 추가했다. native 물리 궤적을 저장한 뒤 한 simulator 실행 안에서 두 카메라로 렌더링하며, 성공 여부는 재실행에서도 다시 확인한다.0개 조건은 이동량0인 성공 사례다.

시스템 중단 시 완결된7batch/6,565개 선택 표본과 원자료 hash를 확인했다. 학습 소스591개·checkpoint·평가 hook hash가 기존 audit와 동일함을 재개 코드에서 확인한 뒤 `--resume`으로 batch7부터 재개했다. 미완결 batch는 통계에 포함하지 않는다. 재시작 과정에서 기존 선반 USD 서버 `omniverse://192.168.0.13`의 TCP3009 연결이 거부되었고, 환경 생성은 `USD file not found`로 종료되었다. `audit.status=failed`이나 기존7개 run·선택 목록은 보존되어 다음 `--resume`에 그대로 사용된다. 사용자에게 기존 서버 가동 확인을 요청했다. workspace·기존 cache·문서·Downloads의 파일명 검색에서는 동일 선반의 명시적 로컬 사본을 찾지 못했다. 다른 선반이나 충돌 형상으로 대체하지 않는다.

당시 선택 수는0–5개 각538,6–9개 각539,10개533,11개446,12개202였다. 수집 완료 전에는 녹화하지 않으며, 녹화 도구에도 `audit.status == passed` 선행 조건을 넣었다. `record.py`의 Python 문법 검사를 통과했다. 실제 카메라 녹화·초기 상태 exact 대조·재실행 성공 여부 검증은 아래 최종 녹화 절에서 다룬다.

사용자가 네트워크 재연결을 알린 후07:33에 같은 명령으로 다시 재개했다. 선반 자산 로딩 및1,000개 환경 scene 구성이 정상 진행되는 것을 확인했다. 서버 오류로 종료된 시도는 새 episode를 추가하지 않았으며 완료된7batch의 raw hash/통계 대조는 통과했다. 당시 원시 정책7,000개 중6,565개 선택, 장애물36,900행·장애물 궤적1,851,529행이었다. 이후 수집·검증을 완료했다.

## 성공·큰 이동 사례의 두 시점 녹화

수집 완료 후 기본13batch를 비교했다. 모든 개수에 성공 사례가 있는 한 배치에서 개수별 최대 변위의 `sum(log(1+변위mm))`가 큰 배치를 택해, 재시작 없이13조건을 함께 재현한다. 선택은 seed42265/batch05다. 해당 배치의 개수별 큰 이동 성공 후보3개씩 총39개를 함께 재실행하고, 다시 성공한 후보 중 실제 최대 변위가 큰1개씩 기록한다. 전체15,000개 중 각 개수의 절대 최대 사례를 녹화한다는 주장은 아니다.

초기 policy108D/obstacles176D 관측과 관절 상태는 원자료 PT 대비 최대 차이0으로 일치했다. GPU 물리 rollout의 궤적·종료 수치는 원자료와 일부 달라졌다. 따라서 `source_*`와 실제 `replay_*` 지표를 분리 저장하며 녹화 재실행 결과를13,000개 평가 통계에 합치지 않는다. 선택13개는 재실행에서도 모두 성공했다. 장애물이 있는12개 사례의 실제100Hz 최대 XY 변위는22.53–146.99mm이고 최종 목표 오차는8.70–21.95mm다.0개 기준 사례는 장애물 변위0,오차3.92mm로 성공했다.

물리 동작의 robot root/joints·17개 물체·shelf 상태를25Hz로 저장한 뒤 동일 simulator 실행 안에서 Top Down/High Angle 두 카메라로 렌더링한다. 각 시점720×480·25fps·251frame(10.04초), 나란히 보기1440×480이다. 마지막10초 terminal을 포함한다. goal은 기존 두 시점 녹화와 같은 충돌 없는 USD3cm 원/십자/비콘으로 표시한다. 실제 pose 재생이며 이미지 생성이나 행동 합성은 사용하지 않는다.

추가 simulator 실행1회에서39개 후보 물리 수행과13장면·두 시점 렌더링을 모두 완료했다. 원본26개와 나란히 보기13개를 보존한다. 출력 루트는 `videos/2026-12-10/v6_obstacle_success_displacement`이며, 사례 CSV에 개수·source env/seed·source/replay 변위·오차·성공 여부·영상 상대 경로를 기록한다.

추가 simulator에서 환경 구성·물리 재실행·모든 렌더링에351.08초가 걸렸다. 실제 렌더링 구간은약159초다.39개 MP4 전체9,789frame을 디코딩하여25fps·251frame·원본720×480/병렬1440×480, 비어 있지 않은 화면과 프레임 간 변화가 있음을 확인했다.13개 전체 두 시점 contact sheet 및1개·12개 조건 원본 화면을 시각 확인했다. 모든 사례 성공·초기 exact·소스 보존을 확인했고13개 병렬 영상 ZIP11,691,401bytes의 CRC를 통과했다. 최종 문서 math/link 검사와 root/문서 submodule의 `git diff --check`를 통과했다. 학습 소스·기존 사용자 변경은 보존한다. 직접 접촉의 인과 판정은 이 평가의 검증 범위에 포함하지 않는다.

## 산출물 위치

[수집 도구](../../../../outputs/v6_obstacle_counts_native_20261210/collect.py) · [조건화·100Hz 계측](../../../../outputs/v6_obstacle_counts_native_20261210/hooks.py) · [진행 audit](../../../../outputs/v6_obstacle_counts_native_20261210/audit.json) · [집계 도구](../../../../outputs/v6_obstacle_counts_native_20261210/analyze.py) · [독립 검증 도구](../../../../outputs/v6_obstacle_counts_native_20261210/verify.py)

[평가 데이터 ZIP](../../../../outputs/v6_obstacle_counts_native_20261210/v6_obstacle_count_results_20261210.zip) · [조건별 통계 CSV](../../../../outputs/v6_obstacle_counts_native_20261210/count_statistics.csv) · [그림](../../../../outputs/v6_obstacle_counts_native_20261210/obstacle_count_performance.png) · [평가 README](../../../../outputs/v6_obstacle_counts_native_20261210/README.md) · [녹화 도구](../../../../outputs/v6_obstacle_counts_native_20261210/record.py) · [녹화 사례](../../../../videos/2026-12-10/v6_obstacle_success_displacement/cases.json)

[영상13개 ZIP](../../../../videos/2026-12-10/v6_obstacle_success_displacement/paired_13_videos.zip) · [영상 목록·시점별 원본](../../../../videos/2026-12-10/v6_obstacle_success_displacement/index.html) · [사례 지표 CSV](../../../../videos/2026-12-10/v6_obstacle_success_displacement/video_cases.csv) · [미리보기](../../../../videos/2026-12-10/v6_obstacle_success_displacement/contact_sheet.jpg) · [전체 프레임 검증](../../../../videos/2026-12-10/v6_obstacle_success_displacement/verification.json)
