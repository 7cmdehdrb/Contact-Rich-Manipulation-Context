# Final-v0 초기화 규칙 HTML — 2026-12-09

## 요청과 범위

사용자는 기존 v6 초기화 설명과 비슷한 느낌으로 v0 설명 HTML을 요청했다. 직전 대화에서 지칭한 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-v0`를 대상으로 했다. 환경 생성·수정 요청이 아니라 설명 산출물 추가다.

작업 기준 workspace HEAD는 `a799b9c68f89d4c90dea793a99fb6918d84deae3`, 문서 저장소 HEAD는 `91583d72ebebfedfaff4d520621de6940a223e58`이다. 시작부터 존재한 IsaacLab·docs/SSH.md·인계·기타 로그·영상 변경을 보존했다. 환경 소스·자산·학습 로그는 수정하지 않았다.

## 산출물과 출처

- [설명 HTML](../../../../outputs/visualizations/prof-final-v0-spawn-rules.html): S → G → H → 장애물 네 단계, 128개 참조 표본 선택, 규칙 설명, 원시 자료와 v6 비교 링크.
- [빌드기](../../../../outputs/visualizations/build-prof-final-v0-spawn.py): 기존 원본 Revision HTML의 표시 구성을 재사용하고 Final-v0의 규칙과 출처를 명시한다.
- [표시 자료](../../../../outputs/visualizations/prof-final-v0-spawn-data.json): `provenance.mode=shared_generator_reference`, 원래 task·파일·SHA256 및 원본 검증 기록을 보존한다.
- [추출기](../../../../outputs/visualizations/capture-prof-final-v0-spawn.py): 추후 자산 서버가 정상일 때 v0 자체 reset을 추출할 수 있다.

새 v0 자체 표본을 추출하려고 Isaac Lab conda 환경에서 실행했다. 최초 제한 실행에서는 사용자 캐시 접근 오류가 있었고, 캐시 접근을 허용한 재실행에서는 선반 USD 서버 `omniverse://192.168.0.13/Library/Shelf/Arena/Collected_speedrack_shape/speedrack_shape.usd` 응답 대기로 진행되지 않았다. 해당 실행은 중단했다. 새 v0 reset 성공이나 GPU 물리 검증을 주장하지 않는다.

대신 [기존 Revision IK-v3-1 자료](../../../../outputs/visualizations/revision-spawn-data.json)의 실제 reset 128개(seed 261206)를 참조 예시로 사용했다. 원본 S/G/H·장애물·손 reservation 좌표를 변경하지 않았다. 페이지 상단과 하단에 **Final-v0에서 새로 추출한 표본이 아님**을 명시했다. 물리 생성 규칙을 공유한다는 근거는 현재 `ProfFinalEventsCfg`의 부모 이벤트 설정, `prof_final.reset_scene` → `prof_revision.reset_scene` 호출, `initialize_short_geometry` → `ProfRevisionShortLayout` 및 결합 손 배치 경로다. 기존 [Final 검증 자료](../../../../outputs/prof_final_validation/main/result.json)의 설정 대조도 보조 근거로 확인했다. Final-v0는 지각 OBB 생성 방식이 다르므로 참조 장면을 v0 정책 관측이나 v0 최종 수락 분포로 취급하지 않는다.

## 코드 대조와 표시 규칙

확인한 실제 파일은 `envs/prof_final_envs.py`, `mdp/events/prof_final.py`, `mdp/events/prof_revision.py`, `mdp/event_functions/prof_final.py`, `mdp/event_functions/prof_revision.py`, `mdp/common/prof_revision_layout.py`, `mdp/common/prof_revision_initial_pose.py`이다.

