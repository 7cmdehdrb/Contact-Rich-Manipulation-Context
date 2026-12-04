# Prof-Final GoalSpawn v0 구현·검증

2026-12-04. 사용자 요청: 승인한 목표 방향별 스폰 규칙을 실제 환경에 반영하되 기존 환경은 보존하고 상속한 새 환경을 만든다. 서로 다른 타겟 시작·목표 방향의 실제 사진을 제공하고 학습 iteration 권장7초 미만·상한10초 미만을 검증한다. [환경 계약](../environments/PROF_FINAL_GOAL_SPAWN_V0.md).

## 기준과 변경 의도

부모는 최신 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-v0`다. 기존 사용자 변경(두 시점 녹화기, IsaacLab 작업트리, 문서 저장소 변경)을 보존한다. 시작 시점 활성 Python341개 SHA256을 workspace의 `outputs/prof_final_goal_spawn_validation/source_before.json`에 남겼다. 기존 학습 로그를 변경·정리하지 않는다.

새 task는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v0`다. EnvCfg/runtime/runner를 각각 부모의 직접 자식으로 추가한다. 부모의 초기화 뒤 자식 전용 geometry/reset을 연결한다. 공유 fast_reset에는 기본 None인 선택적 scene_sampler 인자만 추가해 기존 호출에서는 원래 sampler를 그대로 사용한다.

기존에는 장애물 요청/선택 수가6개로 고정되고, IK 실패 시2회 탐색 뒤 이전 타겟/목표/장애물 장면 전체를 복구했다. 새 환경은 새 S/G를 결정하고 현재 방향의 손 영역과 실제 IK/FK를 확인한 뒤 새16개 후보 OBB를 제한된 탐색으로 배치한다. 전체 장면 복구를 사용하지 않는다. 자식의 새 IK 후보 bank는 물체 장면을 저장하지 않으며 매번 현재 조건으로 재검사한다.

변경 대상은 스폰·초기 자세·해당 캐시·개수 및 전용 실험명이다. 타겟8종과scale, 관측·행동·제어·보상·종료·curriculum·PPO 수치는 부모를 유지한다. 최종 전체 설정 대조와 실제 GPU 결과는 검증 후 아래에 기록한다.

## 초기 검증

부모 관련 CPU 회귀25개 통과: initial_pose/collision_fk/ProfFinal perception/scene_queue. 새 geometry 단위 검사는 별도로 수행한다. 실제 GPU 결과·사진·성능은 아직 진행 중이며 이 단계에서 검증됐다고 간주하지 않는다.

초기 실행에서 확인한 실패:

- 사진 실행1: 전체64환경 scene.reset이 단일 글로벌 카메라의 길이1 timestamp를64행으로 인덱싱해 CUDA assert가 발생했다. 촬영 카메라를 SceneCfg의 일괄 reset에서 분리한 독립 Camera로 수정했다. 두 번째 실행에서 같은 오류는 재발하지 않았다.
- 실제2048환경 학습 및 두 번째64환경 사진 실행: 새 기준 손 자세의 후보가 충분히 수락되지 않아32회 bounded IK 탐색에서 일부 행이 소진됐다. 장면/환경 생성은 성공했으나 학습 iteration·사진 완료는 아니다. 별도 실제 실패 입력과 IK/품질/충돌 단계별 수락률을 저장해 진단한다.
- 소스 검토에서 기존 Hard 가시 OBB 관측기의 활성 source 한도가11개임을 확인했다. 기존 코드는 유지하고17개 source·16개 출력 가시 조각을 지원하는 자식 전용 observer를 추가했다. 출력 슬롯보다 많은 가시 조각은 기존 Hard 방식대로 폭이 큰16개를 유지하며 실제 물체를 비활성화하지 않는다.

기하 배치 단독 실측: RTX4070에서2048행×최대16개×물체당64후보, 손 AABB 및 팔 AABB6개 예약 포함 warm 약64.7~65.7ms, Torch peak 약712MiB. 이는 물리/관측/PPO를 포함한 iteration 시간이 아니다.

### IK 실패 진단

실행 입력을 `pose_diagnostic/pose_probe.pt`에 저장하여 시뮬레이터 재시작 없이 재생했다. 실제13416후보에서 IK616개, 관절 품질까지603개, 선반 충돌까지67개, 최종 방향/타겟/경로까지26개였다. 손 자체 충돌은 전체 통과했다. 첫512후보의 수렴 해23개 중22개에서 전완이 선반 하판/정면 턱과 충돌했다. 손끝을 정면으로 향하면 손목이 EEF보다 선반 안쪽 약14.3cm에 있어 실제 도달 가능한 후보도 정면의 좁은 영역으로 제한된다. 후보 영역 전체를 허용한다는 규칙은 전체 영역의 IK 해를 보장하지 않는다.

손바닥 법선 +Z/±Y/−Z와 여러 손목·어깨·팔꿈치 초기값을 같은 입력·같은 충돌 여유로 대조했다. 단순 손바닥 방향 변경은 해결이 아니었다. 환경별8개 후보를 따로 발견하는 방식 대신, 로봇/선반 기하가 같은 clone에서 인증한 손 자세만 공유하는 후보 reservoir로 개선한다. S/G·장애물 장면은 저장하지 않으며 현재 타겟·목표·반평면에 대한 검사를 생략하지 않는다. 자세 범위나 충돌 여유 완화는 하지 않는다.

공통 후보 방식으로 실제64환경 전체 reset이 통과했다. 최초16384후보에서76개 인증 손 자세를 만들었으며 후보 생성 자체는 약.186초였다. max condition14.65, 첫 배치 방향 Pull6/Push9/Right27/Left22, 독립 cooked-bounds 기반 장애물 금지/겹침/경계/핸드 반평면 검사 위반0건이었다. 첫 전체 reset1.90초에는 관측기 최초 컴파일 등이 포함됐다. 사진3차 실행은 이 검사 이후 카메라 quaternion readback이0으로 남아 annotation 투영에서 NaN이 발생했다. 실제 RGB 저장은 성공했으며, 촬영용 카메라 pose 갱신 설정을 수정한다. 물리 스폰 오류와 구분한다.

공통 후보는 최초16384개를 최대8batch로 검사하여 최소48개를 목표로 하되 비어 있지 않으면 사용한다. 상한256개,16번 선택마다4096개 새 후보를 검사한다. 현재 타겟/목표에 대한32개 단위 chunk 검사와 무작위 선택을 적용하며 실제 FK EEF 위치로 반평면을 판정한다. 명시적 reset seed는 후보군과 자세 RNG 및 인식 noise RNG도 초기화한다. 임시 진단 계측은 제거하고 재현 덤프와 분석 스크립트는 outputs에 남겼다.

### 2048환경 최초 완료 측정 — 성능 기준 미달

`train_2048_v2`는 seed137·2048환경·rollout36·epoch8·minibatch4로12iteration 학습과 model_11.pt 저장을 완료했다. 초기 iteration10.535초, 전체 평균9.304초·중앙값9.171초·범위8.518~10.535초였다. 12회 중11회만10초 미만이고7초 미만은0회다. 초기 회차를 제외하더라도 평균9.192초로 권장 기준에 못 미친다. TensorBoard 경계 wall time도8.599~9.928초로 같은 병목을 확인했다. 해당 실행을 최종 성능 충족으로 보고하지 않는다.

실제 Reset/placement는 배치당 약90~100ms, 손 후보 생성 누적 증가는 iteration당 약.16~.20초였다. 모든 장애물 후보에 대해 작은 Torch 연산을 반복하는 배치 경로를 자식 전용 Warp kernel로 합치는 최적화를 진행한다. 후보 수·물체 크기·간격·금지 영역·검사·PPO 연산량을 축소하는 방식은 사용하지 않는다. 기존 Torch 기하는 CPU/차분 기준으로 유지한다. `iteration_timing_v2.json`과 CSV는 실패 기준 결과까지 보존한다.

## 후속 최적화와 최종 스폰 규칙 대조

