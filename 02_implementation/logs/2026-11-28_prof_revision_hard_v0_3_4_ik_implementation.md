# Hard-v0_3_4-IK 구현 — 넓은 작업 영역과 손 초기 자세

2026-11-28. 사용자가 [개발 명세](../../01_plan/environments/2026-11-28_PROF_REVISION_V0_3_5_SPEC.md)의 새 환경 구현을 요청하고 코드명을 Hard-v0_3_4-IK로 확정했다. 초기 제안명 v0_3_5는 등록하지 않았다. 이 문서는 구현과 실행한 검증을 기록하며 장기 학습 성능 보고가 아니다.

## 기준과 보존

코드 HEAD `545b03610e47f0fedaf756862caf579bf5ed262b`, 문서 HEAD `9dc6e2ab82b5fd071bc34cdd7a0dd662223e3e53`. 작업 시작 시 두 원통 연속 시연 관련 runtime/geometry/contact/README 변경과 새 sequence 파일, 관련 문서 및 수치 오류 조사 문서가 있었다. 이 변경을 보존했다. 수정 전 관련 Python 10개는 `outputs/prof_revision_hard_v0_3_4_ik_validation/before/`에 복사했다. 기존 학습 로그와 `logs/rsl_rl`, IsaacLab submodule을 변경하지 않았다. commit/push 없음.

## 최종 상속과 변경 대조

| 구성 | 부모/새 환경의 관계와 차이 |
| --- | --- |
| Gym ID | `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK` 신규 |
| EnvCfg | `ProfRevisionHardV0_3_4IKEnvCfg(ProfRevisionV0_3_4EnvCfg)` |
| Runtime | `ProfRevisionHardV0_3_4IKEnv(ProfRevisionV0_3_4Env)`; 부모 reset 완료 후 손 제어 상태만 동기화 |
| 보상 상태 | 부모 `ProfRevisionContactAlignedState` 유지; 현재 접촉에 따른 힘 방향 인식 유지 |
| Event | 자식 prestartup Wide layout, 넓은 IK 후보·방향·손가락 굽힘 설정 |
| Layout | `ProfRevisionWideLayout(CircleResetLayout)`; 넓은 p/g·예약 공간 변경·같은 장면 배치 재시도 |
| PPO | `ProfRevisionHardV0_3_4IKPPORunnerCfg(ProfRevisionV0_3_4PPORunnerCfg)`; 실험명만 `inspire_sweep_prof_revision_hard_v0_3_4_ik` |
| Scene | 부모 그대로: 원통 타겟1개, 장애물 요청0–6개, 고정17-body pool, 기존 scale/물성 |
| 관측 | 부모 policy108D + obstacles176D, actor/critic 동일 그룹, 초기 OBB와 기존 noise/frame/순서 |
| 행동 | 부모12D, 팔 OSC·손6구동 정규화 action/12실제관절 mimic |
| 보상 | 14개 활성 term의 이름·callable·params·weight·순서 모두 v0_3_4와 동일 |
| 종료/주기 | 성공 XY≤3cm, 기존 실패/TCP4m/s, 10초, physics.01s/policy.02s 유지 |
| Curriculum/학습 | 빈 curriculum, PPO 모델/하이퍼파라미터·학습 스크립트 유지 |

실제 Cfg를 비교하면 부모 기존 필드에서 바뀐 최상위 필드는 `events`뿐이고, 새 필드 `target_workspace_inset_m=.02`가 추가된다. 등록/runtime/PPO 이름 차이와 reset 동기화는 위 표와 같다. 기존 모든 ProfRevision EnvCfg/PPO의 수정 전/후 `to_dict()`가 일치했다. 기존 selector의 동일 실제 장면·동일 난수 상태에서 반환4개 tensor 및 최종 RNG 상태가 비트 단위로 같았다. 기존 공유 함수의 기본 경로에서는 방향/손가락 추가 연산을 하지 않는다.

## 위치와 목표

선반 local +X는 로봇 쪽, −X는 선반 안쪽, 로봇 기준 왼쪽은 −Y다. 실제 타겟 cooked bounds를 고정 yaw−π/2로 회전한 footprint와 기존2cm/추가2cm 여유를 적용한다. 기준 반지름4cm 원통이면 시작/목표 root 영역은 X±12cm·Y±42cm, scale.9–1.1에서는 크기에 맞춰 다시 계산한다. 시작점은 영역 내 면적 균등, 목표 방향은 최소6cm를 허용하는 각도 구간에서 균등, 거리는 해당 ray의6cm~안전 경계까지 균등이다. `.12m` 상한 제거, `max_goal_distance=None`, `spawn_radius=None`이다. 불가능한 방향을 뽑은 뒤 목표를 clamp하거나 시작점/목표를 다시 뽑지 않는다.

