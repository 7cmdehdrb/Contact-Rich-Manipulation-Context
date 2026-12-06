# GoalSpawn 손 접근·가장자리 여백 인터랙티브 미리보기

## 요청과 범위

사용자는 스폰 권고 중 손 접근 정렬과 가장자리 여백의 시각화를 요청했다. Revision 경로 검사 복원 제안은 채택하지 않았고, Pull 별도 규칙은 보류했다. 환경 구현은 명시적으로 금지했다. 이어 기존 `outputs/visualizations/goal-conditioned-spawn.html` 화면을 참조하도록 지시했다.

## 변경 전후와 의도

- 기존 HTML은 S/G/H 드래그, 방향 프리셋, 좌표 슬라이더와 장애물 투영·재배치를 제공했다. 원본은 보존했다.
- 새 미리보기 `outputs/visualizations/goal-conditioned-spawn-aligned-margin.html`은 같은 조작을 유지하고 현재/제안 규칙 전환 체크박스를 추가했다.
- 검토용 수치는 비-Pull 손 접근 각도 45도 이하, 횡방향 거리 10cm 이하, 타겟 시작 중심 범위 추가 여백 6cm다. 확정된 환경 설정이 아니다.
- 손과 타겟 사이 기존 거리 10–30cm를 후보 영역에 표시했다. Pull의 접근 각도·횡방향 추가 제한은 적용하지 않았다.
- 선반 91×40cm를 등비로 표시하고, 타겟은 회전 없는 5×5cm 사각형 예시로 중심 허용 범위를 계산했다. 기본 workspace 여백 4cm에 예시 타겟 반폭 2.5cm, 제안 시 추가 6cm를 더한다. 실제 물체별 형상·회전과 손 높이·선반 밖 후보는 이 미리보기에서 재현하지 않는다.
- 여백 밖 S는 자동 이동하지 않고 상태를 표시한다. G와 장애물 금지 투영의 규칙은 체크박스로 바뀌지 않는다. 추가 Revision 경로 검사를 넣지 않았다.
- 실행용 wrapper는 `goal-conditioned-spawn-aligned-margin-view.html`, 생성 스크립트는 `build-aligned-preview.py`다. 앞서 만든 정적 20장 비교 자료는 별도로 보존했다.

## 검증과 최종 대조

- `node outputs/visualizations/validate-aligned-preview.cjs` 통과: 스크립트 실행, 방향별 접근 필터, Pull 추가 제한 없음, 목표·장애물 배치 토글 불변, 정확한 추가 6cm, 가장자리 거절, 화면 갱신, 320px 좌표 및 30개 장애물 배치.
- 설치된 Chromium headless shell로 900×1500 화면을 렌더링하고 `aligned-margin-preview.png`를 직접 확인했다. 기본 Push 상태의 후보 영역·타겟 여백·좌표/방향 입력·상태/범례가 표시된다. 드래그는 이벤트 코드와 오프라인 상태 갱신을 확인했으며 실제 포인터 조작은 별도 수행하지 않았다.
- 환경 Python 581개 파일을 기존 평가 감사 해시와 대조해 변경 0개를 확인했다. 원본 HTML, 체크포인트, 학습 로그는 수정하지 않았다. Markdown 수식 검사, 문서 링크 검사(오류 0개), 양쪽 저장소 `git diff --check`도 통과했다.
- 실제 Isaac 환경 실행·학습·성공률 개선·IK 도달 가능성 검증은 수행하지 않았다. 허용 영역은 배치 아이디어를 검토하는 평면 기하 도식이다.

## 산출물

Workspace 기준 `outputs/visualizations/goal-conditioned-spawn-aligned-margin.html`과 `goal-conditioned-spawn-aligned-margin-view.html`.
