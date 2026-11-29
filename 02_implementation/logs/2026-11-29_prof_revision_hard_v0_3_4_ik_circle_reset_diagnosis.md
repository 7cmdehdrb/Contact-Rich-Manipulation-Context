# Hard-v0_3_4-IK 장기 학습 Circle reset 실패 진단

2026-11-29. 사용자 요청은 다른 컴퓨터에서 발생한 오류의 로그 직접 확인, 원인 및 해결 방법 조사이며 GPU 검증을 허용했다. 환경 코드 수정이나 학습 재시작은 수행하지 않았다.

## 확인한 입력과 변경 범위

- 입력: workspace의 `logs/TEMP/2026-11-29/inspire_sweep_prof_revision_hard_v0_3_4_ik/2026-11-28_20-34-51`.
- 저장된 자료는 TensorBoard event 1개, `params/env.yaml`, `params/agent.yaml`, git diff, checkpoint들이다. 해당 디렉터리에 terminal traceback 파일은 없으므로 예외 전문은 사용자가 제공한 내용을 사용했다.
- 저장된 git commit과 현재 코드 HEAD는 모두 `f038bcf3b525bb1bde83ee357004b715e9ddfe26`. 두 layout 파일에 해당 commit 대비 차이가 없었다.
- 설정: seed42, 2048환경, 36step/update, save_interval50, clearance0.01m, cell_size0.005m, epsilon1e-6, workspace inset0.02m, target spawn extra inset0.06m.
- 변경 전후: 환경·PPO·자산·학습 로그 변경 0. 진단 스크립트·JSON·그림과 이 개발 로그만 문서 저장소에 추가했다. 시작 당시 IsaacLab submodule의 사용자 untracked 상태는 보존했다.

## 학습 로그 직접 검사

[집계 JSON](../../03_assets/artifacts/2026-11-29_circle_reset/log_summary.json)에 98개 scalar tag 전부의 범위·마지막 값·마지막100 평균을 저장했다.

| 항목 | 확인 결과 |
| --- | --- |
| 마지막 기록 iteration | 14419, 총14420회 기록 |
| 첫/마지막 scalar 시각 | 2026-11-28 20:36:22 ~ 2026-11-29 11:49:12 KST |
| 기록 구간 | 약15시간12분50초 |
| 기록된 완료 update 기준 transition 수 | 1,063,157,760 = 14420×36×2048 |
| 마지막 value loss | 0.23681478, 마지막100 평균0.23212232 |
| scalar NaN/Inf | 98개 tag에서 없음 |
| 최신 checkpoint | model_14400.pt, 내부 iter14400 |
| checkpoint 유한성 | actor/critic/optimizer 등을 재귀 검사한132개 tensor 전부 finite |

이는 마지막 저장까지 수치적으로 읽을 수 있음을 확인한 것이다. 전체 학습 성능이나 실제 재개 성공의 검증은 아니다. 오류 stack은 reset layout에서 직접 예외를 발생시키며, 뒤의 USD stage detach 및 unloadAllPlugins 경고는 예외 후 종료 과정에 나타났다. 이 stack의 선행 원인으로 볼 근거가 없다.

## 원인

`ProfRevisionWideLayout.sample()` → `_retry_circle_cells()` → `_select_test_cells()`가 실행된다. `CircleResetLayout.sample()`은 실패한 행이 하나라도 있으면 전체 batch를 `RuntimeError`로 종료한다.

- `requested=6`, 선택 순서 `[6,5,2,1,14,15]`, 확장 반지름 약6.42~7.69cm다. 출력된 `radii`는 실제 외접 반지름에 clearance1cm를 더한 값이다.
- target=(-0.05160278, 0.34332377), goal=(-0.01512530, -0.40799105), 이동거리 약0.752m.
- 이동 선분 전체 및 시작점에서 선반 +X 끝까지의 접근 선분을 장애물 금지영역으로 예약한다.
- 5mm 격자의 각 셀 내부 어디에 jitter하더라도 안전하도록 반대각선 약3.536mm와 epsilon을 거리 조건에 더한다.
- 이 조합은 작은 장애물이 들어갈 수 있는 선반 구석의 좁은 공간을 인증된 셀 목록에서 제거한다. 남은 오른쪽 좁은 영역에 6개를 모두 넣을 수 없다.
- 원본 `failed_slot=4`는 0부터 세어 다섯 번째 장애물에서 실패했다는 뜻이다. 앞서 선택한4개 장애물의 배치를 되돌려 다른 격자로 탐색하지 않고, 같은5mm 격자에서 최초1회+순위 이동8회만 시도한다.

