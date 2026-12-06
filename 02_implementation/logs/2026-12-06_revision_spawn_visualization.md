# Revision IK-v3-1 생성 방식 시각화

2026-12-06. 사용자는 기존 GoalSpawn aligned-margin HTML과 같은 방식으로 Revision 환경의 생성 규칙을 보여 달라고 요청했다. 대상은 대화에서 비교한 `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-1`이다.

## 결과와 구현 범위

[원래 Revision 생성 방식 보기](../../../../outputs/visualizations/revision-ik-v3-1-spawn-original-5-10.html)는 외부 통신 없이 열리는 단일 HTML이다. 기존 GoalSpawn HTML과 환경 코드는 수정하지 않았다. 아래 최초 결과는 원래 규칙 기준이며, 기존 표시 경로에는 문서 하단의 후속 수정안을 반영했다.

- 물체S → 목표G → 손H → 장애물의4단계를 한 장면에서 전환한다.
- 실제128개 reset 표본을 이전/다음 버튼과 번호 입력으로 탐색한다. 물체8종, 내부/외부, 모든 방향이 포함된다.
- 붉은 사각형은 S의 물리 중심 생성 범위, 초록 점선은 G의 물리 중심 허용 범위다. 파랑은 손 EEF 후보 창과 실제 손 전체 AABB를 구분한다.
- 주황 영역은 원래 코드의 타겟 통로·손 이동 외피·활성 팔 보호영역을 그린다. 장애물별 반경과 격자 여유는 별도로 추가된다는 설명을 표시했다.
- 장애물은 cooked OBB 투영과 원래 배치 계산 반경을 함께 표시한다. 실제 정책 궤적 또는 새 IK 검사로 오인하지 않도록 설명했다.

## 확인한 실제 규칙

`ProfRevisionHardV0_3_4IKV3_1EnvCfg` → V3 → V2 → V1 계열의 설정과 `ProfRevisionShortLayout`, `hand_start_candidates`, `select_hand_start`, `_sample_hand_aware_scene`, `obstacle_distance`를 확인했다.

S는 물체 크기 및 edge2cm/workspace inset2cm가 반영된 영역에서 추가6cm 안쪽에 생성한다. G는 가능한 방향을 먼저 뽑고 거리5–10cm를 뽑으며 선반 경계에 따라 상한이 줄어든다.

내부 손 EEF는 X 약−20~+20cm, Y±45cm 창에서 목표Y방향의 반대편에 둔다. 외부 EEF는 X28~30cm, 원점 상대 Y반대편10~18cm다. 실제 손 전체는 물체의 반대Y쪽으로3mm 이상 떨어져야 한다. 내부/외부 모두 IK·자세·초기 충돌·손과 물체 통로·손 이동 외피와 선반의 조건을 통과해야 한다. GoalSpawn의 목표방향 반평면/접근 원뿔과 동일한 규칙으로 그리지 않았다.

최초 외부 추첨은20%지만 내부 손/장애물 배치 실패 시 동일S/G로 외부 손을 시도한다. 따라서 최종 외부비율을20% 고정으로 설명하면 잘못이다. 이번 seed261206의128개 최종 reset은54개(42.1875%)가 외부다. 이 표본 비율을 학습 전체의 비율로 일반화하지 않는다.

장애물0–6개를 먼저 요청하고 손을 선택한 뒤 배치한다. 타겟의S–G 캡슐, 손 AABB를 덮는3개 원을 H–S–G 삼각형으로 이동시킨 외피, 높이가 겹치는 팔 box를 피한다. 배치 실패 시 다른 손/장면을 시도하거나 검증된 장면을 재사용한다. 손 외피 검사는 고정 자세의 기하 검사이며 정책이 그 경로를 따라간다는 뜻은 아니다.

## 원시 자료와 재현

[실제 reset 추출기](../../../../outputs/visualizations/capture-revision-spawn.py)는 headless로128환경을 생성해 원본 reset을 실행했다. 학습/정책 실행은 없다. 생성 cache의target/goal/local/yaw, 실제 bounds, 수락된 hand reservation을 추출하므로 브라우저에서 임의 랜덤 물체를 합성하지 않는다.

