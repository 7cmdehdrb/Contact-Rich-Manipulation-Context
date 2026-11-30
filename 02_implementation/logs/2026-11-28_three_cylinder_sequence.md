# IK-v1 체크포인트의 원통 연속 시연

현재 구현은 아래 후속 요청에 따라 **2개·왼쪽→오른쪽**으로 간소화했다. 앞부분의 3개 배치와 결과는 변경 이력이다. 실행 파일 이름 `play_three_cylinder_sequence.py`는 기존 명령 호환을 위해 유지하지만, 현재는 2개만 생성하고 2단계에서 종료한다. 현재 기본 출력은 `outputs/two_cylinder_sequence/<실행시각>`이다.

현재 손 시작 자세는 **일반 `Inspire-Sweep-Prof-Revision-v0_3_3`의 시작 분포**를 사용한다. IK-v1 체크포인트는 그대로 사용한다. 세부 변경과 검증은 마지막 후속 기록을 따른다.

2026-11-28 KST. 사용자가 확인한 엇갈린 원통3개 배치를 한 장면에서 가까운 순서로 왼쪽→오른쪽→왼쪽 민다. 정책의 선반 중앙 학습 분포를 고려해 위치를 조정하며, 단계 종료 때 로봇·물체를 reset하지 않고 타겟·목표·관측 기준만 갱신한다.

## 기준·범위

코드 HEAD `545b03610e47f0fedaf756862caf579bf5ed262b`, 문서 HEAD `9dc6e2ab82b5fd071bc34cdd7a0dd662223e3e53`. 시작 시 IsaacLab의 기존 변경과 문서 저장소의 수치 실패 조사·인계 변경이 있었다. 이 변경과학습로그를 보존한다. [변경 전 소스6개·해시](../../../../outputs/three_cylinder_sequence_validation/before)를 저장했다.

부모 task는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-v0_3_3-IK-v1`, 기본checkpoint는 `logs/TEMP/2026-11-28/inspire_sweep_prof_revision_v0_3_3_ik_v1/2026-11-27_19-25-38/model_16750.pt`다. 새 학습환경ID·PPO·보상 변경을 추가하지 않는다. 기존 task의 EnvCfg를 로드해 시연 실행기에서만 Scene/reset의 명시된 항목을 override하고, 별도 runtime `ProfRevisionSequenceEnv(ProfRevisionV0_3_2Env)`를 직접 생성한다.

## 중앙 배치와 목표

좌표는 shelf frame이며 로봇은+X쪽에서−X를 본다. 로봇 시점 왼쪽은−Y,오른쪽은+Y다. 위쪽카메라도화면오른쪽+Y·위쪽−X로 맞췄다.

| 순서 | 물리 slot | 시작X/Y(m) | 목표X/Y(m) | 방향·거리 |
| --- | --- | --- | --- | --- |
| 1·가까움 | 0 | +0.065 / −0.05 | +0.065 / −0.11 | 왼쪽6cm |
| 2 | 1 | 0 / +0.05 | 0 / +0.11 | 오른쪽6cm |
| 3·안쪽 | 2 | −0.065 / −0.05 | −0.065 / −0.11 | 왼쪽6cm |

세 개 모두 기존 cylinder 형상을 쓰며 실제 radius4cm·scale0.9–1.1·물성은 유지한다. 원통3개를 기존 반경2cm의 spawn 원 안에 동시에 놓을 수는 없으므로, 중앙±6.5cm의 전후 범위와 ±5cm의 좌우 시작 범위를 사용한다. 목표의 좌우 범위는 ±11cm다. 실제 cooked bounds로1cm 분리·선반 여유2cm를 검사하며 실패하면 원통 수를 줄이지 않고 중단한다.17개 고정 body 중 앞3개만 활성, 나머지14개는 부모 parking·중력 비활성 경로를 그대로 사용한다. 형상 재생성·진행 중 스폰은 없다.

첫 안의 전후±6cm·좌우±2.5cm 배치는 실제8cm 지름에 맞지 않아 초기 overlap 검사에서 거부됐다. 전후±10cm·좌우±2cm로 바꾼8cm 스트로크 선행 Play는 첫 단계13.6mm 성공·2단계44.1mm 실패·3단계115.1mm 실패였다. 두 전환 모두 물리 reset0·bitwise 연속성을 확인했다. 같은 시작 배치의6cm 스트로크 녹화는 첫 단계14.9mm 성공·2단계36.7mm 실패·3단계136.6mm와 물체 전도 실패로20.72초에 중단됐다. 해당 영상·실패 metadata도 보존한다.

전도 방향이 선반 안쪽−X여서 전후 범위를 더 줄이고, 원통끼리의 분리는 좌우 엇갈림으로 확보하는 위 최종 배치로 조정했다. 스트로크는 학습 거리 하한6cm다. 이 조정을 성공 보장으로 해석하지 않으며, 각 실제 실행의 결과는 완료 기록에서 구분한다.

## 단계 전환 계약

기존10초timeout을각단계에사용하며성공반경3cm·동시물리실패제외조건을유지한다. 목표반경첫진입만으로즉시단계를종료하지않는다. timeout에서목표미달이면실패를기록한뒤다음타겟으로전환하고,낙하/전도·선반·TCP속도물리실패면전체시연을멈춘다.

자동reset호출을시연runtime의`_reset_idx`에서가로채며,두전환에서는부모`_reset_idx`·`scene.reset`·reset event·관절/물체state writer·ActionManager reset을호출하지않는다. 마지막단계후추가step도거부한다. 정책은한번load한같은인스턴스이고단계별`policy.reset`도호출하지않는다.

갱신하는것은타겟ID0→1→2,목표command,현재물체pose에서다시계산한타겟/장애물초기가시OBB,타겟접촉sensor view/COM,접촉인정이력·거리증분cache,관측cache/history,episode카운터와stage별집계다. 밀어둔원통도다음단계의장애물로계속남는다. 장애물변위reference는각단계시작의실제현재위치다. 매step현재타겟의OBB를Actor에계속제공하지않으며,단계시작snapshot을다음전환까지고정하는부모계약을유지한다.

유지하는것은팔·손관절위치와속도,로봇root,모든물체의pose/velocity,선반state,raw action/이전action,ActionTermtensor와OSCtensor다. 전환직전·직후이들전체buffer를복제해`torch.equal`로검사하고하나라도바뀌면중단한다. 전체손/F/T의물리상태와변화비용이력은유지하며,관측cache만새표본을읽도록무효화한다.

## 코드와 부모 보존

- [공통 계산](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_sequence.py): 고정중앙배치·관측용role순서변환·현재물체의가시성snapshot·target접촉view선택. observer입력만target-first로재정렬하고물리body나pose는재정렬하지않는다. `_obb_sources`는실제물리slot으로되돌린다.
- [Runtime](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/prof_revision.py): 부모에기본geometry/target-speed hook을추가하고기존slot0동작을유지한다. 자식만현재stage의body를사용한다.
- 기존`update_geometry`·`ContactSamples.capture`의`target_index=0`기본값을보존하고자식에서만0/1/2를전달한다. 접촉force·COM·trackedOBB·Formation·거리·성공판정의대상이같다.
- [실행기](../../../../src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py): 기존IK-v1cfg·PPO로드,한장면의최대3×10초Play,선택적3시점녹화,trace·단계결과·전환audit저장. 기존학습등록·EnvCfg·Reward·Scene선언은수정하지않는다.
- [검사](../../../../src/inspire_sweep_baseline/tests/test_prof_revision_sequence.py): 원통수·실제크기/여유·중앙범위·목표거리·overlap거부·물리pose를쓰지않는OBB role변환·target접촉index전달.

## 실행

프로젝트루트에서IsaacLab환경을활성화한다. 기본checkpoint를변경하려면`--checkpoint`를지정한다. GUI는10초씩3번연속실행한후종료한다.

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --real-time
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --headless --record
```

