# 2026-12-03 학습 조건을 맞춘 두 물체 정리 재녹화

## 요청과 변경

[접촉 진단](2026-12-03_clutter_clear_contact_diagnosis.md)에서 확인한 시연 조건 불일치를 수정하고, 같은 최신3개 checkpoint로 재녹화했다. `play_three_cylinder_sequence.py`에 opt-in `--task … --match-training`을 추가했다. 기존 기본 모드와 등록 학습 환경은 보존했다. task는 v3/v3-1/v4를 명시하고 각 task의 EnvCfg·PPO를 직접 읽는다.

시연 전용 `TrainingClutterClearLayout`과 `ProfRevisionTrainingClutterClearEnv`를 기존 역할별 파일에 추가했다. runtime은 기존 ClutterClear와 V1 runtime을 결합하여 자식의 센서·계측 생성 및 초기 손 drive hold를 유지한다. 기존 등록 runtime8개 클래스는 HEAD와 AST 대조 결과 모두 동일했다. Fast 분리 작업과 IsaacLab 사용자 변경은 유지했다.

| 항목 | 이전 공통 시연 | 이번 시연 |
| --- | --- | --- |
| 설정 | 원본 Hard-IK | checkpoint별 v3/v3-1/v4 |
| 목표 길이 | 12 / 13.42cm | 8.4 / 9.391cm, 학습5–10cm 검사 |
| 시작 IK 창 | X0.20–0.30m, Y±0.04m | X0.28–0.30m, Y0–0.08m |
| 물체 scale | 0.9–1.1 | 부모의0.9–1.5 |
| v3-1 정책 OBB | clean | native perceived buffer 및 단계별 noise 재생성 |
| 전환 | 3cm 이하 연속2초 또는10초 timeout | 유지 |

원통 타겟2개와 배경 원통4개는 비교용 고정 장면으로 유지했다. 원통은 v3-1의8종 학습 대상 중 하나를 선택한 것이며,8종 전체 성능 평가가 아니다. 앞 물체 X를0.055→0.065m로1cm 이동하여 최대scale 원통에도 예약 공간을 확보했다. 첫 목표는 `(0.065,-0.184)`, 둘째는 `(0.023,0.184)`이며, 초기 앞 물체는 `(0.065,-0.100)`, `(0.065,0.100)`이다. 나머지4개 위치는 기존과 같다. 손 추가여유8cm와 실제 cooked bounds의 물체/선반/밀기·접근 공간 검사를 유지한다. 두 번째 단계의 손은 재설정하지 않고 첫 단계 종료 상태를 그대로 잇는다.

초기 hand는 고정 장면에 대해 학습의 exterior reference 범위에서 생성한다. native 전체80/20 시작 분포와 랜덤 scene을 그대로 재현하는 것은 아니며, 연속 시연용 단일 exterior 시작을 선택했다. 고정 fixture를 보존하기 위해 coupled scene resampling만 끄고 IK·손 충돌·회전·손가락 검사는 기존 경로를 사용한다.

## 실행과 저장 위치

checkpoint 상위 경로는 `logs/TEMP/2026-12-03`이다. 아래 명령의 task/checkpoint/output-dir을 표에 따라 사용했다. seed42로3개를 순차 실행했고 실패도 그대로 저장했다.

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --scenario clutter-clear --task "<해당 task>" --match-training --checkpoint "<checkpoint>" --output-dir "outputs/clutter_clear_sequence/<폴더>" --stage-seconds 10 --seed 42 --record --headless
```

task 공통 접두사는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-`이며 뒤에 `v3`, `v3-1`, `v4`를 붙인다.

| 정책 | 상대 checkpoint | output 폴더 |
| --- | --- | --- |
| v3 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v3/2026-12-01_14-07-28/model_33700.pt` | `20261203_matched_v3_model33700_seed42` |
| v3-1 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v3-1/2026-12-01_22-26-18/model_14050.pt` | `20261203_matched_v3-1_model14050_seed42` |
| v4 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v4/2026-12-01_16-19-02/model_22000.pt` | `20261203_matched_v4_model22000_seed42` |

각 폴더에는 `high_angle.mp4`, `rear_eye_level.mp4`, `inside_top_down.mp4`, 초기/종료 PNG, `metadata.json`, `trace.npz`, `config.json`, `config_changes.json`이 있다. 영상은960×540/25fps다.

## 결과

| 정책 | 첫 단계: 종료 거리 / 판정 / 시간 | 둘째 단계: 종료 거리 / 판정 / 시간 | 전체 시뮬레이션 |
| --- | --- | --- | --- |
| v3 | 1.234cm /2초 dwell 성공 /2.82초 | 1.338cm /2초 dwell 성공 /2.68초 | 5.50초 |
| v3-1 | 0.511cm /2초 dwell 성공 /2.94초 | 8.565cm /timeout /10초 | 12.94초 |
| v4 | 13.233cm /timeout /10초 | 0.763cm /2초 dwell 성공 /2.72초 | 12.72초 |

세 실행의 초기 관절과 물체 전체 상태 배열이 정확히 일치했다. v3-1의clean/noisy target snapshot을 두 단계 모두 기록했고 각각 서로 다른 새 target에 대한 오차가 적용됨을 확인했다. 나머지 두 정책은clean OBB다. 이는 초기 시각 snapshot 계약을 유지한 것이며, 매step 실제 위치를 정책에 제공하는 수정은 하지 않았다.

실패 시드·결과를 성공 사례로 교체하지 않았다. v4는 이전 진단에서 거리만 줄였을 때 첫 단계에 성공했지만, 물체scale·시작까지 이번 조건으로 맞춘 장면에서는 첫 단계가 실패했다. 따라서 앞선 거리 대조 성공을 모든 물체 크기와 시작 상태에 일반화할 수 없다.

## 검증과 한계

CPU sequence 검사14개 통과: 기존13개와 최대scale 원통의 선반/예약 공간 및5–10cm 목표 검사1개다. Python compile 통과. GPU3실행에서2단계 완료, 물리 reset0회, 전환의 물리/action/controller buffer 보존 검사를 통과했다. 모든trace 값이 finite이고 배치 예약 잔여 최소여유24.745mm였다.9개 영상의 frame count·25fps·첫/마지막 frame decode를 확인했다. 검증 요약은 `outputs/clutter_clear_sequence/20261203_matched_validation.json`에 있다.

각 task의 원래 설정과 시연 설정 대조에서 Action·Observation·Reward 설정 차이는0개다. 차이는 고정 fixture 초기화, 원통 선택, exterior 시작 창/coupled resampling off,2초 dwell 종료,카메라,seed/log-dir/GPU pair capacity뿐이다. PPO 및 등록 task는 변경하지 않았다. 시연은 물리 slot을 바꾸지 않고 target 역할을 전환한다. 학습 runtime의 일부 장애물 계측은slot0 기준이므로2단계의reward/비용trace를 정량 정책 평가로 사용하지 않는다. 여기서 제시한 성능은 현재 target의clean OBB XY 성공/거리와 상태 보존을 기준으로 한다.

전체 시드 성공률·장기학습·새로운 타겟 종류별 성능은 평가하지 않았다. 목표 도달조기전환의추가프레임때문에v3/v3-1 영상은각각5.56/13.00초이며시뮬레이션시간과수십ms차이가있다.
