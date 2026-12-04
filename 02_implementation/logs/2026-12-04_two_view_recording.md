# 두 시점 녹화·새 배치 탐색·타겟 종류 지정 — 2026-12-04

[개발 로그 목록](README.md) · [현재 인계](../../01_plan/00_HANDOFF_BRIEF.md)

## 요청과 작업 범위

사용자는 기존 three record를 기준으로 새 녹화 코드를 요청했다. `rear_eye_level` 제외, 비슷한 초기 배치의 반복 개선, 타겟 종류 지정이 요구사항이며 GPU 테스트를 허용했다. 기준 workspace HEAD는 `89ab42dcb047e1a87815498c36a641839aefcaec`, 문서 submodule HEAD는 `abe12358ee3bec3b05164926881522f96a204690`이다. 시작 시 workspace의 `IsaacLab` untracked 표시가 있었으며 보존했다.

새 실행기는 `src/inspire_sweep_baseline/scripts/record_two_views.py`, 회귀 검사는 `src/inspire_sweep_baseline/tests/test_record_two_views.py`다. 기존 `record_three_views.py`와 학습 EnvCfg·runtime·자산·등록·PPO 소스는 수정하지 않았다. 새 환경이나 task ID는 만들지 않았다. 학습 실행·학습 로그 정리는 수행하지 않았다.

## 배치 반복 원인과 실제 재현

기존 녹화기의 argparse 호출을 AST로 추출해 두 번 파싱하면 기본 seed가 `[42, 42]`였다. 독립 실행마다 다른 기본 seed를 요구하는 assertion이 실패했다. 이는 실행 간 동일한 난수열을 선택하는 원인의 재현이며 물리 결과 자체의 검사는 아니다.

추가 가설은 ① 고정 seed, ② 인증 장면/손 자세 캐시 재사용, ③ 생성 시 고정된 타겟 형상이었다. 실제 `prof_revision_initial_pose._sample_hand_aware_scene`는 `reset_recovery_enabled=True`일 때 짧은 `reset_scene_round_budget` 이후 직전 인증 장면의 물체 위치·yaw·활성 마스크·목표·손 자세를 복구한다. 물체 형상과 scale은 PhysX cooking 시 고정되고 reset은 위치/활성 구성을 바꾼다.

GPU 재현은 아래 조건으로 기존 녹화기의 실제 초기화·runner load 이후 연속 8회 reset을 실행했다. probe는 녹화 루프 직전에 초기 위치·활성 마스크·목표·reset metrics만 수집했고 환경 소스는 변경하지 않았다.

- Task: `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3`.
- Checkpoint: `logs/TEMP/2026-12-01(1)/inspire_sweep_prof_revision_hard_v0_3_4_ik-v3/2026-12-01_14-07-28/model_4650.pt`.
- CUDA: RTX 4070, 환경 1개, seed42, 기본 타겟 종류 유지.
- 기존 경로: 8회 중 물체 위치·활성 마스크·목표를 함께 비교한 고유 배치 4개. `Reset/certified_scene_reuse_fraction=1`인 reset 4회. 고유 배치 8개를 요구하는 assertion 실패.
- 새 녹화기: 같은 task/checkpoint/seed42에서 고유 배치 8/8, 인증 장면 재사용 0회. 동일 assertion 통과. 새 probe 프로세스 exit0.
- 재현 probe: `outputs/diagnose_record_layout_diversity.py`, `outputs/diagnose_record_layout_diversity_fresh.py`. 산출물: `outputs/two_view_validation/native_seed42_gpu/metadata.json`, `outputs/two_view_validation/fresh_seed42_gpu/metadata.json`.

최초 sandbox 실행은 사용자 Kit 설정과 OptiX cache의 쓰기 제한을 보고하고 진행이 멈춰 해당 실행만 중단했다. 승인된 GPU 테스트 범위에서 캐시 접근이 가능한 실행으로 재시도했다. 기존 probe는 PowerShell stderr 리다이렉션을 사용해 도구 exit1이었으나 traceback 없이 metadata `complete`와 8회 결과를 남겼다. 이후 subprocess로 stdout/stderr를 파일에 함께 저장하여 실제 Python 종료 코드를 확인했다. sandbox 실행 성공으로 보고하지 않는다.

## 변경 전후와 영향

| 항목 | 기존 녹화기 | 새 녹화기 |
| --- | --- | --- |
| 카메라 | high_angle, rear_eye_level, inside_top_down | high_angle, inside_top_down만 생성·저장 |
| 기본 seed | 42 | 생략 시 `secrets.randbelow(2**31)`로 실행마다 추첨; `--seed 42`로 재현 가능 |
| 인증 reset 재사용 | task 기본값 | 녹화용 cfg에서 `reset_recovery_enabled=False`, `prefetch_reset_scenes=False`; `--reuse-reset-cache`로 task 기본값 복원 |
| 타겟 종류 | 전용 CLI 없음 | `--target-kind native/random/<8종 이름>` |
| 배치 기록 | frame CSV | 기존 CSV와 metadata의 `episode_layouts`·실제 물체 kind/scale |
| 기본 task/checkpoint | 예전 Holding task·고정 checkpoint | Prof-Final-v0, checkpoint는 명시하거나 파일 상단 `DEFAULT_CHECKPOINT` 설정 |
| 출력 경로 | outputs/three_view_recordings | outputs/two_view_recordings/마이크로초 포함 시각 |

