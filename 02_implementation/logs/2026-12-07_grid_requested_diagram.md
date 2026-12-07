# 요청 그림에 맞춘5열×2행 기본 배치

## 요청과 범위

사용자가 제시한 그림의 물체5개와 이동 순서1→2→3을 기본 시연 JSON에 반영한다. 시작과 목표가 정책 학습 범위 안에 있어야 한다. 배치/목표 외의 등록 환경·정책·물리·손 시작·전환 규칙은 유지한다. 기준은 [학습 영역 정합](2026-12-07_grid_training_workspace.md) 후 실행기다.

## 변경 전후와 좌표

기존2×5 격자의 Y폭70cm를45cm로 줄여 열 간격9cm를 사용한다. X폭24cm와 행 간격12cm는 유지한다. scale0.9 원통의 지름7.2cm와 물체 간1cm 여유를 확보하면서 학습 이동 거리5–15cm를 만족시키기 위한 선택이다.

| 단계 | 시작 셀 | 시작 root XY(m) | 목표 root XY(m) | 이동 |
| --- | --- | --- | --- | --- |
| 1 `front` | 앞줄 오른쪽 `[1,3]` | `(0.06,0.09)` | `(0.06,0.18)` | 오른쪽9cm |
| 2 `middle` | 앞줄 중앙 `[1,2]` | `(0.06,0)` | `(0.06,-0.145)` | 왼쪽14.5cm |
| 3 `back` | 뒷줄 왼쪽 두 번째 `[0,1]` | `(-0.06,-0.09)` | `(-0.06,0)` | 오른쪽9cm |

배경 물체는 뒷줄 양 끝 `[0,0]`, `[0,4]`로 배치한다. 기존6물체에서 그림대로5물체로 바꿨다. 1/3번은 목표 셀로 지정하고2번은 절대 XY로 지정한다. 왼쪽 끝 셀 중심은 중앙에서18cm라 학습 상한15cm를 넘으므로,2번 목표는 왼쪽 끝 셀 안의14.5cm 지점을 선택했다. 모든 시작/목표와 격자 외곽은 scale0.9 원통의 학습 root 영역 X ±12.4cm,Y ±42.4cm 안에 있다.

## 검증

변경 대상은 기본 JSON·해당 배치 테스트·설명 문서뿐이다. generic 최대5단계/좌표/잘못된 설정/정지 조건/학습 workspace 검사를 포함해17검사를 통과했다. 새 검사는 그림의5개 위치,3개 시작/목표,5–15cm 계획 이동, 경고0개를 대조한다. 기존 임의 타겟 순서와 invalid case fixture도 새 기본 배치에 맞춰 수정했다. 시뮬레이터 없는 미리보기는 `outputs/grid_sequence_validation/diagram_layout_plan/plan.svg`에 생성했다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -m pytest tests/test_grid_sequence_config.py -q --basetemp outputs/grid_sequence_validation/pytest_diagram_layout_v2 -o cache_dir=outputs/grid_sequence_validation/pytest_cache
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u src/inspire_sweep_baseline/scripts/play_grid_sequence.py --record --headless --output-dir outputs/grid_sequence_validation/requested_diagram_recording
```

seed42·기존 `model_10100.pt`로 실제 cooked 겹침/시작/목표 검사와 재녹화를 수행했다. 이전 영상과 학습 로그는 보존했다.

## 실제 결과와 최종 대조

[재녹화 영상](../../../../outputs/grid_sequence_validation/requested_diagram_recording/two_views_annotated.mp4)은549frame/25fps/21.96초이며 물리 시간은1093step/21.86초다. 원본2개는960×540, 결합 자막은1920×630이다.

| 단계 | 시간 | 최종 XY 오차 | 종료 이유 | 성공 |
| --- | --- | --- | --- | --- |
| 1 | 1.86초 | 24.829mm | 목표 진입+1초 | true |
| 2 | 10초 | 51.016mm | timeout | false |
| 3 | 10초 | 99.649mm | timeout | false |

모든 계획 시작/목표와 실제 적용 목표가 cooked 형상으로 산출한 학습 root 영역 안에 있고, 계획 이동이9/14.5/9cm임을 확인했다. 첫 녹화 프레임의5개 물체 배치와 격자를 직접 시각 확인했다. 최종 결합 자막도 확인했다. 두 전환의 물리/액션/제어기 exact 보존, reset0회, 소스/checkpoint 불변, 모든 단계의 독립 SwitchClock 재생, 원본/결합 영상 프레임 수·첫/마지막 decode 검사가 통과했다. 상세는 해당 폴더 `validation.json`, `metadata.json`, `trace.json`, `resolved_plan.json`에 저장했다.

최종 변경은 기본 배치/목표 JSON과 그에 맞춘 테스트·설명이다. runtime/관측/보상/제어/PPO·전환 조건은 보존했다. 요청된 배치와 학습 영역 포함은 검증했지만2/3번의 정책 도달 성공은 이번 실행에서 달성하지 못했다. 다른 seed/자산/배치 성공률과 GUI 경로는 미검증이다.
