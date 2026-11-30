# Hard-v0_3_4-IK-v1 구현·GPU 검증

작성일: 2026-11-30. [명세](../../01_plan/environments/2026-11-30_PROF_REVISION_HARD_V0_3_4_IK_V1_SPEC.md)를 기준으로 새 자식 환경 구현과GPU스모크를완료했다. 부모·사용자 작업트리·기존 학습 로그는 보존했다. 장기학습 성능개선은미검증이다.

## 요청·기준

사용자 승인 범위는 명세의 목표5–10cm/선반 경계, 전체 장애물 접촉 하중, 초기 가시 OBB 중심 추적 최대 변위의 사건 비용, 그리고2048headless 배치 실패·reset/iteration 비용 억제다. 도달 후 보상 변경은 제외했다. GPU 스모크 사용을 허용받았다.

source HEAD `ae1b9f609b591e707612b17a66dd0889a6373114`, 문서 HEAD `be85eccc3aee7c70a1bf2b661e05e20c73570319`. 작업 전 파일 해시는 `outputs/hard_ik_v1_validation/before_hashes.json`에 저장했다. 이전 시연·수집기·보고서 변경은 보존했다. 결과는 모두 `outputs/hard_ik_v1_validation/`에 저장하고 `logs/rsl_rl` 및 기존TEMP 학습 로그는 변경하지 않았다.

## 등록·변경 전후