float32 CUDA 전용 `prof_final_spawn_layout_gpu.py`를 추가하여 장애물 후보의 경계·두 평행 확장 금지 영역·초기 손/팔 점유·물체 간 SAT와 최종 pose 작성을 하나의 Warp kernel에서 처리한다. 물체당64후보, 요청 최대16개, 크기·간격·목표 분포를 유지한다. 큰 물체의 후보가 소진되어도 다른 요청 물체의 검사를 계속한다. sparse env ID는 전체 spawn_z에서 읽고, 실제 배치 bounds와 예약 geometry는 현재 배치 행에서 읽는다. 기존 Torch 구현은 CPU 및 차분 기준으로 남겼다.

같은 후보·기하 입력으로 CPU312장면과 CUDA104장면을 비교하여 활성 물체·선택된 후보·pose가 두 경로에서 일치함을 확인했다. RTX4070의2048행 단독 장애물 배치 warm 시간은 기존 약65ms에서 약3.2~3.9ms로 줄었다. 이는 시뮬레이션·관측·PPO를 제외한 단독 배치 측정이며, 전체 iteration 기준 충족을 뜻하지 않는다.

손 후보 검사도 실제38개 링크 FK bounds를 사용한 별도 CUDA probe로 측정했다. 후보256개·리셋64행에서32개 chunk는9.377ms,256개 chunk는1.145ms였다. 임시 추가 메모리는 각각 약1.72MiB와13.67MiB였다.2048행 전체를256개씩 검사하면 임시 메모리가 약435MiB까지 늘어나므로 큰 리셋 배치는32개 chunk를 유지한다. 최종 구현은 리셋 행256개 이하일 때256개 chunk, 그 밖에는32개 chunk를 사용한다. 후보 저장 상한256개와16번 선택마다4096개 재검사하는 일정은 유지했다. [측정 원시값](../../../../outputs/prof_final_goal_spawn_validation/pose_selector_timing.json).

최종 규칙 대조에서 부모의 미래 S→G 경로에 현재 손이 있으면 제외하던 검사를 새 환경에도 적용한 점을 확인했다. 이 검사는 초기 충돌이 없어도 직선 Pull 손 위치를 배제하여 사용자가 승인한 전체 선반 후보 영역을 좁혔다. 자식에서는 모든 방향의 미래 경로 veto를 제거했다. 현재 로봇/손과 선반·타겟의 충돌, IK 수렴·품질·손 자체 충돌, Pull 이외 방향의 목표 반대쪽 반평면은 유지한다. 회귀 검사에서는 S=.03m, H=.10m, G=.13m의 초기 충돌 없는 동일 직선 Pull을 허용하고, Push의 잘못된 반평면 손 위치는 계속 제외한다. 손 후보 관련7개 검사가 통과했다. 부모의 해당 경로 검사는 변경하지 않았다.

### 부모 보존 대조

시작 시점 SHA256341개 중333개 파일은 byte 단위로 동일하다. 나머지8개 기존 파일의 모든 기존 최상위 정의24개를 HEAD와 AST로 비교했다. 기존 부모 class·함수22개는 정확히 같고, 공유 `_snapshot`과 `fast_reset_scene`2개는 기본값None의 선택 인자와 선택 분기만 추가됐다. 해당 선택 인자를 제거한 AST는 이전 함수와 정확히 일치한다. 기존 Gym 등록과 loop도 이전 AST prefix를 그대로 유지한다. 예상 밖 삭제·수정된 기존 정의는0개다. 새 child의 EnvCfg/runtime/runner는 모두 직접 상속하며 기존 부모의 설정·물리·관측·제어·보상·PPO 수치를 바꾸지 않는다.

[재실행 가능한 감사 스크립트](../../../../outputs/prof_final_goal_spawn_validation/audit_source_preservation.py)와 [보존 감사 결과](../../../../outputs/prof_final_goal_spawn_validation/source_preservation_ast.json)를 저장했다. `git diff --check`도 통과했다. 이 대조는 소스/구성 보존 검증이며 실제 새 환경 성능 검증을 대신하지 않는다.

## 초기 실행 검증 완료 — 손끝 방향 정정 전

Warp 배치 경로·손 후보 chunk 조정·미래 경로 제한 제거를 모두 반영한 소스로 실제 사진과2048환경 학습을 완료했다. 아래 두 프로세스는 모두 exit0으로 종료했다. 학습 후 수정은 촬영 시작 배치를 고르는 검증 스크립트 인자뿐이며 환경 소스는 바꾸지 않았다.

### 실제 사진과 배치 검사

[최종 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_reviewed/index.html)와 [검증 요약](../../../../outputs/prof_final_goal_spawn_validation/photos_reviewed/summary.json)을 저장했다.64환경×8reset의512장면에서 실제 타겟 시작 S와 목표 G가 각각512개로 모두 달랐고 실제 EEF H는402개였다. 독립 cooked-bounds 검사에서 금지 투영 영역·물체 겹침·선반 경계·손 반평면 위반은 모두0건이었다. 요청 장애물은0~16개, 실제 배치 최대12개, 부분 배치는299장면이었다. 크기나 간격을 줄여16개를 강제하지 않았다.

최종 공개 사진은 Pull/Push/Right/Left 각각4개, 총16장면이다. 각 장면에 high_angle/inside_top_down 원본과 주석 버전을 저장하여 총64PNG를 제공한다.16장면의 S/G와 방향도 모두 다르며 최소 차이는 S2.515cm, G2.770cm, 방향0.944°다. 사진은 실제 reset이 승인한 물체·로봇 상태를 그대로 렌더링했다. `pull_01`은 H→S와 목표 방향 사이 수직 거리1.431cm인 자연 배치다. 이는 관절 자세가 일직선이라는 주장이나 학습된 Pull 성공 검증은 아니다. 전체 모음과 해당 장면의 두 시점 사진을 육안 확인했다.

초기 배치에서 사진 할당이 모두 차면 뒤의 더 정렬된 Pull을 놓치는 문제를 확인하여 촬영 스크립트에 `--photo-start-batch`만 추가했다. 이전 배치도 모든 기하 검사를 수행하며, 최종 사진은7번 배치에서 선택했다. 촬영용 목표 명령 마커와 EEF gizmo만 숨겼고 원래 목표 명령 좌표는 JSON에 함께 기록했다. 종료 전 command debug callback을 해제하여 scene 삭제 뒤 렌더링의 예외도 방지했다. 명시적 seed 반복2회 exact 재현, 부분 reset의 비대상 물리·관측 행 보존,16step 관측·보상 유한값 검사도 통과했다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --num_envs 64 --headless --enable_cameras --reset-batches 8 --photo-start-batch 7 --seed 137 --steps 16 --output-dir outputs/prof_final_goal_spawn_validation/photos_reviewed
```

### 학습 iteration 시간

기존2048환경·rollout36·epoch8·minibatch4·물리 설정을 유지하고 RTX4070에서 seed137로12iteration을 완료했다. `training_status.json`은 completed, 마지막 checkpoint는 `model_11.pt`다. [실측 JSON](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_final.json)과 [회차별 CSV](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_final.csv)에 초기 회차도 남겼다.

| 측정 | 평균 | 범위 | 7초 미만 | 10초 미만 |
| --- | --- | --- | --- | --- |
| 수집+PPO 전체12회 | 6.504초 | 6.094~7.387초 | 11/12 | 12/12 |
| 첫 회 이후11회 | 6.424초 | 6.094~6.683초 | 11/11 | 11/11 |
| 연속 로그 경계 wall time11개 | 6.507초 | 6.185~6.767초 | 11/11 | 11/11 |

첫 회는7.387초로 권장7초를 넘지만10초 미만이다. 이후 모든 회차는 권장7초 미만이며 전체가 상한10초 미만이다. wall time은 로깅·동기화·중간 저장 등을 포함한다. 시뮬레이터 생성·asset cooking·모델 초기화는 iteration 이전이며 마지막 로그 이후 최종 checkpoint 저장도 별도다. 첫 회의 이전 TensorBoard 경계는 없으므로 첫 wall time을 추정하지 않는다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v0 --num_envs 2048 --headless --seed 137 --max_iterations 12 --resilient-attempt-dir outputs/prof_final_goal_spawn_validation/train_2048_final --resilient-target-iterations 12
```

