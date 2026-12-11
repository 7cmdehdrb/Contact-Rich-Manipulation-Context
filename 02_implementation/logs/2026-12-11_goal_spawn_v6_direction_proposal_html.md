# GoalSpawn-v6 4방향·핸드 시작 조건 개선안 HTML

[기존 초기화 설명 기록](2026-12-11_goal_spawn_v6_scene_initialization_explainer.md) · [개선안 HTML](../../../../outputs/visualizations/goal-spawn-v6-scene-init-standalone.html) · [인라인 원본](../../../../outputs/visualizations/goal-spawn-v6-scene-init.html)

## 요청·사용자 확인·범위

사용자는 v6을 개선할 환경을 고려하며 목표 방향을 ±Y/±X로 나누고, ±X를 각 축의 ±15° 구간으로 정의했다. ±Y와 +X는 기존 Y 부호 기반 반대편 손 규칙을 유지하고, −X는 손 X가 타겟 X보다 작도록 하되 Y쪽 제한을 해제하는 HTML 변경을 요청했다. 실제 환경 생성·수정 요청은 아니다.

사용자의 초기 설명에는 −X가 베이스 쪽이라는 표현이 있었으나, 기존 선반 좌표는 +X가 베이스 쪽이다. 비동기 질문에 사용자가 **기존 좌표 유지: −X 목표에서 Hₓ < Sₓ 적용**으로 명시적으로 답했다. 따라서 좌표축·베이스 표시를 뒤집지 않았고 지정된 수치 규칙을 적용했다.

workspace HEAD는 `468e239802d1087facf3be9430dc2b07f3eb2a0c`이며 활성 패키지 Python594개의 현재 SHA256을 별도 기록했다. 직전 작업 뒤 사용자의 파일 추가·변경이 있었으므로 과거593개 기준으로 현재 작업을 판정하지 않았다. 기존 `2026-12-11_goal_spawn_v6_encoder_tests.md` 수정 및 미추적 benchmark/USD review/pad alignment 문서는 보존했다.

## 변경 전후와 구현

변경 전에는 현재 v6 규칙의 원통 기하 예시64개를 제공하고 모든 목표 방향에서 Y 부호 기반 손 제한을 표시했다. 변경 후에는 개선안의4방향을 선택할 수 있고, 각 방향16개의 예시 중에서 번호/이전/다음/다른 배치를 고를 수 있다. 기존4단계는 유지하며 선택 방향의 부채꼴 목표 후보 영역과 현재 각도·Y 변위·손 조건을 표시한다.

각도 θ는 shelf-local `atan2(ΔY,ΔX)`로 계산한다.

| 목표 구분 | 구간 | 핸드 방향 조건 |
| --- | --- | --- |
| +X | −15°≤θ≤15° | 기존 ΔY 부호의 반대 Y쪽; ΔY=0이면 +Y쪽 |
| −X | θ≥165° 또는 θ≤−165° | Hₓ<Sₓ; Y쪽 제한 없음 |
| +Y | 15°<θ<165° | 기존 −Y쪽 손 |
| −Y | −165°<θ<−15° | 기존 +Y쪽 손 |

±15°/±165° 경계는 X 계열에 포함한다. 남은 영역은 ±Y 각150°다. 방향별 예시 수를 같게 만든 것은 비교용 gallery 구성이고 목표 분포를25%씩 변경하라는 학습 설정으로 해석하지 않는다.

- ±Y와 +X의 내부/외부 후보 창, 손 전체–타겟 Y 간격3mm, 내부/외부 기준은 이전 설명용 규칙을 유지한다. +X는 Y에 deadband를 두지 않는다.
- −X는 **EEF H점의 X<S점 X**를 적용한다. 요청하지 않은 손 전체 X 간격3mm 조건은 추가하지 않았다. Y는 기존 전역 EEF 후보 범위±.449m 안에서 자유이며 기존 설명용 통로·간섭·손 투영 경계 조건은 유지한다.
- 기존 외부 후보 EEF X=.281~.299m는 모든 S의 X보다 크므로 Hₓ<Sₓ를 만족할 수 없다. −X는 해당 창을 제외하고 내부 창 X∈[−.199,Sₓ), Y∈[−.449,.449]를 표시한다. Y 제한 해제를 무한한 Y 좌표나 충돌 허용으로 해석하지 않는다.
- S/G 경계·5–15cm·크기 변화·장애물0–6개·전체원 선반 경계/반원반경 보호영역·물체 간격·보수적 정면 투영 조건은 유지한다. 원통 예시는 형상 중심과 root가 같은 경우다.
- 화면 제목과 부제에 `v6 개선안`, `실제 v6 환경 미반영`, `기하 예시`를 표시한다. 각도별 실제 IK/FK·팔/손 collision mesh·PhysX 수락 장면을 재현한 것으로 표시하지 않는다.

