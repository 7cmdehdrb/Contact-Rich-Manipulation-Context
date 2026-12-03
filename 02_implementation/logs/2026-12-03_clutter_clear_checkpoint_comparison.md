# 2026-12-03 두 물체 연속 정리 체크포인트 비교

## 요청과 실행 조건

`logs/TEMP/2026-12-03`의 최신 v3/model33700, v3-1/model14050, v4/model22000을 기존 앞쪽 원통2개 정리 시연으로 실행·녹화했다. 실패도 그대로 기록하며 시작 관절·배치·목표를 동일하게 비교하는 목적이다. 학습 환경·PPO·보상·실행기 코드는 변경하지 않았다. 기존 Fast 분리 작업과 IsaacLab 사용자 변경은 보존했다.

공통 실행기 `src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py`, 옵션 `--scenario clutter-clear --stage-seconds 10 --seed 42 --record --headless`를 사용했다. 각 실행에는 아래 checkpoint와 output-dir을 지정했다. 물리 장면과 관측은 기존 공통 `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK` 시연 환경이다. 각 자식의 학습 환경을 그대로 재현한 평가는 아니며, 특히 v3-1의 학습용 OBB 노이즈는 이 공통 장면에 적용하지 않았다.

원통6개 중 앞2개를 왼쪽→오른쪽으로 정리한다. 선반 로컬 XY 시작은 `(0.055,-0.100)`, `(0.055,0.100)`, 목표는 `(0.055,-0.220)`, `(-0.005,0.220)`이다. 나머지4개는 배경 장애물이며 기존 밀기/접근 공간 손 여유8cm 검사를 유지했다. 목표 XY거리3cm 이하 연속2초 또는 단계10초 timeout으로 다음 단계에 진입한다. 관절·물체·action·controller는 유지하고 목표·관측·단계 캐시만 갱신한다. 기존 물리 실패 중단은 유지했으며 이번3실행에서는 발생하지 않았다.

## 체크포인트와 산출물

공통 checkpoint 상위 경로는 `logs/TEMP/2026-12-03`이다.

| 정책 | 상대 체크포인트 경로 | output-dir (`outputs/clutter_clear_sequence/` 아래) |
| --- | --- | --- |
| v3 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v3/2026-12-01_14-07-28/model_33700.pt` | `20261203_v3_model33700_seed42_retry` |
| v3-1 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v3-1/2026-12-01_22-26-18/model_14050.pt` | `20261203_v3-1_model14050_seed42` |
| v4 | `inspire_sweep_prof_revision_hard_v0_3_4_ik-v4/2026-12-01_16-19-02/model_22000.pt` | `20261203_v4_model22000_seed42` |

재현 명령은 다음 형식이며 위 표의 경로를 사용한다.

```powershell
python src/inspire_sweep_baseline/scripts/play_three_cylinder_sequence.py --scenario clutter-clear --checkpoint "<checkpoint>" --output-dir "<새 output-dir>" --stage-seconds 10 --seed 42 --record --headless
```

각 폴더에 `high_angle.mp4`, `rear_eye_level.mp4`, `inside_top_down.mp4`, `metadata.json`, `trace.npz`, 초기/단계종료 PNG, 설정 대조 JSON을 저장했다. 960×540/25fps이며9개 영상 모두 첫 프레임 디코딩 및 메타데이터 확인을 통과했다. 검증 요약은 `outputs/clutter_clear_sequence/20261203_comparison_validation.json`에 있다.

## 결과와 검증 범위

| 정책 | 1단계 종료 거리 / 이유 | 2단계 종료 거리 / 이유 | 시뮬레이션 시간 |
| --- | --- | --- | --- |
| v3 | 1.32cm / 도달 유지 성공 | 2.71cm / 도달 유지 성공 | 7.32초 |
| v3-1 | 14.32cm / timeout | 13.51cm / timeout | 20초 |
| v4 | 10.95cm / timeout | 3.35cm / timeout | 20초 |

세 실행의 초기 관절 배열과 물체 전체 초기 상태 배열은 정확히 일치했다. 각 실행은2단계를 완료했고 단계 사이 물리 reset0회, 물리·제어 버퍼 보존 검사를 모두 통과했다. timeout도 다음 단계로 전환됨을 확인했다. v3 영상은 조기 전환 프레임을 포함하여7.36초로 인코딩되었으며 시뮬레이션 시간은7.32초다.

최초 제한 실행은 기본 원격 바닥 USD를 불러오지 못해 정책 시작 전에 중단됐다. 실패 폴더 `20261203_v3_model33700_seed42`와 로그를 보존하고, 동일 설정을 일반 권한 실행으로 재시도하여 완료했다.

이는 공통 고정 장면1개에서의 행동 비교이며 전체 정책 성공률·일반화 성능이나 자식별 학습 관측의 완전 재현을 입증하지 않는다. 추가 시드 평가·학습·보상 수정은 수행하지 않았다.
