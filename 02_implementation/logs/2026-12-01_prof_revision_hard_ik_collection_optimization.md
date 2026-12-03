# Hard-IK 계열 collection 병목과 리셋 배치 최적화

2026-12-02 후속: 사용자가 기존 환경 보존을 요청하여 이 문서의 최적화를 `-Fast` 자식들로 분리했다. 기존6환경은 최적화 전 구성으로 복원했다. 현재 등록·상속·실행은 [Fast 분리 기록](2026-12-02_prof_revision_hard_ik_fast_isolation.md)을 따른다. 아래 성능 수치와 직접 수정 내용은 분리 전의 개발 이력이다.

## 요청·범위·기준

2026-12-01 사용자 요청: `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK`와 하위 v1/v2/v3/v3-1/v4의 collection을 권장5초/차선7초 미만으로 줄인다. 새 환경이 아니라 기존 계열 직접 수정이다. 스폰 목적을 유지하고 PPO·리워드는 변경하지 않는다. 기존 체크포인트 resume와 리셋 실패 복구를 검증한다.

코드 기준 `06f1cde46d4efb8b0d408be2c3d413749dcd1cf6`. 변경 전 Python549파일 및 SHA256 manifest를 workspace `outputs/hard_ik_perf/before/`, `before_manifest.json`에 보관했다. 기존 사용자 변경·IsaacLab submodule·학습 로그는 보존한다. 모든 검증 학습은 `train.py` 및 기존 resilient 출력 경로 기능으로 `outputs/hard_ik_perf/`에만 기록하며 `logs/rsl_rl`을 정리하거나 변경하지 않는다.

## 재현과 진단

RTX4070/Win11/headless/2048환경, seed137, v3의 기존 `model_4650.pt`로 train.py resume했다. 36step rollout·PPO 설정을 유지했다. 첫 profiler 실행6iteration의 collection중앙값11.116초였고 `check_collection.py ... 7`의 임계 검사가 실패했다. profiler 오버헤드가 있으므로 이후 일반 학습 수치와 직접 속도 배율을 계산하지 않는다.

6개 rollout65.925초 중 reset32.687초, 손/장면 탐색27.284초, 로봇 링크 FK14.217초, 물리 fetch11.550초, 촉각 관측5.548초였다. 하위 함수 시간이 겹치므로 이 값들을 합산하지 않는다. PPO학습은 회당 약0.45초로 주요 병목이 아니었다. 먼저 FK, 이어서 작은 reset 배치의 탐색, 마지막으로 촉각 표면 판정을 각각 측정했다.

| 실험 | 실제 측정 | 결정 |
| --- | --- | --- |
| FK 배치화 | 실제 로봇64후보 box계산20.346→0.314ms, 최대좌표차0.954µm | 채택 |
| FK만 적용한2048일반학습 | collection8.270–9.566초, 아직7초초과 | 추가 최적화 필요 |
| 손 자세 bank를각8개로 확장 | collection8.128–9.208초, 전체scene복구약28–40%로 증가 | 폐기; 최종코드의 bank각2개/age8/10%새후보는 원본 그대로 |
| 다음 reset scene 배치 선계산 | collection6.527–7.428초, 캐시 hit 로그평균1 | 채택하되 추가 최적화 필요 |
| 촉각 표면 분류 배치화 첫 측정 | 최초컴파일8.654초, 이후5.960–6.972초 | 경계 보수 처리와 전체계열 대조 후 최종 재측정 |

첫 촉각 커널은 v2 실접촉에서 한 차례 경계 판정 차이가 발견됐다. 이를 무시하지 않고, footprint/normal/surface/점수 동률 경계로부터 안전하게 떨어진 chunk만 빠른 경로를 쓰도록 했다. 경계 인근이면 output을 수정하기 전에 기존 Torch 분류로 되돌아간다. 수정 후 v2의 실제34,179접촉점에서 비트 차이0건을 확인했다. CUDA 커널 컴파일은 scene 초기화 때 수행하여 첫 live contact collection에 컴파일 비용을 넣지 않는다.

