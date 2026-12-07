# GoalSpawn-v6 계획·미리보기 작성 기록

**최신 정정: 방향 영향 완화 구간은 3→1cm, 시작 S 중심 Y만 ±35cm 고정, 목표 G의 Y는 기존 범위 유지다. 아래 최초 작성 당시의 4→2cm·S/G 공통 영역 기록은 이력이며 현재 기준은 문서 끝의 후속 정정을 따른다.**

[개발 명세](../../01_plan/2026-12-07_GOAL_SPAWN_V6_SPEC.md) · [현재 인계](../../01_plan/00_HANDOFF_BRIEF.md)

## 요청·기준·보존 범위

2026-12-07 사용자 요청은 현재 spawn v5를 개선할 v6의 **계획을 먼저** 만들고 과거 방식의 HTML, sweeping 각도 계수 그래프, 개발 명세를 작성하는 것이다. 환경 구현·등록·학습은 이번 단계에서 하지 않는다.

작업 시작 HEAD: workspace `64920197027109684fcdf59de2312f292e5ff919`, 독립 문서 저장소 `ab480906b605d9ac02501572af0ba15b7af9e908`. 기존 workspace에는 영상 파일 삭제·격자 실행기/테스트 등의 사용자 변경이 있고 문서 저장소에도 인계·활성 환경 및 여러 로그 변경이 있었다. 이를 되돌리거나 정리하지 않았다. 서브모듈 HEAD·학습 로그·기존 HTML은 변경하지 않았다.

## 확인과 변경 전후

실제 `ProfFinalGoalSpawnV5EnvCfg`와 `RevisionRandomYawSpawnLayout`을 확인했다. v5 S/G는 동일 영역, 현재 yaw OBB 반폭에 edge 2cm + workspace inset 2cm를 더한다. v5 extra start inset은 이미 0이다. 단순히 extra inset을 0으로 바꿔서는 요청한 확대가 생기지 않는다.

`ProfRevisionPrecisionState.finish` 및 runtime state 생성을 확인했다. 6→3cm는 힘 크기 기준이 아닌 남은 거리 기준의 smoothstep 방향 영향도이며 현재 각도 정렬은 3D force norm으로 나눈 XY 내적이다. force norm·접촉 gate·거리 민감도·weight를 유지하면서 fade 4→2cm, clipped cosine 지수 8을 제안했다. 지수는 사용자 확정값이 아니다.

| 산출물 | 변경 전 | 변경 후·의도 |
| --- | --- | --- |
| 개발 명세 | v6 계획 없음 | X/외접원/Y 교집합 수식, 각도·거리 수식, 역할별 구현 위치, 부모 보존·인수 기준 |
| HTML | 과거 Revision 기반 미리보기만 존재 | 별도 `outputs/visualizations/spawn-v6-plan/index.html`, 128개 기하 S/G 및 조절 가능한 계수 비교 |
| 그래프/수치 | v6 자료 없음 | 3패널 PNG/SVG와 각도별 CSV |
| 재현·검증 | 해당 없음 | Python 생성기/별도 template, preview-data와 verification JSON |
| 환경 소스 | 현재 v5 및 기존 환경 | 변경 없음, v6 미등록 |

외접원은 cooked XY OBB 반대각선이고 기존 타겟 radius 특례와 구분한다. Y 기존 영역을 넓히지 않고 원 내부 조건과 교집합을 취한다. X 확대가 항상 성립하지 않는 긴 물체 자세는 명세/HTML에 명시했다.

## 실제 검증과 최종 대조

`python outputs/visualizations/build-spawn-v6-plan.py` 실행 통과:

- 기존 시각화 입력 hash `785d0204c7ed70942f4bbb7dc41ed10c6e8923fe4032abb9cd3fc6456f685879`, seed 26120706.
- 과거 캡처 128개 크기/8종에서 새 S/G 기하 생성. 시작·목표 각각 외접원 선반 내부, Y 기존 영역 유지, 이동 거리5–15cm 확인.
- 128개 크기 × yaw360개 = 46,080개 경계 검사 통과. X가 v5보다 축소되는 자세118개를 별도 집계(실제 발생 확률 아님).
- 방향 영향 α(2/3/4cm)=0/0.5/1, p=8의 A(0/45/90/180°)=1/0.0625/0/0, 각도에 따른 단조 감소 확인.
- 활성 패키지 아래 `.py/.toml/.md` 592파일 SHA-256이 생성 전후 동일. 이 비교는 실제 소스 불변 확인이며 전체 resolved 설정 검증을 실행한 것으로 해석하지 않는다.

