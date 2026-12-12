# GoalSpawn-v6-test-v2 100에피소드 평균 보상 타임라인

## 요청과 범위

사용자 요청에 따라 test-v2 최신 체크포인트로 약 100에피소드의 0~10초 보상 평균을 그렸다. 개별 보상 14항과 전체 합계를 모두 제공한다. 누적 보상이 아니라 제어 스텝마다 실제 지급된 가중치·dt 포함 보상이다.

- Task: `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6-test-v2`.
- 체크포인트: `logs/TEMP/2026-12-12/inspire_sweep_prof_final_goal_spawn_v6-test-v2/2026-12-12_14-33-14/model_21950.pt`.
- SHA256: `e09d7fee2774bd778a43d130a5a0ee7b691ca9eef18148f68330e5cec6b22d04`.
- 100개 병렬 환경의 첫 에피소드만 사용, seed42, deterministic inference, 원래 관측 noise·물리·보상·reset·종료 설정 유지.
- RTX4070, headless, dt0.02초, 500스텝. 전체 에피소드 100개 종료를 확인했다.

## 구현과 전후 차이

환경·정책·기존 스크립트는 수정하지 않았다. 요청 전에는 이 체크포인트의 평균 타임라인 산출물이 없었고, 요청 후 `outputs/test_v2_reward_timeline_20261212/`에 `collect.py`, `plot.py`, 원시 trace와 설정 스냅샷, 집계 CSV 및 PNG/SVG/PDF가 추가되었다.

`RewardManager.compute`의 원본을 정확히 한 번 호출한 뒤 `_step_reward * dt`와 원본 total을 복사한다. 자동 reset 이전에 종료 여부를 기록하므로 terminal 보상을 보존하며, 후속 에피소드는 집계에서 제외한다. 보상 함수 호출·입력·가중치는 변경하지 않았다. 100개 표본의 고정 평균이며 조기 종료 뒤 기여는 0이다. 샘플은 스텝 끝 0.02~10초, 표시 축은 0~10초이고 평활화나 t0 보상 삽입은 없다.

녹화 없이 계측만 수행했다. GPU 메모리 여유를 위해 기존 계측 실행기의 방식대로 `gpu_found_lost_aggregate_pairs_capacity`만 2^22에서 2^21로 낮췄다. 이는 실행 시 버퍼 예약이며 자산·접촉·solver 설정은 유지했다. `logs/rsl_rl`과 원본 체크포인트에는 쓰지 않았다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/test_v2_reward_timeline_20261212/collect.py --headless
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/test_v2_reward_timeline_20261212/plot.py
```

## 최종 대조와 검증 결과

- native headless 실행 완료, 500스텝·100개 첫 에피소드 종료 확인. 순수 rollout 약54.08초.
- 스텝별 14항 합과 원본 total의 최대 차이 `1.1920928955078125e-07`.
- 평균 14항 합과 평균 total의 최대 차이 `4.3179586295405414e-09`.
- finite 검사, 에피소드당 terminal 1회, 실제 길이와 유효 스텝 수 일치, 체크포인트 실행 전후 SHA256 일치.
- 평균 에피소드 길이 9.9202초, 최단2.02초, 최장10초. 평균 에피소드 return8.46636543.
- `mean_reward_overlay`는 공통 y축에 모든 항·합계를 겹쳐 표시한다. `mean_reward_all_terms`는 작은 항도 볼 수 있도록 개별 y축을 사용하며 전체 합계에 ±1SEM을 표시한다. 두 PNG를 직접 열어 범례·축·14항·전체 합계의 표시를 확인했다.
- 주요 양의 평균 에피소드 기여: sweep_progress4.84036, contact_formation3.55063, reaching2.36759. 작은 항과 음수 비용도 모두 생략 없이 CSV와 그림에 포함한다.

## 산출물과 한계

산출물은 workspace 루트의 `outputs/test_v2_reward_timeline_20261212/`에 있으며 `trace.npz`, `initial_scene.npz`, `environment.yaml`, `agent.yaml`, `metadata.json`, `summary.json`, `mean_rewards.csv`, `episodes.csv`와 두 그래프의 PNG/SVG/PDF를 포함한다. 학습 로그의 Episode_Reward 값(에피소드 누적/10초)과 본 스텝 보상 그래프는 정의가 다르다.

단일 seed·단일 checkpoint의 100개 native 샘플이다. 여러 학습 seed나 전체 배치 분포를 대표하는 성능 검증은 아니다. 계측 hook이 없는 경로와 전 rollout 물리 상태의 동일성은 별도 검증하지 않았으며, 버퍼 용량 변경의 이번 checkpoint에 대한 완전 동등성 실험도 수행하지 않았다. SEM은 이 표본의 에피소드 간 평균 오차이며 학습 불확실성을 뜻하지 않는다.

## 후속 요청: 공통 축의 누적 보상

사용자가 모든 보상 항목의 상대 크기를 한 그래프에서 비교하고 누적 보상으로 변경하도록 요청했다. 같은 원시 100에피소드를 재사용하여 `plot.py`에 누적 겹침 그래프를 추가했다. 환경 재실행이나 기존 결과 삭제는 없다.

dt가 이미 포함된 각 스텝 기여를 시간축으로 단순 합산하며 dt를 다시 곱하지 않는다. t0은 누적값0이고 조기 종료 뒤에는 마지막 누적값을 유지한다. 100개 고정 분모와 0~10초 공통 x축·단일 선형 y축을 사용한다. 범례에 10초 최종값을 표시한다. 전체 합계는 검은색이며 14항을 모두 포함한다.

추가 산출물은 `mean_cumulative_reward_overlay.png`, `.svg`, `.pdf` 및 `mean_cumulative_rewards.csv`이다. 누적 14항 합과 누적 total 일치, 최종 항별 누적값과 독립 에피소드 return 평균 일치, 최종 total8.46636543 일치를 assert로 검사한다. 기존 스텝 그래프·집계도 보존한다.
