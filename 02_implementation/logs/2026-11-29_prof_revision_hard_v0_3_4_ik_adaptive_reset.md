# Hard-v0_3_4-IK 실패 행의 적응형 배치 복구

2026-11-29. 사용자가 [Circle reset 진단](2026-11-29_prof_revision_hard_v0_3_4_ik_circle_reset_diagnosis.md)의 권장 해결책 수행을 요청했다. 새 환경 생성 없이 `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK`를 직접 수정했다. 기준 HEAD는 `f038bcf3b525bb1bde83ee357004b715e9ddfe26`, 시작 당시 IsaacLab submodule의 사용자 변경을 보존했다.

## 원인과 구현

긴 이동·6개 장애물 조합에서5mm 인증 셀이 작은 구석 공간을 제외한다. 같은 격자에서 순위만 바꾸는9회 시도로는 배치가 불가능하지만 더 작은 인증 셀에는 안전한 해가 존재했다.

| 항목 | 변경 전 | 변경 후 |
| --- | --- | --- |
| 정상 배치 | 5mm 최초1회+순위변경8회 | 동일 출력·동일 RNG 소비 |
| 위 시도에서 실패한 행 | 전체 batch 예외 | 2.5mm→1.25mm 각최대256회 독립 재배치 |
| 재배치 입력 | start/goal/count/선택ID/크기/yaw | 모두 고정, 해당 행의 장애물 전체 재배치 |
| 안전 조건 | 외접원+clearance, 이동·접근선분 예약 | 동일 조건, 해상도별 반대각선+epsilon으로 인증 |
| 세분화 후보 | 없음 | 최소 active 반경으로 안전하게 압축, 모든 slot의 유효 셀 포함 |
| 후보16,000개 초과 | Warp kernel 적용 불가 | 전체 후보를 유지하는 Torch 경로 |
| 예산 소진 | 텍스트 일부 값 | 기존 예외에 full replay dump 경로 추가 |
| 계측 | rank retries | refined fraction/attempts/최소 사용해상도 추가 |

자식 `ProfRevisionWideLayout`에만 복구 기능을 둔다. `CircleResetLayout.sample`에는 선택적인 context selector·임의 중심좌표 반환·failure recorder 연결을 추가했다. 기존 인스턴스는 원래 selector 호출·좌표 계산·오류 payload를 유지한다. 복구한 행도 원래 draw의 yaw를 유지하고 위치만 바꾼다. 원형 배치 검사는 yaw에 독립이다.

추가 격자는 첫 실패 때만 생성·cache한다. 해상도별 최대256회이며 기존 layout generator에서 새 draw를 뽑는다. 기본 성공 경로에는 추가 draw가 없다. command/count를 재추첨하거나 clearance를 줄이지 않는다. 모든 해상도에서 소진되면 기존 예외로 중단하므로 무한 재시도는 없다.

## 범위와 최종 계약 대조

| 파일 | 변경 |
| --- | --- |
| `mdp/common/prof_revision_layout.py` | 자식 전용 세분화·계측·재현자료 저장 |
| `mdp/common/wrench_refactor_layout.py` | opt-in selector context/center/failure 연결 |
| `mdp/event_functions/prof_revision.py` | 자식 dump 경로 및 reset 진단3개 |
| `tests/test_prof_revision_hard_v0_3_4_ik.py` | 오류기하·CPU/GPU·비대칭root·ID순서·RNG·dump·큰 후보집합 회귀 |

실제 Sim에서 HEAD의 모든 ProfRevision EnvCfg/PPO Cfg `to_dict()`와 현재값이 완전히 같았다. 등록·상속·runtime·Scene/Command/Event term 구성·관측108/176D·행동12D·보상14항/계수·종료·10초·성공3cm·빈curriculum·물리주기·IK 설정에는 차이가 없다. 부모 Circle sampler와 자식 Wide 정상 경로 모두 전체/부분ID에 대해 HEAD의5개 반환 tensor 및 최종 RNG state가 비트 단위로 일치했다.

새 진단 키는 `Reset/layout_refined_fraction`, `Reset/layout_refined_attempts`, `Reset/layout_cell_size_m`다. 마지막 키는 해당 reset에서 성공에 사용한 최소 해상도이며 fallback이 없으면 기본값이다. 기존 `Reset/layout_resamples=0`은 command 재추첨이 없으므로 유지한다. observer의 기존 target-only 퇴역 fallback은 변경하지 않았다.

실패 시 `env.cfg.log_dir/circle_layout_failure_<uuid>.pt`를 저장한다. 독립 layout에서 경로가 없으면 `outputs/circle_layout_failures`를 사용한다. env_ids·실패mask·bounds·spawn_z·offset·expanded 반지름·selected·requested·start/goal·원본draws·부분root·실패slot·seed·sample 전후RNG·command params·격자/epsilon·해상도별 후보수/시도수·마지막fallback draw를 CPU 자료로 남긴다. OS 저장 오류는 원래 예외의 dump 필드에 포함한다.

## 검증 결과

Windows11·RTX4070·PyTorch2.7.0+cu128·Warp1.15.0·Isaac Sim5.1에서 실행했다. 산출물은 workspace `outputs/circle_reset_fix_validation`이다. 기존 `logs/TEMP`·`logs/rsl_rl`·원본 checkpoint는 수정하지 않았다.