[원시 자료](../../../../outputs/visualizations/revision-spawn-data.json), [정적 템플릿](../../../../outputs/visualizations/revision-spawn-template.html), [빌드·검증기](../../../../outputs/visualizations/build-revision-spawn.py), [검증 결과](../../../../outputs/visualizations/revision-spawn-verification.json), [보존 해시](../../../../outputs/visualizations/revision-spawn-audit.json).

```powershell
python outputs/visualizations/capture-revision-spawn.py --headless
```

현재 빌드기는 아래 수정안 자료를 사용한다. 최초 결과는 보존한 원본 HTML에서 확인한다.

## 검증과 한계

128개 고유 장면, 타겟8종, 목표5–10cm, 시작 영역 추가6cm, 손 전체 반대Y 간격3mm, 외부 기준창, 요청한 장애물 수의 보존을 확인했다. 프로덕션 Python582개와 기존 GoalSpawn HTML의 해시가 동일하다. 캡처 프로세스 exit0이었다.

Playwright로4단계 전환, 실제 표본1→2 및128 선택을 실행했다. 데스크톱과390px 실제 화면을 캡처해 읽었고320px/390px에서 scrollWidth와viewport 폭이 일치했다. [데스크톱 화면](../../../../output/playwright/revision-spawn-desktop.png), [모바일 화면](../../../../output/playwright/revision-spawn-mobile.png). 초기favicon404는 데이터URL 아이콘을 추가해 제거했다. 브라우저에서 새 물리를 실행하거나 유효 후보 전체를 판정하지 않는다. 표시된 후보 창 전체가 IK 수락 가능한 영역이라는 뜻이 아니다.

변경 문서2개의 수식 검사, 전체759개 문서 링크 검사, 변경 문서의 workspace 링크16개 검사와 diff 검사가 통과했다. 시각화의 학습 효과나 성공률은 평가하지 않았다.

## 후속 수정 — S와 G 동일 범위, 목표 5–15cm

사용자는 환경 구현을 변경하지 않고 시각화의 S 허용 범위를 G 수준까지 넓히고 목표 거리를5–15cm로 바꾸도록 요청했다. [기존 HTML 경로](../../../../outputs/visualizations/revision-ik-v3-1-spawn-view.html)를 수정안으로 갱신하고 원래5–10cm 버전은 위 별도 파일에 보존했다.

시각화 추출기의 `--proposal` 실행에서만 `target_spawn_extra_inset_m=0.0`, `max_goal_distance=0.15`를 임시 적용했다. S의 추가6cm 여백을 제거하고 최대 목표10→15cm로 바꿨다. G 영역의 물체 크기·기존 경계 여유, 최소 목표5cm, 손·IK·장애물 규칙은 그대로 사용했다. 프로덕션 환경 구현에 저장한 변경은 없다.

S/G를 옮긴 뒤 원래 손과 장애물을 재사용하지 않고 실제 reset128개를 새로 생성했다. 붉은 S 테두리와 초록 G 점선은 동일 경계에 겹치며, 초록 목표 띠의 외곽을15cm로 갱신했다. 제목·단계 설명·상세 규칙·하단에 시각화 수정안임을 표시했다.

[수정안 자료](../../../../outputs/visualizations/revision-spawn-proposal-data.json), [수정안 보존 해시](../../../../outputs/visualizations/revision-spawn-proposal-audit.json), [수정안 검증](../../../../outputs/visualizations/revision-spawn-proposal-verification.json), [수정 화면](../../../../output/playwright/revision-spawn-proposal.png).

```powershell
python outputs/visualizations/capture-revision-spawn.py --proposal --headless
python outputs/visualizations/build-revision-spawn.py
```

실제128개 모두 S/G 영역 일치, 목표5.0012–14.9712cm,10cm 초과52개,8종, 손 전체 반대Y 간격3mm 이상, 외부 기준창과 요청 장애물 수 보존을 확인했다. 최종 외부61/128개(47.65625%)로, 최초20%와 실패 후 외부 재시도 규칙을 유지한 결과다. 프로덕션 Python582개·GoalSpawn 참조 HTML 해시는 동일하다. 캡처 exit0 및 빌드 검증이 통과했다. 브라우저에서 목표 단계 전환과 수정 화면을 확인했다. 성공률·학습 효과는 평가하지 않았다.

## 후속 수정 — 장애물 중심 사각형과 보호 판정 반경 절반

