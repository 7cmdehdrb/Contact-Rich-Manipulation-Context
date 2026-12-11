# 장애물 일부 제거와 Position·OBB 인코더 출력 재검증

## 요청과 변경 범위

사용자는 일부 장애물 제거 시 출력이 실제로 달라지는지, 행 순서를 조정했는지 확인하고 OBB 이전 Position 정책도 검사하도록 요청했다. 환경·모델·가중치는 수정하지 않고 평가용 스크립트와 결과만 추가했다. simulator 실행이나 녹화는 이번 검사에서 하지 않았다.

기존 Case1 저장 입력의 유효 장애물은 physical ID0/4/8/12의4개다. 원본1개,4개 중1–3개를 제거하는14조합에 빈행 유지/압축2방식의28입력, 순서24개를 합쳐53입력을 생성했다. 부분 제거에서는 항상1–3개 장애물이 남고 전체0 입력은 사용하지 않았다.108D 직접 입력과 남은 장애물 행 값은 bitwise 보존했다.

| 물병 ID8만 제거 | 행0 | 행1 | 행2 | 행3 | 유효 개수 |
| --- | --- | --- | --- | --- | ---: |
| 원본 | ID0 | ID4 | ID8 | ID12 | 4 |
| 빈행 유지 | ID0 | ID4 | 모두0 | ID12 | 3 |
| 남은 행 압축 | ID0 | ID4 | ID12 | 모두0 | 3 |

나머지12행은 모두0이다. OBB 행은 valid+positionXYZ+sizeXYZ+quatXYZW의11값이다. 물병 제거 시 원본 대비 입력 최대 차이는1.0이고 나머지 장애물 값은 그대로다. 기존 영상은 빈행 유지 방식을 썼으며 이번에 압축 방식도 검사했다. 물리 물체 삭제 후 가림을 다시 계산하는 개입은 아니다.

## 현재 V6와 다른 OBB 체크포인트

실제 `ProfFinalModel` 클래스에 state_dict를 strict load해 검사했다. V6 가용42개와 V4/V2/V1 각1개로45checkpoint이며 각53입력을 사용했다. 값은16D 인코더 출력의 원본 대비 최대 절댓값 차이(무차원)다.

| 체크포인트 | 물병 제거·빈행 유지 | 물병 제거·압축 | 부분 제거 출력 변경 |
| --- | ---: | ---: | ---: |
| V6 model37100 | 0 | 0 | 0/28 |
| V6 model1000 | 0.058986954 | 0.175975457 | 28/28 |
| V6 model0 | 0.036417514 | 0.052094311 | 28/28 |
| GoalSpawn V4 model9550 | 0 | 0 | 0/28 |
| GoalSpawn V2 model600 | 0.037464153 | 0.261933088 | 25/28 |

현재 V6는 순서24변형도 출력 차이가0이었다. CPU/GPU도 동일했다. 입력이 바뀌지 않은 것이 아니라 마지막 ReLU에서 차이가 사라진다. 물병만 제거·빈행 유지 조건의 층별 최대 차이는 다음과 같다.

| 위치 | 차이 |
| --- | ---: |
| 입력176D | 1.000000 |
| Linear 176→128 | 2.059358 |
| ReLU128 | 1.247233 |
| Linear 128→64 | 3.394613 |
| ReLU64 | 3.394613 |
| Linear 64→32 | 6.479491 |
| ReLU32 | 0 |
| Linear 32→16 | 0 |

마지막 preactivation32개는 원본과 제거 조건 모두 음수다. 물병 제거 시 최댓값은 빈행 유지-2.216019,압축-1.696438이었다. 마지막 ReLU32개가0이므로 최종16D는 마지막 Linear bias 상수이며0벡터는 아니다. 본53입력에서 모두 확인했다. V6 model0/1000은 반응하고 가용model2000부터37100까지 본 입력에서 반응하지 않았다. 정확한 발생 iteration이나 모든 입력에 대한 전역적 비활성화를 입증한 것은 아니다.

RSL-RL은 ReLU 객체를1/3/5번 위치에서 재사용하므로 객체 hook을 층 번호로 오인하지 않도록 실제 Sequential을 인덱스별로 실행하고 각 결과를 clone했다. 그 결과와 actual encoder.forward 일치를 확인했다. 독립 tensor 계산으로 V6_37100/V6_1000/V2의53입력·각 층·인코더·actor 차이를 대조했고 최대 오차0이었다.

