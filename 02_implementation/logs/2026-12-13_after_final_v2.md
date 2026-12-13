# After-Final-v2 장애물 반경 커리큘럼

2026-12-13 · 기준 d55d59a · [환경 설명](../environments/PROF_FINAL_GOAL_SPAWN_V7_ENVIRONMENT.md)

## 변경 및 대조

초기에 손과 목표 이동 경로 주변을 비우고 마지막에 기존 v1 조건으로 돌아오도록 AfterFinalV1EnvCfg와 AfterFinalV1PPORunnerCfg를 직접 상속했다. 별도 기간 지시가 없어 기본 10,000 iteration을 선택했다. 기존 CurriculumOnPolicyRunner의 learning_iteration으로 리셋 시 1.5에서 0.5까지 선형 감소하고 양 끝에서 고정한다. Curriculum/forbidden_radius_scale로 기록한다.

prof_final_revision_spawn.py에서 배수를 설정하고 prof_final_goal_spawn_layout.py의 Warp 커널에서 경로 캡슐, 손 삼각 영역과 로봇 AABB의 장애물 쪽 반경에만 적용한다. 기존 기본값은 0.5다. 훈련 측정 후 v1 녹화기의 9인자 호출을 보존하도록 인자 전달을 정리했다. v2는 동일한 10번째 인자를 받는다. 최종 코드로 GPU 리셋과 회귀 검사를 진행했다.

기존 v1 검증의 env.yaml, agent.yaml과 대조한 차이는 기간 필드, 로그 경로, 실험명과 검증 길이 6→8회뿐이다. 목표, 방향, 실제 크기와 경계, 상호 간격, 손 탐색, 관측, 보상, 제어, 종료, 물리, PPO 설정을 보존했다.

## 검증

Windows RTX 4070에서 별도 작업 디렉터리 outputs/after_final_v2_validation을 사용했다.

```powershell
python C:/python/Contact-Rich-Manipulation/src/inspire_sweep_baseline/scripts/train.py --task Inspire-Sweep-After-Final-v2 --num_envs 2048 --max_iterations 8 --seed 42 --headless
```

- 36스텝씩 8회, 종료 코드 0. 초기화 제외 7.81, 6.68, 6.57, 6.97, 6.90, 7.08, 7.16, 7.24초. 평균 7.05초. 배수 1.5000~1.4993. [측정 CSV](../../../../outputs/after_final_v2_validation/iterations.csv)
- GPU 128개 환경에서 0, 5000, 9999, 10000, 90000회 직접 설정과 초기 강제 실패를 합쳐 총 768회 리셋 및 각 1스텝 통과. 모든 후보를 선반 밖으로 강제한 배치에서 119개 환경이 총 616개를 요청했고 실제 0개로 타겟을 유지하며 진행했다. 0.5r에서 동일 입력의 v1 기본 호출과 좌표, 마스크, 완료 판정이 일치했다. [검사 코드](../../../../outputs/after_final_v2_validation/probe.py)
- 회귀 검사 176건 통과, ONNX 경고 1건. 손과 배치 실패 40회 후 복구, 가시성 실패 행만 10→5→2→1→0으로 축소, 유효 부분 배치 유지 및 경계 검사 포함.
- 장기 수렴 및 모든 iteration의 시간은 미검증이다. v1의 손 탐색과 시야 재시도는 유효한 해가 존재함을 전제로 한다. 영구적으로 불가능한 형상에서의 종료는 보장하지 않는다.

## TensorBoard 그룹 변경

사용자 요청에 따라 prof_final_revision_spawn.py의 v2 판정 배수 태그를 Reset/forbidden_radius_scale에서 Curriculum/forbidden_radius_scale로 옮겼다. 기존 기록과 부모 환경, 배수 계산 및 리셋 집계 방식은 유지했다. 회귀 검사 36건 통과. outputs/after_final_v2_validation/tb_group에서 공식 train.py로 headless 128환경 3회 실행 후 이벤트 파일에서 새 태그만 확인했다. 소수점 네 자리 기준 1.5000, 1.4999, 1.4998이다. 두 번째 집계값은 다섯 자리 기준 1.49991이다. 장기 학습은 재실행하지 않았다.
