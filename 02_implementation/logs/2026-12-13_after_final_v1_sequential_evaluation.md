# After-Final-v1 model17900: 기존 6배치 연속 호출 평가·녹화

## 요청과 비교 범위

사용자가 지정한 `logs/TEMP/2026-12-13/inspire_sweep_after_final_v1/2026-12-12_19-34-53/model_17900.pt`로 기존 `outputs/v6_sequential_sweeping_grid_20261210`과 같은 연속 실행 테스트·결과 정리·환경 녹화를 수행했다.

참조 grid는 18개 에피소드가 아니라 **6개 에피소드의18개 계획 호출**이다. 기존 V6 원본 에피소드1/3/5/7/9/11을 표시 Episode1–6으로 대응시켰다.2회·3회·4회 연속 호출 배치가 각2개이며 차수별 계획 분모는6/6/4/2다. 이번 모델의 결과로 재선별하거나 성공 배치를 추가 탐색하지 않았다. 각 배치 최종 평가1회이며 실패·미실행을 모두 보존했다.

이전 배치/초기 상태는 현재 `outputs/videos/2026-12-10/v6_continuous_alternating`에 있으므로 원래 스크립트의 `videos/2026-12-10` 경로 대신 이동된 실제 파일을 읽었다. 기존 자료를 옮기거나 수정하지 않았다.

## 정책·초기화·호출 전환

- task: `Inspire-Sweep-After-Final-v1`, 등록된 `AfterFinalV1EnvCfg`와 `AfterFinalV1PPORunnerCfg`를 사용한다. runtime은 해당 task의 `ProfFinalGoalSpawnV6Env` 계통이며 평가용 연속 lifecycle만 확장했다.
- checkpoint SHA256: `dcab370840fb27149fb6bdbbff72b5aec07054452909bfb0e89f3d00319e44d1`
- geometry startup seed280812, 단일 환경, 물리100Hz·정책/trace50Hz·렌더 pose25Hz다. 실제 모델의 장애물 encoder는 LeakyReLU(.01)이며 strict runner load를 사용했다.
- 학습 저장 설정과 실제 평가의 native 설정에서 dt.01·decimation2·10초 deadline·max_obstacles10·fingerprint_alignment·장애물16슬롯을 확인했다. actions/observations/rewards/events는 등록 설정에서 변경하지 않았다. 평가 성공/정지 전환 term·debug 표시·render interval·단일 환경 버퍼만 평가용으로 변경했다.
- 각 에피소드 시작에서 native reset으로 이력들을 초기화한 뒤, 참조 에피소드의 robot root/관절 위치·속도/전체 물체/선반/active mask/이전 action과 OSC tensor 상태를 복원했다. 기하 bounds 차이0, 관절/action/제어 상태는 동일하며 PhysX write/read를 거친 물체·선반 state의 최대 float 차이는2.98023e-7로1e-6 허용 범위 안이다. 모든 PhysX/contact/sensor 내부 이력까지 이전 실행의 bitwise 복제라고 주장하지 않는다.
- 호출 간에는 물리·관절·action/controller 상태를 리셋하지 않는다. 서로 다른 target을 LEFT(선반−Y)/RIGHT(+Y) 교대로 지정한다. 이전과 동일한 실시간 목표 생성 규칙을 적용한다. 실제 다음 대상 위치에 상대 목표 템플릿을 옮기고, 불가능하면 현재 기하에서5–15cm·좌우 방향·목표 경계·이동 통로를 만족하는 후보 중 가까운 것을 고른다. 호출 중 목표는 고정한다.
- 호출마다 현재 장면을 정면 observer로 다시 관측한다. After-Final-v1의17-body/부피 기준 overflow observer, native OBB noise, BASE Y 오름차순 슬롯/1% 누락·압축/1% 인접 교환을 적용했다. 물체를 재배열하지 않으며 관측 행만 구성한다. 각 호출 안에서는 OBB world snapshot을 유지하고 EEF 좌표 변환은 매 step 갱신한다.
- 전환 조건: XY≤30mm 연속1초, 또는 대상과 손 모두 선속도≤20mm/s·각속도≤.25rad/s가 연속3초(호출 시작2초 이후부터 정지 시간 누적), 또는10초 timeout이다. 물리 실패가 없으면 오차 실패 후에도 다음 호출을 시도한다. 물리 실패, 다음 대상 관측 불가, 기존 참조의 시작 영역/목표/실제 통로 조건 불만족 시 남은 호출은 미실행이다.
- 성공은 최종 native tracked target OBB 중심–goal의 XY norm≤30mm이고 물리 실패가 없는 경우다. 전환용1초 dwell과 별도 판정이다. 다음 대상에 대한 기존 참조 범위 검사를 유지했으므로 JSON의 `native V6 start domain`은 모델 버전이 아니라 참조 테스트의 기하 검사 메시지다.