IK EEF 후보는 X−20~+30cm·Y±45cm, 기존 높이 offset1cm/jitter2cm를 사용한다. 6개 초기 후보, 8개 recovery, 9×9×3 격자까지 기존 최대257개 예산을 유지한다. 그 범위의 모든 위치가 도달 가능하다는 뜻은 아니다. 실제 선택 분포는 IK·관절/특이점 품질·외부 충돌·경로 제외 조건에 의해 달라진다. 후보 소진 시 log_dir이 있으면 `initial_pose_failure_<time_ns>.pt`에 실제 장면·bounds·모델 frame·한계·IK params·후보 생성 전 RNG 상태를 저장한 뒤 오류로 중단한다. 강제로 전체 후보를 거부하는 검사에서 정확히257개/5batch 후 중단과 덤프 재로딩을 확인한다.

## 실제 배치 실패와 사용자 결정

첫 실제 seed42/64환경 reset에서 기존 RED extrude 예약을 그대로 적용했더니 env42의 장애물6개 배치가 실패했다. 타겟 root XY 약(−.0461,+.4012)m, 목표(−.00083,−.21947)m였고, 기존 넓은 예약 영역과 외접 원 때문에 네 번째 배치부터 인증 가능한 셀이 없었다. 목표/count를 다시 뽑거나 줄여 통과시키지 않았다.

선택지를 제시했고 사용자는 **“실제 밀기 경로와 시작 접근 공간은 유지하고, 과도하게 넓은 예약 영역을 축소”**를 선택했다. 새 layout에만 타겟 중심의 시작→목표 전체 선분과 시작→선반 앞쪽X=.20 선분의 합집합을 예약한다. 이 두 선분 사이의 볼록 영역 전체는 예약하지 않는다. 타겟은 알려진 수직 원통이므로 실제 XY 최대 반폭을 안전 반경으로 사용한다. 장애물은 부모의 사각형 외접 원, 벽1cm·상호2cm 및 셀 jitter 여유를 유지한다. 원통을 bounding box 대각선 반경으로 부풀리지 않아도 실제 원통 footprint와 clearance는 보존된다.

원래 circle packing을 호출하고 실패 행만 최대8회 순위 변경으로 재시도한다. 동일 p/g/count/물체ID·크기·yaw·jitter를 유지하며, 끝내 실패하면 장면을 포함한 오류로 중단한다. 새 전역 구조/격자 고정 배치를 만들지 않았다. 기존 환경과 이전 Hard의 RED/packing 동작은 그대로다. 부모 observer의 장애물 퇴역 fallback도 유지하므로 요청 수와 관측 후 실제 수는 별도 기록한다.

## 손 구조 확인과 초기 자세

실제 USD에서 추출한 joint frame과 mimic으로 FK를 확인했다. 구동30%에서도 네 손가락 말단 센서 원점은 열린 상태 대비 약51–63mm, 50%에서는 약80–99mm 이동한다. 사용자의 “작은 변화에 그치면 추가하지 말 것” 조건을 고려하여 작은 자세 잡음 대신 의미 있는 굽힘을 제공하는 범위를 선택했다. 70%까지의 넓은 초기 시험은 보수적 자체 충돌 검사에서 대부분 탈락하여 채택하지 않았다.

| 구동 채널 | 정규화 초기 범위 | 구동 관절 최대 각도 |
| --- | ---: | ---: |
| 엄지 굽힘 | 0~.30 | 10.08° |
| 검지·중지·약지 각각 | 0~.55 | 45.32° |
| 소지 | 0~.50 | 41.20° |
| 엄지 대립 | 0~.15 | 10.00° |

12관절을 독립적으로 뽑지 않고 6구동에서 표본화한 뒤 부모 mimic 비율을 적용한다. 실제 selected bounds는 위 후보 범위보다 충돌 검사에 의해 좁아질 수 있다.

손 방향은 자산 FK로 손목→중지 방향과 palm 센서의 법선에서 고정 손 기준을 만든 뒤 EEF와의 회전 C를 캐시한다. 기본 방향에 대해 손 길이축 roll±10°/손 기준 pitch±5°/선반 법선 yaw±15°를 적용하고 합성 tilt≤10°를 검사한다. Roll도 손가락 일부를 낮추므로 전체 실제 손 굽힘을 포함해 선반·물체3mm 여유 및 경로 제외 검사를 수행한다. 선반 충돌을 피하려고 높이를 임의로 올리거나 목표를 줄이지 않는다.

