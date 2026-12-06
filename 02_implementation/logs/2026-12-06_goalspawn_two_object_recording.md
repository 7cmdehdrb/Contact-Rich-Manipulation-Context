# GoalSpawn-v3 두 물체 연속 정리 녹화

## 요청과 작업 범위

이전 두 물체 연속 시연을 GoalSpawn-v3 checkpoint로 녹화한다. 사용자가 지정한 전환 조건은 목표 거리 3cm 미만 최초 진입 후 1초 경과 또는 물체의 실질적 정지 3초 연속 유지다. 등록 학습 환경과 이전 시연 실행기는 보존하고 `outputs/goalspawn_two_object_recording/`에 녹화용 실행기를 분리했다.

## 변경 전후

기준은 [이전 학습 조건 시연](2026-12-03_clutter_clear_training_matched_recording.md)의 `play_three_cylinder_sequence.py`와 `TrainingClutterClearLayout`이다. 타겟 원통 2개, 배경 원통 4개, 목표 8.4/9.391cm, seed42를 재사용한다. 단일 고정 장면이며 GoalSpawn 랜덤 스폰 분포를 평가하는 작업은 아니다.

- 정책/설정: `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v3`, TEMP 2026-12-06의 full-sensor `model_9450.pt`.
- 기존 전환: 목표 XY 3cm 이하 연속 2초 또는 단계 10초 timeout.
- 새 전환: clean tracked OBB 목표 XY 거리가 엄격히 3cm 미만에 최초 진입하면 latch하고, 그 시점부터 1초 후 전환한다. 그 사이 목표 밖으로 벗어나도 지연 타이머를 취소하지 않는다.
- 최종 정지 기준: 현재 target의 3D 선속도 ≤0.01m/s와 각속도 ≤0.1rad/s를 동시에 연속 3초 유지한다. 기준 초과 시 정지 타이머를 초기화한다. 접촉 전부터 정지해 있는 시간도 포함한다.
- 사용자 후속 지시로 **단계 10초 timeout 전환도 유지**한다. 목표 최초 진입+1초, 정지 3초, 단계 10초 중 먼저 만족한 것으로 전환한다. 정지/timeout 전환은 성공 판정과 분리한다. 현재 목표 거리 <3cm 여부를 별도 기록한다.
- 물리 실패 시 중단한다. 두 단계 최대 1000step/20초다.
- 전환 시 물체/손/액션/제어기 상태는 보존하고 target 역할, 목표, 정적 초기 시각 OBB와 Final upright perception만 새로 갱신한다.

`recording_runtime.py`는 Final GoalSpawn-v3 runtime을 상속한다. 기존 Sequence runtime의 타겟 전환·물리 상태 대조 동작과 장면을 녹화용으로 가져오고, GoalSpawn 17-body observer와 Final upright/noisy OBB sampler를 사용한다. Action·Observation·Reward 설정 차이가 있으면 실행기에서 실패하도록 검사한다. 고정 장면은 기존 reset sampler를 사용하므로 native GoalSpawn의 랜덤 손 배치·장애물 스폰 재현을 주장하지 않는다.

## 실행과 초기화 보완

첫 실행은 고정 layout에 `last_retries` 진단 속성이 없어 초기 reset에서 중단됐다. 녹화용 `FixedRecordingLayout`에 고정 배치의 rank retry 수 0을 제공했다. 등록 환경은 수정하지 않았다. 첫 실패 metadata와 로그는 보존하고 재실행 경로에는 `_v2`를 붙였다.