평가 전용 코드는 `outputs/after_final_v1_sequential_20261213`에 추가했고 학습 소스나 task 등록을 수정하지 않았다. 이전 스크립트를 그대로 실행하지 않고 새 정책의 관측 슬롯/observer 계약을 반영했다.

## 최종 결과

셀은 성공 여부 / 최종 XY오차(mm)다. —는 계획이 없는 셀이고 미실행과 구별한다.

| Episode | 계획 호출 | 1회차 | 2회차 | 3회차 | 4회차 |
| --- | ---: | --- | --- | --- | --- |
| 1 | 2 | 성공 / 12.45 | 실패 / 269.91 | — | — |
| 2 | 2 | 성공 / 9.63 | 실패 / 69.82 | — | — |
| 3 | 3 | 성공 / 6.16 | 실패 / 32.55 | 실패 / 42.47 | — |
| 4 | 3 | 성공 / 7.62 | 성공 / 11.14 | 미실행 | — |
| 5 | 4 | 성공 / 3.50 | 실패 / 33.15 | 미실행 | 미실행 |
| 6 | 4 | 성공 / 5.39 | 성공 / 20.82 | 실패 / 288.82 | 미실행 |

계획18회 중14회 실행·8회 성공·6회 실행 실패·4회 미실행이다. 계획 분모 성공률44.44%, 실행 분모 성공률57.14%다. 모든 계획 호출이 성공한 에피소드는0/6이다. Episode1의2회차와 Episode6의3회차는 `object_fall_or_tilt`로 물리 종료했다. Episode4의3회차, Episode5의3·4회차는 다음 대상의 기존 시작 영역 이탈 때문에 실행되지 않았고, Episode6의4회차는 직전 물리 실패로 실행되지 않았다.

| 차수 | 성공/계획 | 실행 수 | 성공률(계획 분모) | 평균 XY오차(mm) | XY오차 분산(mm²) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 6/6 | 6 | 100% | 7.460 | 8.555 |
| 2 | 2/6 | 6 | 33.33% | 72.896 | 8093.118 |
| 3 | 0/4 | 2 | 0% | 165.647 | 15171.510 |
| 4 | 0/2 | 0 | 0% | 결측 | 결측 |

오차는 실패를 포함한 실행 호출만 집계한다. 미실행을0으로 채우지 않았다. 분산은 radial XY norm의 모집단 분산(ddof=0)이며 x/y별 분산이나 반복 시행 간 분산이 아니다. 차수2/3의 평균과 분산은 큰 물리 실패 오차의 영향을 받으므로 개별 값을 함께 읽는다.

이번6개 고정 사례에서는 첫 호출6/6 성공과 이후 성능 저하가 관찰됐다. 기존 V6 grid의15/18 성공과 나란히 볼 수 있는 CSV도 저장했지만, 이 배치들은 원래 V6 결과를 보고 선별한 사례다. 초기 hand pose가 새 모델의 native 초기화 분포와 다르고 관측/센서 cache도 완전한 과거 재현이 아니므로, 모집단 성능이나 정책 개선/악화의 인과효과로 해석하지 않는다.4회차 실제 실행 표본은0개다.

## 영상과 재사용 자료

6개 에피소드 전부 Top Down/High Angle720×480·25fps로 녹화했다. 원본12개와 두 시점 합본1440×544 6개, 총18개다. 정책 평가 중 저장한 물리 pose를 같은 simulator에서 이어 렌더링했으며 녹화용으로 정책을 다시 실행하지 않았다. 마지막1초는 결과 패널/마지막 자세 유지이고 추가 시뮬레이션이 아니다. target bounds/3cm goal 마커는 평가 후 표시만 추가했다.

