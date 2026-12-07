# GoalSpawn-v6 목표 경계 완화·학습 속도·초기 사진

[환경 계약](../environments/PROF_FINAL_GOAL_SPAWN_V6_ENVIRONMENT.md) · [HTML 변경안 이력](2026-12-07_goal_spawn_v6_spawn_rules_html.md) · [이전 v6 구현](2026-12-07_goal_spawn_v6_implementation.md)

## 요청과 변경 범위

사용자가 승인한 HTML의 G 경계 완화를 기존 v6에 직접 반영하고, 이전과 같은 공식 학습에서 매 iteration10초 미만인지 확인하며, 실제 초기 top-down 사진 약30장에 HTML과 같은 규칙을 오버레이하도록 요청했다. 새 환경이나 task ID를 추가하지 않는다.

workspace HEAD는 기존 `64920197027109684fcdf59de2312f292e5ff919`이며 이미 존재하던 v6·격자 시연·영상 및 독립 문서 저장소 변경을 보존했다. [변경 전594개 소스/문서 해시](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/before_source_hashes.json)와 수정 대상3개 Python 원문을 보존했다. `logs/rsl_rl`은 수정하지 않고 검증 학습 출력은 outputs에 저장했다.

## 최종 구현 대조

`mdp/common/prof_final_revision_spawn.py::GoalSpawnV6Layout`의2개 메서드만 동작이 달라졌다.

| 항목 | 변경 전 v6 | 변경 후 v6 |
| --- | --- | --- |
| G 중심 X 한도 | ±(20cm−R) | 동일 |
| G 중심 Y 한도 | ±min(50cm−회전 반폭−4cm,50cm−R) | ±(50cm−R) |
| 명령 가능성 사전 검사 | Y 한도에 기존4cm 여유를 추가 차감 | 실제 외접원 경계와 일치하도록 차감 제거 |
| 시작 중심 | X 외접원, Y ±35cm 고정 | 동일 |
| 이동 목표 거리 | XY5–15cm | 동일 |
| 기타 | 부모 v5 기반 IK/손/장애물/가시성, 보상·센서·제어·종료·PPO | 동일 |

R은 cooked XY OBB 반크기의 대각선이며 회전된 root offset을 빼 실제 root 범위로 변환한다. 개별 물체 외접원이 선반 안에 들어가면 목표에 추가 inset을 적용하지 않는다. `workspace_bounds`의 기존 인자는 호출 계약 때문에 유지하지만 G의 추가 여유로 사용하지 않는다.

전체 resolved EnvCfg/PPO와 v5 ablation3종은 직전 최종 검증 기록과 exact 동일하다. cfg term·weight·params 변경이 아니라 v6 전용 경계 계산의 변경이다. 공유 파일에서 v6 class 밖의 모든 AST는 동일하고, v6 내부도 `workspace_bounds` 및 사전 검사의 한 대입식 외에는 동일하다. [최종 감사](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/final_audit.json).

## 실제 검증

```powershell
python -m pytest -q -p no:cacheprovider src/inspire_sweep_baseline/tests/test_prof_final_spawn_v6.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v5.py src/inspire_sweep_baseline/tests/test_prof_final_spawn_v4.py
python -u src/inspire_sweep_baseline/scripts/check_prof_final_goal_spawn_v6.py --num_envs 128 --steps 520 --headless --output outputs/prof_final_goal_spawn_v6_goal_boundary/gpu
```

CPU72개 통과. 목표 원이 네 선반 경계에 정확히 접하는 조건, yaw/root offset, 시작 ±35cm, edge 인자로 목표 여유가 다시 생기지 않음, 새 목표 strip에 실제 추출되는 표본, seed/부분집합·불가능 명령 거절, v4/v5 회귀와 기존 방향 보상 검사를 포함한다.

실제 GPU128환경·타겟8종·3seed reset, 동일seed exact 재현,8행 부분reset의 다른 행 보존,520step/128episode 자동reset 및 유한 관측/보상·기존 방향 계수를 통과했다. reset 배치의 이전 Y inset을 넘는 목표 수는2/0/2/0이었다. 마지막0은 부분reset 후 전체128행 재검사다. 관측은 policy108D/obstacles176D, 행동12D를 유지한다. [GPU report](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/gpu/report.json).

## 공식 학습 속도

Windows11/RTX4070/Isaac Sim5.1, 이전과 같은seed42·2,048환경·36step·8epoch·4minibatch·12iteration이다. 기존 학습량이나 debug marker 설정을 줄여 시간을 맞추지 않았다.

```powershell
python -u src/inspire_sweep_baseline/scripts/train.py --task inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6 --num_envs 2048 --max_iterations 12 --seed 42 --headless agent.experiment_name=C:/python/Contact-Rich-Manipulation/outputs/prof_final_goal_spawn_v6_goal_boundary/train_2048
python outputs/prof_final_goal_spawn_v6_goal_boundary/summarize_training.py
python outputs/prof_final_goal_spawn_v6_goal_boundary/audit_change.py
```

