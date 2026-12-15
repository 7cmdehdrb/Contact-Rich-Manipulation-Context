# Final-Final-v0-Stablized 물체 접촉 설정

2026-12-15 · 작업 시작 시 workspace main `0f18887`, 문서 main `b7306b8`. 기존 IsaacLab 작업트리 상태를 보존했다. [실행과 설정표](../environments/AFTER_FINAL_FINAL_V0.md#stablized-파생-환경) · [소형 박스 실험](../experiments/2026-12-14_contact_box_tight.md) · [원본 설정](../../../../outputs/contact_box_20261214/tight_tgs/final_ex0/config.json)

## 선택 근거와 변경 대조

일반 v0에 `tight_tgs` 실험의 안정화 조건을 이식했다. 사용자가 세부 후보를 지정하지 않아 장기 재발을 우선한 실험 결론을 따랐다. 120초 통과 박스는 두 후보 모두 13/18이었다. 60초 이후 다시 기준을 넘은 물체는 `ex0`가 4/137개, `p64d2`가 21/132개였다. `p64d2`의 위치 반복 64와 각감쇠 2는 적용하지 않았다.

- [등록](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/__init__.py)과 [설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py)에 요청 철자 `Stablized`를 사용했다. 일반 v0에서 직접 상속하고 같은 런타임을 쓴다. [PPO](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/after_final_final_ppo_cfg.py)는 실험명만 `inspire_sweep_after_final_final_v0_stablized`로 분리했다.
- [실험 실행기](../../../../src/inspire_sweep_baseline/scripts/check_contact_box.py)와 같이 장면 생성 전에 물체 17개 슬롯 각각의 접촉 오프셋을 1 mm에서 5 mm로, 침투 해소 속도 상한을 5 m/s에서 1 m/s로 변경했다. 박스, 구동 파형과 실험 배치는 가져오지 않았다.
- TGS에서 매 반복 외력을 적용하도록 켜고 장면 속도 반복 상한을 255에서 0으로 낮췄다. 하한 0, 물체 요청 16·1, 물리 10 ms와 정책 20 ms를 유지했다. 장면 설정은 로봇에도 적용된다. 별도 PhysX `enable_stabilization` 옵션은 원본과 같이 꺼져 있다.
- 관측, 제어, 명령, 센서, 배치 이벤트와 복구 경로, 보상 14개, 종료, 커리큘럼, Fast, PPO 36스텝과 할인율 0.995를 유지했다. README와 환경 안내, 상세 설명 및 인계에 실행 경로와 적용 범위를 기록했다.

## 검증과 한계

1. [변경 전 설정](../../../../outputs/stablized_20261215/before.json)과 변경 후 일반 v0, High-Freq, All, After-Final-v1, Fast Pull v6의 등록·환경·PPO 구성이 일치했다. [파생 환경의 차이 39곳](../../../../outputs/stablized_20261215/delta.json)은 설정 진입점 2개, 실험명 1개, 장면 2개, 물체 17개 × 2개다. 장면 PhysX 설정 전체가 `final_ex0`와 일치했다.
2. [Isaac Sim 검사](../../../../outputs/stablized_20261215/check.log)에서 시드 42, 128환경의 타겟·목표·회전, 손 시작 구역과 구동 초기값, 물체 위치와 활성 마스크가 변경 전 일반 v0와 일치했다. USD에서 장면 TGS, 속도 반복 0~0, 매 반복 외력 적용과 강체 2,176개의 지정값을 확인했다. PhysX에서 각 강체의 첫 형상 접촉 오프셋 5 mm와 정지 오프셋 0을 확인했다. 36스텝 도중 64개 환경을 시간 만료로 재설정했고 이후에도 오프셋을 확인했다. 관측과 보상은 모두 유한했다.
3. [관련 회귀 검사](../../../../outputs/stablized_20261215/regression.log) 320건을 통과했다. ONNX 내보내기 사용 중단 예정 경고가 1건 있었다.
4. [학습 로그](../../../../outputs/stablized_20261215/bench.log)와 [저장 결과 검사](../../../../outputs/stablized_20261215/audit.log)에서 RTX 4070, 시드 42, 2,048환경 headless의 PPO 3회가 완료됐다. 초기화를 제외한 수집과 학습 시간 합은 7.25초, 6.58초, 6.62초로 평균 6.82초였다. 저장된 설정의 물성, 실험명과 커리큘럼 초기값을 확인했고 TensorBoard 스칼라 39종과 model_0, model_2의 각 132개 텐서가 유한했다.
5. 변경한 문서 4개의 수식·링크, 문서 저장소 전체 링크와 두 저장소의 변경 공백 검사를 통과했다.

검증 시 workspace 루트에서 다음을 실행했다. `before.py`는 변경 전에 실행했다. 변경 후에는 기존 비교 자료를 덮어쓰지 않고 `check.py`부터 실행한다.

```powershell
$train = (Resolve-Path src/inspire_sweep_baseline/scripts/train.py).Path
Set-Location outputs/stablized_20261215
python check.py
python $train --task Inspire-Sweep-After-Final-Final-v0-Stablized --num_envs 2048 --headless --seed 42 --max_iterations 3 --resilient-attempt-dir bench2048 --resilient-target-iterations 3
python audit.py
```

박스 실험에는 로봇이 없었다. 실제 선반에서 잔류 진동이 줄어드는 정도, 로봇 접촉력 변화와 장기 학습 성공률은 별도 비교가 필요하다.