### 최종 대조와 미검증 범위

기하·CPU/GPU 차분·손 후보·17source 관측기 및 관련 부모 pose/FK/queue/perception/model 검사47개를8.72초에 통과했다. 부모 보존 감사와 root `git diff --check`를 다시 통과했고 새 README 링크도 실제 파일에 연결된다. 변경 문서5개의 Markdown 수식 검사와 링크 검사(내부571개·외부11개, 오류0), 문서 저장소 `git diff --check`도 통과했다. 기존 학습 로그와 사용자의 작업트리는 보존했다. 장기 학습의 수렴·성공률·실제 Pull 조작 성공은 이번 짧은 스폰·속도 검증 범위에 포함하지 않았다.

## 후속 정정 — 손끝은 베이스에서 선반 안쪽

사용자가 사진을 확인하고 손끝이180° 반대이며 원하는 기준은 베이스→선반이라고 정정했다. 앞선 구현은 선반 정면을 베이스 방향 +X로 해석했다. 새 GoalSpawn 환경의 `front_reference_quaternion`에만 선반 로컬 Z축180° 회전을 추가하여 손의 길이축을 −X로 변경했다. 손바닥 법선 +Z, 랜덤 roll/pitch/yaw·높이·손가락0, 목표/장애물 스폰 기하와 관측·보상·종료·제어·PPO는 그대로다. 부모 Final은 수정하지 않았다.

임의의 서로 다른 hand mounting/base/shelf 회전에 대해 손 길이축 −X·손바닥 +Z를 검사하도록 기존 회귀 검사를 바로잡았고 손 자세7개 검사를2.57초에 통과했다. 실제 촬영 검증에도 현재 관절 상태의 FK로 손목→중지 벡터를 구하고 손바닥 평면에 사영하여 −X 기준18° 이내인지 검사한다. 사진에서는 이 벡터를 분홍 화살표로 표시한다. 최초 시도는 방향 검사 뒤 화면 밖 손목 화살표의 투영 검사에서 중단했다. S/G/H의 화면 내 검사는 유지하고 보조 화살표만 이미지 경계에서 잘리도록 수정했다. 실패 자료 `photos_inward`는 보존하며 최종 자료는 다음 경로다.

[방향 수정 후 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_inward_v2/index.html)와 [요약](../../../../outputs/prof_final_goal_spawn_validation/photos_inward_v2/summary.json):64환경×8reset=512장면 전체 통과, S/G 각각512개·H458개, 손끝 −X 반대 방향0건, 기준 −X와 각도0.767~15.718°. 장애물 금지·겹침·경계·손 반평면 위반0건, 요청 최대16개·실제 최대15개·부분 배치218장면이다. 사진16장면은 각 방향4개이며 S/G·각도가 모두 다르고 원본/주석·두 시점 총64PNG가 존재한다. 최소 S차이3.739cm·G차이3.660cm·각도차이1.153°다. 전체 사진 모음과 원본·주석 사진을 육안 확인했다. 명시적 seed 재현·부분 reset 보존·16step 유한값 검사를 통과했고 프로세스 exit0과 result.json의 passed를 모두 확인했다. 실패 시 app 종료로 shell exit0이 나올 수 있어 JSON 상태도 함께 확인한다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --num_envs 64 --headless --enable_cameras --reset-batches 8 --steps 16 --seed 137 --output-dir outputs/prof_final_goal_spawn_validation/photos_inward_v2
```

부모 보존 감사도 다시 통과했다(341개 중333개 byte동일, 기존 정의24개 대조, 예상 밖 차이0). 방향 변경이 실제 IK 수락과 배치 분포에 영향을 주므로 기존 속도 측정을 그대로 현재 결과로 사용하지 않고2048환경·기존 PPO12iteration을 재측정한다. 장기 학습 수렴·성공률은 미검증이다.

### 방향 정정 후 메모리와 속도 재검증

첫 재측정 `train_2048_inward`는12회 평균8.314초·최대11.838초로3회가10초를 넘었다. 후반6회는6.708~6.928초였지만 전체 상한 충족으로 보고하지 않는다. [초과를 포함한 원본 실측](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_inward.json)을 보존했다. 느린 구간에는 reset뿐 아니라 PPO learning도 약.4초에서 약1초로 함께 느려졌으며 GPU 전체 사용량은 약11.8GiB였다. 원인을 스폰 계산 하나로 단정하지 않고 GPU 메모리 압박 가능성을 조사했다.

자식 runtime의 첫 CUDA reset 완료 뒤 `torch.cuda.empty_cache()`를 한 번 호출하여 초기 broad IK 탐색의 미사용 allocator block을 반환한다. 반복 reset에서는 호출하지 않으며 살아 있는 tensor·물리 상태·RNG·PPO 설정은 변경하지 않는다.2048환경의 Torch 예약 메모리는1010MiB, 실제 할당206.8MiB였고, 반환 뒤 예약620MiB로390MiB가 줄었다. 이는 OS paging의 직접 계측은 아니며, 메모리 반환과 반복 실행에서의 실제 시간으로 효과를 확인한다. 부모 runtime에는 적용하지 않았다.

최종 `train_2048_inward_trim`은12iteration·model_11.pt 저장과 exit0을 완료했다. [최종 실측 JSON](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_inward_trim.json)과 [CSV](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_inward_trim.csv)에 모든 회차를 남겼다. 수집+PPO 전체 평균6.655초·범위5.985~7.167초로12/12가10초 미만,10/12가7초 미만이다. 첫 회7.130초,4번 회차7.167초로 권장7초를 소폭 초과했다. 첫 회 이후 평균6.611초이며 연속 로그 경계11개의 wall time은 평균6.699초·최대7.250초로 모두10초 미만이다. 물리 설정·2048환경·rollout36·epoch8·minibatch4·seed137은 앞선 실행과 같다. 이 비교로 모든 외부 시스템 부하의 영향을 분리한 것은 아니며 실행 조건과 실제 시간을 함께 기록한다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v0 --num_envs 2048 --headless --seed 137 --max_iterations 12 --resilient-attempt-dir outputs/prof_final_goal_spawn_validation/train_2048_inward_trim --resilient-target-iterations 12
```

