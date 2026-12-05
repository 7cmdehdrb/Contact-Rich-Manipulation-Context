# 중앙 타겟 고정·목표점별 실제 성공률 평가

## 요청과 변경 범위

사용자는 v0/v1 배치 실패 분석에 이어, 타겟 시작 위치를 선반 중앙에 고정하고 다양한 목표점에서 실제 성공률을 측정하도록 요청했다. 기존 GPU 실행 허용을 유지한다. 앞서 비교한 최신 woFT/v0 model7100, woFT/v1 model11350, woFT-Tactile/v0 model11600, woFT-Tactile/v1 model18800 네 정책을 그대로 사용한다.

학습 환경·관측·보상·종료·제어·PPO 코드는 수정하지 않는다. `outputs/goal_spawn_center_analysis`에 평가 전용 명령 샘플러와 집계기를 추가하고, 기존 `outputs/goal_spawn_v0_v1_analysis/evaluate.py`에는 기본 동작을 유지하는 opt-in `--center-grid`만 추가했다. 원본 학습 로그·체크포인트는 읽기만 한다.

## 방법과 근거

실제 전체 물체 OBB 중심을 shelf-local XY=(0,0)에 맞추도록 고정 yaw −π/2의 bounds 평균을 회전한 offset을 link 초기 위치에서 뺀다. 중앙/목표는 native 손 IK·장애물 배치 전에 지정한다. 완성된 장면의 타겟만 이동하지 않는다.

목표 명령은 12시부터45° 간격8방향 × 반경7·10·15cm, 총24개 절대 XY 좌표다. 각 process384clone(목표당16개), seed1711/1912, 정책4개로 총3,072episode를 계획했다. 각 clone의 첫10초 native episode만 집계하며 auto-reset 전에 종료 사유를 기록한다. 기본 성공은 timeout 시 실제 추적점의 XY 목표 오차≤3cm이고 조기 물리 실패가 없는 것이다. v0의15cm는 학습 거리5–10cm 밖이라고 표시한다.

물체 종류/스케일·손/장애물은 native 랜덤화를 유지한다. 각 물체의 native workspace_bounds를 넘는 목표는 분모에서 제외하고, 나머지 clone 실행을 위한7cm placeholder만 생성한다. 실제 성공 판정 추적점과 전체 OBB 중심은 다른 점이므로 물체 중심 고정과 추적점→목표 실제 거리를 구분한다.

## 고정 목표에서 발견한 초기화 문제와 처리

첫 v1 실행은 RSL wrapper의 초기 reset에서 `Goal-conditioned hand IK budget exhausted: count=25`로 실패했다. 원본 traceback은 [실패 기록](../../../../outputs/goal_spawn_center_analysis/initial_fixed_goal_ik_failure.json)에 보존했다. 기존 v1은 불가능한 외부 손 후보에서 목표를 다시 뽑을 수 있지만, 이번 고정 목표 조건에서는 같은 목표만 반복된다.

평가 프로세스 안에서 native32회 탐색을 그대로 수행하고, 여전히 완료되지 않은 외부 행만 초기화 제외로 표시한다. 다른 clone 실행을 계속하기 위해 해당 행에는 native 내부 손 placeholder를 만들되 그 성공/실패는 정책 성공률에 포함하지 않는다. 내부 손에서도 예산 소진 시에는 assertion으로 중단하며 조용히 제약을 완화하지 않는다. 실제 최초 reset의 제외 mask를 snapshot에 복제하여 이후 auto-reset 상태가 통계에 섞이지 않게 했다.

형상 안전 경계 제외와 외부 손 초기화 제외를 분리한다. 유효 초기화 배치의 성공률 외에도 초기화 실패를 실패로 포함한 end_to_end 성공률을 공개한다. 이는 IK 해의 수학적 부재를 증명하는 검사가 아니라 native 예산 내 시작 배치 생성 여부를 측정한 것이다.

## 산출물과 검증

[목표점별 보고서](../experiments/2026-12-05_prof_final_center_fixed_goal_success.md) · [원시 집계/95% 구간](../../../../outputs/goal_spawn_center_analysis/summary.json) · [실행 목록](../../../../outputs/goal_spawn_center_analysis/matrix.log) · [원본 코드/모델 보존 검사](../../../../outputs/goal_spawn_center_analysis/preservation.json).

각 reset snapshot에서 실제 OBB 중심·목표 좌표 오차20µm 이내를 검사한다. episode 성공 조건과 종료 flag의 일치, 목표별32회 시도, 제외 사유와 분모, 같은 환경/seed의 두 관측 조건 초기 물리 hash 일치를 검사한다. 생산 코드345개와 기존 checkpoint5개 hash를 전후 대조한다. 그림은 실제 집계로 그린 목표별 heatmap과 중앙 확대 위치도이며 렌더 육안 검사를 수행한다.

중앙 고정과 동시에 목표 분포를 균등 grid로 바꿨으므로 앞선 랜덤 시작 평가와 전체 평균 차이를 중앙 고정의 순수 인과 효과로 해석하지 않는다. v0/v1은 자기 native 손/장애물 규칙을 유지하므로 같은 물리 배치에서 정책만 바꾼 비교도 아니다. 새 학습·여러 학습 seed·장기 수렴은 평가하지 않는다.

## 최종 결과

8개 process의 첫 episode3,072개를 모두 실행했다. 형상 경계 제외296개, 안전한 목표 중 외부 손 초기화 제외82개를 빼고 유효2,694episode를 집계했다. 공통7/10cm 성공은 woFT v0/v1=353/512·241/485, 둘 다 제외 v0/v1=389/512·268/485다. Pull 공통거리 성공은 각각13/64·0/64·19/64·10/64다. v1의 초기화 제외는135°·225°에만 집중됐다. 15cm의0°·180°는 전부 형상 경계 제외로 N/A이며0%와 구분했다.

독립 [검증 결과](../../../../outputs/goal_spawn_center_analysis/verification.json)는96개 목표 cell/각32회 시도, 실제 중심 최대 축 오차9.31e-10m·목표 명령1.64e-6m, 성공 판정/제외 분모 일치를 확인했다. 같은 환경/seed의 두 관측 조건 초기 물리는4쌍 모두 exact 일치했다. 프로덕션345파일과checkpoint5개 hash가 불변이다. 두 PNG의 실제 렌더와 표를 대조했고 변경 문서의 수식·링크·두 저장소 diff를 검사했다.
