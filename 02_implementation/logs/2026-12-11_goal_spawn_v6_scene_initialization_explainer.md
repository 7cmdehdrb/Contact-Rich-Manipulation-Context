# GoalSpawn-v6 Scene 초기화 설명과 시각화

[환경 계약](../environments/PROF_FINAL_GOAL_SPAWN_V6_ENVIRONMENT.md) · [설명용 배치도](../../../../outputs/visualizations/goal-spawn-v6-scene-init.html)

## 요청·범위·기준

사용자는 `inspire_sweep_prof_final_goal_spawn_v6`의 시작 물체, 목표, 장애물, 핸드 초기 위치 설정 방법과 시각화를 요청했다. 기본 v6의 실제 상속과 reset 경로를 읽어 설명했다. 환경 추가·수정 요청은 없으며 환경·학습 코드 변경은 없다.

- workspace `main`, HEAD `468e239802d1087facf3be9430dc2b07f3eb2a0c`.
- 문서 저장소 HEAD `8d7dcbab6d5ea83f01ec4d92e932511ffa4de8af`.
- 작업 전 문서 저장소에 미추적 `2026-12-11_reset_recreation_benchmark.md`, `2026-12-11_usd_composition_sharing_review.md`가 있었다. 두 파일과 submodule HEAD를 보존했다.
- 실제 대상은 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6`, `ProfFinalGoalSpawnV6EnvCfg`/`ProfFinalGoalSpawnV6Env`다. `test-v1/v2`를 대신 설명하지 않는다.

기존 환경 계약이 링크한 `outputs/visualizations/goal-spawn-v6-rules.html`과 원시 native 자료는 이번 workspace에 없었다. 이전 산출물을 재현했다고 주장하지 않고 새로운 대화용 설명 그림을 작성했다.

## 실제 코드 대조

- Scene 선언은 `assets/scenes/prof_revision.py::ProfRevisionShortSceneCfg`. 선반 root는 환경 원점 기준 `(-.7,0,0)`, XY 배치 판정은 shelf local X ±.2m/Y ±.5m이다. 선반의 +X는 로봇 쪽이다.
- `assets/revision_spawners.py::spawn_revision_object`는 각 물리 slot의 8종 shape와 .9–1.5 uniform scale을 Scene 생성 시 고정한다. 이름이 `mass_cylinder`여도 v6는 `kind_override=None`이다. reset에서 종류/크기를 다시 뽑는 설명과 16개 slot에 반드시 종류별 두 개가 있다는 설명은 틀리다. 물성도 startup에서 고정하며 reset은 pose·활성 membership·관측 snapshot을 갱신한다.
- `mdp/events/prof_final.py::ProfFinalGoalSpawnV6EventsCfg` → `initialize_v6_spawn_geometry` → `GoalSpawnV6Layout`; 실제 reset은 `reset_goal_spawn_scene` → `sample_revision_spawn_scene` → 손 선택 → `pack`이다.
- `GoalSpawnV6Layout`은 cooked XY bounds 반크기의 norm을 경계용 R로 계산한다. 시작 중심 X ±(.2−R), Y ±.35; 목표 중심은 절댓값 X+R≤.2, 절댓값 Y+R≤.5다. G에 시작 Y 제한, 추가4cm 여유, workspace inset을 적용하지 않는다. root 경계에는 회전된 bounds 중심 offset을 뺀다.
- yaw 후보는 −π~π, S 후보는 시작 사각형 안 균등이다. `sample_wide_goals`는 5cm 이동 가능한 각도 구간에서 방향을 균등 추출한 뒤 그 ray의 5cm~min(15cm,경계거리)에서 거리를 균등 추출한다. 목표 후보 면적 균등 분포가 아니며 최종 수락 분포에는 후속 기하·IK·가시성 rejection이 반영된다.
- 손 규칙은 v5 `__post_init__`가 `ProfRevisionHardV0_3_4IKV3_1EventsCfg`에서 복원한다. 최초 exterior 추첨20%, interior 실패 시 exterior fallback이 있어 최종 외부 비율20% 보장은 없다.
- 내부 EEF 후보 X는 −.199~.199m, Y는 −.449~.449m의 목표 반대편 반구간이다. 외부 EEF X는 .281~.299m, Y는 타겟 root Y에서 밀기 Y 방향 반대쪽 .10~.18m offset이다. X 상한은 base X−.05로 추가 제한한다. 실제 손 외피와 타겟 사이 Y 간격은3mm 이상이며 외부 손 전체 X 최솟값 .205m, 내부/외부 전체 손의 후방 경계와 base 간격·충돌도 검사한다.
- 손 높이는 기본 FK EEF shelf-local Z+.01m에 ±.02m jitter, 자세 roll/pitch/yaw 범위10°/5°/15°와 총 tilt10° 제한이다. 정규화 drive 범위는 엄지 굽힘[0,.3], 검지/중지/약지[0,.55], 소지[0,.5], 엄지 벌림[0,.15]다. IK, condition≤80, 관절 여유, 자기 충돌2mm, robot–target/shelf·통로·손 이동 외피–선반 검사를 수행한다. 안전한 손 자세 bank는 현재 target/goal에서 다시 검사한다.
- 장애물 요청 수는 `torch.randint(0,7)`의0–6개, 16개 pool 중 중복 없는6개 후보와 각 yaw를 뽑아 필요한 수만 활성화한다. `max_obstacles` 필드만 바꿔 요청 수가 바뀌는 구조가 아니다.
- `RevisionRandomYawSpawnLayout.pack`은 선반 전체에서 무작위 연속4096개 점을 추출해 첫 유효점을 순서대로 사용한다. 장애물 전체 radius r은 선반 안, 내부 검사에는0.5r를 사용한다. 타겟 capsule·3개 손 원판을 H/S/G hull에 평행이동한 외피·높이 겹치는 팔 AABB의3mm 확장에 대해 검사한다. 물체 사이에는 expanded radius(기본 radius+1cm) 합과 cell margin(.005/√2+1e−6m)을 적용한다. 타겟 packing radius는 XY 반크기 max를 사용하는 기존 규칙이며 v6 경계용 R과 다르다.
- 가시성은 정면 XY 기하 근사이며 보이는 연속 타겟 폭이 max(2cm,전체 투영 폭20%) 이상이어야 한다. pack 및 실제 기록 좌표의 snapshot에서 재검사한다. 실패행은 요청 수를 낮추거나 이전 scene을 재생하지 않고 재탐색한다.
- 물체 바닥은 local Z=1.05m에 정렬한다. `RevisionGoalCommand`는 초기 target root에 sweep delta를 더해 episode 동안 고정된 world goal을 만든다. 그림 S/G는 경계식 이해를 위한 물리 bounds 중심이며 asymmetric asset의 root와 구분한다.

## 산출물·전후·영향

새 [대화용 HTML](../../../../outputs/visualizations/goal-spawn-v6-scene-init.html)은 S → G → H → 장애물 누적4단계를 제공한다. 원통1.0배, S=(−4,30)cm/G=(2,39)cm/H=(10,12)cm, 장애물3개의 설명용 배치다. G Y=39cm를 통해 시작 ±35cm 제한과 목표 외접원 경계의 차이를 보여준다.

손 사각형은 임의의 설명용 AABB이고 실제 FK를 추출한 값이 아니다. 보호영역은 해당 AABB를3개 원판으로 감싼 코드 수식과 타겟 capsule의 투영이다. 팔 AABB는 생략했으며 그림의 범례·접근성 설명·본문에 한계를 남겼다. 이 그림을 native reset 또는 IK 수락 장면으로 해석하면 안 된다.

작업 전 해당 설명 그림은 없었고 작업 후 HTML 및 확인용 JSON3개가 추가됐다. 소스 이동·수정, task/Manager/Scene/command/reset/관측/보상/제어/PPO 변경은0개다. 학습 로그는 읽거나 정리하지 않았다.

## 검증·미검증

- HTML을 실제 파일에서 읽어 literal markup·1MB 이하·JS 구문을 확인했다. Node 모의 DOM에서320/736/1024px,4단계 이벤트, 상태 복원, SVG 수치 유한성을 확인했다. [검사 기록](../../../../outputs/visualizations/goal-spawn-v6-scene-init-dom-check.json). 실제 브라우저의 글꼴·레이아웃·화면 캡처 검사는 수행하지 않았다.
- Python 독립 기하 계산으로 R=5.656854cm, S/G 거리10.816654cm, 시작/목표 경계, 손 후보·반대 Y 간격, 장애물 전체원 선반 경계·반원반경 보호영역 거리·물체 간격을 확인했다. [기하 결과](../../../../outputs/visualizations/goal-spawn-v6-scene-init-geometry-check.json).
- 실제 기존 v6 CPU 테스트 두 개(모든 yaw의 S/G 경계, seed/subset 목표 샘플링)를 실행해2 passed(1.46s). 최초 pytest 실행은 ROS 자동 plugin이 `lark`를 찾지 못해 수집 전 실패했다. `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`로 무관한 plugin 자동 로드를 끄고 재실행했으며 의존성은 설치·변경하지 않았다.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /home/min/miniconda3/envs/env_isaaclab/bin/python -m pytest src/inspire_sweep_baseline/tests/test_prof_final_spawn_v6.py::test_fixed_start_y_separate_goal_and_circumcircle src/inspire_sweep_baseline/tests/test_prof_final_spawn_v6.py::test_sampled_goals_can_exceed_fixed_start_y_and_seeded_subset -q
```

