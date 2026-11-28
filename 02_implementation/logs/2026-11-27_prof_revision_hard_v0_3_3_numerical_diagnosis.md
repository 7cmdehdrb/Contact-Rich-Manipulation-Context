# Hard v0_3_3 수치 오류 조사 기록

2026-11-27 사용자요청은제공된Hard v0_3_3 run의value loss1,575,920.6379394531중단원인확인과수정방안제시다. 환경/PPO수정은하지않고실제실패덤프재생·checkpoint·TensorBoard조사와문서기록을수행했다. [상세근거·재현명령·후보·한계](../experiments/2026-11-27_prof_revision_hard_v0_3_3_numerical_failure.md).

## 기준·의도·영향

Workspace HEAD `545b03610e47f0fedaf756862caf579bf5ed262b`,문서HEAD `9dc6e2ab82b5fd071bc34cdd7a0dd662223e3e53`. 시작시workspace의IsaacLab untracked상태만있었고보존했다. 학습run의기준commit은 `35bfcc2e273cc919c5f6b0abb8b62bea1d7a5f22`다. 핵심모델·PPO·관측·종료·actionclamp의현재코드와차이가없음을확인했다. 부모·현재환경코드·등록·Manager·PPO·학습로그·checkpoint변경은0이다.

## 실제 검증

- `numerical_failure.json`과pt에서iteration26441확인.
- 실제실패전모델과36×2048rollout재생으로NumericalPPO.update의같은오류를두번재현.원본1,575,920.638/CPU재생1,575,920.252. 미저장old distribution/logprob를복원했고minibatch RNG를seed42로고정했다. bitwise원본재생은아니다.
- 단일행step11/env1824의wrist_3속도−71.735rad/s가critic338,462.56과원본action40,307.89를유발. 해당속도한값만직전값으로교체하면critic−0.895/Actor최대2.513.다른그룹교체는문제를유지했다.
- 팔속도관측±5clip의고정trajectory반사실계산은73,728행중1행을변경하며V/GAE재계산MSE를약1,575,517→0.18643으로낮췄다. 실제새정책rollout/재학습성능검증은아니다.
- checkpoint36개×각132tensorfinite,최신model26400의finite확인. 정상분포밖입력에대한안정성을의미하지않는다.
- TensorBoard26441개iteration기록확인;마지막26440의value loss0.159704,직전60회최대0.254737.실패iteration은미기록.
- 원시속도의물리급증원인과충돌형상·제어명령의인과는원시substep덤프부재로미확정.

진단script와JSON/CSV는workspace `outputs/hard_v033_numerical_diagnosis/`에두었다. 진단스킬은 `C:/Users/3cmde/.agents/skills/diagnosing-bugs/SKILL.md`를사용했으며실제PPO의재현가능한실패신호를먼저확보한뒤단일입력교체검증을수행했다. production디버그hook삽입이나환경변경은없다.

변경Markdown3개 수식 검사 통과, 내부 링크237개 검사 오류0, workspace와문서저장소 `git diff --check` 통과. 최종대조에서환경·학습코드변경0,문서인계1개수정·보고서/개발로그2개추가만확인했다.

## 후속: wrist_3 물리 급증 경로 조사

후속 요청은 네트워크 입력 경로보다 앞선 관절 속도 급증 이유를 찾는 것이다. 기존 실패 분석은 보존하고 동일 보고서에 물리 재구성 결과를 추가했다. 로봇/선반 원본 자산·실제 OSC·PhysX를 사용한 진단 실행기와 집계는 ignored `outputs/hard_v033_numerical_diagnosis/`에 추가했다. production 코드·환경 수치·학습 로그·checkpoint 변경은0이다.

- 원본 행10→11의wrist_3 각도 변화는+0.003925rad이고, 큰 정책 출력은 속도 이상 이후다. reset과 관절 위치 한계 도달 증거는 없다.
- 저장된 fingertip pose를 이용해 미저장 손가락 관절 각도6개를 복원했다. 최대 pose 잔차6.6e−6 이하, 손가락 속도는 유한차분 추정이다.
- 급증 직전 Jacobian의조건비약10.92, 복원 첫OSC wrist_3 토크0.05004Nm. OSC 특이점·초기 제어 출력 폭주를 지지하지 않는다. 원본 두 번째 substep 토크는 알 수 없다.
- 팔 부분 질량 행렬에서 최소 관성 고유벡터의wrist_3 성분0.999741, 고유값0.00097449kg·m². 충격에 민감한 축이라는 근거다.
- 초기 OBB의 크기로 가까운 장애물을scale0.9089307의 procedural mug로 식별하고 복원했다. 선반만 있는 조건은 정상 구간과 유사한 속도이며, 머그XY 위치±2cm 스트레스1000개에서는 엄지 접촉과wrist_3 최대9.020rad/s를 관측했다. 초기 관통이 포함될 수 있고 원본 물체의 현재 자세는 미저장이므로 원본 사건 재현이라고 주장하지 않는다.
- 동일1000배치에서velocity iteration4는최대5.311, 외력반복ON은9.398, dt5ms는28.863rad/s. 단순solver옵션 변경을 확정 해결책으로 제안하지 않는다.
- wrist_3 armature0.01kg·m² 진단 개입은최대2.735rad/s,3.2rad/s초과151→0. 작은 관성에 대한 접촉 응답 민감도를 뒷받침한다. 물리사양 검증·정책성능검증 없는 최종값 적용은 하지 않았다.
- 원본−71.735rad/s의 정확한 접촉점·상대·impulse는 여전히 미확정이다. 실제substep 상태·접촉·토크 ring buffer가 필요하다. 사용자에게 이 제한을 명시한다.

진단 중 sandbox에서 원격 선반 자산/Kit 캐시 접근이 제한되어 동일 실행기를 승인된 환경에서 재실행했다. 결과를 저장한 뒤Kit 종료가 지연된 이번 진단 프로세스2개만 정확히 식별해 종료했다. 이후 진단 실행기는 출력flush후 자체 프로세스를 종료하며 사용자 프로세스는 변경하지 않았다.

추가 고정배치100회 시험은최대3.467rad/s·3.2초과51회였으며 기존1000개 순차 시험의9.020 자체는 재현되지 않았다. 접촉 이력/solver 상태까지 동일한 재현이 아님을 보고서에 명시했다. 실제 기본 팔armature는전부0으로 확인했다. 진단Python2개 AST 검사, 변경Markdown3개 수식 검사, 문서 링크 검사(705파일·내부5861링크·오류0), 두 저장소diff공백 검사를 통과했다. Markdown 렌더링과 실제 장기학습은 실행하지 않았다.
