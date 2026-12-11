# Prof-Final-v0 두 물체 연속 녹화 — 기존 방식과 그리드 방식

2026-12-07. 사용자는 `inspire_sweep_prof_final_v0`로 물체2개를 연속 이동하는 영상을 기존 방식1개, 그리드 방식1개로 요청했다. 두 개를 생성했고 각 영상의 두 단계 모두 성공했다.

## 체크포인트와 실행 기반

- task: `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-v0`.
- 최신 제공 checkpoint: `logs/TEMP/2026-12-04/inspire_sweep_prof_final_v0/2026-12-03_22-39-44/model_12850.pt`.
- SHA256: `4a226186599e68cba3df1bb2ca0d55a8327db1b9dc8cc808d41cc7578fbfe146`.
- 기존 두 물체 실행기와 grid 실행기를 outputs에 녹화 전용으로 파생했다. 두 runtime 모두 `ProfFinalEnv`를 직접 상속한다. 기존 방식 helper의 클래스명 `GoalSpawnSequenceEnv`는 이전 도구의 이름이 남은 것이며 실제 부모에 GoalSpawn 환경은 없다. task·checkpoint·agent는 모두 Final-v0다.
- seed42,1개 장면에서 두 타겟 순차 실행. 단계 사이 물리 reset 없이 현재 손·물체·액션·제어 상태를 유지하고 타겟/목표/초기 시각 snapshot만 갱신한다. 현재 접촉 및 거리 캐시는 새 타겟으로 전환한다.
- 등록 환경·원래 실행기·관측·보상·행동·물성·학습 로그·checkpoint는 수정하지 않았다. 기존 고정 배치/그리드, 카메라, 시연용 종료 전환만 녹화 인스턴스에 적용한다. 학습 과업의 무작위 성공률 평가로 해석하지 않는다.

## 기존 방식

기존 `outputs/goalspawn_two_object_recording`의 앞 물체2개+배경4개 고정 XY 장면과 랜덤8종 옵션을 유지했다. 실제 slot별 종류는 cube, cracker_box, mug, cube, cylinder, bottle이다. 두 타겟은 cube와 cracker_box다. 실제 scale은 각각 약0.9150/1.0469이며 전체6개 scale 범위는0.9150–1.3419다.

초기 앞 물체는 shelf XY `(0.065,-0.100)`, `(0.065,0.100)`이고 목표는 `(0.065,-0.184)`, `(0.023,0.184)`다. 계획 이동8.4cm/약9.391cm는 Final-v0의 목표 거리5–10cm 안이다. 기존 고정 시연 좌표를 보존했으며 모든 랜덤 초기 배치 분포와 같은 장면이라고 주장하지 않는다.

## 그리드 방식

기존5×2 균등 분할과 원통5개·전방 오른쪽→전방 중앙 타겟 순서를 유지하되 두 단계만 실행했다. 원통scale0.9다. 기본 v5 JSON의14.5cm 이동은 Final-v0 학습 목표 상한10cm를 넘으므로 **각9cm**로 줄였다. 격자도 초기 추가 inset6cm를 고려하여 X±6.4cm/Y±36.4cm로 줄였다. 실제 배치/목표는 JSON·resolved_plan 및 cooked 경계 검사로 확인한다. 최종 grid는128mm×728mm이며 균등 셀은64mm×145.6mm다.

첫 물체는 front row/column3에서 오른쪽, 둘째는 front row/column2에서 왼쪽으로9cm 이동한다. 계획 시작 XY는 `(0.032,0.1456)`, `(0.032,0)`이며 미리보기 목표는 `(0.032,0.2356)`, `(0.032,-0.09)`다. 실제 둘째 목표는 단계 시작 시점 물체 위치에서9cm를 적용하므로 첫 단계의 작은 외력 이동을 반영한다.

## 전환 조건

사용자 후속으로 확정됐던 가까운 정지 조건을 두 영상에 적용했다.

- 추적점의 목표 XY 거리3cm 미만 최초 진입 후1초 경과.
- 또는 목표5cm 미만이면서 물체3D 선속도≤2cm/s·각속도≤0.25rad/s가 연속3초 유지.
- 또는 단계10초 timeout. 물리 실패는 중단한다.

정지·timeout 전환을 성공으로 해석하지 않고 종료 순간 거리3cm 이내 및 물리 실패 여부를 별도로 기록했다. 이번 네 단계는 모두 목표 진입 후1초 조건으로 전환했고 성공 거리 안에서 끝났다.

## 결과와 영상