| 항목 | Final-v0 설명에 반영한 내용 |
| --- | --- |
| 타겟 | 8종·크기 배율 0.9–1.5·물리 yaw −90° 고정 |
| S/G 경계 | 선반 X ±20cm/Y ±50cm, 실제 물체 형상·edge 2cm·workspace inset 2cm 반영; S에는 각 변 추가 6cm |
| 목표 거리 | 5–10cm; 가능한 방향을 먼저 추출한 후 ray 경계까지의 거리에서 추출 |
| 손 | 내부 후보 X 약 ±20cm/Y ±45cm, 목표 Y 반대쪽; 외부 X 28–30cm/Y 상대 10–18cm; 창 양끝 1mm 여유 |
| 손 검사 | 손 전체 3mm Y 간격·IK·자가/초기 충돌·이동 외피; 최초 외부 20%와 최종 수락 비율 구분 |
| 장애물 | 0–6개; 타겟 캡슐·세 손 원판의 H/S/G 이동 삼각형·활성 팔 AABB 보호 |
| v6와 차이 | v6의 yaw 랜덤화·시작 Y ±35cm·목표 외접원 경계·장애물 보호 반경 0.5r 규칙 미적용 |
| 표시점 | 물리 OBB 중심 S/G와 정책의 초기 지각 OBB 대표점을 구분 |

기존 화면에서 팔 AABB의 3mm 확대를 직사각형 확장으로 그리던 부분은 원본 유클리드 거리 조건과 맞도록 모서리가 둥근 확장으로 표시했다. 외부 손 전체가 잘리지 않도록 도면 범위는 표본의 실제 손 AABB에 맞췄다. 기존 HTML 파일은 덮어쓰지 않았다.

## 검증과 재현

```powershell
python outputs/visualizations/build-prof-final-v0-spawn.py --reference
node outputs/visualizations/check-prof-final-v0-spawn.cjs
```

Playwright CLI의 오프라인 패키지는 캐시되어 있지 않아 기존 설치된 Playwright 런타임으로 검사했다. [검사 결과](../../../../outputs/visualizations/prof-final-v0-spawn-browser-check.json): 128표본 × 4단계=512개 렌더, JS 오류 0, NaN/undefined/Infinity 없음, 단계 상태 정상, 1280/390/320px 가로 넘침 없음. [데스크톱](../../../../outputs/visualizations/prof-final-v0-spawn-desktop.png)과 [모바일](../../../../outputs/visualizations/prof-final-v0-spawn-mobile.png)을 저장하고 직접 열어 확인했다.

[기하 자료 검사](../../../../outputs/visualizations/prof-final-v0-spawn-geometry-check.json)도 통과했다. 참조 원본 SHA256와 128개 장면 좌표가 동일하며, 8종 포함·요청/실제 장애물 수 일치·0–6개·S/G 경계·추가 inset 6cm·목표거리 5–10cm를 확인했다. 실제 참조 목표거리 범위는 5.0174–9.9856cm다.

최종 대조: 추가 파일은 설명·자료·재생성/검사 도구와 본 기록뿐이다. 활성 환경의 Gym 등록·설정·runtime·MDP·PPO에 diff가 없으며 기존 버전·기존 HTML·`logs/rsl_rl`을 보존했다. 문서 수식 검사 1파일 통과, 링크 오류 0, 양 저장소 diff 공백 검사 통과. 새 v0 native reset·정책 rollout·학습·성공률 검증은 수행하지 못했다.

## 후속 — 선반·손 초기 위치 캡처 4장

사용자가 HTML의 선반과 손 초기 위치 부분만 동일한 크기로 약 4장 캡처하도록 요청했다. 기존 HTML의 ③ 손 H 단계에서 표본 1(Push/외부), 2(Left/내부), 3(Right/내부), 10(Pull/외부)을 선택했다. 설명·버튼·장애물은 제외하고 S/G/H와 후보 영역이 있는 도면만 저장했다.

[캡처 실행기](../../../../output/playwright/capture-v0-hand-starts.cjs)와 [파일·출처 목록](../../../../output/playwright/v0-hand-starts/manifest.json)을 추가했다. PNG 4장은 모두 1200×800px, 고정 물리 범위 X −25~55cm/Y −60~60cm다. 선반의 이미지 좌표는 모든 장에서 x=100/y=50, 폭=1000/높이=400px임을 브라우저에서 검사했다. 이미지 크기·선반 테두리 픽셀을 확인하고 캡처를 열어 검토했다. 원본 HTML·환경 소스는 수정하지 않았다. 참조 표본 출처와 새 v0 reset 미실행 한계는 그대로 적용된다.

사용자의 추가 2장 요청에 따라 같은 실행기에 `--additional` 경로를 추가했다. 기존 4개 PNG를 보존하고 표본 13(Pull/내부), 6(Right/외부)을 각각 05·06번으로 추가했다. 크기·배율·물리 crop·③ 손 단계는 동일하다. 선반 좌표 검사를 통과했고 두 이미지를 직접 열어 확인했다. manifest는 기존 4개 항목을 유지한 채 총 6개로 확장했다. 환경과 HTML에는 변경이 없다.

