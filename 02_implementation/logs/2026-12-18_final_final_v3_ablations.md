# 2026-12-18 Final-Final-v3 관측 제거 실험

## 목적과 적용 범위

부모 `583aeb7`의 [v3 관측 제거 실험](../environments/AFTER_FINAL_FINAL_V3.md#관측-제거-실험) 네 가지를 추가했다. 손목 F/T, 촉각, 두 관측의 합, 장애물 압축의 기여도를 각각 비교하기 위한 실험이다. [Gym 등록](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/__init__.py)에서 기존 AfterFinalFinalV1Env 런타임을 사용한다. [환경 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py)과 [PPO 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/after_final_final_ppo_cfg.py)은 각각 AfterFinalFinalV3EnvCfg와 AfterFinalFinalV3PPORunnerCfg를 직접 상속한다.

## 전체 설정 대조

[부모 설정](../../../../outputs/final_v3_ablations_20261218/parent.json)은 이전 v3 검증 시 추출한 설정이다. 네 파생 설정 생성 전후 부모의 실제 등록, 완전한 EnvCfg와 PPO를 다시 추출해 일치함을 확인했다. [변경 경로](../../../../outputs/final_v3_ablations_20261218/delta.json)는 각 환경의 EnvCfg와 PPO 등록 경로, experiment_name 세 곳에 아래 차이를 더한 결과다.

| 접미사 | 추가 변경 경로 | 전체 차이 수 | actor와 critic의 입력 |
|---|---|---:|---:|
| wo_FT | policy.wrist_wrench를 제거하고 두 모델의 raw_observation_dim을 102로 변경 | 6 | 118 |
| wo_Tactile | policy.tactile을 제거하고 두 모델의 raw_observation_dim을 91로 변경 | 6 | 107 |
| wo_Sensor | 두 관측을 제거하고 두 모델의 raw_observation_dim을 85로 변경 | 7 | 101 |
| wo_Encoder | 두 모델을 ProfFinalFlattenModel로 변경하고 양쪽에서 전용 인코더 설정 6개씩 제외 | 17 | 284 |

기존 [관측 순서](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observations/prof_revision.py)의 공통 85차원 다음에 촉각 17차원과 손목 6차원이 온다. 남는 항목의 순서와 잡음, 스케일, [장애물 슬롯 정렬](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/prof_final.py)은 유지한다. wo_Encoder는 장애물 176차원을 입력에 직접 연결한다. 그 외 세 실험에서는 부모의 독립적인 LeakyReLU 인코더를 유지한다.

장면, 물체 종류 및 물성, 센서, 명령, 이벤트와 리셋, 액션, 보상, 종료, 커리큘럼, 로그 항목, PPO 알고리즘과 출력 분포의 설정 차이는 없었다. [손목 변화 비용](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/contact_sweep_clutter_fusion.py)은 관측을 제거한 경우에도 별도 PureWristWrench 판독기를 사용한다.

## 검증

- [등록 및 모델 검사](../../../../outputs/final_v3_ablations_20261218/contract.py)에서 초기 검사 도구가 RSL-RL 이전 호환 설정을 그대로 전달해 stochastic 인수 오류가 났다. 학습 코드와 같은 handle_deprecated_rsl_rl_cfg 변환을 검사 도구에도 적용한 후 [전체 대조](../../../../outputs/final_v3_ablations_20261218/contract.log)를 통과했다. 각 actor와 critic의 차원, 원본 슬롯 값, 인코더 파라미터 유무와 TorchScript 출력 일치를 확인했다.
- 기존 목표 반경 경계, 커리큘럼 전환·되감기, 센서별 입력과 인코더·모델 내보내기를 포함해 [40개 테스트](../../../../outputs/final_v3_ablations_20261218/suite.log)가 통과했다.
- [학습 결과](../../../../outputs/final_v3_ablations_20261218/summary.json)는 각 환경에서 64개 병렬 환경, 시드 42, 36스텝씩 PPO 2회, 총 4,608스텝이다. [검사](../../../../outputs/final_v3_ablations_20261218/verify.py)에서 네 환경의 실제 관측 폭과 센서 항목, 스칼라 229종과 최종 모델의 유한성, 두 체크포인트 간 actor·critic 첫 층 갱신을 확인했다. 세 센서 실험에서 인코더도 갱신됐고 wo_Encoder 체크포인트에는 인코더 파라미터가 없었다.
- 대규모 학습 시간, 수렴과 성공률의 차이는 검증하지 않았다. 검증 로그는 별도 outputs에 보관했다.

```powershell
$ab = "outputs/final_v3_ablations_20261218"
python -m pytest -q src/inspire_sweep_baseline/tests -k 'after_final_final or prof_final_models or prof_final_encoder_variants' --disable-warnings --maxfail=1 --basetemp="$ab/pytest"
python "$ab/contract.py"
foreach ($suffix in @('wo_FT','wo_Tactile','wo_Sensor','wo_Encoder')) {
    python src/inspire_sweep_baseline/scripts/train.py --task "Inspire-Sweep-After-Final-Final-v3-$suffix" --num_envs 64 --headless --seed 42 --max_iterations 2 --resilient-attempt-dir "$ab/$suffix" --resilient-target-iterations 2 *> "$ab/$suffix.log"
}
python "$ab/verify.py"
```