| 검사 | 결과 |
| --- | --- |
| 수정 전 고정 회귀 | 실제 Circle reset 예외 및 dump 부재 확인 |
| 자식 전체 검사 | 14 passed; CPU/GPU 오류기하·반복성 포함 |
| 부모 Fast Reset | 8 passed, 명시적 stress·USD native경로 필요2개 skip |
| Stabilize 회귀 | 95 passed; 기존 selector와오류 payload 보존 포함 |
| GPU 보고기하256행 | 전부2.5mm 복구, 총3,688시도, 독립 scalar 안전거리 검사 통과 |
| 위 최소 추가 여유 | expanded 반지름 조건보다0.375343mm 추가 여유 |
| 논리2048행×100배치 | 204,800장면 통과, 실제64환경 캡처형상 반복, 이번 draw에서fallback0 |
| 실제 Sim64환경 | 전체reset4회,강제fallback230행·20step,IK/간격/손 초기목표 통과 |
| 실제 부분reset | 8행 갱신,나머지56행 joint/물체state 비트 보존 |
| 실제 자동reset | timeout의64행 자동reset 통과 |
| 기본경로 | 실제형상에서 수정전후 전체/부분ID 출력·RNG 일치 |
| checkpoint재개 | 원본model14400 로드,64환경 PPO1회 완료 |
| 재개결과 | value0.2370775·surrogate−0.0335726,132tensor finite,actor/critic 갱신 |

기하 stress에는 PhysX/IK를 포함하지 않는다. 실제 Sim 강제 검사는 coarse selector 결과만 실패로 표시하여 실제형상·명령·count와 이후IK/observer/runtime을 실행한 것이며 일반 학습의 fallback 빈도 측정은 아니다. 강제full reset은 약297~442ms였으며 성능 보장은 아니다.

첫 실제Sim 시도는 샌드박스의 필수USD 접근 실패로 장면 생성 전에 멈췄다. 자산·캐시 접근이 가능한 실행으로 검증을 완료했다. 부모검사를 같은 프로세스에 합친 첫 실행은 기존 `/tmp` Warp cache 쓰기 권한으로15개 실패했다. 파일별 실행 및workspace cache 지정 후 최종 결과는 위와 같다.

[실제 Sim 검증기](../../../../outputs/circle_reset_fix_validation/live_check.py) · [실제 결과](../../../../outputs/circle_reset_fix_validation/live_report.json) · [GPU 검증기](../../../../outputs/circle_reset_fix_validation/gpu_check.py) · [GPU 결과](../../../../outputs/circle_reset_fix_validation/gpu_report.json) · [재개 상태](../../../../outputs/circle_reset_fix_validation/train_resume/training_status.json) · [재개 유한성·갱신 검사](../../../../outputs/circle_reset_fix_validation/train_report.json)

workspace root에서 실행한 명령이다.

```powershell
$validationPython = 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe'
& $validationPython -m pytest src/inspire_sweep_baseline/tests/test_prof_revision_hard_v0_3_4_ik.py -q -p no:cacheprovider
& $validationPython outputs/circle_reset_fix_validation/gpu_check.py
& $validationPython outputs/circle_reset_fix_validation/live_check.py --headless --device cuda:0
& $validationPython src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK --num_envs 64 --headless --seed 42 --max_iterations 1 --resilient-attempt-dir outputs/circle_reset_fix_validation/train_resume --resilient-target-iterations 14401 --resilient-checkpoint logs/TEMP/2026-11-29/inspire_sweep_prof_revision_hard_v0_3_4_ik/2026-11-28_20-34-51/model_14400.pt
```

검증재개는 restored14400에서1회 update했다. RSL-RL은 마지막index를 저장하므로 새산출물도 `outputs/circle_reset_fix_validation/train_resume/model_14400.pt`이며 원본과 다른파일이다. 감독상태 target14401·last14400은 이규약에 따른다. 이후 장기학습은 실행하지 않았다.

## 원래 컴퓨터에서 재개

수정한3개 production 파일을 함께 적용한 뒤 기존checkpoint를 지정한다. 아래는 원래 run 위치 기준이며 실제위치가 다르면 checkpoint 경로를 바꾼다.

```bash
python src/inspire_sweep_baseline/scripts/train.py \
  --task Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK \
  --num_envs 2048 --headless --resume \
  --checkpoint logs/rsl_rl/inspire_sweep_prof_revision_hard_v0_3_4_ik/2026-11-28_20-34-51/model_14400.pt
```

모델·optimizer는 이어받지만 환경/RNG 전체snapshot을 복원하는 재개는 아니다. 저장14400 이후 기록14419까지의 update는 원본checkpoint에 없다.

미검증: 실제2048 PhysX clone의장기부하·원본실패직전RNG의완전복원·모든형상/목표의성공보장·장기학습성능. 실제로불가능하거나 예산안에못찾는조합은 상세자료를저장하고중단한다. 세분화가 발생하면 기존5mm후보밖의안전한위치도 사용하므로 해당장면의배치위치분포는 넓어진다.

문서·정적 검증: 변경한문서와README의 math 검사 및두저장소 `git diff --check`,수정production3파일의 `py_compile` 통과. 링크검사에서 이번추가링크 오류는없다. 패키지README의기존 `FINAL_GOAL_ACCURACY_V0_2_ENVIRONMENT.md` 누락링크1개는HEAD에도존재하며 이번배치수정범위밖이므로보존했다.
