# Inspire-Sweep-After-Final-Final-v4

[부모 v3](AFTER_FINAL_FINAL_V3.md) · [보상 선정 근거와 물체 단면](../../01_plan/environments/2026-12-20_FINAL_FINAL_V4_SPEC.md) · [개발 기록과 검증 결과](../logs/2026-12-20_final_final_v4.md)

## 실행

작업공간 루트에서 Isaac Lab Python으로 각각 실행한다. 두 환경은 독립 실험이다.

```powershell
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v4 --num_envs 2048 --headless --seed 42
python src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-Final-v4-TiltRate --num_envs 2048 --headless --seed 42
```

[등록부](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/__init__.py)에서 두 ID의 실행 클래스는 [AfterFinalFinalV4Env](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/after_final_final.py)다. v3가 쓰는 AfterFinalFinalV1Env의 직계 자식이다. [EnvCfg](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py)와 [러너 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/after_final_final_ppo_cfg.py)은 각각 v3 → v4 → v4-TiltRate 순서로 상속한다. 실험명은 `inspire_sweep_after_final_final_v4`와 `inspire_sweep_after_final_final_v4_tilt_rate`다.

## 모든 타겟의 이동 기준

**전진, 후퇴, 4스텝 방향 정렬은 14종 모두 밑면 기준**이다. 초기 가시 OBB 중심 바로 아래의 점을 실제 로컬 밑면 높이에 두고 물체에 고정한다. 질량중심이나 월드 최저점은 사용하지 않는다. 월드 XY에서 C는 현재 추적 중인 가시 OBB 중심, u는 물체 로컬 +Z의 월드 방향, h는 가시 중심과 실제 로컬 경계 하단 사이 높이다. 이동용 점은 다음과 같다.

```math
P_{xy}=C_{xy}-h\,u_{xy}
```

이 방식은 원점이 밑면에 없는 물체와 가림으로 가시 중심이 치우친 물체도 처리한다. 직립 상태에서는 yaw와 무관하게 두 XY 값이 같아서 기존 보상을 그대로 받는다. 밑면 가장자리를 축으로 회전해 기준점 자체가 움직이는 경우에는 일부 이동이 남는다.

[상태 계산](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py)의 거리 변화, 60 mm 정밀도 구간, 정렬 계수와 직전 거리는 P를 사용한다. 부분 리셋에서는 해당 행의 이력만 초기화한다. 접촉 인정, Formation, 전진 +100과 후퇴 −200은 그대로다. 목표 명령, 접근, Pull, 관측과 최종 오차는 기존 OBB 기준이다. 10초 시점에 XY 오차 ≤ 30 mm이고 물체·선반·TCP 실패가 없어야 성공한다.

## 물체와 비용

[메시](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/final_spawners.py)와 [배정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/revision_spawners.py)은 기존 0~9번을 유지한다. 생성 시 타겟은 14종 균등 추첨이고 리셋에서 형상을 바꾸지 않는다. 장애물 16개 슬롯은 원래 10종을 순환한다. 물체별 배율 0.9~1.5, 질량과 마찰 분포는 유지한다.

| 밑면 치수, 배율 1 | Easy | Medium | Hard |
|---|---|---|---|
| 텀블러 | 10 · Ø54 mm | 11 · Ø46 mm | 8 · Ø38 mm |
| 타원형 병 | 12 · 56×38 mm | 13 · 56×32 mm | 9 · 56×26 mm |

전도 취약 **6종이 타겟일 때만** [기울기 비용](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/reward_functions/after_final_final.py)을 강화한다. 기존 5°~0.9 rad 제곱 비용 g에 3~15° 제곱 비용 e를 더해 `g + 0.20 × (1−g) × e`로 계산한다. 각각의 입력은 0~1로 제한한다. object_tilt 가중치 −30, 제어 주기 0.02초, 타겟 최대 비용 0.6은 유지한다. 기본 8종과 모든 장애물은 기존 g다.

TiltRate는 선반 상대 기울기가 증가하는 속도가 1.5 rad/s를 넘을 때부터 3 rad/s까지 제곱 증가하는 `target_tilt_rate` 항 하나를 더한다. 가중치 −3, 최대 비용은 스텝당 0.06이다. 선반 법선 주위의 yaw, 자체 축 회전, 기울기 회복에는 비용이 없다. 접촉 높이 강제, Sweep 안정성 배율, 추가 전도 종료 비용은 없다. 선반 종료와 근접 비용은 v3 그대로다.

## 실행 비용과 복구

기존 Fast의 Warp IK, 초기 충돌 FK, 촉각 계산, 센서 일괄 리셋, 비활성 슬롯 주차, headless 캐시 정리를 상속한다. [낙하 계산](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/termination_functions/prof_revision.py)은 6종 링을 한 묶음으로 만들고 부족한 행은 마지막 링으로 채워 최저점과 형상을 유지한다. 추가 물리 슬롯은 없다.

- 배치가 어려우면 실패한 행만 새로 뽑는다. 장애물 부분 배치를 허용하고 가림이 계속되면 해당 행의 장애물 예산을 절반으로 낮춘다. 최종 관측에서 소스 용량을 넘은 행도 재배치한다. 유효한 16슬롯 잘림은 기존대로 허용한다.
- 단일 장치 학습에서 [러너](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/curriculum_runner.py)는 RSL의 NaN 검사 또는 [수치 검사](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/numerical_ppo.py)가 거절한 rollout을 버린다. 업데이트 도중 실패하면 모델과 옵티마이저를 복원한다. 전체 환경을 리셋하고 해당 회차를 다시 수집하며 정상 업데이트만 집계한다. 진단 문구는 `[v4] Retrying rejected rollout`이다.
- 환경 설정 오류, 손상된 체크포인트, 파일 시스템·GPU 장애, 수동 중단은 숨기지 않는다. 여러 GPU의 동기화된 수치 복구는 지원하지 않는다. 반복해서 유효한 표본이 나오지 않으면 재시도 중 진도가 멈출 수 있다.
