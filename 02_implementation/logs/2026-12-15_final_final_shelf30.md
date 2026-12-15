# Final-Final-v0 네 환경의 선반 종료 기준 및 실패 보상 변경

2026-12-15 · workspace main `0f18887`, 문서 main `b7306b8`. 기존 작업트리의 Stablized 구현과 관련 문서, IsaacLab 변경을 보존했다. [환경 명세](../environments/AFTER_FINAL_FINAL_V0.md#손목-30-mm와-선반-실패-비용) · [Pull의 기존 설계](2026-12-14_pull_shelf_update.md)

## 요청과 적용 범위

일반 v0, High-Freq, All, Stablized에서 손목이 선반 상면에 10 mm 더 접근할 수 있도록 하고 선반 실패 비용을 −75로 변경했다. 네 환경은 [공통 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py)과 [보상 클래스](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/rewards/after_final_final.py)를 공유한다.

| 항목 | 변경 전 | 변경 후 |
|---|---|---|
| 손목 높이 종료 | 40 mm 미만 | 30 mm 미만 |
| 실패 비용 조건 | 손목 30 mm 미만 또는 선반 속도 초과 | 해당 스텝의 선반 실패 종료 전체 |
| 한 번의 실패 비용 | −3 또는 변위만 초과하면 0 | −75 |

[Pull의 실패 보상 함수](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/prof_revision.py)를 재사용했다. 종료 마스크를 정책 시간 간격으로 나누고 보상 관리자가 같은 간격을 곱한다. 중복 조건도 −75 한 번이다. 선반 속도 지표 0.1 초과와 변위 50 mm 초과, 손가락 검사 비활성, 선반 근접 비용 −0.5, 목표 반경은 유지했다.

## 대조와 검증

- [변경 전 구성](../../../../outputs/final_final_shelf30_20261215/before.json)과 [변경 내역](../../../../outputs/final_final_shelf30_20261215/delta.json)을 비교했다. 네 환경에서 각각 손목 종료 높이, 보상 함수와 가중치만 변경됐다. 등록, 런타임, PPO, 관측, 제어, 배치, 물성, 커리큘럼 및 나머지 보상과 종료는 동일하다. After-Final-v1과 Fast Pull v6의 전체 설정은 그대로다.
- [검사 코드](../../../../outputs/final_final_shelf30_20261215/check.py)를 [일반 v0](../../../../outputs/final_final_shelf30_20261215/check0.log), [High-Freq](../../../../outputs/final_final_shelf30_20261215/check1.log), [Stablized](../../../../outputs/final_final_shelf30_20261215/check2.log), [All](../../../../outputs/final_final_shelf30_20261215/check3.log)에 각각 적용했다. 각 16환경, 시드 42, GPU headless 6스텝 중 한 스텝에서 종료 함수에 합성 경계 입력을 넣고 실제 보상 관리자의 해당 항 기여를 확인했다.
- 29.999 mm에서 −75, 30·30.001·35 mm에서 0이었다. 속도 지표 0.1과 변위 50 mm에서는 0, 각 기준을 단독으로 초과하거나 세 조건이 겹칠 때 −75였다. 다음 스텝에 선반 실패를 해제하자 비용은 0으로 돌아왔다. 시간 만료 8건과 관측·보상의 유한성도 확인했다.
- [회귀 검사](../../../../outputs/final_final_shelf30_20261215/regression.log) 320건을 통과했다. ONNX 관련 사용 중단 예정 경고가 1건 있었다. 실제 손의 선반 접촉 빈도와 학습 성공률, 조기 종료 선택의 변화는 측정하지 않았다.