## 산출물과 보존

기존 fragment/독립 HTML과 [생성기](../../../../outputs/visualizations/build-v6-scene-examples.py), [검사기](../../../../outputs/visualizations/check-v6-scene-examples.py), [예시 자료](../../../../outputs/visualizations/goal-spawn-v6-scene-examples.json)를 개선안으로 갱신했다. 기존 v6 HTML과 생성기/검사기/자료/검사 결과는 `outputs/visualizations/v6-reference-before-direction-proposal/`에 최초1회 복사해 보존했다.

새 bank는 ±Y/±X 각각16개, 외부 손9개(−X0개), 요청 장애물0–6개를 포함한다. −X 손은 S의 Y 양쪽 모두를 포함하고, 목표 Y와 같은 쪽에 놓인 예시도 포함해 이전 Y 제한이 남지 않았음을 확인했다. +X에는 −15°/+15°, ±0.000001°/±0.0001°, 정확히0° 사례가 있다. −X에는165°/−165°와180° 인근 양쪽 사례가 있다.

## 검증·수정·미검증

- [기하 검사 결과](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-check.json): 수기로 지정한13개 경계/부호 각도에 대한 분류,64개 전체의 S/G·거리·그룹별 손 조건·보호영역·물체 간격을 확인했다. 최초 생성 시 방향 그룹 변수와 ray 벡터의 이름 충돌로 발생한 TypeError는 변수 분리 후 해결했다.
- [브라우저 결과](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-browser-check.json): 격리 프로필 Chromium headless shell의 실제320/736/1024px에서 각64×4=256회, 총768회 렌더 검사 오류0개. 방향별 예시16개 필터, 각 그룹 이전/다음 순환·무작위10회, 상태 복원 시 방향/번호 동기화, 선택 sector, −X 창의 실제 SVG X 경계/Y 전체 폭/외부 창 제외를 확인했다. SVG 유한값·라벨 경계·S/G/H 라벨 겹침·가로 넘침·컨트롤 경계도 검사했다.
- 최초 −X 모바일 screenshot에서 S/G 라벨과 하단 설명이 겹쳤다. 목표가 위/아래 어느 쪽인지에 따라 S/G 라벨을 바깥쪽으로 분리하고 하단 설명의 행 간격을 분리했다. 재검사768회 오류0개 후 [−X 데스크톱](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-negative-x.png), [−X 모바일](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-negative-x-mobile.png), [ +X](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-positive-x.png), [다크 테마](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-dark.png) 등을 직접 열어 확인했다.
- [현재 소스 기준 해시](../../../../outputs/visualizations/goal-spawn-v6-direction-proposal-source-hashes.json)의 Python594개는 작업 전후 동일하다. 실제 EnvCfg/runtime/Event/Manager/제어/관측/보상/PPO/학습 로그 변경은0개다. native reset·IK·물리·학습은 실행하지 않았다.
- 변경 Markdown2개의 수식/내부·외부 링크 검사(오류0개) 및 workspace·문서 저장소 `git diff --check`를 통과했다. 실제 환경 계약은 바꾸지 않았으므로 활성 환경 안내와 기존 환경 계약을 개선안으로 덮어쓰지 않는다.

workspace root 재생성/검사 명령은 다음과 같다. 생성기의 renderer와 검사기의 headless shell 경로는 현재 PC 기준이다.

```bash
python outputs/visualizations/build-v6-scene-examples.py
python outputs/visualizations/check-v6-scene-examples.py
```

## 후속: GOAL의 외접원 경계만 적용, 거리5–15cm 유지