새 배치 탐색은 원래 sampler의 128회 탐색 경로와 기존 영역·간격·충돌/IK 채택 검사를 사용한다. 손 자세 캐시와 완성 장면 복구를 사용하지 않으므로 초기화/reset이 느려질 수 있다. 탐색 예산 소진은 오류로 보고되며 이전 배치를 조용히 복구하지 않는다. 모든 seed와 형상에서 초기화 성공이나 배치 차이의 수학적 보장을 주장하지 않는다.

타겟 종류는 **환경 생성 전 slot0의 spawner만** 변경한다. 기존 spawner는 종류 override 전 동일 난수 draw를 소비하므로 종류 선택 자체가 장애물/scale 난수열을 밀지 않는다. `native`는 task의 종류 설정 유지, `random`은 생성 시 8종 중 하나 선택이다. 하나의 실행 안에서 형상·scale이 episode마다 바뀌지는 않는다. 지원 이름은 `cylinder`, `cube`, `mug`, `bottle`, `003_cracker_box`, `004_sugar_box`, `005_tomato_soup_can`, `002_master_chef_can`이다. `kind_override`를 제공하지 않는 spawner에 명시적 종류를 요청하면 오류를 낸다.

최종 대조: 기존 두 카메라 위치·시선·초점거리·clip 범위·선반 기준 top-down 정렬, 720p·50FPS 기준, 공유 render 후 두 camera read, 정책 추론·자동 reset·frame CSV의 시간 의미·runner 선택·단일 환경 PhysX 버퍼 제한을 보존했다. 차이는 카메라 1개 제거, 위 녹화용 cfg override, seed/종류 옵션, metadata와 출력/default 지정뿐이다. 학습 Manager의 관측·행동·보상·종료·커리큘럼·PPO·물성·등록에는 소스 차이가 없다.

## 실행

Isaac Lab 환경을 활성화하고 workspace 루트에서 실행한다. `--task`와 checkpoint는 반드시 학습한 조합을 사용한다. 아래는 검증에 사용한 v3 조합으로 60초 mug 타겟을 녹화하는 예다.

```powershell
.\IsaacLab\isaaclab.bat -p src/inspire_sweep_baseline/scripts/record_two_views.py --headless --task inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3 --checkpoint "logs/TEMP/2026-12-01(1)/inspire_sweep_prof_revision_hard_v0_3_4_ik-v3/2026-12-01_14-07-28/model_4650.pt" --target-kind mug --seconds 60
```

기본 출력은 `high_angle.mp4`, `inside_top_down.mp4`, `metadata.json`, `frames.csv`다. 재현에는 metadata의 seed와 동일 task/checkpoint/옵션을 함께 사용한다. `--preview-only`는 두 PNG만 저장한다. `--reuse-reset-cache`는 배치 반복 가능성까지 포함한 native 복구 동작으로 돌아가는 opt-in이다.

## 검증