전체 task ID는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v1`. 기존 unversioned `...-IK`와의 Gym 등록 충돌 때문에 패키지 namespace를 사용한다. EnvCfg/runtime는 각각 부모 `ProfRevisionHardV0_3_4IKEnvCfg`/`ProfRevisionHardV0_3_4IKEnv` 직접 상속, PPO는 부모RunnerCfg 상속과 실험명만 변경한다.

| 항목 | 구현 |
| --- | --- |
| 거리 | 안전 목표 rectangle과5–10cm ray 교집합을 직접 표집, 경계 clip 없음 |
| 장애물 접촉 | 손·팔·손목·target·다른 장애물의 normal/friction 크기합 및 정적 normal 잔차 |
| 변위 | 초기 유효 가시OBB의 source link-local 중심을 현재pose로 추적, 최대3D변위 potential 증가량 |
| 보상 계수 | 접촉−.04/free5N/raw cap100, 변위−8/허용1cm/scale1cm |
| dt | 접촉은 비용률, 변위는delta-potential/dt를 반환해dt 중복 방지 |
| 상태 | substep peak 수집, step당cache, 부분reset 및 terminal 이전 집계 |
| 배치 | v1 coarse GPU 탐색,학습 중2round 소진 행의 마지막 인증 장면 복구와 계측 |

새 변위 비용은1.5cm−2,2cm−8,3cm−32,5cm−128이며 기존 지속 변위항은 제거했다. 원위치 복귀 환급·기존최대 안 반복이동 비용 없음. 초기 관측되지 않은 장애물은 변위비용에 root로 대입하지 않고 접촉비용으로 보호한다. Actor에 새 live 관측은 추가하지 않았다.

변위합산은유효한초기가시OBB slot단위다. 같은physical source의가시조각이여러OBB로제공되면각중심의비용을합산하므로표는단일OBB기준이다. source mapping은각중심을같은body의local좌표로변환하는용도이며실행중가림변화로slot수를바꾸지않는다.

## API 제약과 명세 조정

실제GPU검사에서 `/World/.*` filter는 원하는 하위 rigid body를 포괄하지 않았으며 Robot wildcard는env당다중body로 filter 개수가 맞지 않았다. 최종 구현은38개 로봇 body와17개 물체를 명시한다. 선반·ground triangle mesh는 GPU point-filter 미지원 warning을 실제 확인하여 지원되지 않는 filter를 제거했다. 정적normal은 전체normal에서 동적normal합을 뺀 잔차 norm으로 포함한다. normal/friction anchor 대응이 없으므로 두 magnitude합을 사용한다. 정적 여러접촉의 상쇄 및 정적마찰 미취득 한계를 명세에 명시했다. 완전한 full contact force 계측으로 과장하지 않는다.

초기 축약 검사 중 센서0값이 나오는 잘못된 filter, Warp 커널 타입/루프상수 오류 및 스모크 실행기의 RSL-RL API 차이를 발견해 수정했다. 실패한 초기 결과는 증거로 보존하되 통과 결과로 사용하지 않는다. 최종 벤치마크는 최적화 커널로 다시 검증한다.

## 실행·검증

CPU검사 명령은 `env_isaaclab/python.exe -m pytest src/inspire_sweep_baseline/tests/test_prof_revision_short.py src/inspire_sweep_baseline/tests/test_prof_revision_hard_v0_3_4_ik.py src/inspire_sweep_baseline/tests/test_prof_revision_precision.py --basetemp outputs/hard_ik_v1_validation/pytest_tmp_bank_final -o cache_dir=outputs/hard_ik_v1_validation/pytest_cache -q`다.61개 통과.10만개 거리·선반경계, 모서리 최소거리, 사건비용 telescoping/무환급, source mapping과부분reset, 새target 충돌 시 손 후보 재사용 거부 및 부모 관련 회귀를 검사했다.

GPU는 Win11/RTX4070 12GB/IsaacSim5.1,dt.01/decimation2/PPO36steps 조건이다. 초기64env에서 강제 hand 후보 실패 시 전체 인증scene 복구가2.00초에 통과했다. 초기2048env 전체reset8회는1.924–3.547초, cache복구1행/16384행, 센서invalid0. 최적화 전 warm36step 환산4.318초이며 PPO갱신을 포함한iteration 수치와 구분한다. scene 구성130.72초는1회startup이며 reset 시간이 아니다.

OBB 실제pose 프로브는1.5cm→0.3cm→3cm 경로에서−2.00027/0/−29.99887로 예상−2/0/−30과 일치했다. 반복reward읽기에서값이소비되지않음을 검사했다. 센서·상태가 함께 동작하는 장기step/자동reset과 실제PPO 결과는 아래 최종 기록으로 보완한다.

학습스모크는 `train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v1 --num_envs 2048 --headless --seed 42 --max_iterations 8 --resilient-attempt-dir outputs/hard_ik_v1_validation/train2048 --resilient-target-iterations 8`을 사용한다. private출력경로 옵션은 기존 로그 보호를 위해 사용하며 일반 학습 명령에는 필요 없다.

### 부분reset 성능 개선

첫2048환경8iteration 학습은 완료했으나 일부iteration이11.07/11.39초로10초를 초과했다. collection10.6–10.9초, learning약.43–.49초, reset batch약.15초가 반복되는 것이 주된 비용이었다. 단순36step 시간만으로 iteration목표를 충족했다고 판단하지 않았다.

따라서env별 내부/외부2개의 검증된 손 후보·collision boxes를 저장하고 새로운target/lane/shelf-transit 검사 통과시 재사용하도록 했다.8회한도·매호출10%신규갱신으로 계속 새로운IK도 생성한다. 새target/goal/장애물 배치는 계속 표집한다. 후보의 개별geometry와 안전검사는 보존하지만 손표본 시간상 상관이 생기는 차이를 명세에 추가했다. packing실패 후보는 다음round 전에 무효화한다.

후속측정에서 범주당1개 후보(`train2048_bank`)는최대11.42초였다. 범주당2개/총4개를첫배치에서준비한실험(`train2048_final`)도최대11.11초로10초기준을완전히충족하지못했다. 해당경로를최종성능달성으로보고하지않고, **인증scene이있는env의신규IK8후보1batch·scene2round**로탐색예산을제한했다. 처음생성에는기존8batch/128round를유지한다. 새구성의최종실행은 `train2048_bounded`다. 실패시삭제/안전여유완화대신검증된scene으로복구하며그재사용비율을기록한다.

최적화후64env/8reset·45step·강제실패·OBB프로브(`bank64`)를 통과했다. 전체reset은.258–3.157초, warm마지막3회는.258/.332/.338초 수준이며 reset별난수차이가 있다. 강제전체인증scene복구.783초/복구비율100%, 센서invalid0, OBB사건비용−1.99989/0/−30.00078이었다. 부모/자식설정대조는 관측/action/command/termination/curriculum/물리 및 다른reward 항 전부 일치했다. 별도parent AST대조12개클래스가HEAD와 일치했다.

### 최종2048환경 PPO 결과

`train2048_bounded`는12iteration(각36step×2048환경) 완료했다. iteration시간은8.98/7.63/8.43/8.70/8.79/8.45/8.82/8.17/8.86/8.66/8.93/9.34초, 평균8.6467초, 최대9.34초다. **측정범위에서10초미만을충족했고권장5초는미달**이다. 다른seed/장기학습에서도 항상10초미만이라는 보장은 아니다. collection평균8.2177초, learning평균.4275초. 캐시없는최초scene구성은별도startup이며이표에포함하지않는다.

logger의 인증scene재사용지표 평균.02596/최대.04577, 손후보재사용지표 평균.79351이었다. 이는iteration내로그평균이며 전체reset행을합산한정확한사건률로해석하지않는다. 접촉invalid0, value loss최대.20567, checkpoint의actor/critic/optimizer등모든tensor가finite였다. 최종checkpoint는검증전용 `outputs/hard_ik_v1_validation/train2048_bounded/model_11.pt`이며새정책의수렴/성능개선checkpoint로간주하지않는다.

요약·재계산은 `outputs/hard_ik_v1_validation/performance_summary.json`과 `summarize_validation.py`에저장했다. PowerShell리다이렉션로그가UTF-16임을판별하여iteration시간을읽었고TensorBoard의collection/learning시간도대조했다. 최종source331파일 snapshot과SHA256manifest를같은output하위에저장했다.

### 최종2048전체reset·복구 검증

`bounded2048_verified`에서같은최종코드로전체2048reset4회, 강제실패복구, OBB비용프로브,40step을실행하여passed를확인했다. 전체reset은 **4.67965/.41566/.42520/.41523초**, 강제후보실패를유도한전체인증scene복구는 **.22061초**·복구율100%다. 일반reset의scene재사용률은0/1.611%/1.660%/1.709%였다. 관측OBB→goal 거리모두5–10cm, 목표footprint안전영역, 실제손joint와초기hand target/action drive동기화를검사했다. 센서invalid0, contactload최대10.082N, warm step평균.102985초. scene생성127.398초는최초1회startup이다.

2048배치world좌표에서float32정밀도때문에OBB프로브비용은−1.999512/0/−29.996582였다. 최초통합검사는고정절대오차.002만적용하여마지막값에서실패했다(`bounded2048` raw기록보존). 작은절대오차에상대오차.0005를함께적용하도록검사기만수정한뒤전체GPU검사를재실행하여통과했다. 환경수식·weight는이수정에서변경하지않았다. CPU float64 독립수식검사는더엄격한오차로통과한다.

최종 GPU 명령은 `python src/inspire_sweep_baseline/scripts/smoke_prof_revision_short.py --num_envs 2048 --resets 4 --steps 40 --force-recovery --probes --output-dir outputs/hard_ik_v1_validation/bounded2048_verified --headless`다. 실제환경에서는 `C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe`를사용했다.

### 최종 계약·문서 대조

부모/자식의관측·action·command·종료·curriculum·물리설정과나머지12개보상항은직렬화값으로일치했고, reward전체14개term이름·순서를보존했다. 차이는지정한2개보상함수/계수/params, 거리제약/자식geometry초기화, 계측sensor16개, reset보호설정및새등록/실험명이다. PPO는실험명외부모설정을계승하며검증실행에서만iteration수를제한했다. 부모12개클래스AST일치와공유함수의기존분기회귀검사로부모변경전파를대조했다. source·문서HEAD는작업전과동일하다.

61개회귀검사, source compile, 변경7개Markdown수식검사통과. 변경문서6개외부workspace포함링크오류0, 문서저장소전체718개링크오류0, 양저장소 `git diff --check` 통과(LF→CRLF안내만존재). package README전체의외부링크검사에서는HEAD에도있는기존 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락1개를확인했다. 이번추가링크와무관하므로이전내용을수정하지않았다. 실제Markdown렌더링검사와장기학습은수행하지않았다.

기존model11250의550step실제Play(`policy64_complete`)는64회자동종료/reset,invalid0,finite통과. 접촉load최대37.758N, 단일step 장애물변위비용최대45.798을 기록했다. 이 실행은 손후보bank 이전 환경이며 최종bank 경로는위별도검사와 후속PPO로검증한다. 새정책성공률측정이아니다.

## 미검증·인계

장기학습 성공률·장애물 보호 개선, 정적 메시 완전한 contact force, 모든 미관측 장애물의 OBB 변위는 검증됐다고 주장하지 않는다. 최초scene 생성은 cache가 없고128round 실패시 진단오류가 가능하다. 학습 중 일반 배치 불가능 행은 인증scene 복구로 회피하지만 자산/설정 오류까지 은폐하지 않는다. reset 전체동시와 부분·PPOiteration 측정을 구분한다.
