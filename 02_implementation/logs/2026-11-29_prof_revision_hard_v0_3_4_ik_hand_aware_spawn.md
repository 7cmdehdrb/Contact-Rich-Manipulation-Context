# Hard-v0_3_4-IK 손·타겟·목표 결합 스폰

2026-11-29. 사용자는 랜덤화된 손과 타겟 사이에 장애물이 놓여 접근 중 간섭이 불가피해지는 사진을 제시했다. 손 시작 위치·타겟·도달점을 모두 고려한 금지 구역, 고정된 선반 외부 시작 영역, 베이스 뒤 스폰 방지를 요청했다. 기존 `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK`를 직접 수정했다. 이전 [적응형 격자 복구](2026-11-29_prof_revision_hard_v0_3_4_ik_adaptive_reset.md)는 유지하며 새 환경을 생성하지 않았다.

## 원인과 회귀 신호

기존 순서는 장애물 배치→손 자세 선택이었다. 배치는 타겟→목표와 타겟→선반 앞 고정 선분을 예약하고, 손 선택은 현재 충돌·타겟 이동 경로 겹침을 검사했다. 실제 선택된 손→타겟 접근 공간은 장애물 배치에 반영하지 않았다.

고정 손XY(−.10,+.32), 타겟(0,0), 목표(0,−.2)의32장면 회귀에서 실제 production sampler가 접근 경로까지26mm인 장애물을 배치했다. 필요한 여유 약52mm를 위반해 수정 전 실패했다. 수정 후 같은 검사는 통과한다.

작업 시작은 이전 수정이 남아 있는 HEAD `f038bcf3b525bb1bde83ee357004b715e9ddfe26`였다. 이번 작업 직전 파일을 workspace `outputs/hand_aware_reset_validation/before`에 보관해 이전 세분화 수정과 이번 변경을 구분했다. 기존 IsaacLab 사용자 변경과 학습 로그를 보존했다.

## 새 랜덤화 순서

1. 기존 범위에서 타겟·목표를 뽑고 장애물 요청 수0~6·선택ID·크기·yaw를 정한다.
2. 내부/외부 시작 종류를50:50으로 정한다. 실제 hand FK·IK·자체충돌·선반/타겟 충돌·타겟 경로·베이스 경계를 검사해 손을 먼저 고른다.
3. 선택한 손·타겟·목표의 convex hull에 실제 손 크기를 반영한 금지 구역을 만든다. 초기 팔 점유 공간도 제외한다.
4. 이 구역 밖에 장애물을 배치한다. 실패한 행만 손을 다시 고르며, 같은 command에서4번의 손 제안을 검토한다.
5. 그래도 불가능하거나 해당 command에 유효한 손 시작 자세가 없으면, 실패한 행의 타겟·목표를 같은 원래 영역에서 다시 뽑는다. 장애물 개수·선택ID·형상·yaw·내부/외부 종류는 유지한다.

손 전체를 반영하면 긴 목표와 큰 장애물6개가 동시에 불가능한 조합이 실제 검사에서 발생했다. 목표를 고정한32회 손 재시도 실험은256행 중1행에서 소진됐다. 따라서 이번 사용자 요청에 따른 결합 랜덤화는 command에도 feasibility 조건을 적용한다. 최대128회 손 제안/행, command 재추첨 최대31회로 제한한다. 이는 기존 범위와 최소6cm를 유지하지만 최종 목표 거리·방향의 분포를 바꿀 수 있다. 특히 장애물이 많은 장면의 긴 목표가 더 자주 거부될 수 있다. `Reset/hand_command_resamples`와 기존 `Reset/layout_resamples`에 재추첨 수/행을 기록한다.

손 제안 하나당8후보×8batch=최대64개의 자세를 검사한다. 유효 손을 찾지 못하면 해당 행을 불완료로 반환해 다음 제안/command 복구에 포함한다. 초기 실험의256후보는 기하적으로 불가능한 command에서 불필요한 IK/FK를 반복하므로 최종64후보로 제한했다.

