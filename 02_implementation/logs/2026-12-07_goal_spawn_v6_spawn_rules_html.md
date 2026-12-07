# GoalSpawn-v6 단계별 스폰 규칙 HTML

[환경 계약](../environments/PROF_FINAL_GOAL_SPAWN_V6_ENVIRONMENT.md) · [현재 인계](../../01_plan/00_HANDOFF_BRIEF.md) · [완성 HTML](../../../../outputs/visualizations/goal-spawn-v6-rules.html)

## 요청·변경 의도

사용자는 이전 v4/v5 계열에서 사용한 HTML 방식을 참고해 이번 v6의 **스폰 구현 규칙**을 보여 달라고 요청했다. 기존 계획 HTML과 native32개 중심점 미리보기만으로는 손·장애물 검사와 생성 순서를 살펴보기 어려웠다. 이전 [Revision 4단계 HTML](../../../../outputs/visualizations/revision-ik-v3-1-spawn-view.html)의 S → G → H → 장애물 UI와 SVG 표현을 재사용했다.

기존 자료는 시각화용 yaw·장애물 재배치가 섞여 있으므로 이번에는 현재 v6를 직접 reset하여 전체 물리 OBB·손 충돌 AABB·검사 외피·장애물을 새로 추출했다. 새 HTML에서 위치와 yaw를 다시 추첨하지 않는다. 이전 HTML·자료·환경 코드는 보존했다.

## 구현 대조

- S 중심은 X ±(20cm−R), **Y ±35cm 고정**이다. cooked XY 반크기의 대각선 R을 사용하며 물체 root offset을 회전시켜 중심으로 변환한다.
- G 중심 X는 S와 같고 Y는 ±min(50cm−회전 OBB 반폭−4cm, 50cm−R)이다. 시작 Y 제한을 목표에 복사하지 않는다. 현재 표본별 수치를 별도 카드에 표시한다.
- yaw·S 후보 추출, 가능한 방향 → 방향별 거리의 목표5–15cm 추출을 설명한다. 초록 띠는 가능 영역이며 면적 균등 분포를 뜻하지 않는다.
- 내부/외부 손 후보 창과 실제 수락된 손 전체를 구분한다. 반대 Y방향·3mm 간격·IK/자가 충돌/선반/통로 검사, 최초 외부20%와 내부 실패 후 외부 fallback, 공유 인증 자세의 현재 장면 재검사를 명시한다.
- 장애물 전체 원 r은 선반 안, 작은 원0.5r은 이동 보호영역 밖이어야 한다. 타겟 캡슐·세 손 원판의 삼각형 외피·팔 AABB의 둥근3mm 확장을 실제 수식과 같이 표시한다. 물체 간 전체 배치 반경 분리와 가시성 조건을 설명한다.
- 경계용 타겟 외접원 R과 타겟 캡슐용 기존 배치 반경+1cm를 구분한다. 주황 영역을 정책 궤적으로 설명하지 않는다.
- 장애물 요청 수를 줄여 수락하거나 이전 장면을 재생하지 않는 현재 재시도 규칙을 반영한다.

## 산출물·재생성

workspace root에서 실행한다. 첫 명령은 Isaac Lab 환경과 기존 원격 자산 접근이 필요하다. task의 물리/스폰 설정은 그대로 두고 환경 수128·seed26120716·출력 로그 경로만 지정한다.

```powershell
python outputs/visualizations/capture-spawn-v6-rules.py --headless
python outputs/visualizations/build-spawn-v6-rules.py
node outputs/visualizations/check-spawn-v6-rules.cjs
```

- [추출 스크립트](../../../../outputs/visualizations/capture-spawn-v6-rules.py), [배치 자료](../../../../outputs/visualizations/spawn-v6-rules-data.json), [보존 해시](../../../../outputs/visualizations/spawn-v6-rules-audit.json)
- [HTML 생성기](../../../../outputs/visualizations/build-spawn-v6-rules.py), [브라우저 확인 스크립트](../../../../outputs/visualizations/check-spawn-v6-rules.cjs), [화면 검사 결과](../../../../outputs/visualizations/spawn-v6-rules-browser-check.json)
- [전체 화면](../../../../output/playwright/spawn-v6-stage-4.png), [모바일 화면](../../../../output/playwright/spawn-v6-mobile.png)

브라우저 확인 스크립트는 현재 PC에 설치된 Playwright 절대 경로를 사용한다. 다른 PC에서는 해당 모듈 경로를 바꿔야 하며, 완성 HTML 자체는 외부 라이브러리·서버 없이 열린다.

## 검증 결과·영향

2026-12-07 Windows11/RTX4070/Isaac Sim5.1의 실제 v6 reset128개, 타겟8종을 추출했다. 외부 손47/128, 요청/배치 장애물371/371, G 중심이 ±35cm 밖인 표본10개다. 손 전체 Y 간격 최솟값은3.1099mm로3mm 이상이다.