기본출력은`outputs/three_cylinder_sequence/<실행시각>`이며`--output-dir`로지정할수있다. 세영상은`high_angle.mp4`, `rear_eye_level.mp4`, `inside_top_down.mp4`다. 정책50Hz·기본녹화25fps·960×540. `--record-every`는렌더주기만바꾸며정책/물리는바꾸지않는다. `--stage-seconds`는기본10초이며짧게지정한실행은lifecycle시험으로구분한다.

산출물`metadata.json`에checkpoint해시·실제단계별성공·최종오차·각물체좌표·전환buffer검사·물리reset수,`trace.npz`에매step관절/물체state·target/stage·목표·행동·보상을저장한다. 새학습과수렴평가가아니다. 검증결과는아래완료기록으로이어진다.

## 최종 배치의 실제 실행 결과

`compact_play`는 기본 seed42, 단계별 10초, 동일한 model16750으로 실행했다. 1500 policy step / 30초를 완료했다. 두 번의 단계 전환에서 관절·물체·선반·action·controller tensor가 모두 동일했고, 최초 reset 이후 추가 물리 reset은 0회였다. 물리 실패는 없었다.

| 단계 | 방향 | 10초 종료 시 XY 오차 | 3cm 성공 |
| --- | --- | --- | --- |
| 1 | 왼쪽 | 20.9mm | 성공 |
| 2 | 오른쪽 | 82.2mm | 실패 |
| 3 | 왼쪽 | 80.1mm | 실패 |

이는 연속 실행과 역할 전환의 검증이며, 세 물체를 모두 성공적으로 밀었다는 결과가 아니다. 중앙에 모은 배치라도 체크포인트가 후속 단계의 새로운 손 자세와 물체 상태에 일반화한다는 보장은 없다. 성공을 만들기 위한 중간 관절/물체 보정, 정책 외 제어, 숨겨진 reset은 추가하지 않았다. 여러 seed의 성공률이나 새 학습 성능은 평가하지 않았다.

[비녹화 실행 metadata](../../../../outputs/three_cylinder_sequence_validation/compact_play/metadata.json) · [step별 trace](../../../../outputs/three_cylinder_sequence_validation/compact_play/trace.npz). 녹화 유무에 따라 PhysX 접촉 궤적이 조금 달라질 수 있으므로 녹화 실행 결과는 별도로 기록한다. 이전 배치의 실패 실행도 validation 폴더에 남겼다. 이전 `central_play`와 `central_6cm_record`의 trace는 단계 경계에서 distance가 다음 목표 기준으로 저장되는 문제가 있었고, 최종 실행 전 이를 고쳤다. 이전 실행의 종료 오차는 metadata의 stage_results가 기준이다.

## 검사와 최종 대조

CPU 검사 명령:

```powershell
python -m pytest src/inspire_sweep_baseline/tests/test_prof_revision_sequence.py src/inspire_sweep_baseline/tests/test_prof_revision.py src/inspire_sweep_baseline/tests/test_prof_revision_precision.py src/inspire_sweep_baseline/tests/test_stabilize_sweep.py -q -p no:cacheprovider --basetemp outputs/three_cylinder_sequence_validation/pytest_final2_tmp
```

164개 통과, 기존 ONNX deprecation warning 1개. 새 배치 4개 검사는 실제 bounds 기반 분리/여유, 과대 크기 거부, 물리 pose를 유지하는 target/OBB 역할 전환, 접촉 COM의 physical slot 전달을 확인했다. CPU OBB 역할 검사에는 observer stub을 사용했다. 기존 observer의 Windows CPU native kernel은 fmin/fmax 컴파일 오류가 있어 CUDA 경로를 실제 Play에서 확인했다. 원래 observer 구현은 수정하지 않았다.

| 항목 | 변경 전후 대조 |
| --- | --- |
| Gym 등록, EnvCfg, PPO, Reward, Termination, Curriculum | 기존 선언 보존. 시연에만 1환경·고정 배치·원통 3개·촬영 설정 적용 |
| Scene/Event 원본 파일 | 저장한 변경 전 SHA256과 동일 |
| 부모 runtime | geometry와 target speed의 기본 slot0 hook 추가 및 해당 호출 3곳 치환 |
| 기존 runtime 자식 클래스 | AST 동일 |
| 공용 geometry/contact | 선택 인자 `target_index=0` 추가. 기존 호출의 기본 동작 보존 |
| 새 시연 runtime | target physical slot0→1→2, 새 관측 snapshot, 관측/목표/단계 cache 갱신 |
| 물리 상태, action/OSC 상태 | 두 전환에서 `torch.equal` 검사 통과 |
| 학습 로그와 체크포인트 | 정리·변경·새 학습 없음 |

[소스 대조](../../../../outputs/three_cylinder_sequence_validation/source_audit.json) · [CPU 결과](../../../../outputs/three_cylinder_sequence_validation/pytest_final2.log). 정적 보존 검사와 실제 정책 성공을 구분한다.

## 최종 녹화 실행