- [전체 배치·결과·영상 갤러리](../../../../outputs/videos/2026-12-13/after_final_v1_sequential/index.html)
- [기존과 같은 결과 grid PNG](../../../../outputs/after_final_v1_sequential_20261213/sequential_sweeping_grid.png) · [PDF](../../../../outputs/after_final_v1_sequential_20261213/sequential_sweeping_grid.pdf) · [SVG](../../../../outputs/after_final_v1_sequential_20261213/sequential_sweeping_grid.svg)
- [6개 배치와 실제 경로](../../../../outputs/after_final_v1_sequential_20261213/scene_plans.png)
- [전체 결과표·조건](../../../../outputs/after_final_v1_sequential_20261213/results_table.md)
- [계획18회 전체 호출 CSV](../../../../outputs/after_final_v1_sequential_20261213/stage_results.csv) · [차수별 평균/분산/중앙/P95 CSV](../../../../outputs/after_final_v1_sequential_20261213/call_statistics.csv)
- [V6 기준 결과와 행별 비교 CSV](../../../../outputs/after_final_v1_sequential_20261213/reference_comparison.csv) · [50Hz 궤적 요약 CSV](../../../../outputs/after_final_v1_sequential_20261213/trajectory_50hz.csv)
- [영상·로그·결과 ZIP](../../../../outputs/videos/2026-12-13/after_final_v1_sequential/videos_and_results.zip)
- [검증 JSON](../../../../outputs/after_final_v1_sequential_20261213/verification.json) · [소스/참조/정책 감사](../../../../outputs/after_final_v1_sequential_20261213/audit.json)

호출별 CSV에 완료 이유·물리 실패·다음 호출 차단 이유·시간·목표 dwell·누적 성공·대상 이동/경로 길이·다른 활성 물체의 최대/평균 peak 이동·root 기준 오차도 저장했다. 각 에피소드 `trace.json`은50Hz action·물체17개 전체13D state·EEF 위치·목표·속도/정지/dwell 지표, `initial_state.pt`는 초기 물리/관측·제어/bounds/active, `frames.pt`는25Hz 렌더 pose다. `metadata.json`에는 호출별 clean/noisy target, obstacle sources·슬롯 순서·mask와 정확한 전환 상태 대조를 남겼다.

## 재현과 검증 범위

```powershell
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/after_final_v1_sequential_20261213/run.py --headless --device cuda:0
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/after_final_v1_sequential_20261213/analyze.py
```

초기 복원 구현에서 새 OSC의 아직 생성되지 않은 tensor 필드가 None인 경로를 처리한 뒤 최종6개를 실행했다. 실패 시도의 로그/audit는 별도 보존했다. 최종 실행에서 소스603개·지정 모델·참조18개 파일의 SHA 불변을 확인했다. 모든 호출 전환에서 물리/action/controller tensor 보존, 에피소드 내 물리 reset0을 확인했다.

실제 rigid pose와 각 호출 관측 중심의 local offset으로50Hz tracked target 오차를 별도로 재구성해 기록 거리와 대조했다. 최대 차이5.30e-8m였다. 목표가 호출 내 고정인지, 각 종료의1초 dwell/3초 정지/10초 timeout을 원시 속도와 거리에서 재계산했다. 별도 `verify_arithmetic.py`는 원시 metadata에서 Python statistics.mean/pvariance로18계획·14실행·8성공 및 차수별 평균/분산을 독립 대조했다. HTML40개 로컬 링크와6개 video player를 확인했다.

18개 영상5205frame 전체 decode·25fps·크기·움직임·frame 수 검사와 ZIP CRC를 통과했다. grid PNG·초기/종료 두 시점 이미지를 직접 확인했다. ZIP은26.8MiB이며 원시 trace/initial/frames와 검증 기록을 포함한다. 변경 문서2개의 수식 검사, 이 문서의 외부 포함 링크13개·인계의 내부 링크394개 검사, 양 저장소 diff check를 통과했다. 검증 범위는6개 단일 실행의 결과·재생·산술이며 반복적 성공률 일반화는 포함하지 않는다.
