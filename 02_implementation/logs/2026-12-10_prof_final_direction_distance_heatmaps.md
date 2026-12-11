# Final-v0·GoalSpawn-v6 방향×거리 자연 샘플 평가

[기존 중앙 시작 8방위 분석](2026-12-08_prof_final_v0_center_direction_accuracy.md) · [실행 드라이버](../../../../outputs/prof_final_direction_distance_20261210/run.py)

## 요청과 변경 범위

첨부 그림은 기존 Final-v0 model12850의 중앙 반경10cm 시작 8방위 성공률·최종 XY 오차 분석이다. 사용자 요청은 v0·v6 최신 정책을 비교하고, 방향을 `[0°,10°)`부터36구간, 초기 목표 거리를 `[5cm,6cm)`와 같은1cm 구간으로 나누는 것이다. 각도·거리·성공 여부에 따른 강제 샘플링이나 재시도 채우기를 적용하지 않는다. 생성되지 않은 조합은 관측 수0·비율과 오차 결측으로 보존한다.

환경 직접 수정이나 새 환경 생성 없이 outputs 아래 평가·분석 코드를 추가했다. 기존 등록·EnvCfg·runtime·Scene·Command·Event·reset·Observation·Action·Reward·Termination·Curriculum·PPO와 자산을 유지한다. 평가용 seed·clone 수·출력 경로·debug drawing만 지정하며, 기존 검증 수집기와 같은 PhysX found/lost aggregate pair capacity `2**22`를 사용한다. v0 native 기본 `2**25`와의 차이는 버퍼 예약 용량이다.

작업 기준 root commit은 `a799b9c68f89d4c90dea793a99fb6918d84deae3`, 문서 submodule commit은 `91583d72ebebfedfaff4d520621de6940a223e58`이다. 작업 전 root의 `docs/SSH.md`, 촬영 스크립트, IsaacLab 및 문서 submodule의 기존 미커밋 변경과 영상 산출물이 있었다. 해당 변경을 보존하며 커밋·학습 로그 정리를 수행하지 않는다.

## 정책·환경과 표본 설계

정책은 다음 경로의 최신 run과 그 run의 가장 큰 iteration을 선택하고 실제 파일 SHA256을 audit에 고정한다.

- Final-v0: `logs` 아래 정확한 `inspire_sweep_prof_final_v0` 디렉터리. 현재 `logs/TEMP/2026-12-04/inspire_sweep_prof_final_v0/2026-12-03_22-39-44/model_12850.pt`.
- GoalSpawn-v6: 사용자 지정 `logs/TEMP/2026-12-10` 아래. 현재 `inspire_sweep_prof_final_goal_spawn_v6/2026-12-07_15-57-29/model_37100.pt`.

등록 ID는 각각 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-v0`와 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6`다. v0는 `ProfFinalEnvCfg`/`ProfFinalEnv`, v6는 `ProfFinalGoalSpawnV6EnvCfg`/`ProfFinalGoalSpawnV6Env`를 그대로 사용한다. full sensor·deterministic inference이며 각 clone의 첫 완전한 에피소드만 자동 reset 직전에 수집한다.

기본 실행은 seed당1,000 clone이다. 새로운 seed는28001/28212/28423/28634/28845/29056/29267/29478/29689/29900이며, 첫2개 seed에서 두 환경의 장면을 두 정책 모두에 교차 적용한다. 두 정책을 동일한4,000개 장면에서 비교한다. 총 정책 실행 결과24,000개이며, 각 정책의 native10,000개와 matched4,000개는 일부가 겹친다. 다른 scope 행을 합쳐 독립 표본 수로 해석하지 않는다.

기존 v0 원본4,000개는 체크포인트·환경 core Python 전체 hash가 현재와 일치하여 검증 후 재사용한다. v0는 새6개 seed×1,000개와 기존 seed1711/1912/2113/2314 각1,000개를 합쳐 native10,000개다. v6는 새10개 seed×1,000개다. 추가 교차4,000개를 포함하여 새로운 실행은20,000개다. 구형4,000개에 없는 경로 길이·항별 보상 등 추가 telemetry는 빈칸으로 두고 `extended_telemetry_available`과 집계별 `samples_<metric>`에 유효 수를 저장한다. `--fresh-final`로 재사용을 끌 수 있다.