사용자는 HTML에서 장애물 중심의 허용 영역을 최대 외접원 반경만큼만 선반에서 줄인 사각형으로 정하고, 보호영역 침범 검사는 기존 초록 원의0.5배 동심원으로 완화하도록 요청했다. [직전 버전](../../../../outputs/visualizations/revision-ik-v3-1-spawn-before-half-radius.html)을 보존하고 기존 HTML을 갱신했다. 환경 구현 변경은 없다.

현재 저장된128개 장면의 활성 장애물 중 최대 배치 반경 R=0.09153828025m를 사용했다. 전체 자산의 이론상 최대값이라는 뜻은 아니다. 공통 중심 범위는 X±10.8462cm, Y±40.8462cm다. 경계에 추가 여유를 넣지 않아 최대 원이 선반 끝에 접하는 위치까지 허용한다. 이 사각형은 S/G의 허용 영역과 별개다.

큰 초록 원r·OBB는 유지하고 내부에0.5r 동심원을 추가했다. 주황 보호영역의 기하는 유지하며 장애물 중심에서 보호영역까지 거리≥0.5r를 판정한다. 여기에 종전의 장애물 clearance·격자 여유를 추가하지 않는다. 따라서 큰 원과 OBB는 보호영역과 중첩될 수 있다. 초기 물체 간 분리는 종전 전체 expanded 반경 및 cell margin 기준으로 유지했다.

S/G/H·손 reservation·목표 거리·물체 크기·회전은 기존 자료를 유지하고, 빌드기에서 seed26120605로 장애물 중심만 기하 재추출했다. 환경 reset 실행 결과로 오인하지 않도록 제목·본문·하단에 시각화 전용 기하 배치로 표시했다.128장면의399장애물 중 큰 원이 보호영역에 겹치는 경우107개, 작은 원 침범0개다. 모든 중심이 공통 사각형 안에 있고 큰 원이 선반 안에 있음을 검사했다. 표본74(내부ID73)는100회 재배치 탐색에서 요청6개 중5개까지 배치되어 화면에 요청 수와 표시 수를 구분했다. 이것이6개 배치의 수학적 불가능성을 증명하지는 않는다.

[기하 배치 자료](../../../../outputs/visualizations/revision-spawn-half-radius-data.json), [검증 결과](../../../../outputs/visualizations/revision-spawn-half-radius-verification.json), [화면](../../../../output/playwright/revision-spawn-half-radius.png). 재현은 기존 빌드기를 실행하면 된다. 원시 reset JSON은 덮어쓰지 않았다. 프로덕션582개·GoalSpawnHTML 해시 보존, 빌드 검증 및 브라우저 렌더 확인을 완료했다. 실제 물리 충돌·정책 성공률·새 규칙의 학습 결과는 미검증이다.

## 후속 수정 — 공통 여백 제거와 선반 밖 금지영역

**현재 규칙은 아래 최종 정정을 적용한다.** 이 절의0.5r 경계 결과와 화면은 정정 전 기록이며, 같은 이름의 기하 자료·검증 JSON은 최종1.0r 기준으로 갱신했다.

사용자는 최대 반경9.15cm 공통 여백이 배치 범위를 오히려 줄였다고 지적하고, 사전 스폰 사각형을 없애 선반 바깥을 금지영역처럼 처리하도록 요청했다. 기존0.5r 판정을 선반 밖에도 동일하게 적용한다고 안내한 뒤 HTML만 수정했다. [직전 공통 여백 버전](../../../../outputs/visualizations/revision-ik-v3-1-spawn-fixed-margin.html)은 보존했다.

후보 중심을 선반 전체 X±20cm/Y±50cm에서 추출하고, 각 물체의0.5r 원이 이동 보호영역과 선반 밖을 침범하지 않는지 개별 검사한다. 공통 중심 사각형 표시는 삭제하고 선반 바깥을 붉게 표시했다. 큰 원·OBB의 일부 선반 밖 돌출은 허용한다는 점을 단계 설명과 상세 규칙에 명시했다. 물체 간 초기 간격은 종전 전체 expanded 반경·cell margin을 유지했다. 붉은 바깥 영역은 장애물 판정이며 외부 손 H의 금지 표시가 아니다.