## OBB 이전 Position 정책

Position 입력은 `[valid, root_x, root_y, root_z]`다. Holding-v0는10슬롯40D·Robot Root 좌표, Relative 계열은16슬롯64D·EEF 좌표다. 아래4개 학습 checkpoint를 실제 클래스에 strict load했다.

OBB 중심을 잘라 쓰지 않고 기존 장면의 physical object root world 위치를 각 좌표계로 변환했다. EEF pose는 저장된 perceived target의 world pose와 같은 target의 EEF 상대 OBB pose를 결합해 복원했다. 이는 V6 장면의 root점으로 만든 공통 fixture 검사이며 과거 환경의 native reset/노이즈/가시성을 다시 실행한 관측은 아니다. Position 정책의55/58D direct 입력은0으로 고정해 장애물 인코더 경로의 민감도만 비교했다. 이 조건의 action 값은 실제 제어 성능으로 해석하지 않는다.

| Position 체크포인트 | 물병 제거·빈행 유지 Δencoder | 물병 제거·압축 Δencoder | 부분 제거 출력 변경 |
| --- | ---: | ---: | ---: |
| Holding_v0_900 | 0.020227253 | 0.013425127 | 28/28 |
| Relative_v3_8700 | 0.152841449 | 0.401752174 | 28/28 |
| Relative_v2_1_9700 | 0.260908008 | 1.184734106 | 28/28 |
| Relative_IK_4250 | 0.158169344 | 0.438784331 | 28/28 |

4개 정책 모두28개 부분 제거에서 출력이 달라졌다. 따라서 일부 장애물 제거를 검사 코드가 놓쳐 항상 같은 결과가 나온 것은 아니다. 이 결과는 실제 회피 성공이나 관측 제거 후 충돌 증가를 입증하지 않는다.

## 산출물과 검증

- [물병만 제거한 실제 입력 전후 CSV](../../../../outputs/obstacle_encoder_partial_removal_20261210/bottle_only_inputs.csv)
- [전체53입력·physical ID](../../../../outputs/obstacle_encoder_partial_removal_20261210/input_variants.json)
- [OBB45체크포인트×53변형 CSV](../../../../outputs/obstacle_encoder_partial_removal_20261210/all_variants.csv)
- [OBB checkpoint 경로·SHA·요약](../../../../outputs/obstacle_encoder_partial_removal_20261210/checkpoint_summaries.json)
- [OBB 각 층·16D 출력](../../../../outputs/obstacle_encoder_partial_removal_20261210/detailed_layers.json)
- [Position 입력·층별 값·결과](../../../../outputs/obstacle_encoder_partial_removal_20261210/position_results.json)
- [Position4모델×53변형 CSV](../../../../outputs/obstacle_encoder_partial_removal_20261210/position_variants.csv)
- [Position 좌표 정의·SHA](../../../../outputs/obstacle_encoder_partial_removal_20261210/position_verification.json)
- [통합 독립 검증](../../../../outputs/obstacle_encoder_partial_removal_20261210/independent_verification.json) · [GPU 대조](../../../../outputs/obstacle_encoder_partial_removal_20261210/gpu_check.json)
- [OBB 검사 코드](../../../../outputs/obstacle_encoder_partial_removal_20261210/audit_partial.py) · [Position 검사 코드](../../../../outputs/obstacle_encoder_partial_removal_20261210/audit_position.py) · [독립 검증 코드](../../../../outputs/obstacle_encoder_partial_removal_20261210/verify_independent.py)

```powershell
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/obstacle_encoder_partial_removal_20261210/audit_partial.py
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/obstacle_encoder_partial_removal_20261210/audit_position.py
C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/obstacle_encoder_partial_removal_20261210/verify_independent.py
```

부분 제거28개에 남은 행이 존재하고 원래 값이 보존되는지 확인했다. OBB45개·Position4개 checkpoint와 관련 모델 소스/원본 snapshot SHA 불변을 확인했다. Position 실제 forward와 별도 linear/ReLU 계산은 bitwise 일치했고 독립 검증도4×28=112개 부분 제거의 출력 변화를 확인했다. 문서 기록의 UTF-8 인코딩과 링크도 검사했다. 정책 수정·재학습·추가 회피 성능 평가나 영상 녹화는 하지 않았다.