추가 초기 자체 충돌 검사는 링크 충돌 형상의 AABB broad phase + 15축 OBB SAT, 비인접 pair 여유2mm다. 고정 tactile 링크는 지지 segment로 묶고 동일/직접 관절 연결부를 제외한다. 엄지 기부의 두 축이 palm/`thumb_1`/`thumb_2`로 나뉘어 있고 열린 자산에서도 palm AABB와 `thumb_2` 장착 부위가 겹친다. 해당 기부 pair만 명시적으로 제외했다. `thumb_3/4` 대 palm 및 모든 엄지-다른 손가락 pair는 검사한다. 열린 기본 자세는 통과하고 과도한 닫힘은 거부하는 것을 확인했다. 이는 OBB 수준의 보수적인 초기 검증이며, 부모의 실행 중 PhysX self-collision 비활성 설정은 유지한다.

위치마다 방향/굽힘 조합 하나를 배정하여 Cartesian 곱으로 IK 횟수를 늘리지 않는다. recovery/격자에서도 선택한 quaternion·finger target·drive·rpy를 함께 전달한다. 부모 reset 후 손 action term의 raw(u)/processed(rad)/12관절 target과 actuator 목표, ActionManager current/previous(u)를 실제 초기 관절과 맞춰 자동으로 펴지는 명령을 방지했다. 부분 reset은 지정 행만 갱신한다. 기존 연속 시연의 단계 전환은 변경하지 않았다.

## 검증과 실행

[검증 디렉터리](../../../../outputs/prof_revision_hard_v0_3_4_ik_validation/)에 실제 스크립트·로그·결과를 저장했다. 첫 제한된 실행은 원격 선반 자산/Sim 캐시 접근 단계에서 지연되어 기존 자산과 캐시 접근 권한으로 다시 실행했다. 검증 코드의 첫 Hydra compose 호출은 decorator 실행 전 등록을 생략해 실패했고, 실제 train과 같은 decorator callback으로 고쳐 통과했다. CPU 교차검증에서는 Warp fixture의 fixed-column−1을 Torch FK의 None으로 바꾸지 않아 생긴 검사 오류도 수정했다.

| 검증 | 결과/범위 |
| --- | --- |
| 기존 회귀 | ProfRevision/precision/Hard/초기 자세 검사82개 통과 |
| 새 기하·자세 | 100,000 p/g 경계/분포, 비대칭 footprint·모서리, 긴 경로+장애물6개, OBB/mimic·frame·재현성·grid recovery/후보 소진 덤프 검사9개 통과 |
| Cfg/PPO/Gym/Hydra | 실제 import·등록·decorator와 부모 계약/기존 Cfg 동등성 통과 |
| 실제 Sim | 최종 seed42·64환경, 반복22batch+부분16행, 측정1,424 reset 통과; 매batch5 policy step hold 및 finite reward/관측 확인 |
| 손 초기 유지 | 0.1초 hold에서 손가락 최대 변화 .011715rad(약.671°); reset 목표 불일치에 의한 자동 열린 손 복귀 없음 |
| 초기 방향 | 실제 EEF 대 선택 목표 최대 .0010443rad(약.0598°) |
| 초기 위치/간격 | 실제 EEF 위치 오차 최대.4957mm, 선택X−.19755~+.29912/Y−.44900~+.44899m, 선반 안쪽58.57%; 실제 초기 joint FK와 장면으로 외부/경로 간격 재검사 통과 |
| 실제 목표 거리 | .0600394~.8215814m |
| 실제 장애물 수 | 관측 후0~6개 각각195/216/201/198/192/187/235회 |
| 부분 reset | 나머지48행 physical joint와 선택 quaternion 비트 보존 |
| 부모 selector | 실제64행 동일 장면/난수에서 반환4tensor·RNG 비트 동일 |
| 학습 연동 | 공식 `train.py`, seed43/64환경/PPO1회 update 통과, value loss.1928/surrogate−.0355, completed 상태·finite checkpoint 저장 및 재검사 |

초기 장애물 없는 분리 진단1,424회도 통과했지만 위 최종 전체 검증 수치와 섞지 않는다. 최종 위치/간격 교차검사를 포함한 실행에서 실제64환경 전체 reset은 warmup2회 제외20회 중앙값159.7027ms/p95 321.9313ms였다. 같은 실제64행의 selector만 측정하면 위치만40.6127ms→방향/손 포함94.7311ms 중앙값으로 증가했다. p95는115.5785→251.8152ms였다. 실행 사이 시간 변동이 커 절대 처리시간을 보장하지 않는다. 손 초기 상태 확대는 무료가 아니며, 이것을 rollout 전체 처리량 차이라고 해석하지 않는다.