새 환경을 구현하지 않았으므로 부모/자식 resolved 계약 대조는 향후 인수 기준으로만 작성했다. 실제 IK·장애물 pack·접촉/가림·PhysX·reset/step·PPO·훈련·성공률은 미실행이다. HTML은 이를 명확히 표시하며 새 손·장애물 결과를 꾸며 넣지 않는다.

## 후속 — 화면·문서 검사

로컬에 이미 설치된 Playwright 패키지로 Chromium headless를 실행했다. HTML 첫 표본(kind5, OBB9.69×4.72cm/r5.39cm/이동10cm) 렌더링과 다음 표본 전환을 확인했다. p=12·거리3cm·각도45°로 조작 시 v5 K=100%, v6 K=50.8%로 바뀌었다. 브라우저 pageerror 0, 390px 모바일 가로 넘침 없음. 1280px 데스크톱/390px 모바일의 전체 스크린샷과 별도 PNG 그래프를 열어 배치·표·축·곡선을 육안 확인했다. 스크린샷은 workspace `output/playwright/spawn-v6-desktop.png`, `spawn-v6-mobile.png`다.

CLI 첫 시도는 npm registry 접근 제한으로 실패했고, 캐시된 CLI는 workspace 밖 daemon 경로 쓰기 제한으로 실행되지 않았다. 설치·권한 확대 없이 기존 로컬 Playwright API로 검사했다. 환경 검증 실패가 아니라 브라우저 검사 도구의 실행 경로 문제였으며 최종 화면 검사는 통과했다.

문서 저장소에서 수행:

```powershell
python 00_guidelines/scripts/check_markdown_math.py 01_plan/2026-12-07_GOAL_SPAWN_V6_SPEC.md 02_implementation/logs/2026-12-07_goal_spawn_v6_plan.md 01_plan/00_HANDOFF_BRIEF.md
python 00_guidelines/scripts/check_document_links.py --check-external 01_plan/2026-12-07_GOAL_SPAWN_V6_SPEC.md 02_implementation/logs/2026-12-07_goal_spawn_v6_plan.md 01_plan/00_HANDOFF_BRIEF.md
python 00_guidelines/scripts/check_document_links.py
git diff --check
```

수식 검사3파일 통과, 변경 문서 링크 오류0(외부workspace 링크21개 포함), 전체769 Markdown 및 데이터셋 링크 검사 오류0. 문서 저장소와 workspace 산출물 대상 diff whitespace 검사 통과. 기존 사용자 변경의 CRLF 안내는 오류가 아니다. 환경 소스·학습 로그 수정 없이 요청한 계획 산출물을 별도 경로에 추가했다.

## 후속 — 사용자 정정: 방향 완화 3→1cm

사용자가 완화 구간을 3→1로 정정했다. 이전 계획의 outer4cm/inner2cm를 **outer3cm/inner1cm**로 교체했다. smoothstep 식은 `t=clip((d-.01)/.02,0,1)`이다. 1cm 이하 방향 무시, 2cm 영향도0.5, 3cm 이상 영향도1이다. 성공 반경3cm, 각도 지수8 제안, 위치 경계와 나머지 계약은 유지한다.

생성기·HTML template·개발 명세·인계 요약을 갱신하고 HTML/PNG/SVG/CSV/검증 JSON을 재생성했다. CSV는 v6 거리1/2/3cm 열로 교체했다. 46,080 기하 검사 및 592 소스 hash 보존 재확인 통과. Chromium에서 90°와 거리1/2/3cm를 조작하여 v6 K=100%/50%/0% 표시를 확인했다. 최초 4→2cm 결과를 설명한 기존 로그·스크린샷은 당시 이력으로 남긴다. 환경 소스·등록·학습은 변경하지 않았다.

## 후속 — HTML 표시 잔존값 수정

사용자 재확인 요청으로 HTML을 다시 읽어 계산은 3→1cm이지만 제목·수식·설명에 4→2cm/inner2cm가 남은 것을 확인했다. 앞선 PowerShell 경유 Python 문자열 치환에서 비ASCII 문구 교체가 적용되지 않았는데 계산값만 검사한 것이 원인이다. `apply_patch`로 template의 제목·수식·1cm 이하 설명을 수정하고 명세의 표·요약과 인계 문구도 대조 수정했다. 생성기에 표시 구간·수식 일치 assertion을 추가해 HTML을 재생성했다. 기존 기록의 ‘모두 갱신’은 이 후속 수정으로 바로잡는다.