추출 시 실제 시뮬레이션 중심과 수락된 명령의 중심을2e-5m 허용오차로 대조했다. S/G 외접원 경계, 고정 S Y, 거리5–15cm, 전체 요청 수, 장애물 선반 경계와0.5r 보호영역, 물체 간 분리, 타겟 가시성, 손 전체 반대편 간격을 검사했다. 생성기는 OBB 모서리에서 R을 독립 재계산하고 S/G 범위를 대조했으며, 선분·삼각형·사각형 거리로 SVG 보호영역을 독립 계산해371개 장애물의 native 거리와2e-5m 이내 일치를 확인했다.

Playwright로128개 표본의 SVG 유효성,4단계 전환, 이전/다음 버튼, 고정 Y 표시,390/768/1280px 가로 넘침 없음, 페이지 오류0개를 확인했다. 데스크톱 전체 단계와 모바일·다크 모드 스크린샷을 저장했고 데스크톱 전체/모바일 이미지를 직접 확인했다.

활성 패키지 Python590개 파일과 이전 참고 HTML의 SHA256이 추출 전후 동일하다. 환경 구현·학습 로그는 변경하지 않았다. 개발 로그와 환경/인계 문서에 새 링크를 추가했다. 장기 학습·정책 조작 성능은 이번 HTML 작업에서 평가하지 않았다.

변경 Markdown3개의 수식 검사와 외부 workspace 링크 검사(내부328/외부28, 오류0개), workspace 및 문서 저장소의 `git diff --check`를 통과했다. CRLF 변환 안내는 기존 작업트리의 줄바꿈 경고이며 검사 오류는 아니다.

## 후속: Reaching 반경 원

사용자의 추가 요청에 따라 같은 HTML의4단계 모두에 청록 점선 Reaching 원과 범례를 추가했다. `ProfFinalEnvCfg.reach_near_radius=.10`을 v6가 상속하며, runtime은 `_obb_live_pos_w`와 실제 EEF 사이의3D 거리를 `ProfRevisionState`에 전달한다. 따라서 전체 물리 중심 S에 임의로 원을 붙이는 대신 실제 보상용 clean OBB 중심 Cᵣ을 native reset에서 추가 추출했다. 이 중심은 초기 정면 관측에 따른 OBB 중심이며 noisy 정책 관측 중심이나 전체 물리 중심과 구분한다.

추출 자료에 `reach_near_radius_m`, 장면별 `reach_center`, `reach_eef`, `reach_distance`를 추가하고 같은seed로128개를 다시 추출했다. 요청371개·외부47개·G 시작 Y 초과10개 등 집계는 동일했다. 3D 거리를 실제 state와2e-5m 이내로 대조하고 생성기에서도 독립 재계산했다. 그림은 반경10cm 구의 XY 투영이며 높이 차이가 있으면 원 내부만으로3D 거리 조건을 판정할 수 없다는 설명을 추가했다. 보상은 max(d−10cm,0)의 감소량 기준이다.

128개 표본의 SVG 원 중심·스케일·반경10cm를 확인했고4단계 모두 원이 존재함을 확인했다. 표본 변경 후 ResizeObserver 갱신을 기다려 화면 크기와 SVG 좌표를 비교한다. 기존 화면 검사와 기하 검사를 통과했으며①단계 스크린샷을 직접 확인했다. Python590개와 이전 참고 HTML의 해시도 다시 보존됐다. 환경 코드는 수정하지 않았다.

## 후속: G 중심 제한 제거안 — HTML만 반영

사용자는 G 중심 범위를 없애고 장애물처럼 선반 밖으로 나가지 않는 조건만 적용하되, **실제 v6 환경은 추후 수정**하라고 지시했다. 이에 완성 HTML과 재생성·화면 확인 도구만 갱신했다. 실제 환경 계약과 스폰 코드는 기존 상태다.

화면에서 G 중심 사각형을 제거하고 기존 Y 여유4cm를 삭제했다. G 후보의 경계는 목표 물체 외접원 전체의 선반 내부 조건, 즉 X 절댓값+R ≤20cm 및 Y 절댓값+R ≤50cm만 사용한다. 별도 추가 여유는0이다. 초록5–15cm 후보 띠의 clip 계산도 이 조건으로 바꿨으며 문구만 수정한 것이 아니다. 목표 경계 카드·범례·단계 설명과 제목/하단에 HTML 변경안·v6 미반영을 표시했다. S Y ±35cm와 Reaching10cm는 보존했다.

기준 v6의128개 S/G/H·yaw·장애물과 원시 JSON은 유지했다. 기존 G는 모두 새 조건도 만족한다. HTML에만 파생한 `goal_boundary_bounds`와 `goal_rule_preview.implemented_in_v6=false`를 추가했으며, 원시 `goal_bounds`는 기준 v6 기록으로 보존했다. 확장 구간에서 새 G와 손/장애물을 다시 생성한 것으로 표시하지 않는다. 새로운 목표 경계에 따른 물리/IK 검증은 아직 수행하지 않았다.

생성기의 기존 기하 검증을 통과했다. Playwright128개 표본에서 G 중심 테두리 제거, 새로운 clip의 위치·가로/세로가 외접원 경계식과 일치, 시작 Y 고정 및 Reaching 원 보존을 확인했다.4단계·이전/다음·390/768/1280px·오류0개 검사를 통과했고②단계 화면을 직접 확인했다. 추출을 다시 실행하거나 환경 파일·학습 로그를 변경하지 않았다.