2,000 clone 본 평가의 환경 초기화가 약4분으로 길어 실제 기본 배치를1,000개로 조정했다. 물체 종류 이름 기록에서 고속 runtime에 없는 속성을 참조한 오류를 정책 실행 전 발견했고, 자산의 `REVISION_OBJECT_KINDS` 상수 import로 수정했다. 실패 JSON/로그는 `initial_metadata_failure.*`에 보존한다. 수정 후32 clone 전체 에피소드·추가 telemetry·항별 보상 수집 시험을 다시 통과했다. 해당 smoke 표본은 본 평가에 포함하지 않는다.

정책 선택은 matched 전체의 native 성공 수가 큰 쪽, 동률이면 전체 최종 XY 평균 오차가 작은 쪽, 다시 동률이면 P90이 작은 쪽이다. matched는 v0·v6 native reset 분포를50:50으로 혼합한 평가 집단이다. 두 환경의 최초 물리 상태 hash와 초기 목표·추적점·물체 중심 좌표 일치를 대조한다. v0와 v6의 native reset·거리 분포가 다르므로 각자의 native 성공률만으로 정책 우열을 단정하지 않는다.

최초 두1,000개 cold 실행 후, 반복 초기화 비용을 줄이기 위해 `prepare_batch.py`/`batch_evaluate.py`를 추가했다. 각 환경의 native geometry/physics pool을 유지하고 seed마다 전체 native reset을 호출한다. 이는 native 학습과 같은 고정 clone 형상/scale/물성에서 여러 장면을 생성하는 방식이다. 실제 `ProfRevisionEventsCfg.object_physics`는 reset 항이 아니라 startup의 `initialize_physics`이며 부모 계약대로 유지한다. 위치·목표·손 자세는 reset 분포로 추출하며 각도·거리 선택은 없다. 물체 형상/scale/물성이10,000개 모두 독립 재추출된 표본이라는 의미가 아니다. `startup_geometry_seed`와 `geometry_cluster_id`로 반복된 geometry/physics clone을 식별한다. `--fresh-process`로 매 seed마다 새 환경을 만들 수 있다.

같은 seed의 두 정책에는 첫 reset 전의 native 난수 Generator와 인증 pose cache를 복제·복원한다. 방향이나 결과를 선택하지 않고 동일한 native 장면을 재현하기 위한 replay이다. 일반 seed의 reset에는 개입하지 않는다. persistent paired 실행은 초기 자세/관측 기준점 hash에 더해 질량·관성·마찰 buffer hash를 비교한다. 초기 policy/obstacle 관측은 저장한 PT를 직접 읽어 별도로 대조한다. 이미 완료된 cold pair는 같은 seed의 독립된 초기화로 재현했으며 추가 dynamics hash는 없고 해당 CSV 필드는 결측이다.

persistent 시험의 첫 에피소드는 통과했으나 두 번째 reset이 추론 모드 밖에서 inference tensor를 수정하여 실패했다. `initial_persistent_reset_failure.json`과 해당 수집기 `batch_evaluate_v1.py`를 보존하고, 전체 배치의 load/reset/rollout을 `torch.inference_mode()` 안에서 실행하도록 수정했다. 원래 rollout도 추론 모드였으며 환경·보상 계산식 변경은 없다. 수정 전 완료된 seed28212 v0와 수정 후 같은 seed v6의 초기 자세·질량/마찰 hash 및 실제 policy/obstacle 입력이 정확히 일치했다. 실패한 reset은 결과 통계에 포함하지 않는다.

## 지표와 그림 정의

방위는 기존 그림과 같이 선반 좌표 N=안쪽−X, E=+Y, S=로봇/전면+X, W=−Y이다. 초기 tracked point에서 목표로 향하는 벡터의 `atan2(dY,-dX)`를0–360도로 변환한다. 기존 중심±22.5도 구간과 달리 이번에는0도부터10도씩 경계로 자른다. 거리는 같은 벡터의 XY 길이이며 실제 실수값의 cm 단위 내림으로 구간을 결정한다. 반올림하거나 샘플 위치·목표를 변경하지 않는다.

