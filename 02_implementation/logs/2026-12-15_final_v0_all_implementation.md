# Final-Final-v0-All 좌우 목표의 손 시작 커리큘럼 구현

2026-12-15 · 작업 공간 main f219a99와 작업트리의 일반 v0, High-Freq를 기준으로 삼았다. 기존 미커밋 코드와 IsaacLab 서브모듈 변경을 보존했다. [설계](../../01_plan/environments/2026-12-15_FINAL_V0_ALL_SPAWN_PLAN.md) · [실행과 단계표](../environments/AFTER_FINAL_FINAL_V0.md#all-파생-환경) · [배치도](../../03_assets/final-v0-all-spawn.html)

## 요청과 최종 대조

일반 v0에서 좌우 밀기를 먼저 학습하고 차츰 목표 쪽에서도 시작하게 하는 안을 승인받았다. 같은 쪽을 최대 30% 확률로 요청한다. 배치 실패가 학습 전체를 중단하지 않도록 행별 대체와 복구 경로를 확인했다.

| 구분 | 부모 | All |
|---|---|---|
| Gym | `Inspire-Sweep-After-Final-Final-v0` | `Inspire-Sweep-After-Final-Final-v0-All` |
| EnvCfg | `AfterFinalFinalV0EnvCfg` | 직계 자식 `AfterFinalFinalV0AllEnvCfg` |
| 실행 클래스 | `AfterFinalFinalV0Env` | 직계 자식 `AfterFinalFinalV0AllEnv`가 쪽 선택 RNG와 배치 후 통계를 관리 |
| PPO | `AfterFinalFinalV0PPORunnerCfg` | 직계 자식 `AfterFinalFinalV0AllPPORunnerCfg`에서 실험명만 `inspire_sweep_after_final_final_v0_all` |
| 리셋 | `sample_revision_spawn_scene` | `sample_all_spawn_scene`가 같은 샘플러에 선택적으로 요청 상태 전달 |
| 커리큘럼 | 기존 4개 term | 동일한 4개에 `same_side_probability`와 `same_side_limit_m` 추가 |
| 관측·보상·종료·제어 | 108+176, 보상 14개, 종료 5개, 12D, 100/50 Hz | 변경 없음. 손목 종료 40 mm와 독립 실패 비용 30 mm 유지 |

[수정 전 설정](../../../../outputs/final_v0_all_20261215/before.json)과 [최종 자식 설정](../../../../outputs/final_v0_all_20261215/all.json)을 비교했다. 등록 경로 3개, 실험명, 샘플러, 신규 일정 2개가 차이의 전부다. 수정 전후 일반 v0, High-Freq, After-Final-v1, Fast Pull v6의 등록과 전체 설정은 같았다. 공통 함수의 선택 인자는 미지정 시 기존 경로를 유지한다.

## 배치 실패와 예외 검토

- 선반 좌표에서 Pull과 −X를 먼저 제외한다. 별도 난수 생성기에서 목표별로 한 번 요청하고 같은 명령을 시도할 동안 재추첨하지 않는다. 난수 시드는 환경 시드 + 8537이며 0단계에서는 추첨하지 않는다.
- [방향 판정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_directions.py), [새 자세](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_initial_pose.py), [공유 자세와 복구](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_revision_spawn.py)에서 같은 쪽을 판정한다. 목표 자체를 반전하지 않아 실제 손 이동 통로를 검사한다. 공유 자세도 현재 타겟 중심과 Y 거리 상한을 다시 적용한다.
- 후보 부족은 완료 마스크로 처리한다. 처음 뽑은 창과 나머지 창에 한 번씩 기회를 주고 같은 쪽 두 번 실패 시 원래 목표로 반대쪽을 시도한다. 반대쪽도 실패하면 해당 행의 명령을 재추첨하고 요청을 갱신한다. 성공한 행은 보존하고 임시 손 예약은 finally에서 해제한다. 새 명령으로 바뀌면 이전 요청은 최종 집계에서 제외한다.
- 일반 v0의 부분 배치와 가시성 실패 시 장애물 예산 축소, 최종 `TargetOccludedError`의 실패 행 재시도를 유지한다. 일반 설정에서는 결합 손 배치가 활성화되어 별도 단일 IK 실패 예외와 구형 고정 예산 소진 예외 경로를 사용하지 않는다. 비정상 자산·잘못된 설정·센서 오류를 일괄 무시하지 않는다. 부모의 명령 탐색과 최종 가림 재시도에는 횟수 상한이 없어 유효한 장면이 영구히 존재하지 않는 조건에서는 대기가 길어질 수 있다.
- 최종 승인된 행만 단계별로 누적한다. `Reset/lateral_requested_fraction`과 `Reset/lateral_same_side_fraction`은 좌우 목표, `Reset/same_side_fallback_fraction`은 그중 같은 쪽을 요청한 행이 분모다. 체크포인트에서 복원하는 값은 일정이며 통계는 새 실행에서 다시 집계한다.

## 검증

1. [회귀 검사](../../../../outputs/final_v0_all_20261215/regression.log) 320건 통과. 기존 ONNX 사용 중단 경고 한 건. [신규 검사](../../../../src/inspire_sweep_baseline/tests/test_after_final_final_all.py)는 일정 전환과 역행, 각도 경계, 두 방향의 간격·상한, 확률, 내부·외부 시작, 강제 실패와 복구를 다룬다. 모의 검사에서 한 행은 40회 연속 실패해도 다른 행을 고정하고 41회째 복구했다. 가시성 실패 시 10 → 5 → 2 → 1 → 0의 예산 감소도 확인했다.
2. [GPU 검사](../../../../outputs/final_v0_all_20261215/final_check.log)는 시드 42, headless, 128환경이다. 0단계 타겟·목표 루트, 타겟 yaw, 외부 여부, 물체 배치, 손 구동, 활성 마스크가 수정 전 부모와 텐서 단위로 같았다. 전체 일정과 역행, 실제 양쪽 간격, 외부 오프셋 및 15스텝 중 64개 행의 강제 시간 만료를 확인했다. 두 번의 20,000회 구간과 35,000회 구간에서 좌우 970건 중 같은 쪽 요청 335건, 실제 290건이었다. 유한 표본의 추첨 편차와 대체가 모두 포함된다.
3. GPU에서 한 행만 최초 스냅샷 가림 예외를 발생시켰다. 두 번째 시도에 복구하고 나머지 127행의 물체 위치가 보존됐다. 별도로 같은 쪽 요청의 모든 손 후보를 거부했을 때 승인된 좌우 목표 106개 중 30개 요청이 모두 반대쪽으로 대체됐다. 공유 자세가 없는 행의 새 IK 병렬 처리도 실제로 호출됐다.
4. 2,048환경 학습은 신규 두 일정만 0~7회에 압축했다. 기존 4개 일정은 정상 초기값이었다. [첫 측정](../../../../outputs/final_v0_all_20261215/audit1.log)에서 회차당 수집·학습 시간 합이 최대 16.06초였다. 공유 자세가 없는 같은 쪽 후보 중 64행 이하의 추가 IK 검사는 최대 8회 × 8개 탐색을 1회 × 64개 병렬 탐색으로 바꿨다. 최대 후보 수와 안전 판정은 같지만 난수 소비 순서는 달라질 수 있다. 큰 배치에는 원래 작업량 상한을 유지한다.

5. [최종 학습 로그](../../../../outputs/final_v0_all_20261215/parallel2048.log)와 [TensorBoard·체크포인트 검사](../../../../outputs/final_v0_all_20261215/audit2.log)에서 시드 42, 2,048환경 headless, PPO 36스텝으로 10회를 완료했다. 수집과 학습 시간 합은 평균 7.748초, 중앙값 7.410초, 최대 9.511초였다. 최종 30%를 적용한 세 회차는 각각 8.843초, 9.290초, 9.511초였다. 두 신규 일정의 20개 기록이 기대값과 일치했고 스칼라 지표와 model_0, model_9의 각 132개 텐서가 유한했다. 시간은 시뮬레이터 초기화를 제외했다.
6. 실제 20,000회 장기 학습과 우회·밀기 성공률은 확인하지 않았다. 2,048환경 시험의 기존 장애물·행동 커리큘럼은 초기 난이도였으며, 128환경에서만 실제 최종 단계의 모든 가중치 및 배치를 함께 적용했다. 강제 실패는 정상 구성의 배치 회복 검증이며 외부 오류나 영구히 불가능한 설정에서의 무중단 보장으로 해석하지 않는다.

## 검증 명령

Isaac Lab Python을 사용했다. `before.py`는 코드 변경 전에 실행한 비교 기준이다. 원자료를 보존하려면 별도 결과 경로를 쓴다.

```powershell
$t = 'src/inspire_sweep_baseline/tests'
$files = Get-ChildItem $t -Filter 'test_*.py' | Where-Object Name -Match '^test_(after_final_final_.*|prof_final_spawn_.*|prof_revision_hard_v0_3_4_ik|prof_revision_precision|prof_revision|prof_revision_short)\.py$' | Select-Object -ExpandProperty FullName
python -m pytest -q @files
$train = (Resolve-Path src/inspire_sweep_baseline/scripts/train.py).Path
Set-Location outputs/final_v0_all_20261215
python final_check.py
$overrides = @()
foreach ($item in 'same_side_probability','same_side_limit_m') {
    foreach ($i in 1..7) { $overrides += "env.curriculum.$item.params.points.$i.0=$i" }
}
python $train --task Inspire-Sweep-After-Final-Final-v0-All --num_envs 2048 --headless --seed 42 --max_iterations 10 --resilient-attempt-dir parallel2048 --resilient-target-iterations 10 @overrides
python audit.py parallel2048
```