기본5mm 최초+8회 배치와2.5/1.25mm 복구를 재사용한다. 결합 검색 중 각 세분화는8회까지 시도하고 다음 손 후보를 검토한다. 최종 손 제안에서만 각256회까지 검사한다. 정상적으로 처리한 행은 다시 뽑지 않는다. 예산 소진 시 `hand_scene_failure_*.pt`에 초기/최종 plan·bounds·outside 종류·좌표변환·난수상태·손 후보·금지영역 및 충돌모델을 저장하고 중단한다. 무한 재시도나 조용한 장애물 수 축소는 없다.

## 금지 구역과 보장 범위

선택한 관절·손가락·방향으로 모든 hand/axia80 collider를 shelf 좌표의 AABB로 감싼다. 이 투영 사각형을 긴 축으로3등분하고 각 조각을 외접원으로 감싼다. 각 원의 중심을 초기 위치·타겟 위치·목표 위치로 옮긴 삼각형을 원 반경+3mm로 확장한다. 세 영역의 합집합은 선택된 손 투영 전체가 세 점의 convex hull 안에서 병진할 공간을 보수적으로 포함한다. 점의 선분거리만 검사하지 않으며 삼각형 내부도 금지한다. 타겟 자체의 기존 swept disk도 유지한다.

초기 팔 collider 중 장애물 높이와 겹치는 것의 XY AABB+3mm도 제외한다. 장애물은 기존 외접원+clearance1cm 및 해상도별 셀 반대각선+epsilon까지 포함해 검사한다. jitter 때문에 금지 영역 내부로 들어가는 셀은 인증하지 않는다. 세분화에서도 같은 금지 구역을 재계산한다.

외부에서 내부로 들어올 때 선반의 앞 턱·옆 기둥을 통과할 수도 있으므로 손 AABB를3점 hull 위로 이동시킨 체적과 실제 선반 collider도 검사한다. Z 분리와 triangle/rectangle SAT5개 축을 사용하고3mm 여유를 적용한다. 시작점에서만 선반과 떨어진 낮은 손이나 도착점에서 기둥을 관통하는 손은 선택하지 않는다. 독립 rectangle clipping oracle로 실제 장면의 연속 영역도 확인했다.

이는 reset에서 선택한 손 형상을 고정한 접근/이동 공간과 초기 팔 충돌을 검사하는 것이다. 정책이 임의로 경로를 벗어나거나 방향/손가락을 크게 바꾸는 움직임, 이동 중 팔 전체의 IK 궤적, 동적 충돌·장기 성공률을 보장하지 않는다. 실제 경로 추종 controller를 추가하거나 보상을 바꾸지 않았다.

## 내부·외부 시작과 특이점 제한

좌표는 shelf-local, +X는 선반 앞에서 로봇 베이스 쪽이다. 선반은X±20/Y±50cm, 현재 베이스 중심은X+70cm다.

| 항목 | 구현값 |
| --- | --- |
| 내부 EEF 후보 | X−20~+20cm, Y±45cm, 경계에서1mm 여유 |
| 외부 EEF 후보 | 고정 X+25~+50cm, 12cm≤abs(Y)≤45cm의 두 띠 |
| 외부 중앙 제외 | abs(Y)<12cm를 제외해 베이스 중심선 부근 후보를 줄임 |
| 실제 손 전체 X 경계 | hand collider AABB 최소X≥−19.5cm, 최대X≤baseX−5cm |
| 외부 실제 손 | 손 AABB 최소X≥+20.5cm로 선반 밖에 위치 |
| 높이·방향·굽힘 | 기존 높이±2cm, roll±10°/pitch±5°/yaw±15°, 합성tilt≤10°, 기존 손가락 범위 |
| IK 정확도 | 위치오차<0.5mm, 방향오차<0.003rad |
| IK 품질 | 기존 `initial_pose_quality`: 선형행/.3로 스케일한 Jacobian condition≤80, 관절 한계 여유≥0.05rad |