다음 명령으로 최종 배치를 실제 녹화했다. 영상은 3개 모두 640×360, 25fps, 750frame, 30초이며 첫/마지막 frame 디코딩과 초기/종료 이미지 확인을 마쳤다.

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --headless --record --width 640 --height 360 --output-dir outputs/three_cylinder_sequence_validation/compact_record
```

녹화 실행도 1500step·두 전환·물리 reset 0회다. 전환마다 55개 물리/action/controller buffer가 정확히 보존됐다. 첫 단계 오차 23.0mm로 성공, 두 번째 97.8mm·세 번째 166.0mm로 실패했다. 중간에 다른 원통도 접촉으로 이동했으며, 후속 단계는 그 상태에서 시작했다. 세 번째는 옆 방향 외에 선반 안쪽으로 크게 밀렸고 최종 frame에서 선반 가장자리로 이동한 것이 보인다. 30초 내 종료 term에 의한 물리 실패는 발생하지 않았지만, 이는 바람직한 최종 위치나 안정성을 의미하지 않는다. 같은 seed 비녹화 실행과의 차이는 물리 실행 결과로 그대로 보존한다.

[위에서 본 영상](../../../../outputs/three_cylinder_sequence_validation/compact_record/inside_top_down.mp4) · [높은 시점](../../../../outputs/three_cylinder_sequence_validation/compact_record/high_angle.mp4) · [후면 눈높이](../../../../outputs/three_cylinder_sequence_validation/compact_record/rear_eye_level.mp4) · [녹화 실행 metadata](../../../../outputs/three_cylinder_sequence_validation/compact_record/metadata.json) · [trace·영상 검증](../../../../outputs/three_cylinder_sequence_validation/video_validation.json).

기존 부모 계열의 실제 Isaac Sim 회귀 검사도 실행했다:

```powershell
python src/inspire_sweep_baseline/scripts/check_prof_revision.py --task Inspire-Sweep-Prof-Revision-v0_3_1 --headless --num-envs 4 --output outputs/three_cylinder_sequence_validation/parent_smoke.json
```

`PROF_REVISION_SMOKE_PASSED` 확인. 4환경에서 108D/176D 입력, 부분 reset, 자동 timeout, 고정 actor OBB와 live OBB 추적, 손가락 EEF frame, JIT export 등 기존 검사 통과. 이는 변경된 공유 함수의 기본 slot0 경로 회귀 검사다. 실제 IK-v1 체크포인트는 위 연속 Play에서 검증했다. [회귀 결과](../../../../outputs/three_cylinder_sequence_validation/parent_smoke.json).

변경 Python 파일 6개에 대한 py_compile, 변경 Markdown 5개 수식 검사, 문서 4개 링크/anchor 검사(내부483·workspace 외부17, 오류0), 코드·문서 저장소 `git diff --check`를 통과했다. 최초 사용자 변경과 기존 학습 로그는 보존했다. 새 학습이나 연속 시나리오에 대한 정책 개선은 수행하지 않았다.

## 후속: 원통 2개로 간소화

사용자가 세 물체 대신 두 물체를 양옆으로 미는 간단한 시연을 요청했다. 기존 시연을 직접 수정했다. 이전 3단계 구현과 영상은 위 이력으로 남기며 현재 실행은 2단계다. 파일 이동 없이 기존 실행 파일 이름을 유지했다.

| 항목 | 이전 | 현재 |
| --- | --- | --- |
| 활성 물체 / 단계 | 3 / 3 | 2 / 2 |
| 방향 | 왼쪽→오른쪽→왼쪽 | 왼쪽→오른쪽 |
| 시작 shelf XY(m) | (+.065,−.05), (0,+.05), (−.065,−.05) | (+.035,−.05), (−.035,+.05) |
| 목표 shelf XY(m) | (+.065,−.11), (0,+.11), (−.065,−.11) | (+.035,−.11), (−.035,+.11) |
| 종료 단계 | 3단계 후 | 2단계 후 |
| 기본 출력 | outputs/three_cylinder_sequence | outputs/two_cylinder_sequence |

두 원통을 앞뒤로 더 중앙에 모으면서, 좌우 10cm 간격으로 실제 지름 최대 8.8cm와 최소 1cm의 분리 여유를 유지한다. 17-body pool 중 처음 두 개만 활성화하고 나머지 15개는 기존 parking 경로로 처리한다. 목표 이동 거리 6cm, 각 단계 10초, 성공 반경 3cm, 동일 checkpoint/model16750과 정책 입력·행동·보상·제어·물리 실패 종료 조건은 그대로다. 단계 전환은 한 번만 발생한다. 목표 미달도 기록하고 다음 단계로 진행하며, 물리 실패 시 중단한다.

수정 범위는 시연용 layout, 시연 runtime의 단계 종료/기록, 실행기의 활성 수/trace/결과 집계, 관련 검사·문서다. 공용 geometry/contact 기본 경로와 기존 학습 환경 설정은 이번 후속에서 수정하지 않았다. `SEQUENCE_COUNT`와 `DIRECTIONS`로 배치·종료·저장 개수를 일치시켰다. 출력 sentinel은 `TWO_CYLINDER_SEQUENCE_RESULT`다.

현재 실행 명령:

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --real-time
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --headless --record --width 640 --height 360 --output-dir outputs/two_cylinder_sequence_validation/record
```

두 물체 배치·겹침 거부·물리 pose를 쓰지 않는 target 역할 전환·실제 contact slot 선택에 대한 4개 CPU 검사를 통과했다. 기존 전체 164개 및 부모 live 회귀 검사는 앞선 3개 구현 때 실행한 기록이며, 이번 후속에서 그 결과를 새로 실행한 것처럼 해석하지 않는다.

최종 seed42/model16750 녹화 실행은 1000 policy step·20초·2단계를 완료했다. 첫 단계는 24.5mm 오차로 성공, 두 번째는 58.6mm로 실패했다. 물리 실패 종료는 없었다. 단계 전환은 1회, 최초 reset 이후 물리 reset 0회였으며 55개 물리/action/controller buffer 동일성 검사를 통과했다. 두 번째 물체는 오른쪽으로 이동했지만 선반 안쪽으로도 치우쳐 목표 반경을 충족하지 못했다. 성공을 보장하도록 정책을 수정하거나 중간 상태를 보정하지 않았다. 이 1회 실행의 1/2 성공을 일반 성공률로 해석하지 않는다.

세 영상 모두 640×360·25fps·500frame·20초이며 첫/마지막 frame 디코딩, 초기/종료 이미지, trace의 2-body shape와 stage 경계·finite 검사를 통과했다. 변경 Python 4개 py_compile도 통과했다. 문서 수식·링크 및 두 저장소 diff 공백 검사를 완료했다.

[현재 위 시점 영상](../../../../outputs/two_cylinder_sequence_validation/record/inside_top_down.mp4) · [높은 시점](../../../../outputs/two_cylinder_sequence_validation/record/high_angle.mp4) · [후면 눈높이](../../../../outputs/two_cylinder_sequence_validation/record/rear_eye_level.mp4) · [현재 결과 metadata](../../../../outputs/two_cylinder_sequence_validation/record/metadata.json) · [trace·영상 검사](../../../../outputs/two_cylinder_sequence_validation/validation.json).

## 후속: 일반 환경의 손 시작 자세 사용

사용자는 손 시작점을 IK 변형이 아닌 환경 기준으로 맞추도록 요청했다. 비교 대상은 체크포인트 환경의 직접 부모인 일반 `Inspire-Sweep-Prof-Revision-v0_3_3`으로 해석했다. 시연 실행기에서 이 task의 원본 EnvCfg를 로드하고 `events.object_spawn.params['ik_params']`만 deepcopy하여 덮어쓴다. 정책/runner/task 로드는 IK-v1/model16750 그대로이며, 학습 환경 선언과 공용 reset 함수는 수정하지 않는다.