처음 선택한 정지 1mm/s·0.01rad/s는 너무 엄격했다. 이전 v3-1 시연의 손대지 않은 두 번째 타겟도 첫 단계 동안 선속도 중앙값 1.617mm/s, 최대 4.102mm/s, 각속도 최대 0.04857rad/s였다. 기존 `_v2` 시도는 전환 대기 중 중단하고 5mm/s·0.05rad/s로 보정했다. 이어 사용자가 10초 전환 유지와 미세 접촉을 고려한 느슨한 정지 판정을 명시했다. 초기화 중인 `rest5mm` 시도를 중단하고 최종 1cm/s·0.1rad/s 및 10초 조건으로 동일 seed/모델/장면을 실행했다. 성공 시드 선별은 하지 않았다. 초기에는 10초 조건을 제거했으나 최종 실행에서 사용자 후속 지시에 맞춰 복원했다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goalspawn_two_object_recording/record.py --scenario clutter-clear --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v3 --match-training --checkpoint logs/TEMP/2026-12-06/inspire_sweep_prof_final_goal_spawn_v3/2026-12-05_19-24-49/model_9450.pt --output-dir videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v3/two_object_sequence_model9450_seed42_final --stage-seconds 10 --max-steps 1000 --seed 42 --record --headless
```

원본 사선/후면/Top-Down은 각각 960×540, 25fps다. 후처리 `finish.py`는 시점 2개와 전환 타이머를 결합한 `two_views_annotated.mp4`를 생성하고 독립 타이머 재생·영상 decode·소스/모델 해시를 검사한다.

## 검증

`switch_clock.py` 검사 통과: 정확히 3cm에서는 진입하지 않음, 진입 후 이탈해도 1초 latch 유지, 연속 정지 150step 전환, 이동 시 정지 타이머 초기화, 각속도 기준 초과 제외. Python compile 및 실행기 `--help` 통과.

## 최종 실제 결과

최종 실행은 정상 완료했다. 타겟 1은 119step/2.38초에 목표 최초 진입 후 1초 조건으로 전환했고, 종료 거리는 2.557mm였다. 타겟 2는 500step/10초에 timeout으로 종료했고, 종료 거리는 38.836mm로 목표 성공이 아니다. 총 619step/12.38초다. 두 단계 모두 정지 3초 조건은 먼저 충족되지 않았다. 종료 시 타겟 2의 선속도는 1.515mm/s, 각속도는 0.01329rad/s였지만 연속 정지 타이머는 직전 움직임으로 초기화되어 0.04초였다.

세 원본 영상은 각각 960×540/25fps/311frame이며, 결합 자막 영상은 1920×650/25fps/311frame/12.44초다. 종료 프레임을 추가해 물리 시간과 0.06초 차이가 난다. 최종 폴더의 `two_views_annotated.mp4`에 현재 타겟, 목표 거리, 목표 진입 후 시간, 연속 정지 시간, 선/각속도, 단계 시간과 종료 원인을 표시했다. 결합 영상의 첫/마지막 프레임 decode와 첫 전환/최종 프레임을 직접 시각 확인했다.

`finish.py` 검증 통과: 저장된 trace에서 독립 SwitchClock으로 모든 step의 타이머를 재생해 목표 지연/timeout의 실제 종료 시점을 대조했다. 10초 timeout 활성 설정 확인, 물리 reset 0회, 전환 시 물리/action/controller buffer 동일, 전 trace finite, 세 원본과 결합 영상 frame/decode 검사, Action/Observation/Reward 설정 차이 0개, production Python 581개 및 checkpoint hash 불변을 확인했다. 문서 수식/링크 검사와 양쪽 저장소 diff 공백 검사도 통과했다. 정지 조건 자체는 경계/연속성 단위 검사에서 검증했으며 실제 이번 rollout의 종료 원인으로 발동하지 않았다.

후처리는 Isaac 환경의 Python으로 실행한다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goalspawn_two_object_recording/finish.py videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v3/two_object_sequence_model9450_seed42_final
```

학습/전체 성공률/새 스폰 규칙의 효과는 이 단일 시연으로 검증하지 않는다. 단계 2의 reward/비용 계측 중 일부는 기존 slot0 기준이라 정책 정량 평가에는 사용하지 않는다.

## 후속: 10초보다 실제 정지를 우선하기 위한 threshold 조정

사용자는 가능하면 10초 제한보다 실질적 정지로 전환하도록 threshold를 추가 조정하라고 요청했다. 앞선 `_final` 영상과 trace는 보존한다. 최신 기준은 선속도 **0.02m/s 이하**, 각속도 **0.25rad/s 이하**, 연속 유지 **3초**다. 목표 최초 진입+1초 및 10초 보조 전환은 그대로다.

앞선 단계 2의 raw 속도를 대입한 결과, 0.01m/s·0.1rad/s에서는 연속 정지 최장 2.54초로 발동하지 않았다. 0.02m/s·0.25rad/s에서는 단계 6.46초에 연속 3초를 충족했다. 해당 3초 동안 위치 최대 변화는 1.524mm, 초기 자세 대비 최대 회전 변화는 0.706도였다. 순간 접촉 속도가 최대 0.01843m/s·0.23772rad/s에 이르러 기존 임계값에서 타이머가 끊기는 상황을 확인했다. 이는 한 장면의 임계값 보정 근거이며 다른 장면 전체의 정지 판정 정확도를 검증한 것은 아니다.

`switch_clock.py`, 생성 실행기의 metadata, 후처리 검증과 README에 같은 임계값을 적용했다. 경계값 포함, 바로 위 값 제외 및 연속 유지/초기화 검사를 다시 통과했다. 동일 seed/장면/정책 재녹화 폴더는 `videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v3/two_object_sequence_model9450_seed42_rest20mm_025rad`다. 실행/후처리 명령은 위 명령에서 output 경로만 바꾼다. 임계값 진단은 `outputs/goalspawn_two_object_recording/threshold_adjustment.json`에 남겼다.

