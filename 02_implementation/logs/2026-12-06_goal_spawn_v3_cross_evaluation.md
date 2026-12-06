# GoalSpawn-v3 배치 가설 교차 평가

## 요청과 변경 범위

GoalSpawn-v3 정책을 Revision IK-v3-1 원본 환경에서 실행하여 성공률 회복 여부를 확인하고, GoalSpawn 원본 환경의 실패 조건을 조사했다. 환경 수정이나 재학습은 요청하지 않았으므로 프로덕션 코드는 보존했다. 평가 실행기·원시 결과·분석은 workspace `outputs/goal_spawn_v3_cross_eval`에만 추가했다.

기준 workspace commit은 `d937dc32a0c01bcadb999c06d40aa41fb7749976`, 문서 저장소 commit은 `6b7c4791bfd3be958e599d90e9ddd88dc3670903`이다. 시작 시 IsaacLab 및 videos 사용자 상태와 기존 `2026-12-05_prof_final_goal_spawn_v3.md` 수정이 있었으며 보존했다.

원본 환경 ID는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v3`, `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-1`이다. Final은 GoalSpawnV3→V2→V1→독립 Final 구성, Revision은 IKV3_1→IKV3 계열이다. 각 환경의 등록·EnvCfg·runtime은 변경하지 않고 정책만 교차 로드했다.

변경 전에는 이번 체크포인트 조합의 교차 평가 자료가 없었다. 변경 후 실제 원본 물리 rollout, reset 전 종료 결과, 재현 seed, 장면·관측 tensor 및 층화 통계를 보존한다. 사용자 정책/모델·학습 로그와 환경 동작에는 변경이 없다.

전체 결과와 재현 명령은 [평가 산출물](../../../../outputs/goal_spawn_v3_cross_eval/README.md)에 있다. 다음은 그 실행 결과의 기록이다.

# GoalSpawn-v3 / Revision IK-v3-1 cross evaluation

2026-12-06. Evaluate the placement-difficulty hypothesis with saved policies and native simulation. No training or production environment changes.

## Method

- Full-sensor GoalSpawn checkpoint: `model_9450.pt`; Revision checkpoint: `model_14050.pt`. Exact paths and SHA256 are in `audit.json`.
- Original registered tasks; 256 clones per seed, seeds 1711 and 1912. Deterministic inference; one complete first episode per clone, 10 s / 500 control steps.
- Capture outcomes immediately before automatic reset. Success is the native predicate at timeout: clean tracked OBB XY distance <= 3 cm, with native failure exclusions.
- Report success/all completed episodes and success/timeout episodes separately. The latter corresponds to the TensorBoard metric definition. Training action sampling differs from deterministic evaluation.
- Both inputs are policy108 + obstacle176; both actor and critic consume these groups. No privileged current object observations were added.
- Evaluation-only settings disable debug visualizers and reduce the PhysX found/lost pair buffer to 2^22. All task, reward, action, termination and spawn rules remain native.
- Initial scene snapshots, joint states and observation tensors are retained in per-run `.pt` files. JSON retains terminal outcomes, contact counts, initial features and trajectories every 25 control steps.

## TensorBoard check

| Policy | Last timeout success | Mean of 100 values ending at checkpoint | Checkpoint iteration |
| --- | ---: | ---: | ---: |
| goalspawn | 50.52% | 48.13% | 9450 |
| revision | 79.80% | 81.30% | 14050 |

These scalar values are logged running rates, not independent episode counts; they are not used as statistical samples.

## Native and cross-policy results

| Policy / environment | Success / all | Rate | Wilson 95% interval | Success / timeout | Rate |
| --- | ---: | ---: | --- | ---: | ---: |
| GoalSpawn policy / GoalSpawn-v3 | 218/512 | 42.58% | 38.37%–46.90% | 218/497 | 43.86% |
| GoalSpawn policy / Revision IK-v3-1 | 245/512 | 47.85% | 43.56%–52.18% | 245/505 | 48.51% |
| Revision policy / Revision IK-v3-1 | 393/512 | 76.76% | 72.91%–80.21% | 393/494 | 79.55% |
| Revision policy / GoalSpawn-v3 | 212/512 | 41.41% | 37.22%–45.72% | 212/462 | 45.89% |

Wilson intervals are descriptive and assume independent episodes; shared seeds and shared proposal banks can create dependencies. Per-seed counts are in `summary.json`.

## Paired native scenes

| Environment / seed | Identical initial physical hash | Both success | GoalSpawn only | Revision only | Both fail |
| --- | --- | ---: | ---: | ---: | ---: |
| revision / 1711 | True | 102 | 16 | 92 | 46 |
| revision / 1912 | True | 110 | 17 | 89 | 40 |
| goalspawn / 1711 | True | 76 | 39 | 38 | 103 |
| goalspawn / 1912 | True | 62 | 41 | 36 | 117 |

On native GoalSpawn scenes (n=512), both policies succeeded on 138; GoalSpawn alone on 80; Revision alone on 74; both failed on 220.
The Revision-only successes establish feasibility for that subset of GoalSpawn-policy failures. Shared failures remain unresolved, not proven impossible.

## Perception-only control

GoalSpawn policy on Revision, seed1711: native perception 118/256; Final upright perception 124/256. Same initial physical hash: True.
Only the reset perception sampler is replaced inside the evaluation process; native Revision scene generation and physics are retained. This does not isolate every other between-environment difference.

## GoalSpawn native failure associations

These are exploratory groups, not causal interventions. All strata, including less favorable evidence, are in `strata.csv`.

| Feature | Group | Success / episodes | Rate |
| --- | --- | ---: | ---: |
| direction | Left | 106/222 | 47.75% |
| direction | Pull | 1/39 | 2.56% |
| direction | Push | 24/52 | 46.15% |
| direction | Right | 87/199 | 43.72% |
| goal_side | along_goal | 1/31 | 3.23% |
| goal_side | behind_0-10cm | 48/189 | 25.40% |
| goal_side | behind_10cm+ | 169/292 | 57.88% |
| approach_angle | 30-60deg | 85/158 | 53.80% |
| approach_angle | 60-90deg | 47/199 | 23.62% |
| approach_angle | <30deg | 85/124 | 68.55% |
| approach_angle | >=90deg | 1/31 | 3.23% |
| approach_lateral | 10-15cm | 48/115 | 41.74% |
| approach_lateral | 5-10cm | 50/72 | 69.44% |
| approach_lateral | <5cm | 41/70 | 58.57% |
| approach_lateral | >=15cm | 79/255 | 30.98% |
| target_abs_y | 20-30cm | 58/152 | 38.16% |
| target_abs_y | <20cm | 146/294 | 49.66% |
| target_abs_y | >=30cm | 14/66 | 21.21% |
| goal_distance | 10-12.5cm | 60/140 | 42.86% |
| goal_distance | <10cm | 118/255 | 46.27% |
| goal_distance | >=12.5cm | 40/117 | 34.19% |
| hand_bottom_gap | 5-10cm | 22/59 | 37.29% |
| hand_bottom_gap | <2.5cm | 106/239 | 44.35% |
| hand_bottom_gap | >=10cm_or_unavailable | 90/214 | 42.06% |
| obstacles | 0 | 16/46 | 34.78% |
| obstacles | 1-2 | 27/84 | 32.14% |
| obstacles | 3-5 | 71/163 | 43.56% |
| obstacles | 6+ | 104/219 | 47.49% |

Native GoalSpawn failures: 294; with recognized target contact: 280; entered 3cm at least once but ultimately failed: 35; terminal error 3–5cm: 117.

## Measured conclusion

The requested ~80% recovery was not observed: GoalSpawn on Revision was 47.85% over all episodes (48.51% over timeout episodes), versus 42.58% in its native environment. Revision on Revision reproduced 79.55% timeout success.
This does not support the specific prediction that moving the GoalSpawn policy to old placement restores the old success rate. It also does not prove native GoalSpawn scenes are feasible: domain transfer and learned contact strategies remain confounded.
Native failure associations prioritize initial approach alignment, Pull starts, and target positions near shelf Y edges for further controlled placement tests. These data do not justify declaring such scenes physically impossible, nor modifying the production sampler without a separate controlled intervention.

## Interpretation and limits

- The requested recovery to about 80% must be judged from the cross-policy measurements, not inferred from TensorBoard curves.
- A low cross-policy rate does not establish that GoalSpawn placement is sound: initial wrist orientation, contact strategy and observation noise differ between training domains.
- Native failures with prior contact or prior goal entry separate manipulation/retention failures from lack of initial reach. Contact alone does not prove goal reachability.
- Solved-by-another-policy paired episodes demonstrate feasibility for those exact scenes only. Both policies failing does not prove physical impossibility.
- Lateral approach offset is the perpendicular distance from initial EEF XY to the tracked target-to-goal line. goal_side is the signed EEF displacement along that line; negative means behind the target. Approach angle is 0 degrees directly behind and 90 degrees directly to the side.
- Pull is +X within 15 degrees; Push is -X within 15 degrees. Left/Right are remaining negative/positive Y goal directions.
- Hand bottom gap uses FK collision-box lower bounds relative to the support plane. The first cross run preceded this added diagnostic and lacks it.
- A fixed checkpoint is tested for each policy; learning iteration counts differ. No expert planner, retraining, exhaustive reachability proof, or intervention on native placement rules was performed.

## Reproduction

Run from workspace root in the Isaac Lab Python environment:

```powershell
python outputs/goal_spawn_v3_cross_eval/run_matrix.py
python outputs/goal_spawn_v3_cross_eval/run_controls.py
python outputs/goal_spawn_v3_cross_eval/summarize.py
python outputs/goal_spawn_v3_cross_eval/plot_scenes.py
python outputs/goal_spawn_v3_cross_eval/plot_summary.py
python outputs/goal_spawn_v3_cross_eval/verify.py
python outputs/goal_spawn_v3_cross_eval/report.py
```

The original sandbox attempt failed to fetch the remote default ground USD. The identical native evaluation was rerun with approved extended access; no replacement ground or task changes were used.

Production Python hashes and checkpoint hashes are recorded before and after in `audit.json` / `audit_after.json`. Training logs, checkpoints and `logs/rsl_rl` were not changed.

Scene evidence: `native_scenes.png`, selected episode records: `selected_scenes.json`. Initial box projections are physical bounds; plotted red trajectories track the clean visible-OBB representative center, which need not coincide with the full physical object center.

## Final verification

Episode/observation verification: passed. Native/cross paired initial physics and initial observation tensors are checked in `verification.json`.
Production Python / checkpoint / event audit unchanged from initial: True. Production Python files checked: 581.
The result figures were rendered and visually inspected. The new development log passed Markdown math and external-link checks; production environment fixes and retraining were not performed.