기존 IK-v1 시작 설정 `initial_pose_mode='shelf_area_v1'`, `initial_x_bounds=(-.2,.3)`, `front_y_bounds=(-.25,.25)` 대신 일반 환경의 `front_clearance=(.08,.10)`, `lateral_offset=(.10,.18)`, `height_jitter=.02`, `height_offset=.01`을 그대로 사용한다. 일반 환경도 관절 해를 구할 때 내부적으로 Warp IK를 사용한다. 이번 변경은 일반 환경의 기존 시작 위치/자세 생성 경로를 사용하는 것이며 reset solver 자체를 제거하는 것은 아니다.

두 원통 배치·좌→우 목표·각 10초·중간 물리/action/controller 상태 보존은 유지한다. 최초 시작 자세만 바뀌며 두 번째 물체로 전환할 때 손을 일반 시작점으로 되돌리지 않는다. `metadata.json`에 `hand_start_reference_task`, 실제 `hand_start_params`, 최초 EEF world 위치와 관절 상태를 추가해 적용 여부를 확인할 수 있게 했다.

검증 실행 명령:

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --headless --record --width 640 --height 360 --output-dir outputs/two_cylinder_sequence_validation/base_start_record
```

실제 seed42/model16750 실행은 1000step·20초·2단계를 완료했고 **2/2 성공**했다. 각 단계 종료 XY 오차는 10.2mm, 5.4mm다. 단계 전환 1회에서 55개 물리/action/controller buffer의 동일성이 유지됐고 추가 물리 reset은 0회였다. 초기 EEF world 위치는 (−0.403416, +0.069146, 1.219411)m였다. 1회 실행의 결과이며 여러 seed의 성공률 검증은 아니다.

이전 실행의 저장 config와 비교하면 `initial_pose_mode`, `initial_x_bounds`, `front_y_bounds` 제거 및 출력 log_dir 외 차이가 없었다. 실제 metadata의 시작 파라미터도 일반 환경과 일치한다. [설정 대조](../../../../outputs/two_cylinder_sequence_validation/base_start_config_audit.json).

3개 영상은 모두 640×360·25fps·500frame·20초다. 첫/마지막 frame 디코딩, 초기/최종 이미지, trace의 physical body 수와 stage 경계·finite 검사를 통과했다. 실행기 py_compile, 변경 Markdown의 수식·링크 및 두 저장소의 diff 공백 검사도 통과했다. 앞선 CPU/부모 회귀 검사를 이번 손 시작 변경에서 다시 실행한 것은 아니다.

[최신 위 시점 영상](../../../../outputs/two_cylinder_sequence_validation/base_start_record/inside_top_down.mp4) · [높은 시점](../../../../outputs/two_cylinder_sequence_validation/base_start_record/high_angle.mp4) · [후면 눈높이](../../../../outputs/two_cylinder_sequence_validation/base_start_record/rear_eye_level.mp4) · [실제 결과](../../../../outputs/two_cylinder_sequence_validation/base_start_record/metadata.json) · [검증 기록](../../../../outputs/two_cylinder_sequence_validation/base_start_validation.json).

## 2026-11-29 후속: 최신 체크포인트·10cm 목표·3초 유지 조기 전환

사용자는 동일 환경 ID로 두 원통 연속 녹화를 다시 사용하되, 특히 두 번째가 짧았던 목표를 더 멀리 두고 XY 거리3cm 미만 상태가3초 유지되면 다음 단계로 전환하도록 요청했다. 기존 시연을 직접 수정했다. 코드 기준 HEAD `ede16c418749c2d0e1818399d6ad0dcf62859c56`, 문서 HEAD `a91c1ae966ffb8aa08caa25893688476934ed238`; 시작 시 코드 작업트리는 IsaacLab 서브모듈의 기존 변경 외 깨끗했다. 사용자 변경과 학습 로그는 보존했다.

| 항목 | 이전 | 현재 |
| --- | --- | --- |
| task ID | inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-v0_3_3-IK-v1 | 동일 |
| 기본 checkpoint | 11-28폴더/model16750 | 11-29폴더/model33650 |
| 시작 shelf XY(m) | (+.035,−.05), (−.035,+.05) | 동일 |
| 목표 shelf XY(m) | (+.035,−.11), (−.035,+.11) | (+.035,−.15), (−.035,+.15) |
| 명목 목표 이동 | 각각6cm | 각각10cm |
| 시연 성공 | 10초 종료 시 반경 내 | 현재 추적 OBB 중심–목표의XY거리3cm 미만 연속3초 |
| 조기 전환 | 없음 | 1단계 성공 즉시2단계, 2단계 성공 즉시 전체 종료 |
| 미달/물리 실패 | 10초에서 미달 기록 후 전환/물리 실패 중단 | 동일; 물리 실패 우선 |
| 중간 상태 | 물리/action/OSC 보존 | 동일; 새 목표의 체류 타이머만0으로 초기화 |

사용자가 명시한 '미만'에 따라 이번 시연 전용 조건은 strict `<.03`이다. 학습 환경의 inclusive 성공 반경은 변경하지 않는다. policy dt=.02s에서 연속150표본이 필요하며 정확히3cm/범위 밖이면 누적을0으로 초기화한다. Z 거리는 사용하지 않는다. `mdp/termination_functions/prof_revision.py`에 시연 전용 함수를 추가하고 `configure_sequence`가 로드한 Cfg 인스턴스의 success term에만 연결한다. 기존 termination 함수와 모든 학습 EnvCfg·등록·runtime·관측108/176D·행동12D·보상·PPO·장애물/원통 구성·일반 환경 기준 최초 손 자세·접촉/OBB 역할 교체는 유지한다. 공용 runtime에서는 `ProfRevisionSequenceEnv`만 변경했다. 기존 success 함수와 다른 runtime 클래스의 AST가 HEAD와 같은 것을 검사했다.

실행기는 기본 체크포인트 경로, 도움말, metadata/trace의 체류 시간 기록을 갱신했다. 기본10초는 미달 시 제한이며 `--stage-seconds`로 기존처럼 조절할 수 있다. 물체의 실제 시작 위치가 앞 단계에서 접촉으로 이동하면 다음 단계의 실제 이동 거리는 명목10cm와 다를 수 있다. 중간 물체 pose를 보정하지 않는다.

현재 실행 명령(프로젝트 루트, Win11 PowerShell):

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --headless --record
```