실제 재녹화도 정상 완료했다. 첫 단계는 기존과 동일한 119step/2.38초, 목표 진입 후 1초 전환이었다. 둘째는 **323step/6.46초에 정지 3초 조건으로 종료**했으며 10초 조건을 사용하지 않았다. 목표 거리는 39.368mm로 목표 도달 성공은 아니다. 정지 판정 직전 3초의 실제 위치 최대 변화는 1.524mm다. 전체 물리 시간은 8.84초, 영상은 222frame/25fps/8.88초다. 원본 세 시점과 결합 영상, 타이머 trace 재생 검사가 통과했고 최종 자막 프레임을 직접 확인했다. 이전 `_final` 실행과 초기 물체 상태 전체 및 초기 관절 배열이 exact 일치한다. 소스 581개와 checkpoint hash 불변, 물리 reset 0회 및 전환 상태 보존도 재확인했다.

## 후속: 동일 위치에 8종 랜덤 물체 사용

사용자는 같은 두 물체 시연에서 원통 고정을 풀고, 환경의 8종에서 랜덤 종류를 사용하라고 요청했다. 실린더도 허용한다고 명시했다. 타겟 2개와 주변 장애물 4개 모두 기존 XY 위치를 유지하고, 네이티브 spawner의 `kind_override=None`으로 각 slot의 종류를 독립 추출한다. 8종은 cylinder/cube/mug/bottle/003_cracker_box/004_sugar_box/005_tomato_soup_can/002_master_chef_can이다. scale 0.9–1.5와 GoalSpawn-v3 정책·관측·보상·행동·전환 임계값은 유지한다. 실제 형상 밑면에 맞춰 Z를 계산한다.

녹화 실행기에 opt-in `--random-object-kinds`를 추가했다. 기본 원통 모드는 보존한다. 초기 시도는 원통 시연의 추가 손 경로 여유 8cm 검사에서 중단됐다. 고정 위치와 원래 크기 분포를 유지하기 위해 랜덤 모드에 한해 이 추가 예약 공간을 진단값으로 분리했다. 실제 cooked AABB 기반 초기 물체 겹침/선반 경계/목표 경계 검사와 초기 손 IK/충돌 검사는 유지한다. 원통 시연의 넓은 무장애 경로가 유지된다고 주장하지 않는다. 임의로 작은 종류만 고르거나 성공 정책 결과에 따라 시드를 바꾸지 않았다.

`RandomFixedRecordingLayout`은 같은 시작/목표 배열을 사용하고 `ClearAndPullLayout.sample`의 실제 경계 검사를 직접 재사용한다. 추가 경로 여유는 bounding sphere 반경으로 계산해 metadata에 기록한다. 첫 보완 시도는 17-body runtime에 없는 종류 이름 속성을 기록하려다 중단됐고, 네이티브 `REVISION_OBJECT_KINDS` 상수로 대조하도록 수정했다. 실패 시도 로그는 보존한다.

최신 실행 경로는 `videos/2026-12-06/Inspire-Sweep-Prof-Final-GoalSpawn-v3/two_object_sequence_model9450_seed42_random8_fixedxy_v2`다. 위 녹화 명령의 output 경로를 바꾸고 `--random-object-kinds`를 추가했다. 후처리는 6개 종류, 각 slot override 해제, 이전과 동일한 초기 XY 및 기본 물리/모델/영상/전환 검사를 수행한다. 영상에 현재 타겟 종류를 함께 표시한다.

실제 추출은 타겟 cube/003_cracker_box, 주변 mug/cube/cylinder/bottle였다. 첫 타겟은 117step/2.34초, 둘째는 89step/1.78초에 각각 목표 최초 진입+1초 조건으로 전환/종료했다. 최종 거리는 각각 9.333mm/38.158mm다. 둘째는 일단 3cm 미만에 들어갔으나 latch 지연 1초 사이 다시 밖으로 나와 종료 시점 목표 성공은 아니다. 조건대로 이탈을 취소 신호로 사용하지 않았다. 전체 206step/4.12초이며 영상은 각 104frame/25fps/4.16초다. 실패 장면을 성공 시드로 교체하지 않았다.

랜덤 6종의 네이티브 목록 대조, kind override 해제, 모든 초기 XY exact 위치(2µm 허용오차), 물리 reset 0회/전환 buffer 보존, 전환 타이머 독립 재생, 원본 세 시점과 결합 영상 decode, 전 trace finite, Action/Observation/Reward 설정 차이 0개, source Python 581개와 checkpoint hash 불변 검사를 통과했다. 초기 Top-Down과 결합 최종 자막 프레임을 직접 확인했다. 문서 수식/링크 및 두 저장소 diff 공백 검사도 통과했다. 서로 다른 크기·종류를 적용한 단일 고정 배치 시연이며 8종 전체 성공률은 평가하지 않았다.