12월2일 추가 측정에서 v1 평균7.697/최대8.462초, v2 평균7.288/최대7.690초로 초과 구간을 발견했다. 다른4개 환경만 통과한 상태를 전체 성공으로 처리하지 않았다. v1의 추가36step 프로파일은 총8.962초 중 촉각3.500초, 물리fetch2.030초, 장애물capture1.007초였다. 촉각439,467점/1,955chunk 중1,900chunk가 경계 원본복귀하여 원본 hull 연산이 반복됐다. 이 수치들은 하위 함수 시간이 겹친다.

경계 점만 골라 원본 분류하는 시도는 v1을 통과했지만 v2의 한 점에서0.555N/접촉bit 차이를 만들었다. 실패 데이터를 저장하고 폐기했다. TF32 켜짐에서 원래140점과 부분10점의 footprint GEMM 결과가 약3µm 차이나, 같은 점이 pad 경계의 양쪽으로 분류됐다. 최종 구현은 좌표변환·normal·footprint·거리 score를 원래 Torch 연산과 chunk shape로 계산한다. 대형 hull만 Warp로 계산하며 hull 경계는 여전히 원래 chunk 전체로 복귀한다. 실패 이력과 데이터는 `family_point_guard/`, `v1_tail/`, `debug_point_guard.log`에 보존한다.

## 최종 구현과 계약

### FK

`mdp/common/prof_revision_collision_fk.py`는 기존 USD 관절 tree·wxyz quaternion·collision bounds로 전체 링크 FK와 AABB 변환을 배치 계산한다. `RobotCollisionModel`의 기존 Torch 구현은 비교/CPU/옵션off 경로로 남아 있다. FMA fusion을 끄고 실제 로봇과 분기 tree를 대조했다. 충돌 여유·물체 크기·스폰 경계는 줄이지 않는다.

### 다음 scene의 배치 선계산

`mdp/common/prof_revision_scene_queue.py`는 환경당 다음 scene1개를 보관한다. 기존 손/장면 생성기 body는 `_sample_hand_aware_scene`으로 그대로 유지하고 공개 wrapper가 준비된 행을 소비한다. 선계산은 원래 샘플러·현재 환경별 bounds·물체 종류/scale·IK/condition·손 자세·비충돌·선반/밀기/접근 예약 검사를 그대로 실행한다. 다른 환경의 scene을 빌려 쓰지 않는다. 준비된 행이 없으면 원래 생성기로 처리한다.

원본 Hard-IK runtime의 `set_learning_iteration`에서 소모된 행의 다음 scene을 묶어서 채운다. 기존 runner가 rollout 첫 step에서 이 메서드를 부르므로 **일반 iteration의 선계산 비용도 collection 타이머 안에 포함**된다. 최초 scene/커널 생성은 별도startup이다. PPO loop·rollout길이·iteration스케줄은 수정하지 않는다.

선계산은 PhysX에 로봇·물체·선반 상태를 쓰거나 물리 step을 진행하지 않는다. 선택 자세/손/예약 metadata를 임시로 사용한 뒤 현재 행의 값을 복원한다. 실제 reset에서 queue의 pose/물체/목표/손 자세를 함께 소비한다. OBB 관측 및 v3-1 perception노이즈는 실제 reset 시점에 원래 경로로 생성한다. 부분 reset은 해당 행만 소비하며, 명시적 seed reset 및 geometry/명령설정 변경은 대기 scene을 폐기한다. 고정 연속시연처럼 `coupled_hand_spawn=False`인 경로는 선계산하지 않는다.

optional 선계산의 기하 탐색 예산 소진은 현재 scene을 변경하지 않고 대기 scene을 포기한다. 실제 reset은 기존 인증scene복구 경로를 사용한다. CUDA/OOM 등 관련 없는 오류는 숨기지 않는다.