## 후속 — 장애물 포함 3열 × 2행 병합

사용자가 같은 6개 이미지에 장애물을 포함하고 가로가 긴 3×2 이미지로 병합하도록 요청했다. 캡처 실행기에 `--obstacles` 경로를 추가해 동일 표본 순서(1/2/3/10/13/6)로 ④ 장애물·전체 단계를 새로 촬영했다. 기존 개별 이미지는 보존했다.

[병합 PNG](../../../../output/playwright/v0-hand-starts-obstacles/v0-six-scenes-obstacles-3x2.png)는 3600×1600px, 각 칸 1200×800px이며 배율·crop·선반 위치를 동일하게 유지했다. [장애물 포함 manifest](../../../../output/playwright/v0-hand-starts-obstacles/manifest.json)에 표본과 출처를 기록했다. 각 장의 원래 장애물 수는 4/4/1/6/0/2개다. 표본 13은 원래 0개라 새 장애물을 만들지 않았다. 주황 보호영역과 초록 장애물 OBB·배치 반경을 HTML 그대로 포함했다.

재현 명령은 `node output/playwright/capture-v0-hand-starts.cjs --obstacles`다. 병합 이미지의 6개 구역이 각 원본 PNG와 픽셀 단위로 동일함을 검사했고, 3열×2행·총 해상도와 결과 화면을 직접 확인했다. 기존 HTML·환경 코드·학습 로그는 수정하지 않았다.

## 후속 — 외부 Hand 스폰 표시만 숨김

사용자는 Hand 스폰을 축소하거나 숨기도록 요청한 뒤, 대상이 **외부 스폰**이라고 정정했다. 전체 파란 영역을 숨긴 중간 시안은 최종 결과로 사용하지 않았다. `--hide-exterior-hand` 옵션으로 외부 EEF 후보 사각형과 외부 시작 표본의 손 AABB 표시만 제거했다. 내부 후보 영역과 내부 손 AABB, 모든 H 점과 연결선, 물체·목표·장애물·주황 보호영역은 유지했다.

[수정 병합 PNG](../../../../output/playwright/v0-hand-starts-obstacles-exterior-hidden/v0-six-scenes-obstacles-3x2.png)는 기존 6표본 순서·3600×1600px·3열×2행·물리 crop을 유지한다. 재현은 `node output/playwright/capture-v0-hand-starts.cjs --obstacles --hide-exterior-hand`다. 원본의 파란 경로 3개를 확인하고, 외부 표본은 내부 후보 1개·내부 표본은 내부 후보와 실제 손 2개가 남는지 자동 검사했다. 선반 위치·크기 검사도 통과했으며 병합 이미지를 직접 열어 확인했다. 원본 HTML·환경·기존 PNG는 보존했다.

## 후속 — 흰 여백 축소·개별 6장

사용자가 외부 손을 지운 자리의 흰 여백도 최소화하고 개별 6장으로 분리하도록 요청했다. `--compact` 표시 옵션을 추가했다. 외부 시작 표본의 H 점과 H→S 연결선도 숨기고, 전체 6표본을 동일한 물리 범위 X −22~26cm/Y −52~52cm로 잘랐다. 실제 내부 손 AABB의 최대 X 23.8165cm까지 포함해 내부 손과 장애물이 잘리지 않도록 했다.

결과는 [개별 파일 목록](../../../../output/playwright/v0-six-scenes-compact/manifest.json)에 기록했다. 모두 1040×480px, 선반 x=20/y=20/폭=1000px이며 기존 배율을 유지했다. 이전 1200×800px에서 불필요한 바깥 여백을 줄였고 병합 파일은 새로 만들지 않았다. 내부 손 표시·장애물·보호영역은 유지했다. 브라우저 선반 좌표 검사를 통과하고 외부/내부 표본 이미지를 직접 열어 확인했다. 원본 HTML·환경·기존 이미지에는 변경이 없다. 재현 명령은 `node output/playwright/capture-v0-hand-starts.cjs --obstacles --hide-exterior-hand --compact`다.

## 후속 — Hand 포함 20장·1초 GIF