중앙 구역 제외에 더해 실제 해의 Jacobian을 검사한다. EEF 점뿐 아니라 손 전체에 베이스 앞5cm 경계를 적용해 베이스 뒤 생성이 불가능하도록 했다. 내부/외부 위치 후보를 바꾸는 재시도에서도 같은 규칙을 사용한다. 손 전체 검사에 따라 위 EEF 창의 모든 점이 최종 허용되는 것은 아니다.

## 변경 범위와 계약 대조

| 파일 | 이번 변경 |
| --- | --- |
| `mdp/events/prof_revision.py` | 대상 자식에만 coupled flag·외부 창·혼합비·베이스 여유·condition 제한6개 key 추가 |
| `envs/prof_revision_envs.py` | 위 외부 창/품질 설정 유효성 검사 |
| `mdp/common/prof_revision_initial_pose.py` | 고정 창 후보·실제 손 IK 선택·결합 장면 검색·실패 자료 |
| `mdp/common/prof_revision_layout.py` | 실제 손의3점 hull/초기 팔 예약, 세분화에서도 동일 예약 |
| `mdp/common/wrench_refactor_layout.py` | opt-in fixed plan·완료 mask 반환·논리 행 context |
| `mdp/common/wrench_refactor_warp_ik.py` | 기존 chain 보관, 수치연산 변경 없이 품질 검사에 사용 |
| `mdp/event_functions/wrench_refactor_relative_ik_test.py` | 자식 flag일 때 결합 검색 사용, 선택한 손을 그대로 commit |
| `mdp/event_functions/prof_revision.py` | command 재추첨 계측 연결 |
| 기존 자식 검사 파일 | 실제 접근 간섭·내외부 창·triangle·도달불가 복구/소진·인구 보존 검사 추가 |

실제 Sim에서 이전 작업 직전 Event/Cfg 모듈을 독립 로드해 비교했다. 모든 다른 ProfRevision EnvCfg가 동일하며, 대상 EnvCfg의 차이는 `events.object_spawn.params.ik_params`의 위6개 추가 key뿐이었다. 기존 params 값과 Scene·관측108/176D·행동12D·보상14항·계수·종료·성공3cm·빈curriculum·물리주기·PPO 구성·등록·상속을 유지했다. 기존 pose selector의 기본 경로는 수정하지 않았다. 공통 fast reset은 flag가 없으면 기존 layout/pose 경로를 사용한다.

## 실제 실행한 검증

Windows11·RTX4070·PyTorch2.7.0+cu128·Warp1.15.0·Isaac Sim5.1에서 실행했다. 추가 학습은 `train.py`의PPO1회 검증만 수행했고 `logs/rsl_rl`·원본TEMP로그/checkpoint를 수정하지 않았다.

| 검사 | 결과 |
| --- | --- |
| 자식+기존 초기 pose CPU/GPU 검사 | 32 passed |
| Stabilize/부모 cooperative 회귀 | 95 passed |
| Fast Reset 회귀 | 8 passed, 별도 stress/USD native경로 필요2개 skip |
| 논리256행20배치 개발 검증 | 5,120장면 통과; 최종 경계/도달불가 처리 보완 전 탐색 결과 |
| 최종 논리2048행5배치 | 10,240장면 통과, 실제64환경 캡처형상 반복; PhysX clone 미포함 |
| 위 내부/외부 | 외부50.146%, 최대 scene제안9회, 최대 condition79.938 |
| 위 요청 수0~6 histogram | 1474/1445/1448/1507/1464/1483/1419, 요청 수 유지 |
| 위 전체 batch 시간 | 약5.09~7.49초, 최초 batch 포함; rollout 처리량 보장 아님 |
| 실제 Sim64환경 | 전체reset12회·36hold step·부분8행·자동timeout64행 통과 |
| 실제 안전거리 | 총840행 독립 scalar triangle-distance oracle 검사, 최소 추가 여유1.089mm |
| 실제 내외부 | 외부434/내부406, 전체 손의 베이스/선반 경계 통과 |
| 실제 IK/손 상태 | 최대 condition76.646, IK오차·손 raw/target 동기화 통과 |
| 선반 이동영역 | 독립 rectangle clipping6,720건 통과; 실제64환경 전체reset 약0.23~1.80초 |
| 부분 reset 보존 | 나머지56행 joint/물체state 비트 보존 |
| 기존model14400 재개 | 최종64환경 PPO1회 완료, value0.1372652·surrogate−0.0345379 |
| 재개 산출물 | actor/critic 갱신,모델·optimizer 포함132tensor finite |