메모리 반환까지 포함한 최종 소스로 사진 검증을 다시 실행했다. [최종 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_inward_final/index.html)와 [최종 요약](../../../../outputs/prof_final_goal_spawn_validation/photos_inward_final/summary.json)은 모두 통과했고 exit0을 확인했다. 위 방향 정정 사진과 비교하여512장면의 모든 기하 row가 Python의 exact equality로 일치했다. 명시적 seed2회 재현·부분 reset 보존·16step 유한값 검사도 통과하여 캐시 반환이 장면/RNG를 바꾸지 않음을 이 조건에서 확인했다. 최종 사진 모음을 육안 확인했으며 이전 v2 자료도 보존한다. 부모 보존 감사는 최종 runtime에서도 통과했다. 장기 학습 수렴·성공률은 미검증이다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --num_envs 64 --headless --enable_cameras --reset-batches 8 --steps 16 --seed 137 --output-dir outputs/prof_final_goal_spawn_validation/photos_inward_final
```

방향 정정 후 변경 문서5개의 수식 검사와 링크 검사(내부573개·외부21개, 오류0), root 및 문서 저장소의 `git diff --check`를 최종 통과했다.

## 후속 변경 3 — 손바닥 왼쪽과 낮은 높이

사용자 요청은①기본 손바닥 왼쪽·손등 오른쪽과 낮은 손 높이②물체가 선반에 걸치거나 밖에 있지 않는 배치③목표 거리5~10cm→5~15cm다. 기존 GoalSpawn-v0에 직접 적용했고 부모 Final은 보존했다. 왼쪽은 로봇 베이스에서 선반을 바라보는 시점의−Y로 정의한다.

### 구현 전후와 영향

- 손 기준: 길이축−X·손바닥+Z에서 길이축−X·손바닥−Y·손등+Y로 변경했다. `front_reference_quaternion`에서 이 기준을 hand mounting/base/shelf frame으로 변환한다. 원래 roll±10°/pitch±5°/선반 yaw±15°·local roll/pitch 합성≤10°와 편 손 drive0은 유지한다.
- 높이: 부모 기본 EEF 높이 약1.21m에±2cm를 더하던 방식 대신 실제 열린 손/손목 센서 충돌 형상의 EEF 상대 모서리를 한 번 캐시한다. 회전별 최하단 offset을 계산하고 실제 지지판 높이1.05m 위1~2cm가 되도록 EEF Z를 결정한다. `goal_spawn_hand_bottom_clearance_m`으로 이 간격을 설정한다. 부모의 height_offset/height_jitter를 여기에 더하지 않는다. IK/관절 품질·현재 로봇/물체/선반·손 자체 충돌 검사는 유지한다.
- 물체 경계: 실제 선반 collider에서 기둥이 Y±.455m까지 안쪽으로 들어온 것을 확인했다. 자식 layout에 half extent(.20,.455)m와 object edge clearance.02m를 전달하여 장애물 전체 회전 외곽을 X±.18,Y±.435m 안에 배치한다. 타겟 시작·목표는 기존 edge2cm+workspace inset2cm로 더 안쪽이다. CPU와 fused Warp 경로에 동일한 경계 파라미터를 적용했다. 물체 종류·scale·개수 요청0~16·한 물체64후보와 부분 배치는 유지했다.
- 목표 거리: 자식 Event의 `max_goal_distance`와 자식 reset 함수 기본값을.15m로 변경했다. 최소.05m, feasible angle/ray sampling과 전체 타겟 footprint의 목표 내부 검사는 유지한다.

관측·센서·제어·보상·종료·성공 반경·curriculum·dt.01/decimation2·PPO rollout36/epoch8/minibatch4는 그대로다. 전체 설정 대조에서 허용한 차이는 자식 스폰 설정·함수와 실험명뿐이며 부모 재생성 설정은 동일했다. 기존341Python 중333개 byte동일·기존 정의24개에 대한 부모 보존 감사도 통과했다.

### 실제 사진과 독립 기하 검증

촬영 검증은 spawn metadata 대신 실제 USD 메시 정점과 primitive extent를 각 root frame으로 변환하여8종의 외곽을 다시 구했다. 원래 metadata와 최대 차이는1.49e−8m로 일치했다. 따라서 메시가 metadata보다 훨씬 커서 생긴 오차로 확인된 것은 아니다. 물체 전체 회전 모서리·목표로 평행 이동한 타겟 전체 모서리·바닥/천장 범위를 검사한다.

기존 가까운 원근 탑뷰에서는 키가 큰 물체 윗부분의 확대 때문에 선반 밖으로 퍼져 보일 수 있었다. 최종 탑뷰는 USD orthographic projection·가로1.2m로 변경하여 높이와 무관하게 footprint를 확인한다. 사선 카메라 높이도1.95→1.50m로 낮췄다. 촬영용으로 다른 clone과 선택 환경의 비활성 대기 물체, 전역 목표 마커/상자를 숨긴다. 선택 환경의 실제 활성 물체·로봇·목표 위치는 바꾸지 않으며 물리와 분석 관측에도 영향을 주지 않는다. 실제 원본/주석 사진을 육안 확인했다.

첫 시도 `photos_side_low`는 새 수직 기준에서도 이전18° 손끝 한도를 사용하여 검사에서 중단했다. 수직 기준에서는 local pitch5°와 선반 yaw15°가 수평 방향에 합산되므로 실제 제어 범위를 유지한 채 검사 한도를 손끝20.3°·손바닥22.6°로 바로잡았다. 이는 angular sampling 범위를 넓힌 변경이 아니다. 중간 원근 사진 `photos_side_low_v2`도 보존하고 최종 사진은 다음 경로에 둔다.

[최종 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_side_low_final/index.html)와 [요약](../../../../outputs/prof_final_goal_spawn_validation/photos_side_low_final/summary.json):64환경×8reset=512장면 통과, S/G각각512개·H469개, 반대 손끝/손바닥 방향0건, 손바닥 기준왼쪽 각도 최대20.200°, 손 최하단 바닥 간격9.973~19.826mm였다. 물체 전체/목표 전체 경계·겹침·금지 영역·반평면 위반0건, 목표 거리5.002~14.934cm·10cm 초과186장면이었다. 요청 최대16개·실제 최대12개·부분 배치271장면이다. 공개 사진은 방향별4개·총16장면·원본/주석 두 시점64PNG이며 S/G와 각도가 모두 다르다.

명시적 seed2회 exact 재현, 부분 reset 비대상 행 보존,16step 유한값 검사와 JSON passed·프로세스 exit0을 확인했다. 전체 관련 CPU49검사를8.84초에 통과했다. 새 회귀 검사는 임의 frame에서 손끝−X/손바닥−Y, 회전별 손 최하단 높이,5~15cm feasible 목표, 기둥 안쪽 경계와 CPU/GPU 차분을 포함한다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --num_envs 64 --headless --enable_cameras --reset-batches 8 --steps 16 --seed 137 --output-dir outputs/prof_final_goal_spawn_validation/photos_side_low_final
```

### 최신 학습 속도

동일 RTX4070·2048환경·seed137·기존 PPO12iteration과 model_11.pt 저장, exit0을 완료했다. [실측 JSON](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_side_low.json)과 [CSV](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_side_low.csv)에 초기 회차도 포함한다. 전체 평균6.573초·첫 회7.442초·이후11회6.361~6.637초로 전체12/12가10초 미만,11/12가7초 미만이다. 연속 로그 경계11개의 wall time도6.445~6.723초였다. 이전의 한 번만 수행하는 startup CUDA cache 반환은 유지했다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v0 --num_envs 2048 --headless --seed 137 --max_iterations 12 --resilient-attempt-dir outputs/prof_final_goal_spawn_validation/train_2048_side_low --resilient-target-iterations 12
```

경계 규칙은 스폰과 목표 위치에 적용하며 물체 이동 중의 상태를 강제로 제한하는 물리 벽은 추가하지 않았다. 장기 학습 수렴·성공률은 미검증이다. 기존 학습 로그·사용자 작업·이전 검증 산출물은 보존했다.

최신 변경 문서5개의 수식 검사·링크 검사(내부575개·외부28개, 오류0)와 root/문서 저장소 `git diff --check`도 통과했다.

## 후속 촬영 — 정책 입력의 관측 가능한 OBB

사용자는 정책에 전달되는 장애물·타겟의 관측 가능한 OBB까지 표시한 실제 사진을 요청했다. 촬영 검사기 `scripts/check_prof_final_goal_spawn.py`에 선택 옵션 `--policy-obbs`를 추가했다. 기본 촬영 동작과 환경·관측·PPO 코드는 변경하지 않았다. 기존 사진과 학습 로그도 보존했다.

이전 사진의 S/G/H·손끝 방향 주석에 더하여, 주황색 T는 타겟 관측 OBB, 초록색 O00~O15는 유효한 장애물 정책 슬롯 OBB를 나타낸다. 실제 `env.reset()` 반환 `policy` 텐서에서 manager term 순서·차원으로 `target_obs_state` 구간을 찾고, `obstacles` 텐서는16×11로 해석한다. 현재 타겟 구간은 `[60:70]`이며 OBB 배치는 EEF 기준 중심 XYZ·크기 XYZ·quaternion XYZW다. 장애물은 앞에 valid mask가 하나 추가된다.

정면 가림 판정 후 인식 노이즈가 적용된 실제 입력을 사용하며 전체 물체 정답 외곽으로 대체하지 않는다. 함수의 perceived 출력과 actor 반환값의 exact 일치, valid mask·비유효 슬롯의0값을 검사한다. EEF 자세로 복원한 월드 중심·크기·회전은 frozen perceived buffer와 대조한다. 중심 허용 오차10μm, 회전 quaternion 내적 허용 오차2e−6, 크기는 exact다. 모든 유효 상자의8모서리와12변을 촬영 카메라의 실제 원근/직교 투영으로 표시한다. 가림과 무관하게 위에 겹치는 주석 선이다. 비유효 슬롯은 그리지 않는다.

O 번호는 물리 물체 번호가 아닌 관측 슬롯 번호다. 각 `scene.json`에는 입력값, valid mask, 원본 물리 슬롯, EEF/월드 자세·크기·모서리·시점별 투영 좌표를 저장했다. 원칙상 한 물체가 여러 관측 조각으로 나뉠 수 있지만 이번 공개16장면에서는 동일 물체의 복수 조각이 없었다.

[OBB 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_policy_obbs/index.html) · [16장면 모아보기](../../../../outputs/prof_final_goal_spawn_validation/photos_policy_obbs/contact_sheet.png) · [입력 대조 요약](../../../../outputs/prof_final_goal_spawn_validation/photos_policy_obbs/policy_obb_summary.json) · [전체 검증](../../../../outputs/prof_final_goal_spawn_validation/photos_policy_obbs/summary.json).

GPU 실행은 exit0·`result.json` passed였다.64환경×8reset=512장면의 기존 기하 검사, 명시적 seed 재현·부분 reset 보존·16step 유한값 검사를 통과했다. 방향별4장면, 총16장면×2시점의 주석32PNG와 원본32PNG를 저장했다. 공개16장면의 타겟16개·유효 장애물 관측70개 모두 실제 입력 일치와 월드 복원 검사를 통과했고 비유효186슬롯은 생략했다.7장면에는 관측되지 않은 실제 장애물이 있었다. 예를 들어 `push_02`의 실제 장애물8개 중6개 관측 상자만 그려지며 일부만 관측된 상자도 확인할 수 있다. 전체 모아보기와 해당 장면의 사선/직교 탑뷰를 육안 확인했다. `py_compile`도 통과했다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --num_envs 64 --headless --enable_cameras --reset-batches 8 --steps 16 --seed 137 --policy-obbs --output-dir outputs/prof_final_goal_spawn_validation/photos_policy_obbs
```

