# 격자 전체를 학습 스폰·목표 허용 영역과 일치

## 요청과 변경

사용자는 좌우로 약1.9배 더 사용할 수 있다는 설명에 따라, 격자 전체 크기를 스폰/목표 허용 영역과 같게 하고 균등 분할하도록 요청했다. 기본 원통(scale0.9)의 native V5 root 영역 X ±0.124m,Y ±0.424m를 그대로 기본 JSON의 격자 외곽에 적용한다.5열×2행은 유지한다.

기존 좌우45cm×앞뒤24cm에서 **좌우84.8cm×앞뒤24.8cm**로 변경한다. 균등 분할 셀은 좌우16.96cm×앞뒤12.4cm이며 행 중심 X ±6.2cm, 열 중심 Y −33.92/−16.96/0/+16.96/+33.92cm다. 물체5개의 셀과1→2→3 순서는 보존한다.

한 칸 중심까지16.96cm라 학습 이동 상한15cm를 넘으므로 기존 그림의 오른쪽/왼쪽/오른쪽 방향을 유지하면서 각14.5cm 이동하도록 설정했다. 앞줄 오른쪽 물체의 계획 목표는 `(0.062,0.3146)`, 앞줄 중앙은 `(0.062,-0.145)`, 뒷줄 왼쪽 두 번째는 `(-0.062,-0.0246)`m다. 모두 같은 학습 root 영역 안이다. 실제 목표는 각 단계 시작의 물체 위치를 기준으로 계산한다. 먼 셀로의 이동은 같은 타겟을 여러 단계에서 호출하면 되며, 기본 단계 수는3개로 유지한다.

## 구성 보존과 검증

변경 대상은 기본 JSON·관련 좌표 테스트·사용 설명이다. runtime의 균등 셀 계산, native 영역 검사, 물리/제어/관측/보상/PPO/checkpoint/손 시작/전환 조건은 수정하지 않는다. 기존 학습 로그와 이전 녹화는 보존한다.

기본 격자 lower/upper가 원통 native 허용 lower/upper와 일치함과 균등 셀 크기를 검사한다. 기본5물체/3단계 배치와 계획 좌표/거리도 확인한다. 관련17검사 통과. 미리보기는 `outputs/grid_sequence_validation/full_workspace_plan/plan.svg`에 생성했다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -m pytest tests/test_grid_sequence_config.py -q --basetemp outputs/grid_sequence_validation/pytest_full_workspace_v2 -o cache_dir=outputs/grid_sequence_validation/pytest_cache
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u src/inspire_sweep_baseline/scripts/play_grid_sequence.py --count 1 --timeout 0.2 --record --headless --output-dir outputs/grid_sequence_validation/full_workspace_smoke
```

실제 cooked 형상에서 격자 경계와 초기 배치를 확인하기 위해 첫 단계0.2초의 짧은 실행을 사용했다.10step/5frame/25fps로 정상 완료했다. 격자4개 경계가 실제 cooked native lower/upper와1e-7m 허용오차 안에서 일치함을 확인했다. 초기 Top-Down을 직접 시각 확인했다. 물리reset0회, 소스/checkpoint 불변과 원본/결합 영상 프레임/decode 검사 통과. 근거는 `full_workspace_smoke/metadata.json`, `validation.json`, `resolved_plan.json`에 저장했다. [실제 초기 배치](../../../../outputs/grid_sequence_validation/full_workspace_smoke/inside_top_down_initial.png)를 확인할 수 있다.

전체3단계 도달 성능 평가가 아니며 해당 범위는 미검증으로 남긴다. 표기한 영역은 현재 원통0.9의 root 허용 영역이며 다른 종류/scale로 바꾸면 실제 런타임 경계 검사를 다시 받는다. 정책 호출당14.5cm 제한은 격자의 시각적 크기와 별개다.

## 후속: 사용자 요청 전체 연속 녹화

사용자의 녹화 요청에 따라 동일 기본 JSON·seed42·`model_10100.pt`로 세 단계 실행을 요청했다. 소스와 설정을 추가 변경하지 않았다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u src/inspire_sweep_baseline/scripts/play_grid_sequence.py --record --headless --output-dir outputs/grid_sequence_validation/full_workspace_recording
```

1번은500step/10초, 최종 오차52.283mm로 timeout 전환했다. 2번은71step/1.42초, 최종 오차131.923mm에서 native `shelf_failure`가 발동해 물리 실패로 중단됐다. 따라서3번은 실행되지 않았다. 실패 상태를 보존하고 seed 변경이나 종료 무효화로 재녹화하지 않았다.

[저장된 결합 영상](../../../../outputs/grid_sequence_validation/full_workspace_recording/two_views_annotated.mp4)은286frame/25fps/11.44초다. 물리 시간은11.42초다. 사선/Top-Down 원본은 각각960×540, 자막 결합은1920×630이다. 원본/결합의 첫·마지막 decode와 프레임 수 검사가 통과했고 최종 자막 프레임을 직접 확인했다. 물리reset0회, 실행한 전환1회의 물리/액션/제어기 buffer exact 보존, 소스/checkpoint 불변, trace 독립 타이머 재생과 실패 term 존재를 대조했다.

결과와 검증은 `full_workspace_recording/metadata.json`, `validation.json`, `trace.json`에 남겼다. 녹화 파일 보존은 완료했으나 전체3단계 완료/목표 성공은 달성하지 못했다. 물리 실패 원인 분석과 배치/정책 조정은 이번 녹화 요청 범위에서 수행하지 않았다.