**단순 재시도 횟수 문제만은 아니다. 원래 격자에서 제거된 공간은 같은 격자 재시도로 복구되지 않는다. 반면 물리적 배치 자체가 불가능한 사례도 아니다. 더 작은 격자에서 같은 조건을 만족하는6개 배치를 실제로 찾았다.**

## 재구성의 근거와 한계

오류에는 obstacle expanded radii와 start/goal은 있으나 target bounds, 장애물 offset/yaw, 실패 직전 RNG state가 없다. seed42만으로 긴 학습의 마지막 난수 상태를 복원할 수 없다.

`spawn_revision_objects`의 실제 난수 소비 규칙(2048개 kind draw 후2048개 scale draw)을 Python `random.Random(42)`로 재현했다. env10의 target radius 후보는0.04291267873175587m다. 같은 흐름에서 얻은 obstacle1/2의 cylinder expanded radii는 제공된 오류와 각각 약3.1e-9m, 1.4e-9m 이내로 일치한다. 이는 target 크기 추정의 교차 확인이며 원본 bounds dump를 직접 읽은 것은 아니다.

장애물은 제공된 확장 반지름을 정확히 유지하고 centered bounds로 재구성했다. 원형 배치 가능성은 형상 offset/yaw와 무관하지만 최종 root pose 및 원본 실패 당시의 부분 배치는 완전 재생하지 않았다.

## 재현·가설 검증

실행기: Windows `env_isaaclab` Python, PyTorch2.7.0+cu128, Warp1.15.0, RTX4070. Isaac Sim은 시작하지 않았다. 실제 production layout 및 cooperative Warp selector를 import했고, simulator import를 피하기 위해 tensor math만 별도로 읽었다.

[진단 스크립트](../../03_assets/artifacts/2026-11-29_circle_reset/diagnose.py)는 workspace root에서 실행한다.

```powershell
$diagnosisPython = 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe'
$diagnosisScript = 'example/Contact-Rich-Manipulation-Context/03_assets/artifacts/2026-11-29_circle_reset/diagnose.py'
& $diagnosisPython $diagnosisScript logs
& $diagnosisPython $diagnosisScript replay --n 256
& $diagnosisPython $diagnosisScript geometry
& $diagnosisPython $diagnosisScript replay --n 256 --target-radius 0.04291267873175587
& $diagnosisPython $diagnosisScript replay --n 256 --target-radius 0.04291267873175587 --cell-size 0.0025
& $diagnosisPython $diagnosisScript fallback --n 256
```

기존 production 예외까지 실제로 실행하는 최소 입력은1환경·6장애물·고정start/goal이다. 아래는 같은 고정 기하에서 독립 draw를 바꾼 검사이며, 일반 학습 전체의 발생률은 아니다.

| 검사 | 결과 |
| --- | --- |
| 기본 반지름4cm, 기존5mm+9회 | 256/256 실패, 동일 예외 |
| 추정 반지름4.2913cm, 기존5mm+9회 | 256/256 실패 |
| 추정 반지름,2.5mm,현재 Torch 경로1회 | 11/256 성공,245/256 실패 |
| 추정 반지름,실패용2.5mm 압축 후보+독립 재시도 | 256/256 성공,최대79회,평균16.957회 |

실험 fallback은2.5mm 전체64,000셀에서 최소 반지름의 물체도 들어갈 수 없는 셀만 제외했다. 남은4,866셀을 수정하지 않은 기존 Warp kernel에 넘겼다. 이 압축은 더 큰 반지름의 유효 후보를 제거하지 않는다. 시도 상한256회, 각 시도마다6×4 draw를 새로 생성했고 실패 행만 반복했다. 원래 coarse 시도를 실행한 후 운영 환경에 연결한 코드는 아니며, 같은 고정 문제에 대한 별도 진단 실험이다.

성공한256개 배치 모두 별도 Python scalar 선분거리·경계·쌍별거리 oracle로 검사했다. 기존 expanded-circle 안전 조건을 넘는 최소 추가 여유는0.00023756m였다. clearance를 줄이거나 count/선택ID/start/goal을 바꾸지 않았다.

[5mm 결과](../../03_assets/artifacts/2026-11-29_circle_reset/replay_cuda_0_0.04291267873175587_0.005.json) · [2.5mm 단일시도 결과](../../03_assets/artifacts/2026-11-29_circle_reset/replay_cuda_0_0.04291267873175587_0.0025.json) · [fallback 결과](../../03_assets/artifacts/2026-11-29_circle_reset/fallback.json) · [배치 그림](../../03_assets/artifacts/2026-11-29_circle_reset/packing_diagnosis.png)