기존128장면의 요청 수0–6개를 늘리지는 않고 전부 수용하도록 재배치했다. 기존399/400개에서 이번400/400개로 모든 요청을 충족했다. 작은 원의 금지영역 침범0개, 큰 원의 이동 보호영역 중첩71개, 선반 밖 돌출137개다. 이전에 하나 부족했던 표본74도6개 모두 배치되었다. 이는 무제한 개수의 최적 패킹을 증명한 결과가 아니다.

[현재 기하 배치](../../../../outputs/visualizations/revision-spawn-outside-forbidden-data.json), [검증](../../../../outputs/visualizations/revision-spawn-outside-forbidden-verification.json), [화면](../../../../output/playwright/revision-spawn-outside-forbidden.png). S/G/H와 타겟·손 reservation 불변, 장애물 종류·크기·회전 보존, 전체 물체 간 배치 반경 간격 및 작은 원 경계 검사를 통과했다. 프로덕션582개·GoalSpawn 참조 HTML은 해시 동일하다. 브라우저 렌더를 확인했다. 환경 구현 변경·새 물리reset·학습·정책 평가는 하지 않았다.

### 최종 정정 — 선반 경계만 1.0r

사용자가 선반 바깥 판정에는0.5배가 아닌1.0배 원을 사용하도록 정정했다. 내부 이동 보호영역0.5r는 유지하고 선반 경계에 대해서만 각 장애물의 전체 반경r를 적용했다. 공통 최대 반경 여백은 다시 도입하지 않았다. HTML의 제목·단계·범례·설명을 이 구분에 맞추고 돌출 허용 문구를 제거했다.

새 기하 배치128장면에서400개 요청 전부 배치, 큰 원의 선반 밖 돌출0개, 작은 원의 내부 보호영역 침범0개를 확인했다. 큰 원의 내부 보호영역 중첩은85개다. S/G/H·종류·크기·회전·물체 간 전체 반경 간격·프로덕션582개·GoalSpawnHTML 보존 검증도 통과했다. 최신 JSON은 위 동일 경로다. 이 정정 후 브라우저 화면은 다시 촬영하지 않았으며 기존 화면은0.5r 경계 버전이다. 환경 구현과 물리 실행은 변경하지 않았다.

## 후속 수정 — 타겟 yaw 랜덤화

사용자는 타겟의−90도 고정을 확인한 후 yaw 랜덤화를 요청했다. 진행 중인 HTML 시각화 범위에만 적용하고 [직전 고정 yaw HTML](../../../../outputs/visualizations/revision-ik-v3-1-spawn-fixed-target-yaw.html)을 보존했다. 환경의 실제 reset yaw는 변경하지 않았다.

seed26120606에서−180~180도 각도 후보를 균등 추출해 물리 중심S 주위로 타겟 OBB를 회전했다. 회전 후 footprint로 S/G 공통 허용 영역(물체 크기+기존 경계 여유4cm)을 재계산했다. S/G/H의 중심 위치는 유지하며 두 끝점의 경계 조건, 손 전체 반대Y 간격3mm, 외부 손의 타겟 원점 상대10~18cm 창을 만족하는 각도만 수락한다. 따라서 조건부 수락 분포이며 최종 yaw가 정확히 균등하다는 뜻은 아니다. 중심과 물체 원점의 offset도 회전하여 target_root/goal_root를 갱신했다.

128개의 서로 다른 yaw를 생성했으며 범위는−178.9791~179.9283도다. 타겟 크기·종류, S/G/H, 장애물 크기·회전·요청 수를 보존했다. 장애물 내부 보호0.5r·선반 경계1.0r 규칙으로 재빌드해400개 모두 배치, 선반 돌출0개와 내부 작은 원 침범0개를 확인했다. 타겟의 보호 캡슐 반경은 기존 값을 유지하므로 yaw에 따라 장애물 후보가 반드시 달라지는 것은 아니다. 실제 IK·손 이동 외피의 선반 충돌·물리 접촉은 새로 실행하지 않았다.

[새 기하 자료](../../../../outputs/visualizations/revision-spawn-random-yaw-data.json), [검증](../../../../outputs/visualizations/revision-spawn-random-yaw-verification.json), [브라우저 화면](../../../../output/playwright/revision-spawn-random-yaw.png). 제목·표본 정보·단계 설명에 yaw를 표시하고 회전된 OBB 렌더를 확인했다. 프로덕션582개와 기존 GoalSpawnHTML 해시는 보존했다. 원래 시뮬레이터 reset 자료도 그대로다.
