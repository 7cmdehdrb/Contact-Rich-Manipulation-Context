# Hard-IK 원본 복원과 Fast 파생 환경 분리

## 요청과 기준

2026-12-02 사용자 요청: 직전 collection 최적화를 기존 환경에서 되돌리고, 해당 최적화를 기존 환경을 상속하는 `-Fast` 환경으로 분리한다. 목적은 기존 환경의 보존이다. 추가 성능 최적화나 재학습은 요청 범위가 아니다.

최적화 전 기준은 코드 `06f1cde46d4efb8b0d408be2c3d413749dcd1cf6` 및 workspace `outputs/hard_ik_perf/before/`의 소스/manifest다. 직전 최적화 상태도 `outputs/hard_ik_fast_split/optimized_before_split/`에 보관했다. 사용자 변경과 IsaacLab submodule·학습 로그를 보존한다.

## 등록·상속

원래 ID와 등록 경로는 유지한다. 아래 다섯 버전 행의 전체 ID 앞에는 `inspire_sweep_baseline/`이 붙는다. 원본 Hard-IK 행에는 namespace 접두사가 없다.

| 부모 ID | 새 ID | 자식 EnvCfg |
| --- | --- | --- |
| `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK` | `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-Fast` | `ProfRevisionHardV0_3_4IKFastEnvCfg` |
| `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v1` | `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v1-Fast` | `ProfRevisionHardV0_3_4IKV1FastEnvCfg` |
| `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v2` | `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v2-Fast` | `ProfRevisionHardV0_3_4IKV2FastEnvCfg` |
| `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3` | `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-Fast` | `ProfRevisionHardV0_3_4IKV3FastEnvCfg` |
| `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-1` | `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-1-Fast` | `ProfRevisionHardV0_3_4IKV3_1FastEnvCfg` |
| `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v4` | `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v4-Fast` | `ProfRevisionHardV0_3_4IKV4FastEnvCfg` |

각 EnvCfg는 해당 부모 EnvCfg를 직접 상속하고 공통 Fast 설정 mixin을 조합한다. 원본 Fast runtime은 `_ProfRevisionHardIKFastRuntime`과 기존 `ProfRevisionHardV0_3_4IKEnv`를 상속한다. v1 이후 Fast runtime은 같은 mixin과 기존 `ProfRevisionHardV0_3_4IKV1Env`를 상속하며, 부모와 같은 v1/v2/v3/v3-1/v4별 설정을 사용한다. 부모의 reset/step과 장애물 상태 비용 처리는 상속한다.

학습 runner도 각 부모 RunnerCfg를 직접 상속한다. 바꾸는 것은 `experiment_name` 끝의 `-fast`뿐이다. 예를 들어 v3의 Fast 학습 폴더는 `inspire_sweep_prof_revision_hard_v0_3_4_ik-v3-fast`다. PPO/model/optimizer/정규화/입출력 크기는 유지한다.

## 원본 복원과 최종 차이

| 항목 | 기존 환경 | Fast 자식 |
| --- | --- | --- |
| EnvCfg·기존 runtime | 최적화 전 정의 복원 | 해당 부모 직접 상속 |
| FK·촉각·센서 reset 가속 | 비활성 | 활성 |
| 다음 reset scene 선계산 | 없음 | rollout 경계에서 native 장면 배치 생성 |
| 원본 Hard-IK의 인증 장면 복구 | 최적화 전 설정 | 활성, scene 2round/hand 1batch |
| v1 이후의 복구 설정 | 기존 값 유지 | 기존 2round/1batch 유지 |
| 목표·물체·관측·행동·물리·보상·종료·커리큘럼 | 기존 구성 | 부모와 동일 |
| PPO 설정값 | 기존 구성 | 동일, 학습 폴더 이름만 분리 |

공용 `prof_revision_initial_pose.py`와 `wrench_refactor.py`에는 Fast 설정을 확인하는 선택적 연결부가 남는다. 기존 환경에는 이 설정이 없으므로 원래 Torch FK·촉각 계산과 native 장면 생성기로 실행한다. 원본 계산식은 보존하며 전역 함수 교체나 전역 가속 설정을 사용하지 않는다. 센서 reset/rollout 선계산/seed 무효화 lifecycle은 Fast runtime에만 있다. 기존 부모의 전체 EnvCfg 및 등록·PPO 경로를 보존한다.