- 활성 패키지 Python593개의 SHA256이 작업 전후 동일하다. [기준 해시](../../../../outputs/visualizations/goal-spawn-v6-scene-init-source-hashes.json).
- 이번 작업에서 native reset, IK/팔 실제 충돌, PhysX rollout, 정책·학습은 실행하지 않았다. 해당 성능·실행 가능성을 그림이나 CPU 수식 확인으로 주장하지 않는다.
- 새 로그의 Markdown 수식 검사, 지정 파일의 내부/외부 링크 검사(오류0개), workspace·문서 저장소 `git diff --check`를 통과했다. 이전 미추적 문서2개는 유지했다.

## 후속: 표시 위치 문의

사용자가 시각화 위치를 문의해 동일 인라인 참조를 다시 제공하고 [독립 실행 HTML](../../../../outputs/visualizations/goal-spawn-v6-scene-init-standalone.html)을 추가했다. Visualize의 `scripts/render.py`로 기존 fragment를 감쌌으며 변환 exit0과 파일 생성을 확인했다. 브라우저 시각 검사는 추가 수행하지 않았다. 환경·원본 fragment 변경은 없다.

## 후속: 배치 예시64개와 전환 기능

사용자는 여러 배치를 볼 수 있도록 HTML에서 배치를 변경할 수 있게 요청했다. 고정 예시1개를64개 설명용 기하 배치로 확장했다. 기존 예시를01번으로 보존하고 번호 선택, 이전/다음 순환, 현재 장면과 다른 무작위 예시를 고르는 `다른 배치 보기` 버튼을 추가했다. 기존4단계 선택은 배치 전환 때 유지한다. 인라인 상태는 단계와 예시 번호를 함께 복원한다.

