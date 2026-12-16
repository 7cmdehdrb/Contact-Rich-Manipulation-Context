# Final-Final-v1-Stablized 핸드·물체 접촉 설정

2026-12-16 · [환경 및 학습 명령](../environments/AFTER_FINAL_FINAL_V1.md#stablized-파생-환경) · [9강체 접촉 실험](2026-12-15_contact_box_hand.md) · [기준 설정](../../../../outputs/contact_box_20261215_hand/cem/final_winner/config.json)

## 요청 및 적용 범위

사용자가 최신 박스 최적화 설정을 물체와 로봇 핸드 모두에 적용한 `Inspire-Sweep-After-Final-Final-v1-Stablized` 생성을 요청했다. 시작 기준은 workspace 23c0990과 문서 c6219a1이다. 기존 IsaacLab 작업트리 상태를 보존했다. 기존 환경과 `logs/rsl_rl`은 수정하지 않았다.

- [등록](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/__init__.py)과 [EnvCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py)에서 `AfterFinalFinalV1StablizedEnvCfg`가 `AfterFinalFinalV1EnvCfg`를 직접 상속한다. 실행 클래스는 `AfterFinalFinalV1Env`다. [PPO](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/after_final_final_ppo_cfg.py)는 일반 v1에서 실험명만 `inspire_sweep_after_final_final_v1_stablized`로 분리했다.
- [전용 로봇 스포너](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/revision_spawners.py)는 기존 로봇을 조립하고 재질을 바인딩한 다음 복제 전에 `HAND_CONTACT_BODY_NAMES` 30개에 강체와 충돌 설정을 적용한다. 같은 값을 17개 물체 슬롯에도 전달한다. 박스에서 강체 하나로 결합했던 핸드를 학습 장면에서는 부모의 관절 구조, 크기, 질량, 센서와 구동기로 유지한다.
- 기준 후보는 `g1_03`이다. [녹화 검증](2026-12-15_contact_box_hand.md)에서 중간 GPU 묶음의 충돌 쌍 버퍼 부족으로 상호작용이 누락됐으므로 `gpu_found_lost_pairs_capacity`만 524288 대신 일반 v1과 같은 2097152를 유지했다. 고정 시험용 물체 배치나 손 재질은 가져오지 않았다.

## 부모 대비 최종 대조

[변경 전 구성](../../../../outputs/stablized_v1_20261216/before.json)과 [파생 환경 구성](../../../../outputs/stablized_v1_20261216/child.json)의 [차이 160개](../../../../outputs/stablized_v1_20261216/delta.json)는 등록·실험명 3개, 장면 14개, 물체 슬롯당 8개씩 136개, 로봇 7개다. 설정 경로 기준이며 새 하위 설정 묶음은 각각 한 경로로 집계했다.

| 범위 | 적용 결과 |
| --- | --- |
| 장면 | TGS·10 ms·정책 20 ms 유지. 위치 반복 1~255에서 16~16, 속도 반복 0~255에서 0~0. 매 반복 외력 켬. 반발 임계 0.2에서 0.5 m/s, 마찰 상관 거리 6.25에서 4 mm, 마찰 적용 거리 40에서 20 mm. CCD, 장면 안정화, 강화된 결정성은 끔 |
| GPU | 강체 접촉 2097152, 패치 131072, 신규·소멸 쌍 2097152, 신규·소멸 집합 쌍 1048576, 총 집합 쌍 65536. 스택과 힙 각각 32 MiB, 임시 8 MiB, 파티션 8 |
| 물체·핸드 | 접촉 5 mm, 정지 0, 분리 상한 3 m/s, 선·각속도 상한 1000 m/s와 120 °/s, 감쇠 0.25와 0.05, 자이로 힘 끔. 충격량 상한 미지정. 강체 요청 반복 16·1, 수면 임계값 0, 안정화 임계값 1e-5 |
| 관절 로봇 | 로봇의 공통 반복·수면·안정화 임계값을 관절 루트에도 지정했다. 장면 상한 때문에 실제 속도 반복은 0회다. 팔과 Axia80에 손 전용 강체·충돌 속성을 덮어쓰지 않았다 |
| 부모 계약 | 관측, 12축 행동과 OSC, 배치·명령·이벤트, 재질·질량 난수화, 비활성 물체 중력 제어, 4스텝 OBB 방향, 보상 14개, 종료, 반경 경계, 스폰 및 보상 커리큘럼과 로그 키, PPO 36스텝 및 γ 0.995 유지 |

## 검증 및 한계

1. [시뮬레이션 검사](../../../../outputs/stablized_v1_20261216/check.log)에서 원본 v1, v0, v0-Stablized, High-Freq, All의 등록·런타임·환경·PPO가 작업 전과 일치했다. 시드 42, 128개 환경의 목표와 타겟, yaw, 외부 시작 여부, 물체 위치, 손 구동 초기값과 활성 마스크가 일반 v1과 일치했다.
2. USD에서 장면, 관절 루트 128개, 손 3840개 링크 및 충돌 형상, 물체 2176개 강체를 검사했다. 팔과 Axia80의 분리 속도·선감쇠를 확인했다. PhysX 뷰에서 손 전체와 물체의 접촉 오프셋 및 정지 오프셋을 확인했다. 36스텝 도중 짝수 행 64개를 시간 만료로 재설정한 후에도 유지됐으며 관측과 보상은 유한했다.
3. [2,048환경 단기 실행](../../../../outputs/stablized_v1_20261216/bench2048.log)은 시드 42에서 3회 완료했다. 초기화 제외 수집과 학습 시간 합은 7.63, 6.65, 6.59초, 평균 6.96초다. PhysX 용량 초과 오류가 없었다. 기존 장면에도 있는 시각화 프로토타입 경고가 있었다. [저장 결과 검사](../../../../outputs/stablized_v1_20261216/audit.log)는 v0 초기 감사 코드의 예상 선반 실패 계수 −3을 일반 v1 기준 −75로 수정하고 14개 가중치 전체를 작업 전 스냅샷과 대조했다. 저장 설정, TensorBoard 스칼라 232종과 두 체크포인트의 각 132개 텐서를 확인했다.
4. [관련 회귀 테스트](../../../../outputs/stablized_v1_20261216/suite.log)는 [33개 파일](../../../../outputs/stablized_v1_20261216/tests.txt)에서 441건 통과, 2건 건너뜀, ONNX 사용 중단 예정 경고 1건이다. 새 환경의 장기 학습, 후기 GPU 용량, 실제 접촉 진동 개선량과 성공률은 검증하지 않았다.

검증 시 루트에서 다음 명령을 사용했다. 최초 [부모 스냅샷](../../../../outputs/stablized_v1_20261216/before.py)은 코드 변경 전에 생성했다. 재검사 시에는 별도 실행 경로를 사용한다.

```powershell
$train = (Resolve-Path src/inspire_sweep_baseline/scripts/train.py).Path
$dir = "outputs/stablized_v1_20261216"
python -m pytest -q --tb=short (Get-Content "$dir/tests.txt" | ForEach-Object { "src/inspire_sweep_baseline/tests/$_" })
Set-Location $dir
python check.py
python $train --task Inspire-Sweep-After-Final-Final-v1-Stablized --num_envs 2048 --headless --seed 42 --max_iterations 3 --resilient-attempt-dir bench2048 --resilient-target-iterations 3
python audit.py
```