위 명령은 기본 checkpoint `logs/TEMP/2026-11-29/inspire_sweep_prof_revision_v0_3_3_ik_v1/2026-11-27_19-25-38/model_33650.pt`를 사용하고 `outputs/two_cylinder_sequence/<실행시각>`에 저장한다. 이번 실제 검증은 다음과 같이 실행했다.

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --headless --record --width 640 --height 360 --output-dir outputs/two_cylinder_sequence_2026-11-29/record_verified
```

최초 제한 권한 실행은 Sim 캐시 쓰기와 원격 자산 접근 단계에서 진행이 멈춰 해당 검증 프로세스만 정리하고 기존 캐시/자산 접근 권한으로 다시 실행했다. 최초 pytest 회귀는 기본 사용자 Temp 접근 실패1개가 있어 workspace 안의 `--basetemp`로 재실행했다. 아래 수치는 최종 정상 실행 결과다.

| 검사 | 실제 결과 |
| --- | --- |
| CPU 회귀 | ProfRevision/precision/sequence70개 통과, 기존 ONNX deprecation 경고1개 |
| 경계/체류 검사 | 2.98초에서는 미완료, 3.00초에서 완료; 정확히3cm/범위 밖 타이머0; 재진입 시 처음부터150표본; Z10m 차이 무시 |
| 최신 정책 녹화 | seed42/model33650,395step=7.90초, 두 단계 모두 성공 |
| 1단계 | 217step=4.34초, 최종XY오차25.648mm, 연속150표본 후 전환 |
| 2단계 | 178step=3.56초, 최종XY오차13.940mm, 연속150표본 후 종료 |
| 연속성 | 물리 reset0회, 단계 전환1회, 물리/action/controller55개 buffer 비트 보존 |
| trace | 모든 값 finite, 목표 체류 시간의 표본별 재계산 일치, 각 단계 최초3초 달성 표본에서만종료 |
| 영상 | 세 시점 모두640×360/25fps/198frame; 첫·마지막 frame 디코딩 및 최종 Top View 확인 |

검증 명령:

```powershell
python -m pytest src/inspire_sweep_baseline/tests/test_prof_revision.py src/inspire_sweep_baseline/tests/test_prof_revision_precision.py src/inspire_sweep_baseline/tests/test_prof_revision_sequence.py -q -p no:cacheprovider --basetemp outputs/two_cylinder_sequence_2026-11-29/pytest_tmp
python outputs/two_cylinder_sequence_2026-11-29/validate.py
```

[최신 위 시점 영상](../../../../outputs/two_cylinder_sequence_2026-11-29/record_verified/inside_top_down.mp4) · [높은 시점](../../../../outputs/two_cylinder_sequence_2026-11-29/record_verified/high_angle.mp4) · [후면 눈높이](../../../../outputs/two_cylinder_sequence_2026-11-29/record_verified/rear_eye_level.mp4) · [결과 metadata](../../../../outputs/two_cylinder_sequence_2026-11-29/record_verified/metadata.json) · [trace/영상/보존 검증](../../../../outputs/two_cylinder_sequence_2026-11-29/validation.json).

최종 변경Python5개 compile, Markdown5개 수식 검사, 문서4개 링크537개 오류0, 두 저장소 diff 공백 검사를 통과했다. README 전체 검사에서는 기존 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락 링크1개만 확인됐으며 이번 수정과 무관하다. 문서 실제 렌더링은 미검증이다.

이1회 실행의2/2 완료는 여러 seed의 성공률을 입증하지 않는다. 첫 물체가 단계 전환 이후에도 목표 안에 머무르는 것은 별도 종료 조건으로 추가하지 않았다. 새로운 학습이나 체크포인트 변경은 수행하지 않았다.

## 2026-11-30 후속: Hard-IK 앞쪽 정리 후 안쪽 물체 당기기

사용자 그림을 로봇이 아래에 있는 Top View로 해석했다. 처음에는 원통5개로 그림의 사선 정리를 구현했다. 이후 사용자가 그림의 모양보다 '앞 물체를 치우고 뒤 물체를 가져오기'가 핵심이며 환경 reset을 참고해도 된다고 명시했다. 현재는 원통3개만 사용해 앞쪽 우/좌 물체를 각각 바깥으로 밀고 중앙 뒤 물체를 앞으로 당기는 간단한 구성이다. 정책1개를3단계 연속 사용하며, 관측을 단계 경계에서 새로 만드는 기존 구조를 응용했다. 사용자는 단계당 최대30초까지 현재 목표를 시도하고 실패하면 다음 단계로 넘기지 않고 종료하는 안을 선택했다.

코드 기준 HEAD `ae1b9f609b591e707612b17a66dd0889a6373114`, 문서 HEAD `be85eccc3aee7c70a1bf2b661e05e20c73570319`. 기존 IsaacLab 작업트리 변경은 보존했다. 기존 두 원통 모드·IK-v1 task·3초 strict 성공 조건·10초 후 전환 동작은 기본 모드로 유지한다. 새 모드는 `--scenario clear-and-pull`이며 Gym ID를 추가하지 않는다.

| 항목 | 새 시연 모드 |
| --- | --- |
| task / runner | Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK / 등록된 동일 PPO runner |
| 기본 checkpoint | logs/TEMP/2026-11-30/inspire_sweep_prof_revision_hard_v0_3_4_ik/2026-11-29_16-32-58/model_11250.pt |
| Runtime | ProfRevisionClearAndPullEnv(ProfRevisionSequenceEnv, ProfRevisionHardV0_3_4IKEnv) |
| MRO 목적 | 기존 sequence 전환과 Hard의 ContactAlignedState·초기 손 제어 동기화를 함께 사용 |
| 물체 | 기존17-body pool 중3개 원통 활성, 나머지14개 parking; 이동 대상slot0/1/2 |
| XY 도달 | 현재 추적 OBB 중심과 목표의XY거리≤3cm, Z 무관 |
| 유지 | 연속2초=policy dt.02s에서100표본; 이탈 시0, 단계 시작 시0 |
| 전환 | 성공해야 다음 물체로 전환, 마지막 성공이면 전체 완료 |
| 미달 | 단계당30초=1,500step에서 stage_timeout으로 전체 종료 |
| 물리 실패 | 기존 fall/tilt·선반·TCP 종료를 유지하고 성공보다 우선 |
| 물리/제어 | 단계 사이 원통·손·팔 pose/velocity, ActionManager/action term/OSC/F/T 이력 보존 |
| 관측 | 단계 경계에 현재 물체로 frontal observer 재계산, 이후 고정 OBB 입력; 접촉 sensor/COM도 동일 body로 변경 |

좌표는 shelf X가 앞뒤(+X=로봇 쪽), Y가 좌우(+Y=화면 오른쪽)다. 실제 cooked bounds를 −π/2로 회전해 모든 초기 물체와 목표의 선반 여유2cm, 물체 사이1cm 분리를 검사하며 겹침을 clamp나 물체 삭제로 숨기지 않는다.

초기5개 구현의 배치 이력(현재 실행 배치가 아님):

| 역할 | 시작 shelf XY(m) | 목표 shelf XY(m) |
| --- | --- | --- |
| 1 오른쪽 정리 | (+.055,+.035) | (+.075,+.170) |
| 2 왼쪽 정리 | (−.020,−.110) | (+.040,−.210) |
| 3 앞으로 당기기 | (−.105,0) | (+.075,0) |
| 왼쪽 장애물 | (−.065,−.330) | 없음 |
| 오른쪽 장애물 | (−.065,+.330) | 없음 |

고정 장면이므로 `initialize_fast_geometry`에 전용 `ClearAndPullLayout`을 연결하고, 학습 시의 command 재표본화를 포함한 coupled_hand_spawn은 시연 인스턴스에서만 끈다. 첫 seed42 실행에서 손이 첫 물체에 접근하며 두 번째 물체를 Y−.110→+.263m로 옮긴 것을 확인했다. 이를 줄이기 위해 최종 시연의 최초 손 후보를 Hard 전체 창 대신 선반 앞 X[.20,.30]/Y[0,.06]m로 제한한다. 기존 IK 위치·관절·충돌 검사와 roll/pitch/yaw·손가락 랜덤화 및 손 제어 동기화는 그대로다. 단계 중 손을 재배치하지 않는다.

`sequence_goal_dwell`의 기본 인자는 기존 strict3초를 유지하며 새 모드만 `inclusive=True,hold_seconds=2`로 설정한다. 공용 sequence runtime에 목표 목록·활성 물체 수·실패 시 전환 여부를 인스턴스별로 제공한다. 기존 학습 환경의 등록·EnvCfg·물성/scale·보상14항·관측108/176D·행동12D·physics/policy dt·PPO·성공/종료·curriculum은 수정하지 않았다. 시연 인스턴스에서만 고정 배치/종류, 최초 손 후보, startup layout, success term,30초, 카메라/출력 경로를 덮어쓴다.

실행 명령(프로젝트 루트, Win11 PowerShell):

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --scenario clear-and-pull --headless --record
```

