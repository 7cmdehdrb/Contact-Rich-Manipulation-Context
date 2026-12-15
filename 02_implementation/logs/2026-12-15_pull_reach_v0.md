# Pull-v3-v0·v4-v0·v5-v0의 Reaching 기준점 이동

2026-12-15 사용자 요청으로 기존 세 환경에서 각각 새 환경을 파생했다. [부모 정책 분석](2026-12-15_pull_diagnosis.md)에서 당기기가 가능한 손 자세가 드물어 5시 근방으로 접근 기준점을 옮겨 시험한다. [등록 ID와 실행 방법](../environments/PROF_FINAL_GOAL_SPAWN_V7_ENVIRONMENT.md#pull-v3-v0--pull-v4-v0--pull-v5-v0)

## 위치 선택

기존 3개 정책의 원래 배치 3,072건에서 첫 힘이 목표 방향이고 첫 접촉 시 가상 손끝과 타겟 OBB의 최소 간격이 5 mm 미만이며 목표 방향 최대 변위가 10 mm 이상인 20건을 골랐다. 최소 간격은 손끝을 거는 자세의 근사 지표다. 실제 접촉 링크를 판정하지 않았다. 같은 시작 배치가 정책 간 겹친다. 접촉 시 EEF 높이 차이는 기록된 3D 거리와 XY 차이로 복원했다. 높이 부호는 초기 타겟 높이 기준이다.

선반을 위에서 볼 때 6시가 로봇 쪽 +X, 3시가 오른쪽 +Y다. 3차원 10 cm 구 안에 포함되는 첫 접촉 EEF 자세를 [후보별로 비교](../../../../outputs/pull_reach_v0_20261215/offset.log)했다. 수평 거리 8 cm와 높이 10 cm가 같을 때 정각 5시보다 오른쪽으로 7.5° 옮기면 당김 사례를 더 포함하고 잘못된 힘 방향의 사례는 덜 포함한다. 높이는 선별된 사례의 상대 높이 중앙값 8.51 cm와 90백분위 10.34 cm를 참고했다.

| 기준점 | 선별 20건 중 반경 안 | 첫 힘이 반대인 1,162건 중 반경 안 |
|---|---:|---:|
| 기존 물체 중심 | 0 | 576 |
| 5시, 수평 8 cm, 위 10 cm | 14 | 618 |
| 4시 45분, 수평 8 cm, 위 10 cm | 17 | 443 |

![위치와 첫 접촉 EEF 비교](../../../../outputs/pull_reach_v0_20261215/reach.png)

## 구현과 대조

- 세 Gym ID는 부모에 `-v0`을 붙였다. 환경과 PPO 설정은 버전마다 해당 부모를 직접 상속한다. 전체 설정 비교에서 추가된 환경 필드는 `reach_offset_shelf_m` 하나이고 PPO는 실험명만 변경됐다. 등록, 환경, PPO의 기존 정의는 변경 전 저장본과 AST가 같다. README에 남았던 과거 v3·v4의 접근 반경 및 가중치 설명도 현행 부모 설정과 맞췄다.
- `runtime/prof_final.py`의 reset과 step에서만 선반 기준 오프셋을 월드 방향으로 회전한 후 Reaching 입력 EEF에서 뺀다. 이는 실제 EEF와 이동된 기준점의 거리를 계산하는 것과 같다. 활성화하지 않은 부모는 기존 EEF를 그대로 반환한다. 실제 로봇과 타겟을 옮기지 않는다. 추적 OBB 중심은 계속 갱신된다.
- 접근 반경 10 cm, 접근 계수 9.8/4.9/9.8, 3 cm XY 성공 반경과 종료 조건, 물리·배치·관측·행동·보상 함수와 가중치, 장애물 및 비용 일정, PPO 설정을 보존했다. 접근 거리·초과·증분 로그는 새 기준점까지의 거리를 나타낸다. 다른 목표·전진·정렬 계산은 원래 중심을 쓴다.

## 실행과 검증

[검증 폴더](../../../../outputs/pull_reach_v0_20261215/)에 비교 코드와 결과를 두었다. env_isaaclab, RTX 4070, 각 버전별 독립 프로세스를 사용했다.

- [check.py](../../../../outputs/pull_reach_v0_20261215/check.py)에서 각 버전 64환경과 19개 시점으로 전체 reset, 첫 물리 스텝, Reaching 거리·증분 및 실제 보상 열, 목표 오차, 관측 108+176차원, 배치 반경과 페널티를 확인했다. 초기·일정 전후·25,000회·0회 복귀를 포함했다. 부분 reset, 선반 회전 0°·90°·180°, 부모 입력 일치, 접근 거리 99/100/101 mm의 초과·증분도 통과했다.
- 관련 7개 테스트 모듈에서 235개 통과, ONNX 관련 경고 1개. [실행 결과](../../../../outputs/pull_reach_v0_20261215/pytest.log)
- 각 버전에서 공식 train.py로 64환경 2 iteration을 완료했다. [대조 스크립트](../../../../outputs/pull_reach_v0_20261215/audit.py)에서 세 model_1.pt의 iteration과 Actor·Critic 가중치 유한성을 확인했다. v5가 실행 중일 때 상태 검사가 한 번 실패해 학습이 끝난 후 전체 검사를 다시 실행해 통과했다. 기존 학습 로그는 수정하지 않았다.
- 기존 궤적에 새 위치를 대입한 기하 비교다. 새 정책의 장기 학습, 손가락 걸기 빈도, 당기기 성공률, 위치의 최적성은 미검증이다.

```powershell
conda activate env_isaaclab
$train = (Resolve-Path src/inspire_sweep_baseline/scripts/train.py).Path
Set-Location outputs/pull_reach_v0_20261215
foreach ($v in 3,4,5) {
    python check.py --variant $v --headless
    python $train --task "Inspire-Sweep-After-Final-v1-Pull-v$v-v0" --num_envs 64 --max_iterations 2 --headless --seed 42 --resilient-attempt-dir "smoke$v" --resilient-target-iterations 2
}
python audit.py
```