배치마다 S/G/H·원통 크기·장애물 위치/수량·보호영역이 함께 갱신된다. 이동 Y 부호에 따라 손 내부/외부 후보 창을 반전하며, R과 타겟 capsule도 실제 예시 크기에 맞춰 갱신한다.64개 중 외부 손12개, 장애물 수는0–6개 전체를 포함하고 G Y가 시작 ±35cm 밖인 예시8개, +Y 이동40개/−Y24개다. 이는 설명용 bank의 구성이고 native 학습 분포나 통계 자료가 아니다.

새 [생성기](../../../../outputs/visualizations/build-v6-scene-examples.py)는 seed261211로63개를 생성하고 원래1개를 합친다. [배치 JSON](../../../../outputs/visualizations/goal-spawn-v6-scene-examples.json)을 HTML 안에도 내장한다. 별도 fetch나 서버 없이 작동한다. [기하 검사 결과](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-check.json)는64개 전체의 S/G 경계·5–15cm·손 후보 창/반대편/통로·손 투영 Y 경계·장애물 전체원 경계/반원반경 보호영역/물체 간격을 확인한다. 가시성은 원 투영으로 타겟 전체 폭을 비우는 보수적 예시 조건이며 native partial-visibility observer를 재현한 것으로 표시하지 않는다.