### 촉각

`mdp/common/paired_tactile_projection.py`는 기존 contact point·normal·pose·footprint·convex hull로 같은 앞/뒤 분류를 수행한다. 좌표변환·normal·footprint·score는 원래 Torch와 같은 배치 크기/연산으로 유지하여 TF32 정밀도 경로도 보존한다. hull의 수천 면을 큰 임시 tensor 없이 Warp로 계산한다. 0.5mm footprint 여유, normal Z0.2, 표면1.5mm, 가장 가까운 pad/표면 선택, chunk256·force norm·index-add·17채널 인코딩·0.05N threshold·기존 noise를 유지한다. hull 판단 경계1e-4 이내 후보가 있으면 해당 chunk 전체는 기존 계산을 사용한다. 접촉/마찰 센서의 수집 주기·필터·버퍼 용량을 줄이지 않는다.

### 원본 Torch 계산의 CUDA Graph 재생

경계 검사의 불필요한 원본복귀를 줄여도 v1 평균8초 수준이 남았다. 프로파일에서 작은 Torch 연산의 반복 호출 비용이 남아 있어, 256점 묶음은 원본 `_accumulate_chunk` 연산을 그대로 CUDA Graph로 캡처·재생한다. 입력 좌표/힘/normal/ID/pose와 기존 누적 output을 매번 복사하고, 같은 Torch 연산·TF32 batch shape·index-add 순서로 계산한 결과를 복사한다. 256점 미만은 위의 보수적 hull 경로와 원본 복귀를 사용한다. 필수 조건에서 충분한 여유로 탈락한 후보는 관계없는 경계 근접만으로 원본복귀하지 않도록 했다.

Graph는 scene 초기화 시 warm-up/캡처하며 매 collection에서 JIT·capture하지 않는다. 256개 이상 환경에서 활성화하고, shape/dtype/TF32 설정이 다르면 일반 경로를 쓴다. 센서 수집 주기/접촉점/힘과 관측·보상 계산 정의는 유지한다. GPU 회귀는 매 재생에서 다른 입력·pose·누적값을 주어 원본과 대조한다. TF32 batch 크기10/140/256의 pad/normal 경계, 명확히 탈락한 후보의 불필요한 원본복귀 생략도 검사한다.

### 설정과 불변 범위

최초 최종비교에서 v3-1은 평균6.920초/최대7.111초여서 추가로 센서 버퍼 초기화를 최적화했다. `mdp/common/prof_revision_sensor_reset.py`는 표준 `ContactSensor.reset`의 timestamp/outdated/force/history/optional tracking 초기화 값을 한 번의 배치 kernel로 쓴다. alias history의 중복 쓰기만 제거한다. 센서 class·PhysX view·필터·용량·갱신 주기·실측값을 바꾸지 않는다. 다른 scene entity reset과 개별 sensor의 직접 reset은 기존 동작을 유지한다. 미지원 buffer layout/dtype은 기존 reset으로 처리한다. pointer 재할당은 descriptor를 갱신한다. v3-1의 실제233개 buffer에 대해 부분/전체/빈 행 초기화 결과를 원본과 정확히 대조했고, 이후 정책접촉30,322점의 bit 차이0 및 강제실패복구100%를 재확인했다.

전체 task ID·entry point·EnvCfg 상속·runtime·PPO 등록은 유지한다. 원본 Hard-IK에 `fast_initial_collision_fk=True`, `fast_paired_tactile_projection=True`, `fast_contact_sensor_reset=True`, `prefetch_reset_scenes=True`를 추가하여 하위 환경에 상속한다. 원본에도 하위v1부터 있던 `reset_recovery_enabled=True`, scene2round/hand1batch를 적용한다. 하위 환경의 기존 복구 수치는 그대로다.