이번 변경은 촬영 검사기의 선택적 후처리다. 학습 경로에 추가되지 않으므로 iteration 시간은 재측정하지 않았고, 직전 환경의 실측값은 위 최신 학습 속도 항목을 따른다. 훈련된 정책 동작 영상이 아닌 reset 직후 사진이다.

변경 로그의 수식 검사·링크 검사(내부1개·외부22개, 오류0), root/문서 저장소 `git diff --check`도 통과했다.

## 후속 변경 4 — 외부 시작 확률20%

사용자가 참조 환경처럼 외부 핸드 시작도 약20% 포함하도록 요청했다. 기존 GoalSpawn-v0에 직접 적용했으며 부모 Final은 보존했다. 이전 내부 전용 수치·사진은 위 기록과 기존 출력에 남겨 둔다.

### 요청 대조와 구현

| 항목 | 변경 전 | 변경 후 |
| --- | --- | --- |
| 외부 시작 | 확률0·모든 수락 행 내부 | reset별 Bernoulli(.2), 재시도에도 해당 구분 유지 |
| 외부 X | 사용 안 함 | 실제 열린 손/센서의 회전된 최소 X를 사용하여 손 전체가 정면 밖5~25mm 여유를 갖도록 EEF X 결정; EEF 허용 창.30~.40m |
| 외부 Y | 사용 안 함 | 참조 환경처럼 타겟 실제 중심에서 목표 Y의 반대편10~18cm; 목표 Y가 같으면+Y |
| 손 후보 cache | 내부256개 | 내부/외부 각256개의 로봇 전용 인증 후보; seed reset에서 둘 다 초기화 |
| 손 목표 규칙 | 내부 Pull 전체, 나머지 반평면 | 내부는 동일하며 외부도 Pull 예외/나머지 목표 반대 반평면 적용 |
| H→S 투영 | 내부 H에서 정면까지 평행 확장 | 외부 H이면 정면 교차점부터 내부 선분을 확장; 내부 H는 동일 |
| 사진 | 내부 위주16장면 | 방향별 내부4+외부1, 총20장면과 실제 정책 OBB 표시 |

설정은 자식 `ik_params.outside_fraction`0→.2, `outside_reference`False→True, `outside_x_bounds`(.28,.30)→(.30,.40), 새 `goal_spawn_exterior_hand_front_clearance_m`(.005,.025)다. 외부 비율을 높이는 자동 fallback이나 내부/외부 간 전환은 추가하지 않았다. `Reset/hand_outside_fraction`에 실제 비율을 기록한다. 두 후보 bank는 기존과 같은 개별 초기16384후보/최대8batch·최소48인증·16번 선택마다4096후보 갱신 예산을 갖는다. 현재 타겟/목표에 대해 다시 검사하고 장면 전체 재사용은 하지 않는다.

외부 형상 계산은 기존 높이 계산과 같은 실제 열린 손/AXIA80 모서리를 사용한다. 손끝−X·손바닥−Y, 높이1~2cm, 각도 범위·편 손 drive0, IK/condition/관절 여유·손 자체 충돌·선반/타겟 충돌, 물체 전체 경계·5~15cm 목표·최대16개 부분 배치는 보존했다. 외부 전체 손의 X>=.205m 검사도 유지한다. 투영은 CPU와 Warp 양쪽에서 외부 H→S를 X=.20과 교차시킨 뒤 확장하여 외부 선분을 반대로 내리면서 생기는 불필요한 내부 금지 영역을 없앴다. 내부 투영 결과와 기존 SAT 간격은 유지한다.

전체 Manager 대조에서 관측·Action·Command·Reward·Termination·Curriculum·Sim은 부모와 동일하고 PPO는 실험명만 다르다. 기존341파일/24정의에 대한 보존 감사도 예상하지 않은 변경0개로 통과했다. 기존 정의22개 동일, 나머지2개는 앞선 작업에서 추가했던 선택적 observer/scene_sampler seam이다. 이번 부모 함수 변경은 없다.

### 외부 위치 진단

처음에는 참조 환경의 EEF X=.28~.30m와 손 전체 X>=.205m 조건을 동시에 적용했으나 외부 후보를 하나도 인증하지 못했다.64환경 사진 검사와16환경 최소 재현 모두 같은 실패였다. 조건별 계측에서 마지막16384후보 중 IK16373개·quality15571개·tilt15724개·self-clear16384개가 통과했지만 손 최소 X는.1622~.1852m였다. 현재 안쪽을 향한 손은 EEF보다 약11.25~11.91cm 전방으로 뻗으므로 기존 EEF 구간과 손 전체 외부 조건은 양립하지 않는다. 따라서20% 확률과 참조 Y 규칙을 유지하면서 X만 실제 형상으로 계산했다. 자세/높이·충돌 조건은 완화하지 않았다. 임시 계측은 제거했고 실패 결과는 `photos_exterior_obbs`/`exterior_probe`에 보존했다.

CPU 회귀 검사는 실제 길이의 손 모서리·여러 회전에서 이전 EEF 구간의 실패와 새 형상 보정 뒤 전체 손 외부 간격을 확인한다. 목표 반평면/외부 Y 경계, 외부 접근의 정면 clipping,104장면의 Torch/Warp 차분에도 외부 H를 포함했다. 관련 Final 관측·모델·센서까지36검사가4.81초에 통과했다. 첫 sandbox 실행의3실패는 Warp 사용자 cache 쓰기 권한 오류였으며 일반 실행 권한의 동일 검사는 통과했다.

### GPU 사진과 실제 비율

64환경×16reset=1024장면의 실제 기하·관측 검사는 passed·exit0이었다. 외부212/1024=20.703%였고 사진은 방향별5장면 중1개씩 외부로 골라 총4/20=20%다. 외부 표시는 실제 `_hand_spawn_outside`와 FK EEF/손 최소 X·타겟 대비 Y를 독립 확인한 값이다. 명시적 seed 재현과 부분 reset 보존 검사에도 외부 flag를 추가했다. 정책 OBB는 actor 입력과 exact 일치·월드 재구성 대조를 통과했다. S/G는 각각1024개, 실제 H는932개로 서로 다른 장면이다.