실제64환경의 형상·joint frame·한계를 저장하고 이를 재사용한 **논리2048행×100배치=204,800장면** 배치/IK 검사도 통과했다. warmup2batch 제외 전체 배치+IK 중앙값359.2179ms/p95 370.3833ms, 평균 후보6.4344개/행, batch 평균 후보 최대6.7661개, 격자 복구 비율 평균.4473%, 배치 재시도 최대2회다. 거리 .06000005~.85910106m, 요청0~6개 각각29,248/29,284/29,064/29,417/29,226/29,316/29,245장면이며 모든 요청 수를 배치했다. 이 검사는 PhysX clone/observer/PPO를 포함하지 않는다. [결과 JSON](../../../../outputs/prof_revision_hard_v0_3_4_ik_validation/batch_report.json) · [검증기](../../../../outputs/prof_revision_hard_v0_3_4_ik_validation/batch_check.py).

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK --num_envs 2048 --headless
```

실제 학습 연동 검사에서는 로그를 `logs/rsl_rl` 밖에 두기 위해 기존 resilient worker 인자를 사용했다. 장기 학습이나 자동 재시작 학습은 수행하지 않았다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK --num_envs 64 --seed 43 --headless --max_iterations 1 --resilient-attempt-dir outputs/prof_revision_hard_v0_3_4_ik_validation/train_smoke --resilient-target-iterations 1
```

[실제 검증 결과](../../../../outputs/prof_revision_hard_v0_3_4_ik_validation/live_report.json) · [물리 검증기](../../../../outputs/prof_revision_hard_v0_3_4_ik_validation/live_check.py) · [학습 상태](../../../../outputs/prof_revision_hard_v0_3_4_ik_validation/train_smoke/training_status.json).

장기 PPO 학습의 안정성·성공률, 10초 안에 장거리 목표를 완료하는 비율, 실제2048개 PhysX clone 전체 부하, 2/3개 연속 조작의 개선, 가능한 모든 배치의 수학적 복구 보장은 이번 검증 범위에 포함하지 않는다.

## 최종 확인

기존 회귀82개 + 새 검사9개 + 기존 sequence4개, 총95개가 통과했다(`pytest_release2.log`,26.80초). 기존 ONNX exporter deprecation 경고1개 외 실패 없음. 후보 소진 덤프의 초기 시험은 monkeypatch된 instance method까지 `vars(model)`로 직렬화하려다 실패했다. 저장 필드를 geometry/frame tensor와 경로로 명시하여 수정했고,257개 후보 후 중단·실패 장면/RNG 덤프 재로딩을 포함해 전체 재검사를 통과했다.

변경Python compile 및 EnvCfg/Event/PPO/runtime 기존 클래스의 AST 보존 검사를 통과했다. 문서6개 수식 검사, 문서 저장소 변경5개 링크(내부497/외부21, 오류0), 새 README 링크 검사, 두 저장소 diff 공백 검사를 확인했다. README 전체 검사에서 HEAD에도 있던 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 미존재 링크1개가 발견됐으며 이번 변경과 무관하여 유지했다. [README 검사 결과](../../../../outputs/prof_revision_hard_v0_3_4_ik_validation/readme_links.json). Markdown 실제 렌더링 확인은 이번 구현 작업에서 수행하지 않았다.

최종 요청 대비 의도된 차이는 신규 이름/상속 자식 등록, 넓은 p/g·IK 위치, 손 방향/의미 있는 굽힘·초기 충돌 검사·제어 동기화, 사용자 승인한 예약 공간 축소와 제한된 재시도다. 부모 보상·관측·제어·종료·물성·PPO 및 기존 연속 시연은 보존했다. 장기 학습은 시작하지 않았고 검증용1 update만 outputs 아래에 저장했다.

## 후속 — 초기 타겟 스폰 영역 축소

2026-11-28. 사용자가 학습 환경 실행 후 선반 테두리에 가까운 타겟은 손이 선반 밖으로 나가야 밀 수 있다고 보고했고, 초기 물체 영역의 추가 축소를 요청했다. 기존 환경에 직접 반영한다. 목표 경계와 손 IK 후보를 함께 좁히지 않고 초기 타겟만 각 변6cm 안쪽으로 옮긴다.