물체 종류/scale, 스폰/목표 영역·거리, 장애물 수, 손 각도/접힘/외부확률, collision/IK조건, 가시 OBB 중심 계약, 관측108D/176D·행동12D·물리dt/decimation·성공/실패/timeout·커리큘럼을 유지한다. 난수 호출의 배치 시점이 달라지므로 기존 seed의 rollout까지 bitwise 동일하다는 뜻은 아니다.

보호대상 PPO/model/runner/reward 및 obstacle protection/state66파일은 변경 전 SHA256과 모두 같다. 기존 체크포인트 schema·정규화·optimizer·네트워크 크기를 변경하지 않았다. 비교 산출물은 `protected_files.json`, 각 stress `result.json`의6환경 최종 config차이에 있다.

원래 손/scene 생성기·자세 bank·fast 분기 외 원본 촉각 chunk 함수의 AST가 변경 전과 동일함을 추가로 검사했다.

## 검증과 미검증

CPU/CUDA 회귀225개 통과(20.01초). `test_prof_revision_scene_queue`는 행별 소비/metadata 동기화/geometry·설정 무효화, optional 계획 예산 소진 시 원상복원 및 OOM 비은폐를 검사한다. `test_prof_revision_collision_fk`는 분기 FK/box/부분배치를, `test_paired_tactile_projection`은 실제17개 hull·회전·양면·중복접촉·경계 chunk 원본복귀를 검사한다. `test_prof_revision_sensor_reset`은 부분/전체/빈 행과 slice/mask/음수/scalar 인덱싱, NaN/boolean/history 및 비대상 행 보존을 검사한다. 기존 모델 gradient/checkpoint/export 및 v4·초기화·관측·정밀보상 회귀도 포함한다. ONNX 기존 deprecation과 최종 실행은 테스트 캐시 plugin을 끄고 통과했다. 이전 실행의 캐시 쓰기 권한 경고 외 추가 실패는 없다.

CUDA Graph 추가 전 GPU 계열 검사: 원본/v1/v2/v3/v3-1/v4 각각64환경×정규reset25회, 손 후보 전부 실패/packing 전부 실패 각1회, checkpoint정책180step을 실행했다. 두 강제 실패 복구율은 모든 환경에서100%였다. 원본에는model24100, v1은9900, v2는10300, v3은4650, v4는2200을 로드했다. v3-1은 아직 이 검증의 자체 checkpoint가 없어 부모v3의4650으로 네트워크/입력 호환성과 rollout을 검사했다.

| 환경 | 대조한 실제 접촉점 | 촉각 bit 차이 | 강제 실패 복구 |
| --- | ---: | ---: | ---: |
| 원본 | 9,481 | 0 | 100% |
| v1 | 46,872 | 0 | 100% |
| v2 | 34,179 | 0 | 100% |
| v3 | 15,936 | 0 | 100% |
| v3-1 | 30,322 | 0 | 100% |
| v4 | 15,231 | 0 | 100% |

총152,021점/9,541chunk를 같은 실제 contact buffer로 원본·최적화 분류에 입력했다. 가중 전 force 합 최대차는 v1/v2의1.907e-6N, 다른 환경은0이었다. bit 차이는0이었다. TF32는 train.py와 같이 켰다. 이 단계의 결과는 `family_hybrid_final/summary.json` 및 각 환경의 `result.json`에 있다. `family_final.json`, `family_guarded/`, `family_guarded_extra/`는 이전 보수 경로의 검증 이력이다.

선계산 전후 실제 joint/velocity/object state/OBB/action/current hand drive가 bitwise불변이었다. 소비 시 활성 물체의 world pose와 손 drive가 저장한 native 계획과 일치하는 검사도 v3-1/v4에서 추가했다. 위치·목표 분포 검사는 native가 제한하는 `sweep_dir`의 길이를 사용한다. 최초 검사기의 v3-1 OBB–goal 거리5–10cm assertion은 원래 Command가 root+delta를 쓰는 것과 혼동한 검사 오류였으며, 수정 후 root delta와 가시 OBB–goal 거리를 따로 기록했다. 비대칭 타겟의 두 중심 차이는 기존 동작이고 이번 성능 작업에서 Command/보상 기준을 변경하지 않았다.