`configclass`가 필드 전용 mixin에도 초기화 hook을 생성하여 첫 구현에서 부모 초기화가 가려지는 것을 전체 설정 대조가 발견했다. Fast mixin의 `__post_init__`에서 `super().__post_init__()`를 명시해 부모 초기화를 전부 실행하도록 수정했다. 최종 대조에서는 최적화 플래그 외 제어·dt·보상·관측 차이를 허용하지 않는다. 실패한 검사 로그도 workspace에 남긴다.

## 검증

정적 대조: 기존 EnvCfg 20개·runtime 정의 8개·PPO 클래스 21개의 AST가 최적화 전과 일치한다. 기존 literal Gym 등록 27개를 보존하고 Fast 등록 6개만 추가했다. 전체 Python compile 검사를 통과했다. 결과는 `outputs/hard_ik_fast_split/audit.json`에 있다.

실제 Isaac Lab 설정 대조: 기존 6환경의 전체 `to_dict()`는 최적화 전과 차이 0개다. 부모→Fast 전체 설정 차이는 가속/복구 관련 7개 필드 이내이며, 각 Fast는 대응 부모의 자식이다. PPO 전체 대조의 유일한 차이는 `experiment_name`이다. 모든 Reward·Termination·Curriculum·Scene·Command·Observation·Action 설정도 이 전체 대조에 포함한다.

변경 Markdown 5개 수식 검사·문서 저장소 전체 링크 검사(errors0)·두 저장소 `git diff --check`를 통과했다. 패키지 README 외부 링크 검사는 기존 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락1건을 보고했다. 이번에 추가한 Fast 문서 링크는 정상이며 요청 밖의 기존 링크는 수정하지 않았다.

최종 회귀225개가25.09초에 통과했다(기존 ONNX deprecation 경고1개). GPU smoke 결과는 다음과 같다.

| 실제 실행 | 검사 | 결과 |
| --- | --- | --- |
| 기존 원본 ID /64환경 | 전체reset·20step·부분reset·iteration 갱신 | 가속 FK/촉각/센서 reset/scene queue 모두 비활성, 유한한 관측/보상 |
| 원본 Fast /64환경 | 8seed reset·40step·checkpoint24100 재생 | 통과, 센서153buffer reset 원본과 정확히 일치 |
| v3-1 Fast /64환경 | 8seed reset·40step·부모checkpoint4650 재생 | 통과, 센서233buffer reset 원본과 정확히 일치 |
| 두 Fast | 손 후보 전부 실패·packing 전부 실패 강제 | 인증 장면 복구100%, 장애물/공간 규칙 유지 |
| 두 Fast | 준비 장면 소비·seed 무효화·선계산 전후 물리 상태 대조 | 통과 |
| 원본 Fast 촉각 | 실제639점/115chunk 원본 대조 | 힘 차이0·bit 차이0 |
| v3-1 Fast 촉각 | 실제2,836점/254chunk 원본 대조 | 힘 차이0·bit 차이0 |

실행기와 raw 결과는 workspace `outputs/hard_ik_fast_split/`의 `validate_fast.py`, `base_fast/result.json`, `v3_1_fast/result.json`, `original_smoke.json`, `pytest_final.log`에 있다. 첫 원본 smoke의 Gym 래퍼는 `env_ids`를 받지 않아 검사 호출을 raw 환경의 부분 reset API로 바꿔 재검증했다. 운영 코드의 reset은 바꾸지 않았다.

Fast ID의 2048 collection 시간을 다시 측정하거나 장기 학습하지 않았다. v1/v2/v3/v4 Fast의 개별 물리 실행은 이번 분리 작업에서 하지 않았으며 전체 설정/등록/상속 대조를 수행했다. 64환경에서는 256점 고정 chunk용 CUDA Graph를 활성화하지 않으므로 Graph 재생 자체는225개 회귀의 GPU 동적 입력 검사와 분리 전2048 실접촉 대조를 근거로 한다. 이전 성능 수치는 [최적화 개발 로그](2026-12-01_prof_revision_hard_ik_collection_optimization.md)의 **분리 전 구현**에서 얻었으므로 새 ID의 재측정 수치로 표시하지 않는다.

## 실행

기존 학습 명령은 그대로 원래 환경을 실행한다. 최적화 환경은 `--task`만 해당 Fast ID로 바꾼다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-Fast --num_envs 2048 --headless
```

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-Fast --num_envs 2048 --headless
```

기존 체크포인트의 관측·행동·네트워크 계약은 유지한다. Fast는 별도 실험 폴더를 사용하므로 기존 체크포인트를 이어 쓸 때는 해당 체크포인트 경로를 명시한다. 기존 `logs/rsl_rl`이나 TEMP 로그를 이동·삭제하지 않았다.