기본 출력은 `outputs/clear_and_pull_sequence/<실행시각>`다. 체크포인트는 `--checkpoint`로 변경 가능하다. `metadata.json`에 단계 결과·체류 시간·종료 이유·runtime MRO·state type, `trace.npz`에 실제 활성 물체의 매 step 상태를 저장한다. `config_changes.json`은 Sim이 경로를 해석하기 전 의도한 인스턴스 설정 차이만 기록한다. 촬영 시 각 단계의 마지막 frame도 남긴다.

초기 구현 회귀는 ProfRevision/precision/sequence/Hard-IK100개 통과(기존 ONNX deprecation 경고1개)다. 도달 경계 바로 아래/정확히/바로 위,2초100표본과 이탈 초기화,30초 실패 중단·동시 물리 실패 우선·기존 timeout 후 전환·성공 시 다음 단계 전환을 검사했다.

초기 넓은 손 후보의 seed42 녹화는1단계4.12초/오차8.33mm 성공,2단계30초/오차531.38mm timeout으로 종료했다. 물리 reset0, 전환1회/55개 buffer 보존. seed43 비녹화는 첫 단계30초/58.2mm timeout이다. 이들은 실패와 접근 충돌을 확인한 개발 이력이며 성공 시연으로 해석하지 않는다. [초기 실패 녹화 metadata](../../../../outputs/clear_and_pull_sequence_validation/record_seed42/metadata.json).

초기 seed44는20.2초에서 물체 전도/낙하 term으로 종료됐다. 이후 X[.20,.30]/Y[−.12,−.06]m의 앞쪽 왼손 후보 시험은 후속 물체의 이동을6.61mm 이하로 줄였지만, 첫 목표를5.13cm 벗어나30초 종료했다. 최종적으로 손 후보를 앞쪽 중앙 Y[0,.06]m로 옮기고, 초기 목표(+.100,+.230)/(+.100,−.240)/(+.100,0)m를 위 표처럼 안쪽으로 조정했다. 이동 방향과 원통 배치·2초·3cm·30초 조건은 유지한다. 명목 이동 거리는13.65/11.66/18.00cm다. 이 조정은 주어진 그림의 대략 배치 안에서 손의 접근 충돌과 경계 근처 밀기를 줄이기 위한 시연 인스턴스 변경이며 정책이나 물리 상태 보정이 아니다.

### 사용자 후속 반영 — 현재3개 배치

앞서 기록한5개/사선 목표의 모양은 보존 의무가 없다는 사용자 후속 지시를 반영했다. Hard reset과 같은 선반 footprint·초기 간격·IK 충돌 검사와 중앙 작업 영역을 기준으로 앞2개/뒤1개 구성을 단순화한다. 양옆의 추가 장애물은 제거하고 필수3개만 활성화한다. 실제 물체를 옮기는 것은 정책뿐이며 단계 사이 pose를 다시 배치하지 않는다.

| 단계 | 시작 shelf XY(m) | 목표 shelf XY(m) | 명목 거리 |
| --- | --- | --- | --- |
| 1 앞 왼쪽→왼쪽 | (+.055,−.100) | (+.055,−.220) | 12cm |
| 2 앞 오른쪽→오른쪽 안쪽 | (+.055,+.100) | (−.005,+.220) | 약13.42cm |
| 3 뒤 중앙→앞 중앙 | (−.065,0) | (+.065,0) | 13cm |

앞2개가 중앙 통로를 막고 있다가 바깥으로 이동하는 구성이다. 처음에는 두 목표의 X를 시작 X와 같게 두었으나, 실제 두 번째 정리에서 Y는 도달하고 X가 안쪽으로5~6cm 밀리는 패턴이 관측됐다. 사용자가 허용한 핵심 과제 범위에서 두 번째 목표를 안쪽 측면으로 옮겨 통로를 비우도록 했다. 순서는 기존 두 원통 시연에서 사용한 왼쪽→오른쪽으로 선택한다. 목표는 실행 전에 고정하며 실제 위치를 보고 종료 직전에 바꾸지 않는다. 최초 손 후보는 X[.20,.30]/Y[−.04,+.04]m의 선반 앞 중앙이다. Hard reset의 손 각도/굽힘 랜덤화와 관절/선반/물체 충돌 검사는 유지한다. fixed layout은 reset의 자산 크기·yaw·footprint와 기존 유효성 검사를 재사용하되 coupled command 재표본화는 하지 않는다. 학습 환경을 수정하거나 그 랜덤 장면을 그대로 사용한 것으로 해석하지 않는다.

### 최종 실행 결과

최종 배치의 실제 측정 결과는 다음과 같다.

| 단계 | 시뮬레이션 시간 | 종료 XY 오차 | 결과 |
| --- | --- | --- | --- |
| 1 왼쪽 정리 | 3.58초,179step | 16.818mm | 연속2초 유지 성공 |
| 2 오른쪽 정리 | 2.86초,143step | 10.029mm | 연속2초 유지 성공 |
| 3 뒤 물체 당기기 | 30.00초,1,500step | 149.622mm | timeout, 전체 종료 |

총36.44초/1,822step이다. 정책3회가 같은 물리 장면에서 실행됐고 두 번의 전환에서 각55개 물리/action/controller buffer가 비트 단위로 보존됐다. 최초 초기화 이후 물리 reset은0회다. 단계1/2의 최초 연속100표본 도달 시점에 즉시 전환했고, 마지막 단계의 미달 시 강제 성공이나 추가 물체 전환을 하지 않았다. 손·관절·원통 pose를 단계 중 쓰지 않았다.

