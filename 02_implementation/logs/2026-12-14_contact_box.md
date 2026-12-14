# After-Final 열린 박스 물리 진단 개발 로그

2026-12-14 · workspace main 9763ecd, 문서 main 495ed23, IsaacLab 929f0fe. 시작 시 IsaacLab의 기존 미추적 파일과 문서 서브모듈 HEAD를 유지했다. [실험 결과와 해석](../experiments/2026-12-14_contact_box.md) · [결과 화면](../../../../outputs/contact_box_20261214/index.html)

## 요청과 변경 대조

사용자는 로봇과 정책이 없을 때도 실제 물체가 접촉 후 튀거나 진동하는지 확인하고, 박스 정지 이후 안정화까지 물체별 힘과 속도를 기록하도록 요청했다. 활성 Gym 환경을 변경하지 않고 독립 실행기를 추가했다.

| 대상 | 변경 전 | 변경 후와 영향 |
| --- | --- | --- |
| [Pull-v4](../environments/PROF_FINAL_GOAL_SPAWN_V7_ENVIRONMENT.md#after-final-v1-pull-v4) | Pull-v3 → Pull-v4, runtime ProfFinalGoalSpawnV6Env | 등록, 부모, EnvCfg, PPO, runtime, Scene, Asset, Manager, 관측, 행동, 보상, 리셋, 종료, 커리큘럼, log key 모두 기존 코드 그대로다. 학습 재개나 정책 변경은 하지 않았다. |
| [물리 실행](../../../../src/inspire_sweep_baseline/scripts/check_contact_box.py) | 기존 작업에 로봇과 선반이 포함됨 | Pull-v4의 실제 물체 생성 코드와 sim 설정만 가져와 단일 SimulationContext에서 여러 박스를 독립 배치했다. 적층, dt 세분화, PGS, 외력 갱신, 속도 반복, 각감쇠가 진단 전용 옵션이다. |
| [통계 실행](../../../../src/inspire_sweep_baseline/scripts/report_contact_box.py) | 에피소드 종료와 센서 집계만으로는 재발을 식별하기 어려움 | 매 스텝 힘, 운동, 에너지, 음의 분리 거리, 상대별 하중과 구동 전후를 구분했다. 최종 연속 2초 이상 조건과 장기 재발을 검사한다. |
| [CPU 회귀](../../../../src/inspire_sweep_baseline/tests/test_contact_box.py) | 신규 절차의 단위 검사 없음 | 파형, 기하 여유, 경계, 뒤늦은 재발과 검열, 관성 좌표계와 진동 성분 검사를 추가했다. |

기존 활성 패키지의 추적 파일 622개 변경 0개다. 학습 로그를 쓰지 않았다. 보조 도구와 산출물은 outputs/contact_box_20261214에 둔다. 로그·체크포인트는 logs/TEMP/2026-12-14/inspire_sweep_after_final_v1-pull-v1/2026-12-13_19-16-57의 model_0.pt, model_5000.pt, model_10400.pt다. 원본 SHA와 설정은 motion/probe_*.json에 있다. [계측 방법](../../../../outputs/contact_box_20261214/motion/README.txt)을 참조한다.

## 실행

Windows, env_isaaclab, Isaac Sim 5.1, RTX 4070, cuda:0, headless D3D12를 사용했다. workspace 루트에서 실행한다. 아래 재실행 경로는 기존 측정 결과를 보호하기 위해 별도로 지정했다. 기존 trace.npz가 있는 경로에는 덮어쓰지 않는다.

```powershell
conda activate env_isaaclab
$o = 'outputs/contact_box_20261214'
$s = 'src/inspire_sweep_baseline/scripts'
$t = 'src/inspire_sweep_baseline/tests'
python "$o/motion/training.py"
python "$o/motion/probe.py" --headless
python "$o/motion/check.py"
$dir = "$o/replay"
$v = 0,.02,.07,.13,.23,.33,.49,.927,1.0862
foreach ($mode in 'base','d1','pd','p3','pq') {
    $opts = switch ($mode) {
        'base' { @() }
        'd1' { '--subdivide',2,'--angular-damping',1 }
        'pd' { '--subdivide',2,'--pgs','--velocity-iterations',4,'--angular-damping',1 }
        'p3' { '--subdivide',2,'--pgs','--velocity-iterations',4,'--angular-damping',3 }
        'pq' { '--subdivide',4,'--pgs','--velocity-iterations',4,'--angular-damping',1 }
    }
    python "$s/check_contact_box.py" --headless --output "$dir/spread_$mode" --speeds @v @opts
    python "$s/check_contact_box.py" --headless --output "$dir/packed_$mode" --speeds @v --packed @opts
    python "$s/check_contact_box.py" --headless --output "$dir/extra_$mode" --speeds @v --packed --seeds 91 92 93 @opts
}
python "$s/check_contact_box.py" --headless --output "$dir/extra_60" --speeds @v --packed --seeds 91 92 93 --subdivide 4 --pgs --velocity-iterations 4 --angular-damping 1 --min-post 60 --max-post 60
python -m pytest -q "$t/test_contact_box.py" "$t/test_prof_final_spawn_v7.py" "$t/test_prof_final_spawn_v6.py" "$t/test_prof_final_spawn_v5.py"
```

다음은 원래 결과 폴더에서 실행한 통계와 검증 절차다. 시드가 다른 묶음은 따로 대조한다. 화면은 원자료와 같은 폴더에 있는 viewer.py로 생성한다.

```powershell
python "$s/report_contact_box.py" "$o/packed_base" "$o/packed_half" "$o/packed_quarter" "$o/packed_d1"
python "$o/verify.py" packed_base packed_pq spread_pq
python "$o/verify.py" extra_base extra_pq
python "$o/verify.py" extra_pq extra_60
python "$o/compare.py"
python "$o/viewer.py" "$o/packed_base" "$o/packed_pq" "$o/extra_base" "$o/extra_pq" "$o/spread_base" "$o/spread_pq" "$o/extra_60"
```

## 실패 처리와 검증

1. 처음 GPU 텐서의 키네마틱 목표 호출이 미구현 오류로 중단됐다. 큰 질량의 지지체만 속도 구동하고 실제 6개 부품의 자세를 확인했다. 두 번째 예비 실행은 미세한 수직 오차가 수평 속도 검사에 섞여 집계가 중단됐다. 지지체 질량과 관성을 각각 10⁶에서 10⁸로 올리고 수평 속도와 3차원 궤적 오차를 별도 검사했다. 두 pilot은 비교에서 제외했다. 본 비교의 기본·pq 궤적 최대 오차 0.24 µm 미만, 정지 뒤 박스 좌표 오차와 회전 오차 0, 접촉 버퍼 최대 1,828/27,648개다.
2. 초기 독립 실행에서 Kit 종료 시 렌더 콜백이 반복됐다. 원자료 저장이 끝난 해당 진단 프로세스만 종료하고 SimulationContext.clear_instance를 종료 전에 호출해 해결했다. 해당 원자료는 별도 통계기로 재집계했다. 짧은 8초 관찰에서 뒤늦은 재발을 놓칠 수 있어 주요 설정은 모두 30초로 통일했다. 400 Hz PGS 후보와 60초 재검사까지 원자료와 CSV를 확인했다.
3. [설정별 비교](../../../../outputs/contact_box_20261214/variants.csv)에 배치와 시드, 시간 간격, 최소 속도 반복, 솔버, 각감쇠, 외력 처리의 별도 비교를 보존했다. 분산 TGS 10 ms 외력 매 반복 + 속도 반복 4회는 212/216, 밀착 5 ms·2.5 ms만 적용하면 각각 214/216이었다. 30초 전체 동일 표본의 결과는 [실험 기록](../experiments/2026-12-14_contact_box.md)을 기준으로 한다.
4. 독립 검증에서 동일 시드의 실제 질량, 관성, 재질, 무게중심, 기하 경계, 속도, 필터, 원점 일치와 모든 물리 프레임의 유한성, 접촉 쌍 대칭, 운동량 수지, 회전 행렬로 계산한 에너지, 최종 판정, CSV 대조를 통과했다. 실행 결과를 check_*.txt에 보존했다. 세션별 GPU 순서에 따른 수치 차이가 가능하다. CPU 검사 143개 통과. 로컬 Chrome에서 100/400 Hz 화면, 하중, 자세 재생, 시각 이동, 60초 재검사 버튼과 +55.07초 원통 경보를 확인했다.
5. RL 학습과 실제 장비 실험은 하지 않았다. PGS 2.5 ms 후보는 독립 장면에서만 다뤘다. 50 Hz 정책을 유지하려면 물리 스텝 수, 제어 갱신, 센서 시점 등을 별도 검증해야 한다. 학습 초기와 이후의 모든 행동을 재현한 것은 아니며 여러 물리 파라미터를 함께 바꿔 어느 하나의 인과 효과를 분리하지 않았다.

## 최종 산출물 검사

분석·검증 스크립트와 원본 trace.npz는 workspace의 출력 폴더에 유지했다. [공유용 ZIP](../../../../outputs/contact_box_20261214/contact_box_results.zip)은 오프라인 재생 HTML, 실험 기록과 CSV, 60초 결과, 계측 요약을 담고 원시 프레임은 제외했다. 변경 Markdown 두 파일 수식과 외부 경로 링크, 전체 문서 링크, 양쪽 git diff --check를 검사했다.