중간 사진 `photos_exterior_obbs_v2`는 전체 검사에 통과했으나 외부 손목 일부가 탑뷰 아래로 잘렸다. 최종 촬영은 직교 가로 범위를1.8m, 중심을 선반 X=.15m로 옮겨 손과 선반을 함께 보도록 한다. 촬영 카메라만 바꾸며 학습 카메라나 물리 상태는 변경하지 않는다. 최종 출력·학습 속도 결과는 이어서 기록한다.

최종 [OBB 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_exterior_obbs_final/index.html) · [전체20장면](../../../../outputs/prof_final_goal_spawn_validation/photos_exterior_obbs_final/contact_sheet.png) · [외부/OBB 대조 요약](../../../../outputs/prof_final_goal_spawn_validation/photos_exterior_obbs_final/exterior_validation.json) · [설정 전후 차이4항목](../../../../outputs/prof_final_goal_spawn_validation/photos_exterior_obbs_final/configuration_delta.json) · [전체 기하 검증 요약](../../../../outputs/prof_final_goal_spawn_validation/photos_exterior_obbs_final/summary.json).

최종 촬영도 passed·exit0이고 외부212/1024회와 seed/부분 reset/16step 검사를 재확인했다. 실제 외부 EEF X=.320423~.343350m, 손 전체의 정면 경계 여유5.008~25.081mm, 바닥 여유9.938~19.956mm였다. 이 작은 범위 초과는 목표 자세와 실제 FK의 millimetric IK 오차 안이다. 외부 사진은 `pull_02`, `push_01`, `right_03`, `left_05`이며 각 방향의 내부4장면과 함께 총80PNG를 저장했다.20장면의 타겟20개·유효 장애물 관측82개가 실제 actor 입력 일치·월드 복원 검사를 통과했다. 최종 전체 모아보기와 외부 Push 탑뷰를 육안 확인했고 손 전체가 프레임 안에 보인다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --num_envs 64 --headless --enable_cameras --reset-batches 16 --steps 16 --seed 137 --policy-obbs --photos-per-direction 5 --outside-photos-per-direction 1 --output-dir outputs/prof_final_goal_spawn_validation/photos_exterior_obbs_final
```

### 외부 시작 적용 후 학습 속도

동일 RTX4070·2048환경·seed137·기존 PPO rollout36/epoch8/minibatch4로12iteration을 완료했다. `training_status.json` completed·`model_11.pt` 저장·프로세스 exit0을 확인했다. [실측 JSON](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_exterior.json) · [CSV](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_exterior.csv): 전체 수집+학습 평균6.984초, 최소6.699초, 최대7.656초다.12/12회10초 미만,8/12회7초 미만이며 권장7초는4회 초과했다. 첫 회 이후 평균6.922초·최대7.547초다. 로깅을 포함한 연속 경계11개 wall time 평균7.012초·최대7.631초로 모두10초 미만이다. 평균 수집6.565초·학습.418초이며 초기 회차나 느린 회차를 제외하지 않았다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v0 --num_envs 2048 --headless --seed 137 --max_iterations 12 --resilient-attempt-dir outputs/prof_final_goal_spawn_validation/train_2048_exterior --resilient-target-iterations 12
```

위 학습은 실행/속도 검증이다. 장기 수렴·성공률은 미검증이며 기존 학습 로그와 모든 이전 산출물을 보존했다.

변경 문서5개의 수식 검사와 root/문서 저장소 `git diff --check`는 통과했다. 문서 저장소의 변경4개 링크 검사도 통과했다(내부520개·외부42개, 오류0). 패키지 README 전체를 포함하면 기존 HEAD에도 있는 과거 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락 링크1건만 검출됐다. 이번 추가·수정 링크는 오류0이며 해당 과거 환경 링크는 요청 범위 밖으로 보존했다.

## 후속 변경 5 — 목표7~20cm와 재촬영

사용자는 타겟 시작→목표 XY 거리를7~20cm로 설정하고 사진을 다시 뽑도록 요청했다. GoalSpawn-v0의 Event 최소 거리.05→.07m·최대.15→.20m만 직접 변경하고 자식 `reset_goal_spawn_scene` 기본 인자도 맞췄다. 부모 Final과 모든 관측·제어·보상·종료·curriculum·Sim·PPO, 외부 시작 확률20%, 물체 전체 경계/장애물 규칙, 손 방향/자세/높이와 IK/충돌 검사는 보존했다. 최종 실제 EnvCfg 전후 대조의 변경 경로도 이 두 Event params뿐이었다. 부모 대비 모든 Manager/PPO 계약 대조와 기존341파일·24정의 보존 감사에서 예상하지 않은 차이0개였다.

검사기는 하드코딩된5~15cm 대신 활성 Event의 최소/최대 거리를 독립 측정된 S/G 거리와 대조한다. 갤러리 설명도7~20cm로 맞췄다. 실제 기둥 안쪽 경계에서2048개의 CPU 명령 샘플이7~20cm 및19cm 초과를 포함하는지 검사하도록 기존 거리/경계 회귀 검사를 갱신했다. 스폰/손/OBB/Torch-Warp 관련21검사가2.98초에 통과했다.

[새 갤러리](../../../../outputs/prof_final_goal_spawn_validation/photos_goal_7_20_obbs/index.html) · [전체20장면](../../../../outputs/prof_final_goal_spawn_validation/photos_goal_7_20_obbs/contact_sheet.png) · [거리/설정 전후 대조](../../../../outputs/prof_final_goal_spawn_validation/photos_goal_7_20_obbs/goal_range_validation.json) · [전체 검증 요약](../../../../outputs/prof_final_goal_spawn_validation/photos_goal_7_20_obbs/summary.json).

GPU64환경×16reset=1024장면의 실제 목표 거리는7.003~19.936cm,15cm 초과253장면이다. 외부 시작은212/1024=20.703%이며 공개 사진은 방향별 내부4+외부1, 총20장면의 두 시점 주석40PNG·원본40PNG다. 타겟20개·유효 장애물 관측94개의 actor 입력 exact 일치와 월드 재구성 검사를 통과했다. 물체/목표 전체 경계·금지 영역·겹침·손 방향/자세/높이·반평면·외부 위치 검사, seed 재현·부분 reset 비대상 보존·16step 유한값도 통과했고 `result.json` passed·프로세스 exit0이었다. 전체 모아보기를 육안 확인했다. 이전 사진은 보존했다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --num_envs 64 --headless --enable_cameras --reset-batches 16 --steps 16 --seed 137 --policy-obbs --photos-per-direction 5 --outside-photos-per-direction 1 --output-dir outputs/prof_final_goal_spawn_validation/photos_goal_7_20_obbs
```

범위 확장 뒤의2048환경 PPO iteration 속도도 같은 조건으로 재측정하며, 이전 범위의 수치를 새 범위의 검증으로 대체하지 않는다. 최종 실측은 이어서 기록한다.

RTX4070·2048환경·seed137·기존 PPO12iteration 재측정은 exit0·completed·model_11.pt 저장을 완료했다. 저장된 env.yaml도 최소.07·최대.20·외부 확률.2임을 확인했다. [7~20cm 실측 JSON](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_goal_7_20.json) · [CSV](../../../../outputs/prof_final_goal_spawn_validation/iteration_timing_goal_7_20.csv): 전체 평균6.887초·최대7.952초(첫 회),12/12회10초 미만·10/12회7초 미만이다. 첫 회 이후 평균6.790초·최대7.035초다. 로깅을 포함한 연속 경계11개 평균6.878초·최대7.124초로 모두10초 미만이다. 권장7초는 전체2회 초과했고 초기 회차도 보고에 포함했다. 장기 수렴·성공률은 미검증이다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v0 --num_envs 2048 --headless --seed 137 --max_iterations 12 --resilient-attempt-dir outputs/prof_final_goal_spawn_validation/train_2048_goal_7_20 --resilient-target-iterations 12
```

변경 문서5개의 수식 검사, root/문서 저장소 `git diff --check`와 수정 Python 파일의 `py_compile`을 통과했다. 최종 실측 링크 추가 뒤 문서 저장소의 변경4개 링크 검사도 내부521개·외부52개, 오류0으로 통과했다. 기존 README 과거 누락 링크1건은 앞선 기록과 같다.

## 후속 추가 6 — Final을 직접 상속하는 GoalSpawn v1