| 영상 | 단계1 | 단계2 | 물리 실행 시간 | 최종 영상 |
| --- | ---: | ---: | ---: | ---: |
| 기존 방식 | 성공2.68cm/103step | 성공2.08cm/81step | 3.68초 | 168frame/6.72초 |
| 그리드 방식 | 성공1.20cm/104step | 성공1.89cm/78step | 3.64초 | 166frame/6.64초 |

사선+상단1920×650/25fps이며, 최종 영상에 처음2초·끝1초 정지 화면을 추가했다. 기존 방식은 홀수 step에서 단계가 끝나 별도 terminal frame이 포함돼 원본 영상 시간이 물리 시간보다0.04초 길다. 실제 step/time은 metadata와 trace에 보존했다. 화면에는 task/model,단계,실시간 목표 거리,진입/근거리 정지 타이머를 표시한다.

- [기존 방식 최종 영상](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-v0/two_object_model12850/original_two_objects.mp4)
- [그리드 방식 최종 영상](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-v0/two_object_model12850/grid_two_objects.mp4)
- [두 영상 재생 페이지](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-v0/two_object_model12850/index.html) · [검증 결과](../../../../videos/2026-12-07/Inspire-Sweep-Prof-Final-v0/two_object_model12850/verification.json)

각 하위 `original/`, `grid/`에 metadata·config 변경 내역·raw 카메라·trace·초기/종료 장면을 보존했다. 원본과 그리드 모두1회 물리 상태 보존 전환, 실행 중 물리reset0회다. 성공 seed를 선별하거나 실패 궤적을 성공 영상으로 대체하지 않았다.

## 실행 도구·검증·변경 범위

- [파생 도구 생성](../../../../outputs/final_v0_two_sequences/build.py) · [checkpoint·환경 소스 hash](../../../../outputs/final_v0_two_sequences/manifest.json) · [두 영상 실행](../../../../outputs/final_v0_two_sequences/run.py).
- [기존 방식 runtime](../../../../outputs/final_v0_two_sequences/original_runtime.py) · [그리드 runtime](../../../../outputs/final_v0_two_sequences/grid_runtime.py) · [Final-v0 그리드 설정](../../../../outputs/final_v0_two_sequences/grid.json).
- [자막·모음·독립 타이머 검증](../../../../outputs/final_v0_two_sequences/finish.py) · [최종 계약 대조](../../../../outputs/final_v0_two_sequences/verify.py).
- 그리드 최초 시도는 outputs로 실행기를 복사하며 scripts import 경로가 빠져 `cli_args` 모듈을 찾지 못했다. 시뮬레이션 시작 전 오류였다. 경로를 수정하고 같은 seed/정책/JSON으로 다시 실행했다. 초기 실패 자료는 videos의 `grid_setup_attempt1`에 남겼다. 배치나 정책을 변경하지 않았다.
- 두 실행 모두 최종 exit0/complete.각2개 타겟과1회 전환·총4단계 성공, transition 전체 물리/액션/제어 buffer exact 및reset0회를 확인했다. runtime MRO의 실제 기반이 Final-v0이고 GoalSpawn runtime을 상속하지 않음을 대조했다.
- 전환 타이머를 기록된 거리·속도로 별도 재생해 기록된 entry/stationary elapsed와 종료 이유가 일치함을 확인했다. 원본 clock의5cm 경계·목표3cm latch·속도 초과 초기화 CPU 검사도 통과했다.
- 두 config delta에서 actions/observations/rewards 변경이 없음을 확인했다. 환경 패키지Python590개와checkpoint hash가 전후 동일하다. 생성 플레이어와runtime·도구 구문 검사가 통과했다.
- 최종 MP4 두 개를 끝까지 디코딩해 프레임 수·길이·1920×650·25fps를 확인했다. 중간 프레임을 열어 두 시점·격자·타겟·자막을 확인하고 불확실한 목표 색상 설명을 제거해 자막을 재생성했다. HTML의 로컬 링크도 확인했다. 변경 Markdown 수식·링크·문서 저장소 diff 검사를 수행했다.
- 변경 전에는 Final-v0 정책의 요청 두 영상이 없었고, 변경 후에는 outputs의 격리 실행/검증 도구와 videos의 전용 폴더 및 이 기록/인계만 추가했다. 등록 학습 환경·기존 시연·로그·사용자 변경은 보존했다. 재학습은 실행하지 않았다.
- 미검증: 다른 seed·종류·배치에서의 연속 성공률,5단계 실행, 전체무작위분포 성능. 이번 네 단계 성공을 전체 정책 성공률로 확대 해석하지 않는다.
