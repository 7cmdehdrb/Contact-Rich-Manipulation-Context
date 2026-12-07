# 격자 시연: 목표 근처에서만 정지 전환

## 요청과 수정 범위

사용자는 앞선 격자 시연에서 목표까지 약10cm가 남았는데도 정지3초로 다음 단계로 넘어간 점을 지적하고, 정지 전환을 **목표 거리5cm 미만 AND 연속3초 정지**로 변경한 뒤 재실행하라고 요청했다.

수정 대상은 `mdp/common/grid_sequence_plan.py`의 녹화용 `SwitchClock`, 기본 JSON과 사용 설명, 관련 테스트다. 등록 GoalSpawn-v5 환경·정책·물리·배치·손 시작·보상·관측·PPO는 변경하지 않는다. 기존 목표3cm 미만 최초 진입 후1초 latch와10초 timeout은 유지한다. 이는 정지 전환 분기에 추가 거리 조건을 요구한 것으로 해석했으며 실행 전 사용자에게 유지 범위를 알렸다.

## 변경 전후

이전에는 속도 조건만3초 유지하면 거리와 무관하게 전환됐다. 수정 후에는 `distance < stationary_radius_m`과 기존 선속도≤0.02m/s·각속도≤0.25rad/s가 동시에 만족한 step만 정지 타이머에 누적한다. 거리 또는 속도 조건을 벗어나면0으로 초기화한다. 기본 `stationary_radius_m`은0.05m이며 JSON에서 조정 가능하다. 정확히5cm는 인정하지 않는다. 마지막 순간에만5cm 안으로 들어와도 이전의 멀리서 정지한 시간을 재사용하지 않는다.

종료 시 목표 성공은 기존3cm 반경 기준을 그대로 사용한다. 3–5cm에서 정지하여 전환해도3cm 목표 성공으로 표시하지 않는다.

## 검증과 실행

CPU14검사를 통과했다. 새 검사는 멀리서3초 이상 정지해도 전환하지 않음, 정확히5cm 제외,5cm 밖으로 나가면 타이머 초기화,5cm 미만에서150step/3초 연속 유지 시 전환을 확인한다. 기존 목표 진입 latch와 timeout 검사도 통과했다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -m pytest tests/test_grid_sequence_config.py -q --basetemp outputs/grid_sequence_validation/pytest_near_rest_01 -o cache_dir=outputs/grid_sequence_validation/pytest_cache
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u src/inspire_sweep_baseline/scripts/play_grid_sequence.py --record --headless --output-dir outputs/grid_sequence_validation/near5cm_rest3s_recording
```

재실행은 동일한 기본6물체/3단계 배치, seed42, 전체센서 GoalSpawn-v5, 지정 `model_10100.pt`를 사용한다. 기존 영상은 보존한다. 실행 로그는 `outputs/grid_sequence_validation/near5cm_rest3s_recording.log`다.

## 실제 재녹화 결과

두 단계는 각각500step/10초에 timeout으로 전환·종료했다. 첫 단계 최종 오차104.566mm, 둘째100.025mm로 둘 다 목표 성공이 아니다. 정지3초 전환은 발생하지 않았다. 세 번째 타겟은 계속 앞 물체에 가려져 `target_unobservable`로 중단됐다. 조건을 바꾸어도 이번 배치에서 정책이 충분히 밀지 못한다는 결과는 그대로다.

[재녹화 결합 영상](../../../../outputs/grid_sequence_validation/near5cm_rest3s_recording/two_views_annotated.mp4)은20초,500frame/25fps,1920×630이다. 두 원본은 각각960×540이다. 세 영상의 첫/마지막 decode와 프레임 수 검사를 통과했고 최종 자막 프레임에서 rest0.00초/timeout 표기를 직접 확인했다.

실제1000step trace를 독립 SwitchClock으로 재생하여 단계별10초 timeout과 모든 정지 누적 시간을 대조했다. 거리≥5cm인 모든 step의 정지 시간이0임을 확인했다. 전환 시 물리/액션/제어기 buffer exact 보존, 물리reset0회, 실행 중 소스/checkpoint SHA256 불변을 확인했다. 영상 폴더의 `metadata.json`, `validation.json`, `trace.json`, `resolved_plan.json`에 근거를 보존한다.

전체 대조에서 변경은 녹화용 정지 거리 gate·기본 JSON·테스트·설명뿐이다. 목표 진입 latch/timeout/속도 임계값과 등록 학습 환경은 보존한다. 실제 이번 실행의5cm 이내 정지 전환은 발동하지 않았으며, 그 경계와 연속성은 CPU검사로 검증했다. 다른 배치의 성공률과 정책 개선은 미검증이다.