사용자는 실제 스폰 개수를 고려한 목표 기반 스폰 규칙의 새 파생 환경을 만들고 기존 `inspire_sweep_prof_final_v0`를 상속하라고 요청했다. 앞선 권고인 요청 장애물0~5개를 채택했으며 타겟1개는 별도다. 새 task는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v1`, 새 실험명은 `inspire_sweep_prof_final_goal_spawn_v1`이다. 기존 Final·GoalSpawn-v0의 동작·소스·실험 폴더는 보존했다.

### 상속과 전체 대조

| 구성 | v1의 직접 부모 | 구현 |
| --- | --- | --- |
| EnvCfg | `ProfFinalEnvCfg` | `envs/prof_final_envs.py:ProfFinalGoalSpawnV1EnvCfg` |
| runtime | `ProfFinalEnv` | `runtime/prof_final.py:ProfFinalGoalSpawnV1Env` |
| PPO | `ProfFinalPPORunnerCfg` | `agent/prof_final_ppo_cfg.py:ProfFinalGoalSpawnV1PPORunnerCfg` |
| Event | 공유 GoalSpawn Event | `ProfFinalGoalSpawnEventsCfg`, 기존 함수 재사용 |
| 등록 | 새 Gym task | 패키지 `__init__.py`의 v1 등록만 추가 |

GoalSpawn-v0를 EnvCfg/runtime/PPO의 부모로 두지 않고 기존 Final에서 직접 상속했다. 자식 설정은 v0의 스폰 설정과 같으며 `max_obstacles`만16→5다. `_layout_capacity()`5는 부모의 max_obstacles 일치 검사에 맞춘 요청 상한이다. 실제 물리 풀은17개·장애물 관측 슬롯은16개를 유지한다. 각 reset의 요청은0~5 균등 추첨, 실제 수는 현재 손/타겟/목표·공간에 맞춰 그 이하를 허용한다. 무리하게 물체를 밀어 넣거나 축소하지 않고 실제 개수는 active mask 합으로 계산한다.

부모와 전체 설정 대조에서 관측108+176D·Action·Command·Reward·Termination·빈 Curriculum·Sim이 같고 PPO는 실험명만 다르다. EnvCfg/runtime 직접 상속도 실제 import로 확인했다. v0 대비 실제 EnvCfg 차이는 `/max_obstacles` 단1개임을 assertion으로 검사했다. 목표7~20cm·외부20%·손끝/손바닥 기준·낮은 높이·목표 방향별 반평면·두 투영 금지 영역·실제 OBB·기둥 안쪽 경계·충돌/IK·scale/종류는 그대로다.

runtime에는 v0와 같은 seed/RNG·내외부 손 후보 bank 초기화와 한 번의 startup CUDA cache 반환만 넣고 그 외 lifecycle은 Final을 직접 상속한다. 기존 v0 reset은 수정하지 않았다. 코드 이동/부모 refactor 대신 새 클래스만 추가하여 보존 범위를 명확히 했다. 검사기에는 `--task`를 추가했으며 기본값은 기존 v0다. v1 선택 시 요청/실제 상한5개와 v0/v1 차이도 검사한다.

작업 전 현재345개 package Python 파일을 별도로 snapshot했다. [소스 보존 결과](../../../../outputs/prof_final_goal_spawn_v1_validation/source_preservation.json):341개 파일은 byte동일, 나머지4개는 기존 전체 텍스트가 파일 앞부분에 그대로 남고 새 코드만 뒤에 추가됐다. 기존 Final·GoalSpawn-v0와 공유 스폰 함수의 변경은0개다. 기존 사용자 변경·submodule 상태·학습 로그를 보존했다.

### 실제 배치 개수와 GPU 검증

[v1 사진 갤러리](../../../../outputs/prof_final_goal_spawn_v1_validation/photos/index.html) · [실제 개수 통계](../../../../outputs/prof_final_goal_spawn_v1_validation/photos/population_summary.json) · [기하/관측 검증 요약](../../../../outputs/prof_final_goal_spawn_v1_validation/photos/summary.json).

64환경×16reset=1024장면, seed137에서 다음 실제 개수를 확인했다.

| 실제 장애물 수 | 장면 수 |
| --- | --- |
| 0 | 184 |
| 1 | 160 |
| 2 | 179 |
| 3 | 168 |
| 4 | 179 |
| 5 | 154 |

요청 평균2.542개·실제 평균2.449개이며947/1024=92.480%에서 요청 수를 전부 배치했다.77장면은 부분 배치였다.5개 요청188회는 실제 평균4.771개·전부5개154회(81.915%)였다. 배치 상한과 전체 물체/목표 경계·겹침·금지 영역·손 방향/자세/높이·반평면·외부 위치 검사를 통과했다. 실제 목표7.003~19.936cm, 외부212회(20.703%)였다. seed exact 재현·부분 reset 비대상 물리/관측/외부 flag 보존·16step 유한값 검사도 통과했다.

방향별 내부4+외부1, 총20장면을 두 시점 원본/정책 OBB 주석80PNG로 저장하고 전체 모아보기를 육안 확인했다. 사진 OBB는 실제 actor 반환값과 exact 일치하고 perceived buffer의 월드 복원 검사를 통과했다. `result.json` passed·프로세스 exit0을 확인했다. 관련 스폰·관측·모델·센서 CPU36검사는4.90초에 통과했고 수정 Python5파일의 `py_compile`도 통과했다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v1 --num_envs 64 --headless --enable_cameras --reset-batches 16 --steps 16 --seed 137 --policy-obbs --photos-per-direction 5 --outside-photos-per-direction 1 --output-dir outputs/prof_final_goal_spawn_v1_validation/photos
```

동일2048환경·기존 PPO12iteration 학습 검증을 이어서 수행한다. 장기 수렴·성공률과 배치 최적 개수의 수학적 보장은 검증 범위가 아니다.

### v1 학습 실행과 iteration 실측

RTX4070·2048환경·seed137·기존 PPO rollout36/epoch8/minibatch4로12iteration을 완료했다. `training_status.json` completed·last_iteration11, `model_11.pt` 저장·프로세스 exit0을 확인했다. 저장된 env.yaml은 max_obstacles5·목표.07~.20·외부 확률.2이고 agent.yaml은 새 실험명 및 부모 PPO 값이었다.

[v1 실측 JSON](../../../../outputs/prof_final_goal_spawn_v1_validation/iteration_timing.json) · [CSV](../../../../outputs/prof_final_goal_spawn_v1_validation/iteration_timing.csv): 전체 수집+학습 평균6.800초·최소6.550초·최대7.823초(첫 회)다.12/12회10초 미만,11/12회7초 미만이며 첫 회 이후 평균6.707초·최대6.902초로 모두7초 미만이다. 로그 경계 wall time11개도 평균6.792초·최대6.993초로 모두7초 미만이다. 첫 회도 전체 통계에 포함했다. 장기 수렴/성공을 주장하는 검증은 아니다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v1 --num_envs 2048 --headless --seed 137 --max_iterations 12 --resilient-attempt-dir outputs/prof_final_goal_spawn_v1_validation/train_2048 --resilient-target-iterations 12
```

일반 학습은 동일 task를 `scripts/train.py`에 전달하고 max_iterations/출력 검증용 옵션을 생략하면 된다. 부모 Final과 v0의 기존 로그는 건드리지 않았다. 변경 문서6개 수식 검사, 최종 실측 링크를 포함한 변경5개 링크 검사(내부582개·외부63개, 오류0), root/문서 저장소 `git diff --check`를 통과했다. 기존 패키지 README의 과거 누락 링크1건은 앞선 기록과 같다.

## 후속 추가 7 — GoalSpawn-v1 센서 관측 ablation3종

사용자는 GoalSpawn-v1을 상속하는 F/T 제외·Tactile 제외·둘 다 제외3개 환경을 요청했고, Actor와 Critic의 관측 차원만 줄이는 구조임을 명시했다. 기존 Final ablation의 관측 Cfg를 재사용하여 새 EnvCfg/PPO 세트를 추가했다. runtime은 부모 `ProfFinalGoalSpawnV1Env`를 그대로 사용한다. 부모와 기존 모든 환경·센서 처리·모델·보상 코드는 보존했다.

### 등록·상속·관측 차원

공통 task prefix는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn`이다.