기존 분석과의 일관성을 위해 기본 구간은 추적점 기준이다. 지각 OBB와 실제 물체 중심은 다르므로 native 명목5–10cm/5–15cm 경계를 조금 넘을 수 있다. 해당 에피소드를 자르지 않고 공통 거리 축에 추가한다. CSV에는 실제 OBB 중심–목표 거리·방향 및 명목 `sweep_dir`도 별도로 저장하여 추후 기준을 바꿀 수 있다.

기존 그림과 연결되는 `native_center`는 초기 실제 물체 OBB 중심의 선반 XY 반경10cm 이하만 선택한다. `native_all`도 함께 제공하고 전체 에피소드 CSV에는 중앙 포함 여부를 기록한다. matched에도 동일한 중앙 보충 집계를 제공한다.

성공은 native 종료 flag이며, 오차는 성공·실패·조기 종료를 모두 포함한 reset 직전 tracked point–goal XY 거리다. 평균·중앙값·분산(ddof0)·표준편차·RMSE·Q1/Q3/IQR·P05/P10/P90/P95/P99·최소/최대와 성공만의 보충 오차를 저장한다. 성공률 Wilson95% 구간은 독립 에피소드를 가정하는 기술적 근사이며 반복 geometry/clone 군집이나 학습 seed의 불확실성을 보정하지 않는다. 군집 재표집에는 `geometry_cluster_id`를 사용한다.

원형 그림의 각도는 목표 방향, 반지름은 초기 목표 거리(cm), 색은 성공률 또는 최종 XY 오차다. 기본 오차 그림은 전체 결과 평균이며 중앙값 그림도 저장한다. 표본 수 그림과 CSV를 함께 제공한다. 모든36방위×공통 거리 축을 명시하여 관측이 없는 칸을 회색으로 두며 보간하지 않는다. 빈 구간은 구조적 불가능을 입증하지 않으며, 이번 자연 표본에서 관측되지 않았다는 의미다.

원시 CSV에는 실수 각도·거리, 물체 종류/scale/yaw/크기, 손 자세·초기 drive·가시 OBB 수·장애물 수, 초기/최종 물체·손·목표 좌표, 모든 종료 flags, 최소 오차·최초 목표 진입/접촉 step·체류/접촉 비율, 최대 변위·진행·횡오차, 매 policy step 경로 길이, 활성 장애물 실제 중심 최대 XY 이동량, 가시 장애물 추적점 최대3D 이동량, 접촉 load와 센서 유효성, 최대 속도, 항별 누적 보상도 포함한다. 물체 중심 이동량과 가시 추적점 이동량은 서로 다른 정의다. 접촉 load는 기존 보호 센서의 값으로 선반 정적 접촉 잔차 근사가 포함되며 정확한 접촉 역학 측정으로 해석하지 않는다.

궤적 CSV는5Hz의 첫 에피소드 live frame과 정확한 종료 frame을 저장한다. 각 run의 원시 JSON·config JSON·초기 snapshot PT를 함께 보존하여 정책/critic 관측·관절·OBB·회전·활성 마스크도 재사용할 수 있다.

## 실행과 검증