첫2048행 검사에서는 내부 손 후보 자체가 소진되는1행을 발견했다. 이를 오류로 즉시 종료하지 않고 결합 검색의 불완료 행으로 반환하여 command feasibility 재추첨에 포함하도록 수정했다. 최종2048행 검사는 이 보완을 포함한다. 실제Sim 검증기의 첫 설정 대조는 import된 EventCfg도 EnvCfg로 취급해 실패했으며, 검증기를 고쳐 모든 EnvCfg 대조 후 물리 실행을 완료했다.

[실제 검증기](../../../../outputs/hand_aware_reset_validation/live_check.py) · [실제 결과](../../../../outputs/hand_aware_reset_validation/live_report.json) · [대규모 검증기](../../../../outputs/hand_aware_reset_validation/batch_check.py) · [대규모 결과](../../../../outputs/hand_aware_reset_validation/batch_report.json) · [실제 내외부 배치 그림](../../../../outputs/hand_aware_reset_validation/hand_target_goal_examples.png) · [재개 유한성 결과](../../../../outputs/hand_aware_reset_validation/train_report.json) · [재개 상태](../../../../outputs/hand_aware_reset_validation/train_release/training_status.json)

재현은 workspace root에서 수행한다.

```powershell
$handValidationPython = 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe'
& $handValidationPython -m pytest src/inspire_sweep_baseline/tests/test_prof_revision_hard_v0_3_4_ik.py src/inspire_sweep_baseline/tests/test_prof_revision_initial_pose.py -q -p no:cacheprovider
& $handValidationPython outputs/hand_aware_reset_validation/batch_check.py 2048 5
& $handValidationPython outputs/hand_aware_reset_validation/live_check.py --headless --device cuda:0
& $handValidationPython src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK --num_envs 64 --headless --seed 42 --max_iterations 1 --resilient-attempt-dir outputs/hand_aware_reset_validation/train_release --resilient-target-iterations 14401 --resilient-checkpoint logs/TEMP/2026-11-29/inspire_sweep_prof_revision_hard_v0_3_4_ik/2026-11-28_20-34-51/model_14400.pt
```

원래 컴퓨터에는 변경한8개 production 파일을 함께 반영한다. 기존 학습 명령과 checkpoint로 재개할 수 있으나 reset 분포가 달라졌다. 새프로세스가 필요하며 이미 실행 중인 환경에는 자동 적용되지 않는다. 실제2048개 PhysX clone·장기 학습·모든 임의 정책 궤적·모든 가능한형상의 무실패 보장은 미검증이다.

최종 정적·문서 검증: 수정 production 파일의 `py_compile` 및 두 저장소 `git diff --check` 통과. 변경 Markdown6개 math 검사 통과, 문서5개 외부경로 포함 링크 검사529건·오류0. 패키지 README의 기존 누락 역사문서 링크는 이번 변경 범위 밖이며 앞선 적응형 복구 기록과 같다. 실제 배치 그림은 렌더 후 시각 확인했다.

## 후속 — 실제 초기 상태 30장 촬영

사용자가 초기 상태 약30장을 균등하게 촬영하도록 요청했다. 같은 `Hard-v0_3_4-IK`의 실제64환경을 seed20261129로 초기화하고, 내부15/외부15를 선택했다. 각 영역의 실현된 손XY를 축별 정규화한 뒤 farthest-point sampling으로 서로 떨어진 위치를 고르고 Y순으로 정렬했다. 전체 후보 창의 확률적 균일 표본이 아니라 IK·선반·장애물 제약을 통과한 실제 후보들의 공간적 커버리지 표본이다. 장애물 수는0~6개이며 별도 균등화하지 않았다.