뒤 물체는2단계 종료 시 shelf X 약−.0818m로 약간 더 안쪽으로 이동해 있었다. 3단계 종료 X는약−.0841m여서 이번 실행에서는 앞으로 가져오는 동작이 성립하지 않았다. 현재 체크포인트의 이 배치/이어진 손 자세에서의 실패이며, 모든 reset 상태에서 당기기가 불가능하다는 결론은 아니다. 성공3단계 시연을 확보했다고 보고하지 않는다. 정책/보상을 새로 학습하거나 종료 기준을 완화하지 않았다.

실제 최종 실행 명령:

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --scenario clear-and-pull --headless --record --width 640 --height 360 --seed 42 --output-dir outputs/clear_and_pull_sequence_validation/task_aligned_record_seed42
```

[최종 Top View 영상](../../../../outputs/clear_and_pull_sequence_validation/task_aligned_record_seed42/inside_top_down.mp4) · [높은 시점](../../../../outputs/clear_and_pull_sequence_validation/task_aligned_record_seed42/high_angle.mp4) · [후면 눈높이](../../../../outputs/clear_and_pull_sequence_validation/task_aligned_record_seed42/rear_eye_level.mp4) · [최종 metadata](../../../../outputs/clear_and_pull_sequence_validation/task_aligned_record_seed42/metadata.json) · [최종 배치 그림](../../../../outputs/clear_and_pull_sequence_validation/three_body_layout.png).

세 영상 모두640×360/25fps/912frame, 첫·마지막 frame 디코딩과 단계2/3 종료 Top View 확인을 마쳤다. 전환이 홀수 policy step에서 발생하면 마지막 상태를 추가 촬영하므로 영상 길이는36.48초이며 시뮬레이션36.44초와0.04초 차이가 난다. 세 시점의 촬영 frame 선택은 동일하다.

추가3개 배치의 오른쪽 우선 순서 시험은1단계 성공 후2단계56.70mm/30초 미달, 왼쪽 우선·두 목표X고정 시험은1단계 성공 후2단계31.91mm/30초 미달이었다. 기존5개 compact 시험도1단계 성공 후2단계62.16mm/30초 미달이었다. 이들 실패는 출력 폴더에 보존하고 최종 배치의 성공률로 합산하지 않는다.

검증기는 모든 저장 실행의 finite trace, 실제 활성 물체 수, 단계별 연속 도달 시간, 최초100표본 전환, timeout 후 중단, 성공/물리 실패 구분, 전환 buffer 보존과 영상 frame을 재검사했다. 실제 runtime MRO에서 Hard-IK가 V0_3_2보다 앞서고 상태가 `ProfRevisionContactAlignedState`인 것을 확인했다. 수정 전 HEAD와 비교하여 시연 외 runtime/기존 layout·snapshot·configure 함수/기존 학습 성공 함수 AST가 동일했다. [전체 검증 JSON](../../../../outputs/clear_and_pull_sequence_validation/validation.json) · [검증 실행기](../../../../outputs/clear_and_pull_sequence_validation/validate.py) · [의도한 인스턴스 설정 차이](../../../../outputs/clear_and_pull_sequence_validation/task_aligned_record_seed42/config_changes.json).

최종3개 배치 회귀100개 통과, 마지막 목표 조정 후 sequence12개 재검사 통과. 변경Python5개 compile, Markdown5개 수식 검사, 문서4개 링크/anchor와 두 저장소 diff 공백 검사 통과. README의 기존 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락 링크1개는 그대로다. Markdown 실제 렌더링은 미검증이다. 사용자 학습 로그·체크포인트와 기존 IsaacLab 변경은 보존했고 추가 학습은 하지 않았다.

### 추가 후속 — 미달이어도10초 후 자동 전환

사용자가 녹화에서 목표3cm를 충족하지 못하는 상황을 확인하고, 미달도10초 후 이전 단계를 완료한 것으로 취급하여 자동 다음 타겟 전환하도록 명시했다. 앞선30초 미달 중단 결정을 이 후속으로 대체한다.

| 항목 | 수정 전 | 수정 후 |
| --- | --- | --- |
| clear-and-pull 기본 단계 제한 | 30초 | 10초 |
| 미달 시 | 전체 중단 | 현재 단계 완료 취급, 다음 타겟 전환 |
| 마지막 미달 | stage_timeout | 전체 complete |
| XY≤3cm 연속2초 | 조기 전환 | 동일 |
| 물리 실패 | 우선 중단 | 동일 |

코드 변경은 실행기의 `--stage-seconds` 기본값과 도움말, `ProfRevisionClearAndPullEnv.sequence_stop_on_timeout=False`뿐이다. 기존 sequence의 timeout 전환 경로를 재사용한다. 물체 배치·목표·model11250·정책·보상·손 시작·state·기존 두 원통 모드·학습 환경과 단계 사이 물리/action/OSC 보존은 변경하지 않았다. `success`와 `all_stages_success`는 실제 거리/체류 조건만 기록하며 미달을 도달 성공으로 위조하지 않는다. 단계 진행의 완료와 목표 도달은 별도로 해석한다.

sequence12개 검사 통과(2.57초). 성공 조기 전환, timeout 시 다음 단계 진행, 동시 물리 실패 우선,2초/반경 경계 및 이탈 초기화를 확인했다. 최신 녹화는 다음 명령으로 실행했다.

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --scenario clear-and-pull --headless --record --width 640 --height 360 --seed 42 --output-dir outputs/clear_and_pull_sequence_validation/timeout_advance_record_seed42
```

실제 최신 녹화는 complete,822step=16.44초다. 단계1은3.58초/16.818mm, 단계2는2.86초/10.029mm에서2초 유지로 조기 전환했다. 단계3은미달149.673mm 상태에서500step=10초에 시연 전체 완료로 처리됐다. 물리 reset0회, 전환2회에서각55개 buffer 보존. 실제 목표 도달 성공은2/3으로 따로 남고 시연 진행은3/3 완료다.

세 영상640×360/25fps/412frame, 첫·마지막frame 디코딩과 전체 trace의 체류/timeout/전환 시점을 검증했다. sequence12개/변경Python2개 compile/문서5개 수식/문서4개 링크551개와 두 저장소 diff 공백 검사 통과. 이후 추가한 아래 결과 링크도 존재한다. 학습·체크포인트·배치·목표는 변경하지 않았다.

[최신 Top View 영상](../../../../outputs/clear_and_pull_sequence_validation/timeout_advance_record_seed42/inside_top_down.mp4) · [높은 시점](../../../../outputs/clear_and_pull_sequence_validation/timeout_advance_record_seed42/high_angle.mp4) · [후면 눈높이](../../../../outputs/clear_and_pull_sequence_validation/timeout_advance_record_seed42/rear_eye_level.mp4) · [metadata](../../../../outputs/clear_and_pull_sequence_validation/timeout_advance_record_seed42/metadata.json) · [trace/영상 검증](../../../../outputs/clear_and_pull_sequence_validation/validation.json).

### 추가 후속 — 당기기 제거·주변 장애물 추가

