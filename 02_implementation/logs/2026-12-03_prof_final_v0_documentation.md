# Prof-Final v0 상세 설명 문서 보완

## 요청과 변경 범위

사용자가 `Inspire-Sweep-Prof-Final-v0`의 환경 구성·관측·보상 등을 상세히 기록한 문서를 요청했다. 별도 중복 명세를 만들지 않고 기존 [환경 기준 문서](../environments/PROF_FINAL_V0.md)를 확장했다. 실행 코드, 환경 설정, 자산, 학습 로그에는 수정하지 않았다.

기존 문서는 독립 계통, OBB noise, ablation 등록, Fast 설정과 구현 검증 요약을 중심으로 설명했다. 보완 후에는 Scene·물리 주기·reset·목표 샘플링·좌표계·관측 전체 slice·센서 noise·12D 제어·활성 보상 14개·수식·종료·PPO·runtime 및 코드 링크를 제공한다. 기존 요약과 ablation·구현 검증 기록은 보존했다.

## 실제 코드 대조

`ProfFinalEnvCfg` 및 runtime을 시작점으로 실제 import된 Scene/MDP/모델과 계산 함수를 확인했다. 공통 구성의 초기값과 최종 post-init override를 구분했다. 주요 확인 사항은 다음과 같다.

- `policy`108D + `obstacles`176D, Actor/Critic 동일 관측 그룹, 각각 독립 encoder, 결합 latent124D.
- `ee_pose`는 wxyz, OBB·finger pose는 xyzw. 초기 world snapshot의 EEF 재표현과 live clean 물체 추적을 구분.
- OBB Z/h 연동 및 base yaw-only와, 관측 센서의 step별 noise를 구분.
- 보상 14개와 최종 weight 확인. manager dt가 상쇄되는 증분·사건 항과 연속 rate 항 구분.
- Sweep 3–6cm smoothstep/거리 potential/2-of-3 접촉 gate, Formation 거리×cos², 장애물 최대 변위 potential 증가, 보상용 noise 전 F/T 크기 변화 확인.
- 선반 연속 비용의 +1.06m와 종료 기준 +1.05m, 선반 displacement-only 종료와 사건 비용의 차이 기록.
- 10초 시점 XY≤3cm 성공 및 같은 step 실패 배제; TCP cutoff의 실제 body는 wrist_3_link 원점.
- inherited reset 함수의 legacy 관측 인자를 새로운 OBB noise로 오해하지 않도록 실제 populate_legacy_observation=False 경로 기록.
- 장면당 shape/scale 생성 시점과 episode reset 시점을 구분. 최종 외부 손 시작 비율과 최초20% 샘플링 비율을 구분.

## 최종 대조와 검증

이번 변경 대상은 환경 설명 Markdown과 이 기록뿐이다. 환경·관측·행동·보상·종료·학습 동작의 전후 변경은 없다. 기존 CPU89개/GPU4종 smoke/2048환경8iteration 결과는 이전 [구현 로그](2026-12-03_prof_final_v0_implementation.md)를 인용한 것이며 이번 작업에서 재실행한 결과로 기록하지 않았다.

검증 결과: 변경 Markdown 2개에 대한 `check_markdown_math.py` 통과, `check_document_links.py --check-external` 통과(내부5/외부 workspace13개 링크, 오류0), 문서 저장소 `git diff --check` 통과. 기존 인계·활성 안내의 LF→CRLF 경고만 있었다. 상세 설명의 수치와 수식은 해당 callable에 대조했으며 실제 Markdown GUI 렌더링, 추가 GPU 실행, 장기 학습 수렴 및 실물 센서 정확도는 이번 문서 작업의 검증 범위에 포함하지 않는다.
