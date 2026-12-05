# Prof-Final v0 / GoalSpawn-v1 성공률 격차 분석 작업 기록

## 요청과 범위

사용자는 `logs/TEMP/2026-12-04`와 `2026-12-05`에서 관측 조건이 같은 v0/v1의 TensorBoard 성공률 차이를 실제 실행으로 분석하도록 요청했다. GPU 사용을 허용했다. 이후 “두개의 텐서보드 상에서 성공률”이라는 기준을 명확히 했으므로 학습 지표를 본문 기준으로, 체크포인트 교차 평가를 보조 진단으로 구분했다.

비교 대상은 Prof-Final-woFT-v0 / GoalSpawn-woFT-v1 및 Prof-Final-woFT-Tactile-v0 / GoalSpawn-woFT-Tactile-v1이다. GoalSpawn-v0와 비교하는 것이 아니다. 전체 센서 Final-v0는 대응 v1이 없어 제외했다.

## 변경 전후와 영향

환경·관측·보상·제어·PPO 소스는 변경하지 않았다. 원본 학습 폴더와 체크포인트도 읽기만 했다. 분석 코드·실제 평가 데이터·그림은 `outputs/goal_spawn_v0_v1_analysis`에 추가했다. 보고서는 [실험 문서](../experiments/2026-12-05_prof_final_v0_v1_layout_failure_analysis.md)에 저장한다.

리셋 예산 소진 수정이 반영된 workspace commit `76882667d921bfafa74132353b0220d831fed2a8`에서 native v0/v1 환경을 평가했다. IsaacLab 서브모듈의 기존 사용자 작업트리는 보존했다. 프로덕션 345개 Python 파일과 원본 checkpoint 5개의 SHA256를 전후 대조한다.

## 실험 설계와 근거

TensorBoard 두 success 태그를 모두 추출하고 선택 checkpoint 직전 100 iteration을 평균냈다. 평균 창을 checkpoint 뒤의 로그까지 확장하지 않았다. 전체 설정 대조로 목표 5–10→7–20cm, 초기 손가락 굽힘→펼침, 타겟 범위·방향별 손 규칙 차이를 확인했다.

네 정책의 평균 행동을 사용하여 두 seed × 256 clone × 정책/환경 2×2 × 두 관측 조건 = 4,096개 첫 episode를 실제 실행했다. 같은 환경·seed의 초기 물리/입력 exact 일치를 검사하며, auto-reset 전에 종료 사유를 수집한다. 첫 episode 이후 clone의 결과는 표본에 포함하지 않는다. 실제 접촉 인식·최소/최종 목표 오차·손 접근 거리·종료 사유와 0.5초 간격 궤적을 저장한다.

목표 길이만의 보조 대조는 v1/seed711에서 물리 배치를 그대로 유지하고 10cm 초과 목표만 같은 방향 10cm로 줄인다. 두 관측 조건 512 episode를 별도로 실행하며 학습 환경은 수정하지 않는다. 기존 짧은 목표의 입력 exact 일치와 결과 변화 수를 함께 공개한다.

평가 하네스의 초기 wrapper reset 인자, 7D 명령의 위치 분리, NumPy metadata 처리 오류는 하네스에서 수정했다. 실패 파일은 통계에 포함하지 않으며 각 최종 JSON의 `status=passed`를 확인한다. App 종료의 exit code만으로 성공을 판단하지 않는다.

## 최종 대조와 검증

주요 TensorBoard 수치는 F/T 제외 75.4→42.0%, 둘 다 제외 87.5→47.6%다. 실제 episode 집계와 원본 이벤트 재추출을 독립 대조한다. 전체 평가·배치별 표·그림·대조 결과는 [보고서](../experiments/2026-12-05_prof_final_v0_v1_layout_failure_analysis.md)와 [검증 결과](../../../../outputs/goal_spawn_v0_v1_analysis/verification.json)에 모은다. 모델/환경 코드 보존은 [SHA256 대조](../../../../outputs/goal_spawn_v0_v1_analysis/preservation.json)에 기록한다.

배치 구분은 중복될 수 있으며 인과 기여도를 더하지 않는다. 접촉 후 목표 미도달과 Pull/횡방향 접근 실패를 구분한다. 목표 길이 한 seed 대조를 학습 성공률의 인과 분해로 해석하지 않는다. 두 관측 조건은 같은 배치를 재사용하므로 독립 배치 2배로 합산하지 않는다.

미검증 범위는 여러 학습 seed, 장기 재학습, Linux 학습 당시 전체 코드/드라이버 재현, v2 정책의 성공률, 힘 방향/마찰의 직접 원인 분리다. 문서 수식/링크·diff 검사와 그림의 실제 렌더 육안 검사를 구분하여 수행한다.

최종 실제 실행은 18셀/4,608episode 전부 passed다. 독립 검사에서 원본 TensorBoard 스칼라800개를 재추출하여 평균을 대조했고, native 집계4,096episode·고유배치1,024개·정책 쌍8개의 초기 상태/입력 exact 일치를 확인했다. v1 native 성공은 woFT207/512, woFT-Tactile238/512였다. 횡방향 어긋남≥10cm 성공은111/375·153/375, Pull은1/40·3/40이다.

10cm 제한 민감도 검사의 원래 긴 목표160개 성공은69→65,75→84였다. 명령을 바꾸지 않은 짧은 목표96개에서도8개·2개의 결과가 달라져 전체 rollout의 난수/물리 경로까지 통제된 순수 인과 대조가 아니라고 보고서에 명시했다. 초기 물체/손/관절/인식 및 짧은 목표 입력은 exact 일치한다. 단순 목표 길이 효과나 학습 성공률 기여율로 환산하지 않았다.

TensorBoard 곡선·전체 교차 평가·배치별 구간·실제 OBB/궤적의 네 PNG를 렌더 확인했다. 대표 사례의 “도달 후 이탈”은 물리 조기 실패를 제외한 timeout 실패로 선택하도록 보정했다. Markdown 표의 절댓값 기호는 셀 구분자로 오인되지 않게 escape했다. 변경3문서 수식 검사·workspace 외부 링크 검사·두 저장소 diff 검사를 수행했다.