| Suffix | EnvCfg | PPO runner | 직접 관측 | OBB 포함 원본 | MLP 입력 |
| --- | --- | --- | --- | --- | --- |
| `-v1` | `ProfFinalGoalSpawnV1EnvCfg` | `ProfFinalGoalSpawnV1PPORunnerCfg` | 108D | 284D | 124D |
| `-woFT-v1` | `ProfFinalGoalSpawnV1WoFTEnvCfg` | `ProfFinalGoalSpawnV1WoFTPPORunnerCfg` | 102D | 278D | 118D |
| `-woTactile-v1` | `ProfFinalGoalSpawnV1WoTactileEnvCfg` | `ProfFinalGoalSpawnV1WoTactilePPORunnerCfg` | 91D | 267D | 107D |
| `-woFT-Tactile-v1` | `ProfFinalGoalSpawnV1WoFTTactileEnvCfg` | `ProfFinalGoalSpawnV1WoFTTactilePPORunnerCfg` | 85D | 261D | 101D |

새3개 EnvCfg/PPO의 직접 부모는 각각 GoalSpawn-v1의 EnvCfg/PPO 클래스다.

Actor/Critic 모두 `policy`와 `obstacles` 그룹을 사용한다. EnvCfg는 F/T6D·Tactile17D의 해당 ObsTerm만 None으로 제거한다. PPO는 양쪽 `raw_observation_dim`을 같은 값으로 줄이고 실험명만 분리한다. 장애물176D→16D 인코더와 그 뒤 hidden256/128/64, action12D, distribution, algorithm·epoch8/minibatch4/rollout36은 그대로다. 입력 차원에 대응하는 첫 MLP 층의 폭만 줄며 별도 Critic 센서·privileged 관측을 추가하지 않는다.

실험명은 `inspire_sweep_prof_final_goal_spawn_woft_v1`, `inspire_sweep_prof_final_goal_spawn_wotactile_v1`, `inspire_sweep_prof_final_goal_spawn_woft_tactile_v1`이다. 일반 학습은 기존 `scripts/train.py`에 해당 task를 전달한다.

### 전체 대조와 부모 보존

새3개 EnvCfg의 직접 부모가 GoalSpawn-v1인지 확인하고, 부모의 직렬화된 전체 설정에서 제거할 ObsTerm만 None으로 바꾼 예상 설정과 exact 대조했다. 실제 차이는 해당 관측 항뿐이었다. PPO 차이는 실험명·Actor/Critic `raw_observation_dim`3경로뿐이었다. runtime entry point는4환경 모두 동일한 GoalSpawn-v1이고 스폰·물성·센서 Scene·보상·제어·종료·curriculum·Sim은 동일했다. 부모 GoalSpawn-v1, GoalSpawn-v0와 Final을 다시 생성한 설정도 원래와 같았다.

F/T를 관측하지 않을 때는 기존 WrenchMagnitudeChangePenalty의 물리 reader fallback을 그대로 사용한다. Tactile의 실제 센서/접촉 처리도 유지한다. 관측 입력 제거를 물리 센서나 보상 항 제거로 확장하지 않았다.

[소스 보존 대조](../../../../outputs/prof_final_goal_spawn_v1_sensor_ablations/source_preservation.json): 기존345개 package Python 파일 중342개는 byte동일, EnvCfg·PPO·등록3개는 기존 전체 텍스트 뒤에 새 코드만 추가했다. runtime·관측 함수/관측 Cfg·센서/보상·모델·스폰 함수는 전부 byte동일하다. 기존 코드·학습 로그·사용자/submodule 변경은 보존했다.

### 실행한 검증

[4환경 GPU·모델 종합 결과](../../../../outputs/prof_final_goal_spawn_v1_sensor_ablations/checks/result.json): 부모 포함4개를 독립 simulator process로 실행하여 모두 passed·exit0이었다. 각64환경·seed137에서 reset/16step·부분 reset·유한 관측/보상·frozen OBB·upright perception/noise/support 조건을 확인했다. 같은 seed의 초기 object states·joint positions·goal·active mask·outside flag는4환경 모두 절대 허용 오차1e−6 이내로 일치했다. 실제 Scene 센서는 모두50개로 유지됐다.

실제 GPU 관측으로 선언된 Actor/Critic을 구성하여 출력12D/1D와 양쪽 raw 차원108/102/91/85·인코딩 후 입력124/118/107/101을 확인했다. 각 variant의 실제 PPO 설정으로 모델을 구성한 갱신에서도 유한 loss/파라미터·Actor와 Critic 양쪽 장애물 인코더의 갱신을 확인했다. 관련 CPU15검사는3.79초에 통과했고4차원별 checkpoint reload·JIT export·masked invalid box·wrench 보상 이력/부분 reset 보존을 포함한다. 수정 Python4파일의 py_compile도 통과했다.

기존 `check_prof_final.py`에 선택적 `--goal-spawn-v1` 모드만 추가하여 위 전체 설정/입력/초기 물리 대조를 재현할 수 있게 했다. 기본 모드는 기존 Final 검사를 유지한다. 환경을 닫기 전 command debug callback 해제도 검사기 teardown에 적용했다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/check_prof_final.py --goal-spawn-v1 --all-variants --num_envs 64 --steps 16 --headless --output-dir outputs/prof_final_goal_spawn_v1_sensor_ablations/checks
```

### 실제 학습과 반복 시간

추가3개 각각 RTX4070·2048환경·seed137·기존 PPO rollout36/epoch8/minibatch4로4iteration 학습을 완료했다. 세 프로세스 모두 exit0, `training_status.json` completed·last_iteration3, `model_3.pt` 저장을 확인했다. 저장된 EnvCfg는 장애물 상한5개·2048환경이며 Actor/Critic 입력은 각각102/91/85D이고 PPO 설정은 유지됐다.

| 환경 | 전체4회 평균 | 전체 최대(첫 회) | 첫 회 이후3회 최대 | 7초 미만 / 10초 미만 |
| --- | --- | --- | --- | --- |
| woFT | 6.821초 | 7.547초 | 6.678초 | 3/4 · 4/4 |
| woTactile | 6.381초 | 7.060초 | 6.755초 | 3/4 · 4/4 |
| woFT-Tactile | 6.060초 | 7.086초 | 5.789초 | 3/4 · 4/4 |

수치는 TensorBoard의 collection+learning 합이며 첫 회도 전체 통계에 포함했다. 각 환경 첫 회는 권장7초를 초과했고 이후3회는 모두7초 미만이었다. 전체12회는 마지노선10초 미만이다. 연속 로그 경계 wall time도 환경별 최대6.757/6.855/5.870초였다. 짧은 학습 실행과 속도 검증이며 장기 수렴·성공률은 미검증이다.

[학습 상태·입력·PPO·시간 종합](../../../../outputs/prof_final_goal_spawn_v1_sensor_ablations/training_summary.json) · [woFT 실측](../../../../outputs/prof_final_goal_spawn_v1_sensor_ablations/timing_woFT.json) · [woTactile 실측](../../../../outputs/prof_final_goal_spawn_v1_sensor_ablations/timing_woTactile.json) · [woFT-Tactile 실측](../../../../outputs/prof_final_goal_spawn_v1_sensor_ablations/timing_woFT-Tactile.json).

실행 명령의 task suffix와 출력 경로만 각 환경에 맞춰3회 실행했다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-woFT-v1 --num_envs 2048 --headless --seed 137 --max_iterations 4 --resilient-attempt-dir outputs/prof_final_goal_spawn_v1_sensor_ablations/train_2048_woFT --resilient-target-iterations 4
```

기존 Final·GoalSpawn-v0/v1 및 사용자 변경과 학습 로그를 보존했다. 변경 Markdown6개 수식 검사, 문서 저장소의 변경5개 링크 검사(내부586·외부72·오류0), root/문서 저장소 `git diff --check`를 통과했다. 기존 package README의 과거 끊긴 링크1건은 이번 작업 범위에 포함하지 않는다.