Windows workspace root의 Isaac Lab conda Python을 사용한다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_direction_distance_20261210/prepare.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_direction_distance_20261210/prepare_batch.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u outputs/prof_final_direction_distance_20261210/run.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_direction_distance_20261210/analyze.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_direction_distance_20261210/verify.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_direction_distance_20261210/plot.py
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/prof_final_direction_distance_20261210/package_results.py
```

`prepare.py`는 기존 검증 수집기를 변경 횟수 assertion과 함께 복제하고 telemetry만 추가한다. `run.py`는 체크포인트와 수집기 hash·환경·seed·clone 수가 일치하는 완료 run만 재사용한다. core Python 파일은 시작·종료 해시를 대조하며 원본 학습 로그를 쓰거나 정리하지 않는다.

최초 sandbox 실행은 기본 ground USD의 외부 S3 접근이 제한되어 초기화에 실패했다. 정책 실행 전 `default_environment.usd`의 `FileNotFoundError`를 실패 JSON에서 확인했다. 같은 pilot 경로의 재실행 결과가 실패 파일을 대체했으므로 최초 실패 이력은 이 문서에 남긴다. Isaac Sim 자산 다운로드와 설치 경로 캐시 접근을 허용한 재실행으로 해결했다. 그 외 환경/물리 설정 우회는 하지 않았다.

## 완료된 정책 비교

두 환경×2개 seed의 동일4,000개 장면에서 초기 자세·입력 일치를 확인했다. persistent pair에는 질량/관성/마찰 buffer hash 일치도 적용했다. 기본 선택 기준인 native 성공 수로 v6 model37100을 선택한다.

| 평가 장면 | 장면 수/정책 | v0 성공 | v0 성공률 % | v6 성공 | v6 성공률 % |
| --- | ---: | ---: | ---: | ---: | ---: |
| v0 native reset 장면 | 2,000 | 1,633 | 81.650 | 1,716 | 85.800 |
| v6 native reset 장면 | 2,000 | 1,194 | 59.700 | 1,553 | 77.650 |
| 동일 비중 혼합 | 4,000 | 2,827 | 70.675 | 3,269 | 81.725 |

v6가442개,11.05%p 높았다. 이는 이번 체크포인트·평가 집단의 비교이며 학습 seed의 일반적인 우월성을 입증하지 않는다. 각자의 native 분포에서 얻은 성공률끼리의 직접 비교와 구분한다. v0 native10,000개는8,247성공(82.47%)으로 수집 완료했다.

## 최종 산출물과 검증

전체24,000개 수집·집계·독립 검증을 완료했다. 새로운20,000개와 hash가 동일한 기존 v0 4,000개이며, 각 정책 native10,000개와 추가 cross4,000개로 구성된다. 선택 정책은 GoalSpawn-v6 model37100(SHA256 `6c78c4611a3f15ec8cf42ccf538750a735c445470b7059b7ec57f42b97cd9b02`)이다. v0는 model12850(SHA256 `4a226186599e68cba3df1bb2ca0d55a8327db1b9dc8cc808d41cc7578fbfe146`)이다.

| 정책·native 모집단 | 표본 | 성공 | 성공률 % | 전체 평균 오차 cm | 중앙값 cm | P90 cm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| v0 전체 시작 | 10,000 | 8,247 | 82.4700 | 1.917535 | 1.418970 | 3.952425 |
| v0 중앙 반경10cm | 3,295 | 2,891 | 87.7390 | 1.665119 | 1.290384 | 3.227704 |
| v6 전체 시작 | 10,000 | 7,779 | 77.7900 | 2.450272 | 1.569734 | 5.567494 |
| v6 중앙 반경10cm | 2,013 | 1,650 | 81.9672 | 2.192264 | 1.475577 | 4.425757 |

서로 다른 native 분포의 위 수치를 정책 선택 기준으로 사용하지 않았다. 동일4,000개 장면에서 전체 평균 오차는 v0 2.784090cm 대 v6 2.164731cm, P90은6.418974cm 대4.759476cm다. 두 정책 모두 성공2,603개, v0만 성공224개, v6만 성공666개, 둘 다 실패507개로 성공 수 차이442개가 재현된다.

주요 산출물:

- [결과 묶음 ZIP](../../../../outputs/prof_final_direction_distance_20261210/direction_distance_results_20261210.zip): 전체 CSV·그림 PNG/PDF/SVG·지표 사전·실행/분석 코드·설정·검증·manifest.
- [선택 v6 중앙 시작 성공률/평균오차 원형 그림](../../../../outputs/prof_final_direction_distance_20261210/selected_native_center_mean.png) · [중앙값 오차 그림](../../../../outputs/prof_final_direction_distance_20261210/selected_native_center_median.png).
- [v0/v6 중앙 시작·표본 수 공통 척도 비교](../../../../outputs/prof_final_direction_distance_20261210/native_center_heatmaps.png) · [전체 시작 비교](../../../../outputs/prof_final_direction_distance_20261210/native_all_heatmaps.png) · [동일 장면 비교](../../../../outputs/prof_final_direction_distance_20261210/matched_all_heatmaps.png).
- [24,000개·261열 개별 결과 CSV](../../../../outputs/prof_final_direction_distance_20261210/episodes.csv) · [방향×거리3,456행 집계](../../../../outputs/prof_final_direction_distance_20261210/direction_distance_statistics.csv) · [4,000개 짝지은 결과](../../../../outputs/prof_final_direction_distance_20261210/paired_comparison.csv).
- [1,198,432행 궤적 CSV](../../../../outputs/prof_final_direction_distance_20261210/trajectories.csv) · [열/단위/정의 CSV](../../../../outputs/prof_final_direction_distance_20261210/column_dictionary.csv) · [전체 정의 JSON](../../../../outputs/prof_final_direction_distance_20261210/data_dictionary.json).
- [전체 통계·출처 JSON](../../../../outputs/prof_final_direction_distance_20261210/summary.json) · [독립 검증](../../../../outputs/prof_final_direction_distance_20261210/verification.json).

거리 축은 실제 관측 범위를 포함한4–16cm이며1cm×36방위를8개 policy/scope 조합에 명시했다. 원래 명목 범위5–10cm/5–15cm 밖의 작은 구간도 추적점 기준 관측값으로 남긴다. v6 native 중앙 그림은432칸 중367칸 관측·65칸 결측이며 관측 칸의 표본 수 중앙값5개(범위1–16)다. v0 중앙은195칸 관측·237칸 결측이며 중앙값17개(범위1–31)다. 결측은 구조적 불가능 확정이 아니라 이번 표본의 미관측이다. 빈 칸의 비율·오차는 CSV 공란이며 그림은 회색이다. 소표본 해석에는 표본 수와 원자료를 함께 사용한다.

검증 결과:

- `verify.py`가 분석 모듈을 import하지 않고 CSV를 독립적으로 읽어 전체24,000개 유일 키·기하 오차·중앙 판정·방향/거리 구간 경계·성공 수·모집단 분산·보간 분위수를 재계산했다. 비어 있지 않은 집계2,490개(전체8개 포함)와 빈 셀974개를 대조했다.
- 모든 궤적을 streaming으로 읽어 reset 이후 frame 누출이 없고 에피소드마다 정확한 terminal row가1개씩 있음을 확인했다. 실제 종료 좌표·step·시간·오차가 개별 CSV와 일치했다.
- 네 matched cohort의 policy/obstacle 입력이 비트 단위로 일치했다. dynamics hash가 있는 세 pair의 질량/관성/마찰도 일치했다. cold pair에는 해당 hash가 없으며 동일 seed·코드·startup의 재현 조건을 기록했다.
- 기존 v0 4,000개의 성공3,223개, 중앙1,234개·중앙 성공1,082개가 새 CSV에서 재현됐다. 원시 JSON·체크포인트 hash 및 환경 core Python348개 파일의 작업 전후 동일성을 확인했다.
- 8개 figure를 각각 PNG300dpi·SVG·PDF로 저장했다. 실제 Times New Roman을 사용하며 선택 v6 중앙 두 패널과 정책 비교 여섯 패널을 직접 열어 방위·반지름·색상 척도·빈 칸·표본 수·범례·여백을 확인했다. 관측값 보간·성공 사례 선별·오차 outlier 제거는 하지 않았다.
- ZIP은76개 항목·114,942,520bytes이며 전체 CSV를 포함한다. ZIP CRC 검사 통과, SHA256 `3d1effb1305bd6638aaf81b2b12dcf7b679fb09d86073991c9cace506555dbcb`. `manifest.csv`에 항목별 byte 수·SHA256을 기록했다. 생성/검증/그림/패키징 스크립트 py_compile, 변경 Markdown2개 수식 검사, 내부358·외부33링크 검사(오류0), root/submodule `git diff --check`를 통과했다.

최종 대조: 환경 코드와 등록·EnvCfg·runtime·Scene·Command·Event·관측·행동·보상·종료·커리큘럼·PPO의 소스 변경0개다. 작업 차이는 outputs의 평가/계측/집계/그림/검증 도구, 본 개발 로그와 인계 항목이다. 실제 실험의 seed·geometry pool 재사용·추론 모드·debug/buffer 예약 차이는 위에 명시했다. 학습 로그와 사용자 기존 작업트리 변경을 보존했다.

실물 로봇·새 학습·다른 학습 seed 일반화 및 GPU 재실행의 비트 단위 trajectory 재현은 검증 범위 밖이다. native 분포·거리·형상을 고정한 방향 단독 인과 실험이 아니며, 특정 방향의 낮은 성공률을 방향 하나의 원인으로 단정하지 않는다.
