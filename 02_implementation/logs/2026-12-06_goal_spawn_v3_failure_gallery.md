# GoalSpawn-v3 실패 장면 20개 시각화

## 요청과 범위

앞선 교차 평가에서 실패로 집계한 장면 약 20개를 그림 또는 캡처로 보여 달라는 요청이다. 재현 시뮬레이션의 새 장면을 실패 사례로 혼동하지 않도록, 실제 평가에서 보존한 초기 물리 상태와 궤적을 사용해 그림을 만들었다. 렌더 캡처가 아니라 데이터 재구성 그림임을 각 이미지와 갤러리에 명시했다.

이전에는 seed1711 일부 실패와 성공을 섞은 12개 미리보기가 있었다. 이번에는 실패만 20개, 장면별 PNG, 전체 미리보기, HTML 갤러리, 에피소드 수치 JSON과 ZIP을 별도로 추가했다. 원본 환경·정책·학습 로그와 기존 평가 결과는 수정하지 않았다.

## 선택과 표시

- 환경: `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v3`.
- 정책: 전체 센서 `model_9450.pt`. 평가 seed1711/1912의 원래 GoalSpawn 결과만 사용했다.
- Pull, 횡방향 거리15cm 이상, 타겟 선반 Y가장자리, 목표3cm 진입 후 이탈에서 각각5개를 중복 없이 선택했다. 각 그룹에서 최종 오차의 최소부터 최대까지 균등 순위로 골랐다. 그룹은 선택 기준이며 다른 조건과 겹칠 수 있다. 발생 비율을 대표하는 무작위20개 표본은 아니다.
- 왼쪽: 초기 XY 물리 경계상자, EEF 시작점·손끝 방향, 목표와3cm 반경. 오른쪽: 실제 추적 타겟 OBB 중심과 EEF의 이동 궤적.
- 하단: 초기 XZ/YZ 경계상자 투영과 EEF 높이. 손 전체 형상을 그린 것은 아니며 파란 표식은 EEF 기준점과 손끝 방향이다.
- 물리 타겟의 전체 경계상자 중심과 평가용 가시 OBB 추적점은 다를 수 있다. 붉은 점과 선은 후자다. 장애물과 타겟 상자는 초기 상태이며 최종 물체 형상을 나타내지 않는다.
- 궤적은 원본에 기록된0.5초 간격 및 종료 시점이다. 접촉 시간은 인지 접촉 step수×0.02초이며 최종·최소 오차는 전체 정책 step에서 측정한 수치다.
- 실패 오차가 반올림되어3.0cm로 보이는 혼동을 줄이기 위해 오차는 소수 둘째 자리까지 표시한다. 실패 판정 자체는 원래 종료 결과를 그대로 사용했다.

## 산출물과 재현

- [20개 이미지 갤러리](../../../../outputs/goal_spawn_v3_cross_eval/failure_gallery_20/index.html).
- [전체 미리보기](../../../../outputs/goal_spawn_v3_cross_eval/failure_gallery_20/overview_20.png).
- [원본 PNG와 갤러리 ZIP](../../../../outputs/goal_spawn_v3_cross_eval/failure_gallery_20.zip).
- [선택한 에피소드 수치](../../../../outputs/goal_spawn_v3_cross_eval/failure_gallery_20/episodes.json).
- 생성기: workspace `outputs/goal_spawn_v3_cross_eval/make_failure_gallery.py`.

workspace 루트에서 실행한다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe outputs/goal_spawn_v3_cross_eval/make_failure_gallery.py
```

## 검증과 한계

20개 모두 원래 평가 JSON의 실패 결과와 일치하고 seed/env ID중복이 없음을 확인했다. PNG20장 및 별도 미리보기1장, HTML의 이미지 경로, ZIP무결성을 검사했다. 전체20개 미리보기와 각 선택 그룹의 개별 이미지를 시각적으로 검사했다. Markdown 수식·외부 링크 검사를 수행했다.

이번 작업에서는 새 물리 rollout이나 렌더 캡처를 실행하지 않았다. 재구성 그림은 실패 배치·이동 결과를 보여 주지만 물리적 도달 불가능성이나 단일 실패 원인을 증명하지 않는다. 손의 실제 메시 형상과 전체 시간 해상도의 움직임은 이 그림만으로 판단할 수 없다.