| 계약 | 수정 전 | 수정 후 |
| --- | --- | --- |
| 초기 타겟 | footprint+기존 가장자리2cm+workspace2cm | 기존 계산 결과에서 각 변6cm 추가 축소 |
| 기준반지름4cm 중심 범위 | X±12/Y±42cm | X±6/Y±36cm |
| 초기 표면–선반 테두리 최소 간격 | 4cm | 10cm |
| 목표 영역 | X±12/Y±42cm, 최소6cm~ray 경계 | 동일 |
| 초기 분포 | 기존 영역 면적 균등 | 축소 영역 면적 균등; clamp/재추첨 없음 |

`ProfRevisionHardV0_3_4IKEnvCfg.target_spawn_extra_inset_m=.06`을 추가하고 유한·비음수 조건을 검사한다. 자식 startup wrapper가 `ProfRevisionWideLayout`으로 전달한다. layout은 기존 `workspace_bounds`를 목표 전용으로 그대로 사용하고, 별도 `spawn_bounds`와 `sample_commands`의 타겟 표본화에만 여유를 적용한다. 시작 영역이 비면 설정 오류로 중단한다. 실제 크기·비대칭 footprint를 그대로 반영한다. 추가 여유0이면 이전 시작/목표 샘플러가 같은 seed에서 비트 단위로 재현된다.

의도된 변경은 위 초기 타겟 분포와 자식 설정1개뿐이다. 실제 Cfg 직렬화 비교에서 새 필드를 제외한 자식 설정과 다른 모든 ProfRevision EnvCfg가 수정 전과 동일했다. 목표 계산/최소 거리·타겟 종류/크기/물성·장애물 수/종류·실제 밀기 경로 및 시작 접근 공간 확보·IK 위치/방향/손가락/충돌 검사·관측/보상/제어/종료/성공/PPO·기존 연속 시연은 유지한다. 타겟 시작점 변화에 따른 경로 및 장애물 위치의 변화는 자연스러운 결과다.

[검증 출력](../../../../outputs/prof_revision_hard_v0_3_4_ik_spawn_inset_validation/)에 수정 직전 소스3개, 실행기, 로그, 결과를 보관했다.

| 이번 변경 검증 | 결과 |
| --- | --- |
| 관련 pytest | Hard-v0_3_4-IK·Hard·초기자세26개 통과, 18.87초 |
| 기하 표본 | 100,000장면의 축소 시작 경계/균등 분포, 기존 목표 경계, 최소6cm, 시작 영역 밖 목표 유지 |
| 실제 Isaac Sim | seed42,64환경×6회=384초기화; 매 회3 policy step hold, finite 관측/보상 및 종료 없음 |
| 실제 초기 중심 | X −.059788~+.059534m, Y −.356397~+.353915m |
| 실제 물체 표면–선반 테두리 최소 간격 | .10023648m, 약10.02cm |
| 실제 목표 거리 | .0600657~.6724980m; 관측 범위이며 인위적 상한 아님 |
| 기존 목표 영역/추가 여유0 | 수정 전 목표 경계 및 샘플러 결과 비트 단위 동일 |
| 부분 reset | 8행 갱신 시 나머지56행 물체/joint/목표 방향 비트 단위 보존 |

[실제 결과 JSON](../../../../outputs/prof_revision_hard_v0_3_4_ik_spawn_inset_validation/live_report.json) · [검증 실행기](../../../../outputs/prof_revision_hard_v0_3_4_ik_spawn_inset_validation/live_check.py) · [pytest 로그](../../../../outputs/prof_revision_hard_v0_3_4_ik_spawn_inset_validation/pytest.log).

문서6개 수식 검사 통과, 문서 저장소 변경5개 링크525개 오류0, 두 저장소 `git diff --check` 통과. README 전체 링크 검사에서는 이전부터 있던 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 미존재 링크1개만 재확인됐으며 새 링크는 유효하다. Markdown 실제 렌더링은 검사하지 않았다.

앞 절의1,424reset/204,800장면/PPO1회 수치는 추가 축소 전 구현 검증 이력이다. 이번 변경에서는 위 범위만 새로 검사했으며2048개 PhysX clone, PPO 학습 및 장기 성공률은 다시 측정하지 않았다. 손 전체가 실행 중 선반 내부에 머무는 것을 보장하는 변경은 아니다. 기존 목표 영역과 IK의 선반 안팎 후보는 유지한다. 학습 로그·체크포인트를 수정하거나 학습을 시작하지 않았다. 동일한 기존 학습 명령으로 새 프로세스를 시작하면 적용된다.
