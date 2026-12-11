# 첨부 스폰 도식의 Isaac Sim Top-Down 재현 — 2026-12-10

## 요청과 자료 출처

사용자는 이전에 만든 v0 스폰 도식과 같은 배치를 시뮬레이터에 구현하고 같은 Top-Down 뷰로 촬영하도록 요청했다. 첨부 도식은 저장된 `revision-spawn-data.json`의 첫 번째 표본(id 0, seed 261206)에 해당한다. 대상 sugar box 1개와 장애물 4개, 외부 손, S/G/H 위치를 사용했다.

원시 표본의 실제 task는 `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-1`이다. 앞선 [v0 도식 작업 기록](2026-12-09_prof_final_v0_spawn_rules_html.md)에 설명한 공유 생성기 참조 자료이며, 이번 산출물도 Final-v0에서 새로 무작위 reset한 결과라고 주장하지 않는다. 원시 파일 SHA256은 `653d0d8ee7e0d66f45b7cf1ea8f2b0b0adaab62ef7e48e537980cc6ae89d7555`이다.

## 구현과 변경 전후

이전에는 HTML 도식과 저장된 좌표만 있었다. 별도 [촬영 실행기](../../../../src/inspire_sweep_baseline/scripts/photograph_exact_spawn_reference.py)를 추가하여 실제 USD 선반·물체·로봇 손을 Isaac Sim에 배치하고 직교 카메라로 촬영했다. 환경 등록, MDP, 정책, 학습 설정은 변경하지 않았다.

선반은 기존 실제 촬영 USD `outputs/shelf_front_24/front_scene_001.usdc`에서 가져왔다. 이 파일에 포함된 물체 자산의 종횡비가 원시 표본과 다른 경우 현재 native `_spawn_prototype`로 물체를 생성했다. 기록된 네 모서리에서 yaw와 등방성 scale을 복원하고, 선반 표면 Z=1.05 m에 바닥을 맞췄다. 비등방성 변형으로 모서리를 억지로 맞추지 않는다.

손은 현재 native robot 자산, 기본 관절 자세, authored joint-frame FK, 기록된 6개 hand drive와 mimic 비율을 사용했다. native 초기화의 hand-frame 회전 합성을 따라 기록된 H·높이·roll/pitch/yaw를 적용했다. 손과 axia80 센서만 표시하고 나머지 로봇 팔은 숨겼다. 이는 원래 도식이 표시한 손 배치와 같은 비교 범위를 제공한다.

촬영 범위는 선반 로컬 X=[-0.22, 0.48] m, Y=[-0.52, 0.52] m, 해상도 1040×700이다. 화면 위=-X, 오른쪽=+Y이며 도식과 같은 축 방향·비율·여백을 사용했다. 녹색 원은 G의 반경 3 cm 목표점이다. 도식의 예약 구역과 OBB 보조선은 렌더링에 덧씌우지 않았다.

## 산출물과 재실행

- [Top-Down PNG](../../../../outputs/exact_spawn_reference_2026_12_10/top_down.png)
- [복원한 USD 장면](../../../../outputs/exact_spawn_reference_2026_12_10/exact_spawn_scene.usdc)
- [좌표·크기·손 경계 검증 JSON](../../../../outputs/exact_spawn_reference_2026_12_10/match_verification.json)

Workspace 루트에서 실행한다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe src/inspire_sweep_baseline/scripts/photograph_exact_spawn_reference.py --headless
```

## 검증과 한계

Isaac Sim 렌더링을 실제 실행하고 PNG를 직접 열어 선반, 대상 1개, 장애물 4개, 외부 손과 카메라 방향을 확인했다. 다섯 물체의 모서리 재구성 최대 오차는 0.00001 mm 미만이고, 각 물체의 두 XY 치수를 등방성 scale로 동시에 맞추는 assertion을 통과했다. 손의 native collision AABB와 저장된 경계의 최대 차이는 0.00743 mm이며 0.2 mm 허용 검사를 통과했다. 손 경계 오차는 mesh 표면 전체의 일치 오차를 의미하지 않는다.

물체의 높이는 현재 native prototype에서 복원한 scale과 바닥 지지 조건으로 정했다. 원시 JSON에는 모든 3D 정점이나 원래 USD snapshot이 없으므로 과거 mesh의 모든 정점까지 같다는 보장은 없다. 물리·정책 step 없이 초기 배치를 고정하여 촬영했고, exported scene의 rigid body와 joint를 비활성화했다. 동역학 안정성이나 학습 성능 검증은 수행하지 않았다. 실행 중 초기 joint transform 및 종료 시 physics tensor 경고가 있었지만 PNG/USD/검증 JSON을 정상 저장하고 exit 0으로 종료했다.

Python AST, 문서 링크·수식과 diff 공백 검사를 수행했다. 최종 대조에서 변경 범위는 새 촬영 실행기와 이 로그뿐이며 기존 사용자 변경과 학습 로그를 보존했다.