사용자는 GOAL 위치 제한을 문의하고 외접원이 선반을 벗어나지 않는 한 허용하고 싶다고 요청했다. 비동기 질문에 **5–15cm는 유지하고 외접원 경계 조건만 적용**이라고 답했다. 대상은 목표에 놓인 타겟 외접원이며 실제 장애물 배치 규칙 변경이나 실제 v6 수정으로 확대하지 않았다.

실제 `GoalSpawnV6Layout.workspace_bounds`와 HTML 목표 clip은 이미 타겟 R 기준 X 절댓값+R≤.2m, Y 절댓값+R≤.5m이고, 별도4cm/inset 여유가 없었다. 그러나 예시 생성기에는 `max(abs(q.y)+handHalfY+.003 for q in (S,G,H))≤.5`라는 추가 필터가 있었다. 이 식은 설명용 손 외피를 G로 평행이동했을 때의 Y 여유를 GOAL 수락 조건에도 적용하여, 작은 타겟의 외접원이 안전한 일부 목표를 예시에서 배제했다.

사용자의 조건에 맞춰 이 필터를 초기 S/H에만 유지하고 G를 제외했다. GOAL 자체의 위치 조건은 거리5–15cm와 타겟 외접원 선반 내부만 사용한다. 앞서 정한4방향 분류와 핸드 시작 조건, 초기 손 통로·간격, 장애물 배치 조건은 유지한다. 선택 방향은 전체360°의 분류이며 추가 누락 방향은 없다.

이 변경은 손을 G까지 옮겼을 때 선반과 충돌해도 된다는 실제 환경 계약이 아니다. GOAL 후보의 허용 범위와 최종 손/팔 이동·IK/물리 가능성을 구분한다. 실제 v6 reset은 손의 이동 외피–선반 검사를 별도로 수행하므로, 목표 후보가 허용돼도 최종 장면이 재탐색될 수 있다. 현재 개선안은 native IK/FK/PhysX로 검증하지 않았고 화면에도 손 이동·IK가 별도 미검증임을 표시한다.

각 방향의 첫 예시를 외접원이 해당 선반 경계에 정확히 닿는 장면으로 바꿨다. 원통1배/R=5.656854cm의 +Y/−Y 첫 목표 중심은 각각 Y=±44.343146cm이며, 기존 손-at-G 필터에서는 제외됐지만 외접원 경계와5–15cm 거리를 만족한다. +X/−X 첫 목표는 X=±14.343146cm에서 경계에 닿는다. 나머지 예시에는 작은±Y 성분·정확한0·±15°/±165° 경계 사례를 유지했다.

- 부제에 `GOAL: 거리5–15cm + 타겟 외접원 선반 내부 · 추가 여유0`을 표시하고, 각 방향01번에 `경계 접함` 표시를 추가했다. 목표 단계는 외접원과 선반 사이의 최소 간격mm를 표시한다.
- 보호영역의 선반 밖 부분은 후보 장애물을 검사하는 영역이 아니므로 그림에서는 선반 사각형으로 clip했다. 실제 거리식과 장애물 수락 규칙은 변경하지 않았다.
- [기하 결과](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-check.json)에 경계 접촉4개와 옛 G 손 Y필터 제거를 기록했다.64개 모두 거리·외접원 경계와 기존 방향별 손 시작/장애물 기하 검사를 통과했다.
- [브라우저 결과](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-browser-check.json)는320/736/1024px의64×4단계(총768회) 모두 오류0개다. 실제 SVG GOAL clip의 위치·크기를 R만으로 독립 계산해 비교하고 경계 접촉4개도 확인했다. [데스크톱](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-desktop.png)과 [모바일](../../../../outputs/visualizations/goal-spawn-v6-scene-examples-mobile.png)을 직접 열어 목표 외접원 접촉과 표기를 확인했다.
- 변경 전4방향 HTML/생성기/검사기/자료는 `outputs/visualizations/v6-direction-proposal-before-goal-boundary/`에 보존했다. [새 기준 SHA](../../../../outputs/visualizations/goal-spawn-v6-goal-boundary-source-hashes.json)의 활성 패키지 Python594개는 작업 전후 동일하다. 사용자 `docs/SSH.md`, 최적화 스크립트와 문서 작업트리는 보존했다.
- 환경·학습 코드/로그 변경과 native 시뮬레이션 실행은0개다. 변경 Markdown 수식·내부/외부 링크(오류0개) 및 workspace/문서 저장소 `git diff --check`를 통과했다.