변경 전549개 Python 중 기존4개만 수정하고 나머지545개 SHA256은 모두 불변이다. helper4개·회귀4개를 추가했으며 전체557개 Python compile 검사를 통과했다. `final_audit.json`, `final_source_manifest.json`에 최종 대조를 기록했다.

## 최종 측정과 종료 판단

RTX4070/Win11/2048환경/headless/seed137, 기존 checkpoint resume 및 동일 PPO/36step rollout 조건이다. 일반 학습 구간은 profiler 없이 실행했다. `run_with_tail.py`는 원래 train.py를 실행하고 **학습 측정이 끝난 뒤** 별도36step에서 원본 촉각 대조를 수행한다. 별도 검증 구간 시간은 collection 성능 수치에 섞지 않는다. scene 선계산은 평소 collection 타이머에 포함하며 최초 scene/커널/graph 준비는 startup이다.

| 환경/시점 | 측정 iteration | collection 평균(초) | 최대(초) | 코드 단계 |
| --- | ---: | ---: | ---: | --- |
| v3 변경 전 | 3 | 10.698 | 11.105 | 최적화 전 |
| 원본 | 6 | 5.717 | 5.966 | CUDA Graph 추가 전 |
| v1 | 6 | 6.828 | 7.046 | 최종 코드 |
| v2 | 6 | 6.302 | 6.532 | 최종 코드 |
| v3 | 12 | 6.139 | 6.614 | CUDA Graph 추가 전 |
| v3-1 | 8 | 6.622 | 6.868 | CUDA Graph 추가 전 |
| v4 | 6 | 6.580 | 6.805 | CUDA Graph 추가 전 |

최종 코드에서 시간이 가장 길었던 v1/v2를 다시 측정했다. 나머지4개 환경의 표 수치는 CUDA Graph 추가 전 측정이며 최종 코드의 전수 성능 보장으로 인용하지 않는다. `final_benchmarks.json`은 최종/중간 단계를 구분한다. `verified_graph_final/summary.json`과 `v1_graph_validated/`가 최종 원본이다. 체크포인트 iteration 복구·정상 완료·scalar 개수·저장한 전체 모델/optimizer/정규화 tensor의 유한성을 확인했다.

| 최종 코드/2048환경 | 별도 대조 접촉점 | bit 차이 | 힘 합 최대 수치차(N) |
| --- | ---: | ---: | ---: |
| v1 | 439,467 | 0 | 3.81469727e-06 |
| v2 | 255,933 | 0 | 3.81469727e-06 |

권장5초에는 도달하지 못했다. v1의 최종6회 평균은7초 미만이지만 최대7.046초로 단발 초과가 있었다. 모든 seed·장기학습·모든 iteration이7초 미만이라는 보장은 하지 않는다. 원본의 별도 startup(scene 생성/simulation start 약28.77/99.14초)은 이 작업의 단축 목표가 아니다.

12월2일 사용자가 “구조적으로 더 이상 줄일 수 없다면 적당히 만족하고 종료”하도록 지시했다. PPO/reward/physics 주기를 보존한 현재 성과에서 추가 최적화와 남은4개 환경의 전체 재측정을 중단한다. 현재 결과는 평균 개선과 단발 초과를 함께 보고하며, 불가능한 시간 상한을 달성했다고 처리하지 않는다. 리셋 복구의 장기 무중단 보장이나 임의로 잘못된 자산 설정의 무조건 복구도 이번 검사 범위를 벗어난다.

실패한 실험·프로파일·검증 실행기는 workspace `outputs/hard_ik_perf/`에 보존한다. 일반 학습과 resume 명령은 기존 `src/inspire_sweep_baseline/scripts/train.py`를 그대로 사용한다.
