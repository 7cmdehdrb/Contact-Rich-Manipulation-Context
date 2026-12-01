# Hard v0_3_4 IK v3-1: 타겟 종류와 초기 OBB 인식 오차

## 요청과 기준

2026-12-01 사용자 요청으로 v3를 직접 상속하는 새 환경을 추가했다. 부모 v3 직접 수정이 아니다. 코드 기준 commit은 `4ad39419c27b921472343cdac6324931441d52c5`이며 기존 사용자 변경은 보존했다. 변경 전 파일은 workspace `outputs/v3_1_validation/before/`에 보관했다.

전체 task ID: `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-1`.
EnvCfg: `ProfRevisionHardV0_3_4IKV3_1EnvCfg(ProfRevisionHardV0_3_4IKV3EnvCfg)`.
Runtime: 부모와 같은 `ProfRevisionHardV0_3_4IKV1Env`.
PPO: `ProfRevisionHardV0_3_4IKV3_1PPORunnerCfg`, 실험명 `inspire_sweep_prof_revision_hard_v0_3_4_ik-v3-1`.

## 확인 결과와 변경

| 항목 | 부모 v3 | 자식 v3-1 |
| --- | --- | --- |
| 타겟 종류 | 원통 고정 | cylinder/cube/mug/bottle/cracker box/sugar box/tomato soup can/master chef can 균등 선택 |
| 물리 크기 | 모든 물체 균일 배율 0.9–1.5 | 그대로 상속 |
| OBB 중심 노이즈 | 없음 | 축별 Gaussian 표준편차 3mm, ±9mm 제한 |
| OBB 크기 노이즈 | 없음 | 축별 배율 표준편차 3%, ±9% 제한 |
| OBB 회전 노이즈 | 없음 | rotation vector 성분별 표준편차 2°, 각 성분 ±6° 제한; 최종 quaternion 정규화 |
| 노이즈 수명 | 해당 없음 | 리셋별 1회, 초기 world OBB에 고정; 현재 EEF frame 변환만 매 관측 수행 |
| 보상·성공의 기준점 | 가시 OBB 중심 | 동일한 깨끗한 가시 OBB 중심; 인식 노이즈는 정책 입력에만 적용 |

종류와 물리 크기는 기존 spawner와 마찬가지로 환경 생성/PhysX cooking 때 샘플링하며, 같은 환경의 일반 episode reset에서는 재선택하지 않는다. 병렬 환경·생성 seed 사이에서 8종을 분산한다. 물리 크기 범위와 별개로 정책에 보이는 크기는 인식 노이즈 때문에 ±9% 달라질 수 있다.

부모 Event의 `observation_noise=.01`은 남아 있지만 현재 `_snapshot`/GPU observer의 실제 타겟·장애물 OBB를 교란하지 않는다. 이전 legacy observation 경로의 노이즈와 이번 OBB 노이즈를 혼동하지 않는다. 이번 수치는 실제 perception 모델 잔차를 실측한 결과가 아니라 시작 설정이며, 향후 실측 오차로 조정할 수 있다.

## 구현 경로와 보존 계약

EnvCfg는 부모의 Scene을 상속하고 타겟 `kind_override`만 `None`으로 바꾼다. 물체별 실제 bounds를 이용한 기존 스폰 높이·선반 경계·밀기/손 접근 예약·IK 검사는 그대로 사용한다. 장애물 개수 분포도 부모 그대로이며 녹화 전용 6개 고정은 적용하지 않는다.

`mdp/events/prof_revision.py`의 자식 EventsCfg는 부모 reset 호출을 감싼 `reset_perceived_scene`을 사용한다. 부모 reset이 깨끗한 가시 OBB·local reference를 완료한 뒤 `mdp/observation_functions/prof_revision.py`의 `cache_perceived_obbs`로 별도 noisy buffer를 만든다. 별도 seed stream(`cfg.seed + 31031`)으로 배치/IK 난수 소비를 바꾸지 않는다. 부분 reset은 해당 행만 갱신한다.

