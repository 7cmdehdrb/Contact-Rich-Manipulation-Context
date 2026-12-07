# 격자를 GoalSpawn-v5 학습 영역에 맞춤

## 요청과 재현

사용자는 정책이 물체를 제대로 찾지 못하므로 격자가 정책 학습 범위 안에 생성되도록 조정을 요청했다. 이전 실행 `near5cm_rest3s_recording/trace.json`의 첫 단계만 재생하면 최소 목표 오차73.55mm로5cm 미만에 한 번도 들어가지 않음을 재현한다. 단일 첫 단계 trace가 접근 미달의 최소 관찰 단위다. 임의 배치에서의 학습 정책 실패를 CPU검사만으로 개선했다고 판단하지 않고, 실제 고정 seed 재녹화를 비교한다.

진단 가설은 학습 workspace 경계 불일치, 시연용 손 초기화와 native 초기화 차이, 뒤 타겟 가림 순으로 확인한다. 앞선 두 번의 동일 장면 녹화가 같은 실패를 보였으므로 기존 물리 실험을 다시 수행하는 대신 저장 trace를 재현 신호로 사용했다.

## 실제 학습 계약

`RevisionRandomYawSpawnLayout.workspace_bounds`는 물체 회전에 따른 root offset/half extent와 `edge_clearance + target_workspace_inset_m`을 사용한다. 실제 설정은 edge2cm+workspace inset2cm다. 기존 격자 실행기는 선반 edge2cm만 검사했다. scale0.9 원통의 반경은3.6cm이므로 허용 root 영역은 X ±12.4cm,Y ±42.4cm다.

기존3행 격자의 셀 중심 X ±12cm 자체는 해당 원통의 영역 안에 있지만 **격자 전체 외곽 X ±18cm**는 범위를 넘는다. 따라서 격자 외곽 불일치가 발견됐다는 사실만으로 기존 정책 실패의 원인이라고 단정하지 않는다. 기존 고정 시연 손 창과 v5 학습 손 샘플링 차이도 따로 확인한다.

## 수정

기본 JSON을2행×5열,X ±12cm,Y ±35cm로 바꿨다. 셀 중심은 X ±6cm,Y −28/−14/0/+14/+28cm다. 원통의 크기/scale/seed/checkpoint/전환 조건은 유지한다. 첫 두 타겟은 전면 왼쪽/중앙에 두고 각각7cm 좌/우 이동, 뒤 중앙 타겟은9cm 앞왼쪽 이동으로 지정한다. 뒤 타겟이 앞 타겟 정리 후 보일 수 있도록 배경은 뒷줄에 둔다.3행을 좁은 깊이에 그대로 압축하면 원통 사이1cm 여유를 확보하기 어려워2행을 선택했다.

pure helper `training_grid_bounds`는 모든 실제 cooked 형상/yaw에 대해 native V5와 같은 root 영역을 계산하고 그 교집합에 **격자 전체**가 포함되는지 검사한다. 범위를 넘으면 허용 수치를 표시하고 거절한다. 실제 단계 목표는 edge+workspace inset과5–15cm 이동 거리도 검사한다. 실제 허용 영역을 resolved plan/metadata에 기록한다. 초기 손 조건은 첫 비교 실행에서 그대로 두어 격자 변경 효과를 먼저 분리한다.

## 검증

기존 기본 JSON에서 `test_default_grid_fits_v5_cooked_cylinder_workspace`가 X ±18cm 범위 때문에 실패하는 것을 확인한 뒤 JSON을 수정해 통과했다. 설정/전환을 포함한 CPU16검사 통과. 기존 선반 안에는 들어가지만 학습 영역 밖인 격자를 거절하는 검사도 추가했다. Action/Observation/Reward와 등록 환경/PPO는 변경하지 않는다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -m pytest tests/test_grid_sequence_config.py -q --basetemp outputs/grid_sequence_validation/pytest_training_green -o cache_dir=outputs/grid_sequence_validation/pytest_cache
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u src/inspire_sweep_baseline/scripts/play_grid_sequence.py --record --headless --output-dir outputs/grid_sequence_validation/training_grid_legacy_hand
```

## 실제 비교 결과

[재녹화 영상](../../../../outputs/grid_sequence_validation/training_grid_legacy_hand/two_views_annotated.mp4)은13.48초,337frame/25fps다. 물리 시간은669step/13.38초다. 종료 프레임을 추가하므로 영상과 물리 시간이0.1초 다르다.

| 단계 | 시간 | 최소 목표 오차 | 종료 목표 오차 | 종료 이유 | 성공 |
| --- | --- | --- | --- | --- | --- |
| 1 | 1.94초 | 1.813mm | 7.017mm | 목표 진입+1초 | true |
| 2 | 1.44초 | 16.044mm | 16.210mm | 목표 진입+1초 | true |
| 3 | 10초 | 83.464mm | 83.466mm | timeout | false |

격자/배치/목표 조정으로 첫 두 타겟이3cm 이내에 들어왔고 기존 첫 단계 미접근 재현 검사도 통과했다. 제3타겟은 관측 가능해 호출은 진행됐지만 충분히 이동시키지 못했다. 손 초기화는 기존 시연 모드를 그대로 사용했으므로 이번 개선에 native 손 샘플러 교체는 필요하지 않았다. 셀 위치·배경 위치·목표 거리가 함께 바뀌었으므로 각각의 기여를 분리했다고 주장하지 않는다.

실제 cooked 형상에서 계산된 허용 root 영역은 X ±0.12400000155m,Y ±0.42400000155m였고 격자 전체가 그 안에 포함됨을 검사했다. 두 전환의 물리/액션/제어기 buffer exact 보존, reset0회, 실행 중 소스/checkpoint SHA256 불변, 모든 단계의 독립 SwitchClock 재생, 두 원본/결합 영상 decode·프레임 수 검사가 통과했다. 초기 Top-Down과 최종 결합 자막을 직접 확인했다. 검증 근거는 해당 폴더의 `validation.json`, `metadata.json`, `resolved_plan.json`, `trace.json`에 보존한다.

최종 대조에서 신규 변경은 격자 JSON의 크기/배치/목표, 학습 workspace 검사·실제 목표 거리 검사, 검사 결과 기록, 테스트·설명이다. 등록 환경의 학습 스폰/손/관측/보상/제어/PPO와 checkpoint는 변경하지 않았다.5cm 미만+3초 정지와10초 제한, 목표 진입+1초 latch도 그대로다. 이번 단일 장면에서의 앞2단계 개선과 영역 포함을 확인했으며,3단계 성공·다른 물체/yaw/scale의 성공률·GUI·장기 학습은 미검증이다.