사용자는 마지막 당기기만 제거하고 주변을 다소 복잡하게 만들되, 물체 배치 규칙에 따라 밀기 공간을 유지한 실행/녹화를 요청했다. 기존 두 대상의 시작·목표·순서·model11250·손 초기화·2초 도달 조기 전환과10초 미달 자동 전환은 그대로 사용한다. `--scenario clutter-clear`를 추가해2단계만 실행하고, 기존 clear-and-pull/두 원통 모드는 보존한다.

코드/문서 HEAD는 앞선 작업과 같은 `ae1b9f609b591e707612b17a66dd0889a6373114`/`be85eccc3aee7c70a1bf2b661e05e20c73570319`다. 작업 시작 시 이전 시연 변경6개와 IsaacLab의 기존 사용자 변경이 남아 있었으며 보존했다. 학습 환경의 등록·EnvCfg·Scene 원본·보상/종료·PPO·체크포인트·학습 로그는 수정하지 않는다.

| 역할 | 초기 shelf XY(m) | 목표 shelf XY(m) |
| --- | --- | --- |
| 대상1 왼쪽 | (+.055,−.100) | (+.055,−.220) |
| 대상2 오른쪽 | (+.055,+.100) | (−.005,+.220) |
| 뒤 중앙 장애물 | (−.120,0) | 없음 |
| 뒤 왼쪽 장애물 | (−.100,−.355) | 없음 |
| 뒤 오른쪽 장애물 | (−.120,+.385) | 없음 |
| 앞쪽 가장자리 장애물 | (+.080,−.410) | 없음 |

총6개 원통을 활성화하고11개는 기존 parking으로 처리한다. 각 단계의 장애물은 나머지 대상1개+주변4개로5개이며 부모 최대6개 이내다. 원래 당기기 대상이 있던 중앙 뒤 공간은 통로 여유를 위해 뒤쪽으로 더 물린 장애물로 대체했다.

`ClutterClearLayout(ClearAndPullLayout)`은 기존 cooked footprint의 선반 여유2cm·물체 사이1cm 검사를 재사용한다. 부모 layout의 좌표 목록을 인스턴스/클래스별로 제공하도록 한정 변경했으며 기존3개 기본값과 출력은 유지한다. 새 layout만 Hard reset의 `ProfRevisionWideLayout.approach_and_lane_distance`를 재사용해 **시작→목표 밀기 구간과 시작→선반 앞X=.2 접근 구간 모두** 비운다. 주변4개 장애물에 대해 각 경로의 centerline 거리에서 해당 타겟 반경·장애물 반경·배치 간격1cm·손 추가 여유8cm를 뺀 값이 음수면 배치를 거부한다. 고정 upright 원통이므로 실제 XY최대 반폭을 반경으로 사용하며 박스 대각선으로 부풀리지 않는다. 일반 물체 간 겹침이 없더라도 밀기/접근 공간을 침범하는 배치를 거부하는 회귀 검사를 추가했다.

`ProfRevisionClutterClearEnv`는 기존 Hard-IK sequence runtime을 상속하여2개 목표·6개 물체만 제공한다. 부모 constructor가 이미 제공된 시연 목록을 덮어쓰지 않도록 기본값 적용만 조정했다. 상태는 기존 `ProfRevisionContactAlignedState`, 최초 손/제어 동기화·관측108/176D·행동12D·단계 전환의 실제 body/sensor/COM/OBB 역할 변경·물리/action/OSC 보존은 그대로다. 실행기는 새 scenario 선택과 출력 경로, 배치 여유 metadata만 추가했다.

실행/녹화 명령:

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --scenario clutter-clear --headless --record
```

기본 출력은 `outputs/clutter_clear_sequence/<실행시각>`이다. 실제 seed42 검증은 다음과 같이 실행했다.

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --scenario clutter-clear --headless --record --width 640 --height 360 --seed 42 --output-dir outputs/clutter_clear_sequence_validation/record_seed42
```

| 최종 검증 | 결과 |
| --- | --- |
| 회귀 | ProfRevision/precision/sequence/Hard-IK101개 통과,12.20초; 기존 ONNX deprecation 경고1개 |
| 기하 | 반지름4.4cm 최악 크기로6개 벽/물체 간 여유·두 경로 검사; 비겹침 상태의 경로 침범 거부 |
| 실제 대상1 | 179step/3.58초, XY오차18.328mm, 연속2초 유지 성공 |
| 실제 대상2 | 144step/2.88초, XY오차14.084mm, 연속2초 유지 성공 |
| 전체 | complete,2/2 성공,323step=6.46초, 당기기 단계 실행 없음 |
| 연속성 | 물리 reset0회, 전환1회에서55개 buffer 비트 보존 |
| 예약 공간 | 손 추가8cm를 포함한 모든 여유 차감 후 최소27.576mm 추가 잔여 공간 |
| 주변 장애물 이동 | 4개 최대 XY변위 .0290/.0448/.0123/.0492mm; 최대약0.05mm |
| 관측/trace | 활성6개 유지, 실제 물체 trace `[323,6,13]`, 모든 값 finite, 두 단계의 최초100표본 도달 시 전환 확인 |
| 영상 | 세 시점640×360/25fps/163frame, 첫·마지막 디코딩 및 초기/최종 Top View 확인 |

단계 끝이 홀수 step일 때 추가 촬영하므로 영상은6.52초이며 시뮬레이션은6.46초다. 이1회 시연에서 주변 장애물 접촉/이동을 사실상 만들지 않았지만, 다른 seed나 정책 이탈까지 무충돌로 보장하는 주장은 아니다. 배치 검사는 초기/명목 경로 공간을 보장한다.

[최신 Top View 영상](../../../../outputs/clutter_clear_sequence_validation/record_seed42/inside_top_down.mp4) · [높은 시점](../../../../outputs/clutter_clear_sequence_validation/record_seed42/high_angle.mp4) · [후면 눈높이](../../../../outputs/clutter_clear_sequence_validation/record_seed42/rear_eye_level.mp4) · [초기 배치 이미지](../../../../outputs/clutter_clear_sequence_validation/record_seed42/inside_top_down_initial.png) · [metadata](../../../../outputs/clutter_clear_sequence_validation/record_seed42/metadata.json) · [trace·영상 검증](../../../../outputs/clutter_clear_sequence_validation/validation.json) · [검증 실행기](../../../../outputs/clutter_clear_sequence_validation/validate.py).

최종 변경Python4개 compile, Markdown5개 수식 검사, 문서4개 링크566개 오류0, 두 저장소 diff 공백 검사 통과. README 전체 검사에는 이전부터 있던 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락1개만 있으며 새 링크는 유효하다. 문서 실제 렌더링은 미검증이다. 실제 녹화 stdout의 기존 sentinel은 CLEAR_AND_PULL_SEQUENCE_RESULT였고 이후 새 모드의 출력 이름만 CLUTTER_CLEAR_SEQUENCE_RESULT로 구분했다; 동작/결과 데이터는 동일하다.