원통 타겟과 설명용 손 AABB는 유지했다. 실제8종 mesh/FK/팔 AABB/높이/PhysX/IK를 추출하거나 인증하지 않았다. 최종 scene이 native reset에서 수락될 것을 보장하지 않는다. 처음부터 이를 제목 부제·접근성 설명과 범례에 명시하며 실제 환경 코드는 변경하지 않았다.

독립 HTML도 같은 내용으로 갱신했다. Visualize render의 테마/CSS를 적용한 뒤 미리보기 iframe을 풀어 브라우저 문서 전체에서 스크롤되도록 했다. export에는 `window.openai` 호출과 외부 script 의존성을 제거했다. 인라인 fragment는 기존 위치를 유지한다.

실제 Browser 스킬로 연결했으나 브라우저 attach가 앱 버전/network policy 제한으로 실패했다. 선택 브라우저의 문제 해결 지침을 확인한 후, 사용자 프로필과 분리된 임시 프로필의 설치된 Chromium headless shell로 검증했다. 최초 일반 headless Chrome은320px 요청에도 최소500px로 열려320px 검증으로 기록하지 않았고, headless shell로 실제320px를 다시 검사했다.

- [검사기](../../../../outputs/visualizations/check-v6-scene-examples.py) 및 [브라우저 결과](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-browser-check.json): 실제320/736/1024px에서64예시×4단계=각256회, 총768회 렌더 검사. 고유 scene64개, SVG 유한값·라벨 경계·가로 넘침·선택/순환/무작위10회·상태 복원 오류0개.
- [데스크톱](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-desktop.png), [모바일](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-mobile.png), [다크 테마](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-dark.png) screenshot을 직접 열어 확인했다. 다크 검사는 테스트 사본의 `data-theme=dark`를 사용했다.
- 활성 패키지 Python593개 SHA256 동일, fragment1MB 미만, 독립 HTML의 iframe/호스트 API/외부 script 의존성 없음 확인. 환경·PPO·학습 로그와 사용자 기존 문서는 보존했다.
- 변경 로그 Markdown 수식/내부·외부 링크 검사 및 workspace·문서 저장소 `git diff --check` 통과. native 시뮬레이션·IK·학습은 이번 HTML 확장에서도 실행하지 않았다.

재생성·검증은 workspace root에서 실행한다. 검사기 Chromium 경로와 생성기의 Visualize render 경로는 현재 PC 기준이다.

```bash
python outputs/visualizations/build-v6-scene-examples.py
python outputs/visualizations/check-v6-scene-examples.py
```

## 후속: 4방향 개선안으로 HTML 갱신

사용자 요청에 따라 현재 HTML은 [4방향·핸드 조건 개선안](2026-12-11_goal_spawn_v6_direction_proposal_html.md)으로 갱신됐다. 이 문서 위의 내용은 기존 v6 설명 작업의 기록이며 실제 v6 코드는 유지된다. 기존64개 예시 HTML/자료는 `outputs/visualizations/v6-reference-before-direction-proposal/`에 보존했다.