촬영은 RTX4070·Isaac Sim5.1·D3D12에서 수행했다. 초기화 이후 정책·물리step은0회다. 초안에서 손이 팔에 가려지는 장면이 있어 사선 시점을 반대편으로 바꿨다. 최종 촬영 전용 실행에서는 Fabric을 끄고 실제 PhysX/FK link pose를USD에 반영했으며, 물체의 원래 scale을 보존했다. 다른 환경 clone·목표 marker 및EEF축은 표시만 숨겼다. 매 사진에서 모든 로봇 link의USD world translation과 실제 body pose 오차<0.01mm를 검사했고, 촬영 전후 전체 joint position·object link state의 비트 동일성을 확인했다. 학습 환경 source·보상·reset 분포·기존 로그는 이번 촬영 작업에서 수정하지 않았다.

최종 원본은1600×1200 PNG30장, 내부/외부 각15장 모음, 전체30장 모음, 클릭 확대·영역 필터가 있는 로컬HTML, 좌표/촬영정보 manifest, 실제 초기 상태tensor 및ZIP으로 저장했다. 내부 손EEF의 실제 표본 범위는 X−8.84~+18.32cm/Y−30.64~+39.24cm, 외부는 X+28.85~+48.38cm/Y−42.73~+39.89cm다. 모든 사진의 해상도·30개 고유SHA256·manifest 일치·내외부15개씩·ZIP CRC를 검사했다. 전체 모음과 개별 원본을 시각 확인했다. 단일 사선 시점이므로 일부 손·물체는 팔 또는 선반에 부분 가려질 수 있으며, 사진만으로 임의 제어 궤적의 무충돌을 보장하지 않는다.