추가 필요조건 검사:5mm의 모든 유효 셀을 jitter 범위까지 포함한 직사각형으로 느슨하게 감싸고, 장애물 중심의Y순서720가지를 전부 검사했다. 모든 순서에서 필요한 최소Y간격 합이 사용 가능한 폭을 넘으며 최솟값도 약18.22mm 부족했다. 따라서 이 재구성의5mm 인증 셀에서는 탐색 순서만 바꿔도 해결되지 않는다. 연속공간을 과대근사한 별도 검사에서는 이런 불가능성을 증명할 수 없었고,2.5mm 성공 좌표가 연속공간의 실제 가능성을 입증한다. [기하 데이터](../../03_assets/artifacts/2026-11-29_circle_reset/geometry.json)

## 권장 수정안 — 아직 환경에 미적용

1. `ProfRevisionWideLayout`에만 실패 행용 adaptive fallback을 추가한다. 기본5mm fast path는 유지한다.
2. 실패한 행은 target/goal/requested/selected와 형상을 고정한 채 이미 놓은 장애물도 전부 다시 배치한다.2.5mm 필요시 추가 세분화 또는 국소 탐색을 사용한다.
3. 세분화 후보를 안전하게 압축한 후 제한된 독립 재시도를 한다. 장애물 clearance, 경로 예약, 목표거리와 개수 분포를 임의로 줄이지 않는다. 좁은 영역의 사용은 배치 위치 분포에 영향을 줄 수 있으므로 fallback 비율을 기록한다.
4. 세분화까지 실패하면 full bounds, expanded radii,offset,selected,start/goal,draws/RNG state,grid 해상도·시도 수를 저장한다. 물리적으로 불가능한 다른 조합까지 성공을 보장하려면 별도 feasibility 처리 정책이 필요하다. 무한 재시도나 조용한 count 축소를 사용하지 않는다.
5. 실제 환경의 전체/부분/자동reset과2048개 실제 형상,기존 경로 회귀,짧은PPO update를 검증한 뒤 장기 학습을 재개한다.

**`layout_cell_size=.0025` 한 줄 변경은 충분한 해결책이 아니다.** 현재 `sample()`은 float32 및cell수≤16,000에서만 retry selector를 사용한다.2.5mm는64,000셀이므로 selector가None이 되고 Torch 단일 패스로 바뀐다. 위245/256실패는 이 경로를 실제로 실행한 결과다.

seed 변경·단순 restart는 같은 사건을 바로 피할 수 있어도 이 구조적 실패를 없애지 않는다. 장애물 감소나 goal 재추첨은 생성 분포를 바꾸므로 기본 해결안으로 택하지 않았다.

## 학습 재개

수정과 실제reset 검증 후 기존 checkpoint에서 이어갈 수 있다. 모델/optimizer를 처음부터 학습할 필요는 없다. 현재 원격 컴퓨터의 checkpoint 실제 경로로 바꿔 실행한다.

```bash
python src/inspire_sweep_baseline/scripts/train.py \
  --task Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK \
  --num_envs 2048 --headless --resume \
  --checkpoint /actual/path/model_14400.pt
```

`train.py`는 존재하는 explicit checkpoint 경로를 지원한다. checkpoint는 환경·reset RNG의 전체 snapshot이 아니므로 마지막 trajectory를 동일하게 재생하는 재개는 아니다. 마지막 기록14419와 저장14400 사이 약19개 update는 checkpoint에 없다.

## 최종 대조와 미검증 범위

환경·보상14항·관측·제어·종료·PPO·자산·등록·부모 함수의 변경은 없다. 원본 학습 로그 및 checkpoint를 수정하지 않았다. 진단 산출물만 추가했다.

검증 완료: TensorBoard98tag, 최신checkpoint132tensor, GPU production sampler 예외 재현,5mm 후보 가능성 필요조건,2.5mm actual Torch 경로,압축Warp fallback256배치 및 독립 안전거리검사,그림 생성 후 시각 확인.

미검증: 원본 마지막RNG state의 완전 재생,다른 컴퓨터의실제USD bounds 직접 회수,수정안의runtime 통합,PhysX·IK·PPO 재개,장기 학습과전체형상 분포의무실패 보장.

문서 검증: 변경한Markdown1개 math 검사 통과,외부 경로 확인을 포함한해당문서 link 검사7개·오류0,문서 저장소 `git diff --check` 통과. 전체 역사 문서는 이번 변경 범위가 아니므로 전수 링크 검사를 실행하지 않았다.