CPU 검사:

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -B -m pytest -q -p no:cacheprovider src/inspire_sweep_baseline/tests/test_record_two_views.py src/inspire_sweep_baseline/tests/test_renderer_compatibility.py
```

23개 통과. seed 생략/명시, 녹화 cfg 한정 재사용 해제, 8종 및 random 선택, 타겟 scale·장애물·기타 cfg 보존, unsupported spawner 오류, 두 카메라 pose/focal과 실제 종류 roster의 일치, 기존 Windows renderer 호환성을 검사했다. 새 파일 compile과 양 저장소 `git diff --check`도 통과했다.

GPU 8회 reset 비교는 위 결과를 따른다. 실제 녹화는 같은 v3 checkpoint/seed42에 `--target-kind mug --seconds 22 --headless --output-dir outputs/two_view_validation/mug_seed42_22s`를 지정해 새 실행기를 직접 실행했다. Python 프로세스 exit0, metadata `status=complete`다. `outputs/two_view_validation/mug_seed42_22s.log`에 100~1100프레임 진행이 남았다.

`& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -B outputs/validate_two_view_recording.py`는 exit0이었다. 두 MP4 모두 1280×720, 50FPS, 1100프레임, 정확히22초이며 첫/마지막 프레임 decode·uint8 RGB·비단색 검사를 통과했다. rear 영상은 없고 CSV1100행·자동reset2회·metadata초기배치3개가 일치했다. 실제 USD에서 읽은 slot0 종류는 mug였다. 세 배치의 활성 물체 위치·마스크·목표 조합이 모두 달랐고 reset frame/time도 CSV와 일치했다. `validation.json`에 검사 결과를 남겼으며 두 시점 첫 프레임을 시각 확인해 mug·선반·목표가 보이는 것을 확인했다.

최종 문서 검사: 변경 Markdown3개 수식 검사 통과, 해당3개 파일의 link/anchor323개 오류0개, 양 저장소 diff whitespace 검사 통과. 기존 녹화기와 HEAD의 텍스트 비교는 줄바꿈 정규화 후 동일했다. 최초 raw byte 비교는 checkout CRLF와 Git blob LF의 차이로 실패했으며 소스 변경으로 해석하지 않았다.

미검증 범위: Prof-Final/다른 task와 checkpoint의 실제 영상, 8종 전체의 GPU 물리 실행, 장시간 녹화 및 여러 seed의 전수 탐색, 다른 runner 실동작, 학습 성능. CPU 종류 파싱/override 통과를 모든 형상의 GPU 성공으로 해석하지 않는다.

## 후속 요청 — 12월 4일 세 학습 계열의 60초 녹화

사용자는 코드 작성 완료 후 `logs/TEMP/2026-12-04`의 3개 checkpoint로 60초 녹화를 요청했다. 실제로는 학습 계열3개에 중간 checkpoint들이 있어, 각 계열에서 숫자 iteration이 가장 큰 파일을 선택한다고 알린 뒤 진행했다.

| 학습 계열 | 전체 task의 마지막 부분 | run 디렉터리 | 선택 checkpoint |
| --- | --- | --- | --- |
| inspire_sweep_prof_final_v0 | Inspire-Sweep-Prof-Final-v0 | 2026-12-03_22-39-44 | model_12850.pt |
| inspire_sweep_prof_final_woft_v0 | Inspire-Sweep-Prof-Final-woFT-v0 | 2026-12-03_22-40-23 | model_7100.pt |
| inspire_sweep_prof_final_woft_tactile_v0 | Inspire-Sweep-Prof-Final-woFT-Tactile-v0 | 2026-12-03_22-40-04 | model_11600.pt |

전체 ID 접두사는 `inspire_sweep_baseline/`이다. 저장된 `params/agent.yaml`의 experiment_name·ProfFinalModel과 환경의 센서 ablation 설정을 확인해 현재 등록에 대응했다. 각 녹화는 기본 native 타겟 선택, 실행별 새 seed, 인증 장면/손 자세 캐시 해제, 두 시점1280×720·50FPS·60초다. 타겟 종류를 고정하라는 추가 지시는 없어 task의 종류 선택을 유지했다. 이 실행들은 서로 다른 seed를 사용하므로 정책 성능의 통제 비교 실험이 아니다.

실행 배치 `outputs/record_prof_final_three_60s.py`가 GPU 메모리 중복을 피하도록 순차 실행하고, 각 영상의 frame 수·duration·첫/마지막 프레임 decode·CSV/reset metadata·고유 초기 배치를 검사한다. 선택 checkpoint의 SHA256을 실행 전후 비교한다. 입력 checkpoint/params·학습 로그·기존 출력은 수정하지 않는다.

```powershell
& C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe -u -B outputs/record_prof_final_three_60s.py
```

배치 출력은 `outputs/two_view_recordings/20261204_115934_prof_final_three_60s`이며 계열별 하위 폴더에 두 MP4·metadata·frames CSV·검증 JSON·확인용 첫/마지막 PNG를 저장했다. 루트의 `summary.json`에는 전체 명령·checkpoint/hash·seed·진행 상태·검증 결과를 저장하고, 계열별 로그는 형제 `.log` 파일이다.

### 실제 완료 결과

배치 Python 프로세스 exit0, summary `status=complete`, 세 녹화 subprocess 모두 exit0이다. 각 계열 폴더의 `high_angle.mp4`, `inside_top_down.mp4` 총6개를 검증했다.

| 모델 iteration | seed | 실제 target 종류 | 자동 reset | 고유 초기 배치 | 녹화·검증 wall time |
| --- | --- | --- | --- | --- | --- |
| Final12850 | 1134149859 | bottle | 6회 | 7/7 | 388.1초 |
| woFT7100 | 1384315181 | 005_tomato_soup_can | 6회 | 7/7 | 399.2초 |
| woFT-Tactile11600 | 1441449548 | cylinder | 6회 | 7/7 | 372.5초 |

모든 영상은 1280×720·50FPS·3000프레임·60.0초다. 각 영상 첫/마지막 프레임 decode, uint8 RGB·비단색 검사, CSV3000행, reset frame/time과 metadata의 초기 배치 대응이 통과했다. 활성 물체 위치·마스크·목표를 함께 비교한 초기 배치는 각 모델7개 모두 달랐다. 각 모델의 사선 첫 프레임과 top-down 마지막 프레임도 시각 확인했다. rear 영상은 생성하지 않았다.

선택 checkpoint3개의 SHA256 실행 전후 동일성이 통과했고 세 실행 로그의 `[Error]`·`CUDA error`·`Traceback` 검색은0건이다. 환경/학습 소스와 입력 로그/checkpoint는 변경하지 않았다. 이번 후속 실행으로 위 미검증 범위 중 Prof-Final-v0·woFT·woFT-Tactile의 지정 checkpoint60초 영상은 검증 범위에 포함된다. 정책 성공률·센서 ablation 효과의 통제 비교·8종 전체GPU·다른 seed/장시간 실행은 여전히 평가하지 않았다.
