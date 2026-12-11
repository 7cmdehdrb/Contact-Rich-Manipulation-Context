# Prof Final-v0 무필터 4,000 에피소드 평가

[현재 인계](../../01_plan/00_HANDOFF_BRIEF.md) · [환경 계약](../environments/PROF_FINAL_V0.md)

## 요청과 평가 범위

사용자 요청은 `inspire_sweep_prof_final_v0`에 별도 조건을 붙이지 않고 약 4,000개 에피소드를 실행하여 성공 수·성공률·최종 XY 오차의 평균·중앙값·분산·P90을 계산하는 것이다. 이전 작업의 중앙 시작 위치, timeout만 선택하는 필터, 방향·물체 종류·이동량 조건은 적용하지 않는다.

등록 환경은 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-v0`, 체크포인트는 실행 시 최신 `model_12850.pt`이다. 원본 경로는 `logs/TEMP/2026-12-04/inspire_sweep_prof_final_v0/2026-12-03_22-39-44/model_12850.pt`, SHA256은 `4a226186599e68cba3df1bb2ca0d55a8327db1b9dc8cc808d41cc7578fbfe146`이다.

## 변경 전후와 의도

기존 평가 도구는 GoalSpawn-v5와 Revision IK-v3-1만 선택할 수 있었다. 해당 도구를 outputs 아래로 복제하고 `final` task mapping을 추가했다. 원래 환경 코드·학습 로그·체크포인트를 수정하지 않고 동일한 종료 직전 수집 방식을 재사용한다.

- [실행 드라이버](../../../../outputs/prof_final_v0_evaluation_4000/run.py): seed 1711·1912·2113·2314에서 각각 1,000개 clone의 첫 완전한 에피소드, 합계 정확히 4,000개. GPU 작업은 순차 실행한다.
- [평가 수집기](../../../../outputs/prof_final_v0_evaluation_4000/evaluate.py): full sensor, deterministic inference policy. native reset 직전 실제 종료 flags·물체 추적점·목표 거리·step을 저장한다.
- [집계·검증 코드](../../../../outputs/prof_final_v0_evaluation_4000/analyze.py): 전체 4,000개를 동일 가중치로 통합하여 집계하며 배치 평균이나 배치 P90을 다시 평균하지 않는다.

실행 구성에서 seed·clone 수·출력 경로를 지정하고 debug drawing을 끈다. 기존 평가 도구의 PhysX found/lost aggregate pair 용량 `2**22`를 유지한다. 이는 native 기본 `2**25`와 다른 메모리 버퍼 용량이며 물리 방정식·정책·스폰·관측·보상·종료 조건의 변경은 아니다. 버퍼 오류 유무는 실행 로그로 확인한다.

## 지표 정의

- 성공: native `success` flag. 500 policy step·10초 종료 시 물체 추적점의 목표 XY 거리 3cm 이하이며 object fall/tilt·shelf failure·TCP velocity failure가 없어야 한다.
- 성공률 분모: 성공·timeout 실패·조기 종료를 모두 포함한 4,000개. native success와 timeout은 동시에 참일 수 있다.
- 오차: 자동 reset 전 마지막 물체 추적점과 목표 사이 XY 유클리드 거리. 초기 물리 OBB 중심이나 중간 최소 오차가 아니다.
- 기본 오차 모집단: 전체 4,000개 종료 결과. timeout만의 수치는 보충 집계로 명확히 분리한다.
- 평균·중앙값·P90 단위는 cm, 분산은 모집단 분산 `ddof=0`이며 cm². P90은 정렬 순위 사이 선형 보간이다.

## 실행 결과와 검증

4개 시드 모두 정상 완료했다. [통합 결과 JSON](../../../../outputs/prof_final_v0_evaluation_4000/summary.json), [4,000개 개별 결과 CSV](../../../../outputs/prof_final_v0_evaluation_4000/episodes.csv), [실행·소스 보존 감사 기록](../../../../outputs/prof_final_v0_evaluation_4000/audit.json)을 저장했다. 시드별 원시 JSON·초기 snapshot PT·config JSON·실행 로그는 같은 outputs 폴더에 있다.

| 항목 | 전체 에피소드: 기본 결과 | timeout만: 보충 결과 |
| --- | ---: | ---: |
| 에피소드 수 | 4,000 | 3,885 |
| 성공 수 | 3,223 | 3,223 |
| 실패 수 | 777 | 662 |
| 성공률 | 80.575% | 82.9601% |
| 최종 XY 평균 오차 | 2.02950073cm | 1.89982068cm |
| 중앙값 | 1.47835165cm | 1.43358726cm |
| 모집단 분산 | 4.68251122cm² | 2.68160058cm² |
| P90 | 4.15723771cm | 3.80472600cm |
| 표준편차 | 2.16391109cm | 1.63755934cm |

timeout 3,885개와 조기 종료 115개를 모두 기본 결과에 포함했다. 종료 flag 합계는 object fall/tilt 70개, shelf failure 45개, TCP velocity 0개, timeout 3,885개, success 3,223개이다. 성공은 timeout과 중복되므로 이 다섯 flag를 합산해 전체 에피소드 수로 해석하지 않는다.

| Seed | 에피소드 | 성공 | 성공률 | 조기 종료 | 전체 평균 오차 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1711 | 1,000 | 797 | 79.7% | 32 | 2.03370215cm |
| 1912 | 1,000 | 812 | 81.2% | 30 | 1.96581381cm |
| 2113 | 1,000 | 796 | 79.6% | 25 | 2.17793957cm |
| 2314 | 1,000 | 818 | 81.8% | 28 | 1.94054738cm |

최대 오차 67.1340cm는 seed 2113/env 169의 step 79 object fall/tilt 조기 종료이다. 목표와 마지막 물체 XY로 거리 재계산이 일치하며, seed 2113/env 328의 40.9373cm 조기 종료도 존재한다. 큰 오차를 배제하지 않았으므로 전체 분산은 timeout만의 분산보다 크다. 최대 timeout 오차 33.0205cm는 같은 seed/env 699의 정상 500-step 종료 실패이다. 관측된 큰 오차를 임의 제거하거나 시드를 재선정하지 않았다.

검증 결과:

- `(seed, env_id)` 유일 키 정확히 4,000개, 누락·중복·NaN·무한대 없음. 모든 clone의 첫 에피소드가 완전히 종료됨.
- 4,000개 전부 저장된 최종 거리와 마지막 물체 추적점·목표의 XY 거리 대조 통과. native timeout flag와 500-step 종료 여부가 전부 일치하고, 모든 성공은 timeout 및 3cm 이하 조건을 만족함.
- 전체·timeout 보충·4개 seed 각각의 평균·중앙값·모집단 분산·P90을 `math.fsum`·`statistics`·명시적 순위 보간으로 독립 재계산하여 NumPy와 대조 통과.
- 체크포인트 SHA256 및 활성 패키지 Python 590개 파일의 평가 전후 hash 보존. 원래 환경·정책·학습 로그 변경 없음.
- 4개 실행 로그에서 overflow·Traceback·Error·illegal·NaN 문자열 미검출. 코드 syntax compile 통과. Isaac Sim의 기존 Fabric/인터페이스 performance warning은 평가 실패로 분류하지 않음.

최종 대조는 사용자 요구의 기본 모집단과 `summary.json`의 `all_episodes`가 일치하는지 확인했다. 학습 재실행이나 개선 정책 비교는 요청 범위가 아니므로 수행하지 않았다.

## 해석 범위

### 후속: 성공 에피소드만의 오차

같은 데이터에서 성공한 에피소드만 재집계하라는 후속 요청으로, 집계 코드와 통합 JSON에 `success_only`를 추가했다. 원시 평가·체크포인트·환경은 유지하며 시뮬레이션 재실행 없이 native `success=True`인 3,223개만 선택했다.

| 항목 | 성공 3,223개 |
| --- | ---: |
| 최종 XY 평균 오차 | 1.32808624cm |
| 중앙값 | 1.23039065cm |
| 모집단 분산 | 0.52274898cm² |
| P90 | 2.40255762cm |

전체 4,000개 기준 결과는 보존했다. 기존 원시 결과 hash·종료 좌표 대조와 독립 통계 검증을 다시 통과했으며, CSV에서 성공 행을 별도로 읽은 `statistics.mean`·`median`·`pvariance` 결과도 통합 JSON과 일치했다. 이는 성공 조건을 충족한 에피소드의 조건부 오차이며 전체 성능의 대체 수치가 아니다.

이번 결과는 해당 체크포인트의 deterministic 평가이다. 학습 중 stochastic action·이동 윈도우 TensorBoard 집계와 동일한 표본이라는 의미는 아니다. 여러 시드와 많은 clone을 사용해도 GPU 물리 재실행의 비트 단위 재현성을 보장하지 않는다. 원래 환경의 collision-free 스폰 및 가시성 조건은 유지하며, 사용자가 요청한 무필터는 생성된 평가 에피소드에 추가적인 위치·방향·결과 선택 조건을 적용하지 않는다는 뜻이다.