사용자는 Hand 쪽을 포함한 이미지 20장을 만들고 각 1초 정도의 GIF로 묶도록 요청했다. `--sequence20` 캡처 경로를 추가해 같은 HTML의 참조 표본 1–20을 ④ 장애물 단계로 저장했다. 이번 산출물은 내부/외부 후보 영역·실제 손 AABB·H 점과 연결선을 모두 복원했다. 선반과 외부 손을 포함하는 기존 1200×800px/crop X −25~55cm/Y −60~60cm를 사용하고 이전 이미지들은 보존했다.

- [20장 목록·출처](../../../../output/playwright/v0-20-scenes-hand-included/manifest.json)
- [GIF](../../../../output/playwright/v0-20-scenes-hand-included/v0-20-scenes-hand-included-1s.gif)
- [GIF 빌드기](../../../../output/playwright/build-v0-20-scenes-gif.py)
- [GIF 검증 결과](../../../../output/playwright/v0-20-scenes-hand-included/gif-verification.json)

재현은 `node output/playwright/capture-v0-hand-starts.cjs --obstacles --sequence20` 후 `python output/playwright/build-v0-20-scenes-gif.py`다. Pillow로 하나의 공통 256색 팔레트를 만든 뒤 원본 순서대로 GIF를 저장했다. 검증 결과 PNG 20개, GIF 20프레임·1200×800px·각 1000ms·총 20초·무한 반복이며 파일 크기는 1,227,039바이트다. 처음과 마지막 PNG를 열어 Hand 포함 상태와 crop을 확인했다. HTML 원본·환경·기존 PNG는 수정하지 않았다. 새 시뮬레이션 실행 없이 동일한 저장 참조 자료를 사용한다는 기존 출처 한계도 유지된다.

## 후속 — 설명용 5단계 개별 이미지

사용자는 전체 규칙을 순서대로 연결해 설명하려고 빈 선반 → 물체·목표 → 목표에 따른 핸드 → 핸드에 따른 금지영역 → 장애물의 개별 5장을 요청했다. [전용 캡처 실행기](../../../../output/playwright/capture-v0-five-rule-steps.cjs)를 추가하고 동일한 참조 표본 1을 단계적으로 표시했다. 원본 HTML의 ④ 단계를 분리해 4번에는 주황 보호영역만, 5번에는 실제 장애물까지 표시했다. 1번은 선반과 좌표 격자만 남겼다.

[5장 목록](../../../../output/playwright/v0-five-rule-steps/manifest.json)에 파일명·단계·출처를 기록했다. 모두 1040×700px, 선반 좌표 x=20/y=20/1000×400px로 고정했으며 외부 손을 포함한다. S/G/H와 손·물체 좌표는 단계 사이에 변경하지 않았다. 단계별 장애물 수 0/0/0/0/4, 파란 손 영역 수 0/0/3/3/3, 주황 보호영역 수 0/0/0/1/1을 자동 검사했다. 모든 이미지를 열어 확인했다. 주황은 기존 HTML의 보호영역이며 실제 장애물 중심 검사에는 각 장애물 반경·격자 여유가 추가되는 기존 설명이 적용된다. 새 환경 실행이나 원본 HTML 수정은 없다.

## 후속 — 선반 내부 핸드 후보 영역만 제거

사용자가 선반 안 파란 핸드 스폰 가능 구역만 삭제하도록 요청했다. 전용 캡처기에 `--hide-internal-candidate`를 추가해 3–5단계의 내부 EEF 후보 영역만 제거했다. 외부 후보 창·실제 손 AABB·H 점/연결선·보호영역·장애물은 유지했다. 기존 결과를 보존하고 [수정 5장 목록](../../../../output/playwright/v0-five-rule-steps-no-internal-zone/manifest.json)에 새 결과를 기록했다.

같은 표본·1040×700px·선반 배율과 위치를 유지했고, 파란 경로 수 0/0/2/2/2 및 기존 단계별 장애물/보호영역 수를 검사했다. 5단계 결과를 직접 열어 내부 파란 영역만 사라졌음을 확인했다. 1–2단계 내용은 동일하며 원본 HTML·환경 소스는 수정하지 않았다. 재현 명령은 `node output/playwright/capture-v0-five-rule-steps.cjs --hide-internal-candidate`다.