iteration 시간은7.84/7.18/7.03/7.37/7.50/7.85/7.77/7.79/7.99/7.83/8.08/8.32초, **평균7.7125초·최대8.32초**,12회 모두10초 미만이다. 직전 평균7.7417초·최대8.19초와 비교하면 평균−0.38%로 큰 저하를 관측하지 않았다. 병목 해소를 위한 추가 환경·알고리즘 변경은 필요하지 않았다. 시작 시 장면 구성 시간은 iteration 시간과 구분한다.

정상 종료(exit0), loss 유한, Actor/Critic 양쪽과 각 encoder 갱신, optimizer step32→384를 확인했다. 최종 checkpoint는 출력 run의 `model_11.pt`다. [학습·시간·가중치 검증 JSON](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/train_2048_summary.json). 이12회 측정은 장기 학습 성공률이나 지속적인 최악 iteration 시간을 보장하지 않는다.

## 실제 초기 사진·HTML 동기화

[사진 갤러리30장](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/gallery/index.html) · [한눈에 보기](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/gallery/contact_sheet.jpg) · [첫 오버레이 PNG](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/gallery/overlay/scene_01.png) · [원본 사진](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/gallery/raw/scene_01.png) · [현재 단계별 HTML](../../../../outputs/visualizations/goal-spawn-v6-rules.html)

```powershell
python -u outputs/visualizations/capture-spawn-v6-rules.py --photo-count 30 --headless
python outputs/prof_final_goal_spawn_v6_goal_boundary/render_gallery.py
python outputs/visualizations/build-spawn-v6-rules.py
node outputs/visualizations/check-spawn-v6-rules.cjs
```

현재 v6·seed26120716·128환경의 실제 초기 배치를 새로 추출했다. 외부 손48/128, 장애물371개 요청/배치 일치, G가 시작 ±35cm 밖인 표본9개다. 이 seed에는 이전 Y inset을 넘는 G가0개지만 새로운 목표 후보 경계로 실제 샘플링했다. 확장 strip 사용 근거는 앞 GPU3seed 검사에 별도로 남겼다. 최초 촬영은 이 seed에서 새 strip 표본이 반드시1개 이상 있어야 한다는 추출 스크립트의 과도한 assertion 때문에 저장 전에 종료됐다. 유효한 배치에는 필요한 조건이 아니므로 해당 assertion을 제거하고 오류를 shutdown 전에 출력하도록 보완했다. 환경·기하 조건은 완화하지 않았다.

사진은 단일 전역 정사영 카메라1600×1200, 가로 시야1.4m, shelf local eye=(.2,0,1.48)m,12시−X/3시+Y/6시+X다. 물체를 촬영용으로 이동하지 않고 선택한 clone만 렌더링했다. 초기 reset 후 정책 동작0회·추가 물리step0회이며 사진 전후 물체 link state·로봇 joint tensor가 exact 동일하다. 사진 전용으로 EEF/목표/타겟 상자 debug 표시만 끄고 센서를 추가했다. 학습 속도 검증은 이 사진 설정을 사용하지 않았다.

30장은 타겟8종을 포함하고 Left8/Right8/Pull7/Push7, 외부10/내부20이다. 원본30개는 `gallery/raw/`, 오버레이30개1600×1460은 `gallery/overlay/`에 저장했다. HTML과 같은 S 중심 범위·새 G 후보5–15cm·목표/시작 외접원·Reaching10cm·손 제안 창과 실제 AABB·주황 이동 보호영역·장애물r/0.5r·S/G/H를 표시한다. G 중심 사각형은 그리지 않는다. 설명 띠는 사진 밖에 붙였다. 높은 물체와 손의 사진에 겹치는 선·면은 가림과 무관한 XY 투영이다.

카메라 위치/방향 readback과 shelf/world 독립 투영을 검사했다. 오버레이의 S/G/H 픽셀 좌표는 캡처 때의 독립 투영과0.04px 이내다. [캡처와 camera/scene 근거](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/gallery/capture.json), [최종 이미지 검사](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/gallery/verification.json). 원본 첫 장·오버레이·30장 contact sheet를 직접 확인했고 폰트가 지원하지 않던 첨자/마이너스는 사진 설명에서 ASCII C_R/-X로 바꿨다.

HTML은 변경안 표시를 제거하고 실제 현재 v6 자료로 갱신했다. Reaching10cm, 목표 추가 여유0, 새 clip 좌표와 테두리 제거,128개 표본/4단계·모바일/데스크톱 화면 검사를 통과했다. 기존 raw JSON과 HTML 변경안은 `before_artifacts/`에 보존했다. 새 HTML에 사진 갤러리 링크를 연결했다.

최종 납품 검사는 원본/오버레이60개 디코딩, 원본30개 고유 이미지, 사진30개의 scene과 현재 HTML 원시 자료 exact 일치, local 링크126개 존재를 확인했다. [납품 검사 JSON](../../../../outputs/prof_final_goal_spawn_v6_goal_boundary/delivery_verification.json). 최종 소스594개 중590개 byte 동일이며 변경4개는 v6 전용 경계 파일·관련 검사2개·README다. 변경 Markdown4개의 수식 검사와 외부 workspace 링크 검사(내부593/외부34, 오류0), 양쪽 저장소 `git diff --check`를 통과했다. 줄바꿈 변환 안내는 기존 CRLF 경고다.
