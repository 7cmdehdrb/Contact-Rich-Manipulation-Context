# High-Freq 기본 실험명 분리

2026-12-16 · 작업 공간 `d09b32c`, 문서 `ca70cd7`. 기존 IsaacLab 및 접촉 실험 작업을 보존했다. [환경 설명과 실행](../environments/AFTER_FINAL_FINAL_V0.md#high-freq-파생-환경)

사용자가 High-Freq ID와 기본 저장명에 같은 접미사를 요청했다. 기존 명령을 계속 사용할 수 있도록 [Gym ID](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/__init__.py) `Inspire-Sweep-After-Final-Final-v0-High-Freq`를 유지했다. 일반 v0의 [PPO 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/after_final_final_ppo_cfg.py)을 상속해 기본 실험명을 `inspire_sweep_after_final_final_v0`에서 `inspire_sweep_after_final_final_v0_high_freq`로 변경했다. [train.py](../../../../src/inspire_sweep_baseline/scripts/train.py)는 이 이름을 로그 저장 및 기본 재개 경로로 사용한다. 기존 학습 로그와 체크포인트는 이동하지 않았다.

[변경 전 설정](../../../../outputs/high_freq_log_20261216/before.json)과 [변경 후 차이](../../../../outputs/high_freq_log_20261216/delta.json)를 비교했다. High-Freq의 PPO 진입점과 실험명 두 곳만 달라졌다. [등록 검사](../../../../outputs/high_freq_log_20261216/check.log)에서 일반 v0, High-Freq, All, Stablized의 기본 실험명이 모두 다르고 High-Freq가 물리 400 Hz와 정책 100 Hz를 유지함을 확인했다. After-Final-v1과 Fast Pull v6 구성도 동일했다. 새 학습이나 이전 체크포인트의 재개는 실행하지 않았다.