정책의 target term과 obstacle term만 `perceived=True`를 사용한다. 장애물 유효 mask·source·slot 순서는 바꾸지 않고 무효 slot은 전체 0을 유지한다. 관측 manager의 차원 추론은 최초 reset 이전에 수행될 수 있으므로, noisy buffer 생성 전에는 기존 초기 buffer를 사용한다. 이후 실제 rollout은 noisy snapshot을 사용한다.

Actor 입력은 기존 policy 108D, obstacles 176D이며 term 순서·단위·frame을 유지한다. Critic 별도 group 없음, 행동 12D·OSC·촉각/F/T 노이즈·나머지 관측은 부모 그대로다. 보상 callable/params/weight 전체, 성공 반경·비교 연산자, failure/timeout, Command, Curriculum, Sim, runtime은 부모 그대로다. PPO 차이는 experiment name 하나다.

## 검증

CPU 회귀: `test_prof_revision.py`, `test_prof_revision_precision.py`, `test_prof_revision_short.py`, `test_prof_revision_perception.py` 총 86개 통과. 새 검사는 노이즈 범위·표준편차·seed 재현성·단위 quaternion·0노이즈 항등성·부분 reset 행 격리·깨끗한 OBB 불변성을 검사한다.

GPU(RTX4070, headless, seed137, 64환경) 실제 검증 통과:

- 실제 cooked 타겟 분포: cylinder8/cube6/mug8/bottle9/cracker box2/sugar box13/tomato soup can11/master chef can7. 8종 모두 존재한다.
- 전체 물체 실제 scale 최소0.9002668/최대1.4998294.
- 생성 및 최초 reset 합계14.91초(64환경, scene 생성 포함). 이후 전체 reset3회0.196/0.193/0.191초. 2048환경 reset 시간으로 해석하지 않는다.
- 20step zero action에서 policy108D/obstacles176D와 reward가 finite. target/obstacle 양쪽의 실제 noisy buffer가 깨끗한 buffer와 다름을 확인했다.
- 부분 reset1·3행만 noisy snapshot 갱신, 나머지62행은 bitwise 불변. 무효 장애물 slot은 전체0.
- 부모 EnvCfg가 자식 생성 전후 불변. 최종 부모/자식 EnvCfg 차이는 정확히7개 leaf: 타겟 kind override1, reset wrapper1, noise params3, observation term params2. PPO 차이는 experiment name1개. 나머지 모든 Manager·Sim은 동일하다.

검사 명령: `python outputs/v3_1_validation/smoke.py --headless`. 상세 config diff·실측 결과는 workspace `outputs/v3_1_validation/result.json`, 실행로그는 같은 폴더의 `smoke.log`에 있다. 이 실행기는 검증 산출물이며 학습 entry point가 아니다.

장기 학습 성능·perception 모델 실측 오차와의 적합성·2048환경 처리 시간은 이번 검증 범위가 아니다.

수정 전 파일과 AST 대조에서 기존 EnvCfg·EventsCfg·ObservationsCfg·PPO class 및 event 함수의 정의는 모두 동일했다. 기존 observation 함수2개에만 기본값 `perceived=False`인 선택 경로를 추가했고, 부모의 기본 경로는 유지했다. 결과는 workspace `outputs/v3_1_validation/existing_definitions_audit.json`에 있다.

문서 수식4파일·문서 저장소 전체 링크(오류0)·양쪽 `git diff --check` 통과. 외부 README 링크 검사에는 이번 작업 전부터 존재하던 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락1건이 남아 있으며 이번 새 링크는 정상이다. 관련 없는 경로는 변경하지 않았다.

CPU 재현 명령:

```powershell
python -m pytest src/inspire_sweep_baseline/tests/test_prof_revision.py src/inspire_sweep_baseline/tests/test_prof_revision_precision.py src/inspire_sweep_baseline/tests/test_prof_revision_short.py src/inspire_sweep_baseline/tests/test_prof_revision_perception.py -q -p no:cacheprovider --basetemp outputs/v3_1_validation/pytest_regression
```

## 실행

Workspace 루트에서 Isaac Lab 환경으로 실행한다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-1 --num_envs 2048 --headless
```