[갤러리](../../../../outputs/hand_aware_initial_photos/index.html) · [전체30장 모음](../../../../outputs/hand_aware_initial_photos/all_30_contact_sheet.jpg) · [내부15장](../../../../outputs/hand_aware_initial_photos/inside_15_contact_sheet.jpg) · [외부15장](../../../../outputs/hand_aware_initial_photos/outside_15_contact_sheet.jpg) · [원본ZIP](../../../../outputs/hand_aware_initial_photos/initial_30_photos.zip) · [좌표·촬영정보](../../../../outputs/hand_aware_initial_photos/manifest.json) · [촬영기](../../../../outputs/hand_aware_initial_photos/capture.py)

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' outputs/hand_aware_initial_photos/capture.py --headless --device cuda:0
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' outputs/hand_aware_initial_photos/package_photos.py
```


## 후속 — 외부 확률20%·타겟 Bounding Box·Top View

사용자가 외부 시작 확률을20%로 낮추고 Top View를 포함한 초기30상태 및 시각 효과만 있는 타겟 Bounding Box를 요청했다. 동일한 `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK`에 직접 적용했다.

| 파일 | 이번 변경 |
| --- | --- |
| `mdp/events/prof_revision.py` | `outside_fraction=.5`→`.2`; 내부80/외부20 Bernoulli 선택 |
| `envs/prof_revision_envs.py` | 해당 자식에만 `target_box_debug_vis=True` 추가 |
| `mdp/command_functions/revision.py` | 기존 goal debug 표시 경로에 opt-in 타겟 테두리 추가 |
| 기존 자식 검사 파일 | full bounds·현재 pose 추적 및 렌더링 gate3개 검사 추가 |

테두리는 주황색12개 직육면체 막대(두께2mm)다. 관측용 가시 조각이 아닌 `target_id` 물체의 전체 실제 local bounds에 각면3mm 여유를 두고 현재 physical link position/quaternion으로 변환한다. Collision/RigidBody/Mass API가 없음을 실제 stage에서 확인했다. GUI/offscreen 렌더링에서만 생성하고 기존 command debug 표시 토글을 따른다. 일반 비렌더 headless 학습에는 생성하지 않으며 관측·보상·성공·접촉/물리에 사용하지 않는다.

작업 직전 Event/EnvCfg를 별도 보관한 뒤 실제 Sim에서 ProfRevision EnvCfg15개 전체를 대조했다. 대상의 차이는 확률1개·시각 flag1개뿐이고 나머지14개 EnvCfg는 동일했다. Scene·MDP·관측·보상·제어·종료·성공·PPO 및 기존 reset 창·IK·금지영역·안전 여유는 유지했다. 공통 goal command는 flag가 없으면 기존 목표 표시만 수행한다. 새 확률은 새 프로세스에 적용되며 실행 중인 학습에는 자동 반영되지 않는다.

실제 검증은 RTX4070·Isaac Sim5.1·D3D12에서 수행했다.

- Seed20261129·실제96환경 초기화: 내부75/외부21(21.875%). Bernoulli20%의 작은 표본 변동이다. 영역별 손XY의 farthest-point coverage로 내부24/외부6을 선택했으며 사진의 정확한80:20은 층화 선정 결과다. 학습 batch의 개수를 강제한 것이 아니다.
- 동일30초기상태를 사선과 직교 Top View로 촬영했다. 원본PNG60장(각1600×1200), 두 시점 JPG30장(각3200×1260), 클릭 확대·영역 필터HTML, 모음, 상태tensor·좌표metadata·ZIP을 저장했다. Top View는 별도 render-product camera를 사용하며 위쪽 선반 visual primitive만 촬영 중 숨기고 복원했다. Collider는 유지했다.
- 초기화 후 물리step0회, joint position/object link state의 전후 비트 동일성 통과. 모든 선택 장면의12개 테두리를 물체 local frame으로 역변환하여 두 면 위·한 축 중앙 및3mm 여유를 독립 검사했다. 60개 원본 해상도·hash·중복, 내부24/외부6, ZIP98항목 CRC 검사를 통과했다. Top View 전체30장과 개별 두 시점 원본을 시각 확인했다.
- 기존 reset/IK32검사 통과, 추가 full bounds·현재 pose 추적/headless·이전환경 gate3검사 통과. 첫 기존 검사는 시스템 임시 폴더 권한으로12개 fixture가 실패하여 workspace `--basetemp`로 재실행했다.
- 실제 비렌더 headless4환경 reset·3 policy step에서 box 미생성 및 reward finite를 확인했다. 이번 후속에서 학습·PPO update는 실행하지 않았다.

첫 사진 실행은 Manager 생성 시 env render_mode가 아직 정해지지 않아 box를 생성하지 못했다. Sim의 공개 rendering mode로 gate를 변경한 뒤 통과했다. 첫 Top View는 main viewport camera의 투영/자세가 controller와 간섭하여 별도카메라로 대체했다. 최종 사진은 수정 후 결과만 포함한다. 이전30장과 학습 로그는 보존했다.

[새 갤러리](../../../../outputs/hand_aware_initial_photos_20pct_top/index.html) · [Top View30장](../../../../outputs/hand_aware_initial_photos_20pct_top/top_30_contact_sheet.jpg) · [사선30장](../../../../outputs/hand_aware_initial_photos_20pct_top/oblique_30_contact_sheet.jpg) · [원본ZIP](../../../../outputs/hand_aware_initial_photos_20pct_top/initial_30_top_bbox.zip) · [촬영정보](../../../../outputs/hand_aware_initial_photos_20pct_top/manifest.json) · [설정 대조](../../../../outputs/hand_aware_initial_photos_20pct_top/contract.json) · [headless 결과](../../../../outputs/hand_aware_initial_photos_20pct_top/headless_report.json) · [촬영기](../../../../outputs/hand_aware_initial_photos_20pct_top/capture.py)

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' outputs/hand_aware_initial_photos_20pct_top/capture.py --headless --device cuda:0
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' outputs/hand_aware_initial_photos_20pct_top/package_photos.py
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' outputs/hand_aware_initial_photos_20pct_top/headless_check.py --headless --device cuda:0
```

미검증 범위는20% 분포의 장기 학습 성능과 실제2048환경 렌더링 부하다. 사진은 초기 배치 검토용이며 임의 정책의 연속 궤적 무충돌을 보장하는 결과가 아니다.

최종 정적·문서 검사: 변경 production3파일 `py_compile`, 두 저장소 `git diff --check`, 문서5개 math 검사 및 외부경로 포함547건 링크 검사(오류0) 통과.
