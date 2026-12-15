# Final-Fast-v1-Pull 세 환경과 DRL cost 패치

2026-12-15 사용자가 전달한 `example/DRL_cost_patches_2026-12-15.zip`을 적용하고 [당일 추가한 세 환경](2026-12-15_pull_reach_v0.md)을 각각 직접 상속했다. [환경과 실행 명령](../environments/PROF_FINAL_GOAL_SPAWN_V7_ENVIRONMENT.md#final-fast-v1-pull)

## 기준과 보존

- 작업 기준은 99ec2892b2b287f77df12fb421ae283a4169293e다. ZIP SHA256은 `108b8b7dbfabb9478d8fae61d2b2a8e80be55608e3090866b20b846e6e583561`이다. 두 패치 세트 중 이 커밋에 맞는 patches_head만 사용했다.
- 기존 미커밋 수정이 있는 작업트리 그대로 유지했다. 원본 파일 사본과 패치 대상 목록을 [검증 폴더](../../../../outputs/fast_pull_20261215/)에 남겼다. 최초 일괄 검사에서는 K2가 선행 변경을 찾지 못했고, 저장소 하위 사본에서는 git이 경로를 건너뛰었다. 사본의 상위 저장소 탐색을 제한하고 git apply로 0001부터 0007까지 순서대로 적용했다. 사본의 변경과 구문을 검증하고 현재 파일이 원본 사본과 일치하는지 확인한 뒤 반영했다. 브랜치·커밋·인덱스 변경이나 로그 정리는 하지 않았다.
- 이전 Reaching 기준점과 reset/step 계산을 유지했다. Gym 등록과 환경·PPO 설정 파일은 새 정의를 제외한 AST가 사본과 같다. 등록된 부모와 자식의 전체 설정 대조 결과는 환경 플래그 한 개와 PPO 실험명뿐이다. 부모별 배치, 관측, 행동, 물리, 보상 13개, 종료, 커리큘럼, 네트워크, gamma 0.995를 유지했다. 환경별 이름은 위 실행 문서에 기록했다.

## 공통 사항과 활성 조건

| 원본 패치 | 적용 내용 | 적용 범위 |
|---|---|---|
| K + K2 | 폭·부피 기준 observer의 스레드 로컬 배열을 장치별 버퍼로 옮기고 host lock과 CUDA event로 재사용 순서를 보장 | 두 observer의 공통 경로 |
| OP | Warp 출력 뷰와 stream·정수 변환 재사용 | 공통. 마지막 서브스텝에만 변위 증가분을 계산하는 변경은 Fast 전용. v4의 15 mm 이후 선형 옵션 유지 |
| DV | GUI·RTX 센서·render mode가 없으면 센서 debug 표시 해제 | Fast 전용 |
| WW | 손목 보상 계산용 상태의 유한값 검사를 합산 | 검사 공통. 같은 스텝 표본을 다시 마스킹하는 동작은 Fast 자동 reset에만 적용. 스텝 외부 reset에서는 캐시 무효화 |
| DUP | 같은 카운터의 기울기·선반 충돌 결과를 복제해 재사용 | Fast 스텝 중에만 활성화. 리셋 중 비우고 종료 시 해제 |
| P1 | 부동소수점 묶음 norm을 확인한 뒤 비유한 결과는 개별 검사로 재확인. 정수 혼합은 기존 검사 | NumericalPPO 공통 |

공통 계산의 메모리 사용량이나 실행 비용은 기존 ID에서도 달라질 수 있다. 시점과 표시 동작에 민감한 최적화는 원본 ZIP에 Fast 활성 조건을 추가했다. 새 환경에서만 `fast_drl_cost=True`를 선언한다. 실행 결과 비교는 패치 이전 자료를 기준으로 했다.

## 검증 결과

- RTX 4070, env_isaaclab, headless 단일 GPU에서 [probe.py](../../../../outputs/fast_pull_20261215/probe.py)를 패치 전 `--base`와 적용 후에 각각 `--variant 5 --headless`로 실행했다. 64환경, seed 42, 같은 행동 90스텝, 3회 부분 reset, 39개 시간 만료와 0→5,000→20,000→0 일정 전환을 포함했다. [compare.py](../../../../outputs/fast_pull_20261215/compare.py)로 초기·현재 관측, 항별·전체 보상, 종료 신호, 목표, 접촉 등 15개 배열 1,924,736개 값을 비교해 비트 일치를 확인했다. 접근 기준점·보상 계산과 캐시 종료도 확인했다.
- [observer_probe.py](../../../../outputs/fast_pull_20261215/observer_probe.py)를 before와 after로 별도 실행했다. 폭과 부피 우선 커널 모두 64·2,048·8,192·413행에서 출력 3,257,968개가 비트 일치했다. 첫 64행 호출 전후 장치 전체 여유 메모리 감소는 4,528 MiB와 32 MiB였다. 단일 시점 차이이며 학습 중 프로세스 최대 사용량과 구분한다. 8,192행 작업 공간 554,663,936바이트는 작은 배치에서도 유지됐다.
- 세 Fast ID를 공식 train.py로 각각 64환경·seed 42·2 iteration 실행해 모두 완료했다. [audit.py](../../../../outputs/fast_pull_20261215/audit.py)로 직전 부모 실행과 매칭한 model_0.pt, model_1.pt 각각의 132개 텐서가 shape·dtype·내용까지 모두 일치하고 유한함을 확인했다. 두 스텝의 전체 정책 학습 곡선을 일반화할 수 없다.
- ZIP 지정 3개 모듈과 관련 회귀를 합친 13개 모듈에서 [296개 통과](../../../../outputs/fast_pull_20261215/regression.log), ONNX 폐기 예정 경고 1개. 두 CUDA stream에서 512행과 413행의 서로 다른 observer를 연속 제출하는 회귀를 추가했다.
- 대규모 장기 학습의 수렴과 성공률, 2,048환경 학습 속도, 45분 비교, 실제 프로세스 VRAM 피크, 다중 GPU 및 GUI·영상은 미검증이다. observer는 eager 실행만 사용하고 CUDA graph에 넣지 않는다. observer 예외 후 프로세스를 재사용하지 않는다. 같은 카운터에서 상태를 다시 쓰는 term을 추가할 경우 캐시를 재검토한다.

## 실행 예시

```powershell
conda activate env_isaaclab
$train = (Resolve-Path src/inspire_sweep_baseline/scripts/train.py).Path
Set-Location outputs/fast_pull_20261215
python probe.py --variant 5 --headless
python compare.py
foreach ($v in 3,4,5) {
    python $train --task "Inspire-Sweep-Final-Fast-v1-Pull-v$v-v0" --num_envs 64 --max_iterations 2 --headless --seed 42 --resilient-attempt-dir "smoke$v" --resilient-target-iterations 2
}
python audit.py
```