사용자의 ‘HTML 계산도 6인지’ 질문에 대응해 v5 비교 곡선6→3cm와 v6 실제 계산3→1cm를 제목·범례에 각각 명시했다. 별도 거리 민감도6cm도 방향 완화와 다름을 표시했다. 동일 내용의 새 파일 `outputs/visualizations/spawn-v6-plan/spawn-v6-3-to-1cm.html`을 추가해 기존 열린 파일과 구분했다. 새 파일을 Chromium에서 열어 현재 v6 inner=.01/outer=.03 표시와 90°·거리1/2/3cm의 K=100/50/0%를 assertion으로 확인했고 pageerror는 없었다. 새 스크린샷은 `output/playwright/spawn-v6-3-to-1cm.png`다. 수식·외부 링크·diff 검사도 통과했다.

## 후속 — 시작 Y 한도 고정, 목표 영역 유지

사용자가 Y 제한의 목적을 손 진입 공간 확보라고 정정했다. 좌우 프레임 바로 옆에서 시작하면 반대쪽에서 물체를 밀기 위해 접근하는 손이 프레임에 충돌할 수 있으므로, 물체 크기/yaw에 따라 시작 중심 Y 한도가 움직이면 안 된다. 후속 질문에 **‘S만 ±35cm, G는 기존 범위 유지’**를 명시했다.

이전 시작 Y 식 `min(.46-hy,.5-r)`을 `.35` 고정으로 교체했다. 목표 Y는 이전 식을 그대로 유지했다. X의 외접원 경계, 목표 거리5–15cm, 방향 완화3→1cm 및 각도 지수8 제안은 그대로다. 원점 offset은 중심 기준 고정값을 root 경계로 옮길 때 보정한다. 손·장애물 영역 자체를 ±35cm로 바꾸지 않는다.

HTML은 S 실선/G 점선 영역과 개별 한도 표를 표시하고 시작 전용 좌우15cm 중심 금지 띠를 음영으로 표시한다. 표본1은 시작 +Y 경계/외접원 +X 접선, 표본2는 시작35cm·목표38.47cm를 보여준다. ‘15cm’는 중심부터 프레임까지 거리이며 손 전체의 충돌 방지 보장으로 표기하지 않는다. 실제 IK/손·프레임 clearance는 미검증이다.

개발 명세·인계·생성기/template·128개 preview 데이터·기존 HTML 두 경로를 갱신하고 `outputs/visualizations/spawn-v6-plan/spawn-v6-fixed-y.html`을 추가했다. 명세에는 시작과 목표 경계를 분리하여 `sample_commands`에서 목표 고유 경계를 사용해야 한다고 기록했다. 기존 `workspace_bounds` override만으로 두 영역이 분리되는 것처럼 쓰던 구현 계획을 수정했다.

실제 검사:

- 생성기46,080개 yaw 기하 검사, S 고정35cm/외접원/기존4cm 표면 여유 검사 통과. G의 기존 Y/외접원 검사 통과. 128개 중9개 G가 시작 전용35cm 한도 밖에 있어 목표까지 잘못 제한하지 않음을 확인했다.
- 기존 패키지592개 소스 hash 불변. 환경 코드/등록/학습 로그 변경 없음.
- Chromium에서 표본1/2/51/128의 시작 Y 표시가 모두 ±35.00cm이며, G는 각각42.63/38.47/39.25/39.39cm로 원래 가변 경계를 유지함을 확인했다. pageerror0, 모바일390px 가로 넘침 없음. 데스크톱 전체 화면을 열어 경계·음영·표·목표 예시를 확인했다.
- 스크린샷: `output/playwright/spawn-v6-fixed-y-desktop.png`, `spawn-v6-fixed-y-mobile.png`. 첫 UI assertion 시 셸 비ASCII 인코딩으로 기대 문자열의 ±가 ?로 변해 실패했으며, 기대 문자열을 Unicode escape로 바꿔 화면 실제값과 일치함을 확인했다.
- 변경 Markdown 수식3파일·외부workspace 링크·문서 저장소 diff 검사 통과. 실제 reset/물리/학습은 미실행이다.
