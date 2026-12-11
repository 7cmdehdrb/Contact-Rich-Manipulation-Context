# GoalSpawn-v6 풀 재사용 대 리셋 시 물체 재생성 실측

2026-12-11. 사용자 요청: 공간 밖에 준비한 물체 풀을 재사용하지 않고 리셋마다 새로 생성하면 시간이 증가하는지 실제 GPU에서 비교한다. [형상 공유 구조 검토](2026-12-11_usd_composition_sharing_review.md)의 후속이다.

## 실험 범위와 공정성

Ubuntu / RTX 3090 24GB / Isaac Sim 5.1 / 현재 설치 Isaac Lab / CUDA에서 native `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v6`를 실행했다. 원래 Nucleus 자산을 사용했고 형상·물리·센서·보상·관측 설정은 바꾸지 않았다. 두 방식 모두 8종 공유 형상과 instanceable 참조를 유지한다. `src/inspire_sweep_baseline` 코드 commit은 `468e239802d1087facf3be9430dc2b07f3eb2a0c`, Isaac Lab commit은 `929f0fe1e9c1699efebf31b2ad0ab723a7d6e7e9`다.

비교 A는 기존 `env.reset()`이다. 비교 B는 동일 물체 경로의 prim을 실제 삭제한 뒤, 처음 준비한 얇은 root spec에서 다시 생성하고 물리·센서 연결을 복원한 후 `env.reset()`한다. 삭제와 생성은 서로 다른 `Sdf.ChangeBlock`으로 처리하고 중간에 prim이 존재하지 않는 것을 assert하여, 단일 change block에서 사실상 무변경으로 합쳐지는 측정을 피했다.

재생성에는 이미 준비된 root template을 사용한다. 형상 원형 재생성, asset 재다운로드, 크기·종류 재추첨은 포함하지 않는다. 따라서 무거운 형상을 매번 다시 생성하는 경우보다 재생성 방식에 유리한 조건이다. 객체 종류/scale/개수는 유지하여 기존 환경의 고정 17-slot 계약과 같은 물성으로 비교했다.

`scope=active`는 직전 native reset에서 활성화된 목표/장애물만 삭제·재생성한다. **비활성 물체와 기존 17-slot 센서 구성을 완전히 없앤 새 환경은 아니다.** 이 대조는 실제 교체 수 감소만으로 재등록 비용이 크게 줄어드는지 확인한다. 이를 “필요한 물체만 존재하는 가변 개수 환경의 성능”으로 해석하면 안 된다.

앱 시작·자산 로딩·환경 최초 생성은 시간에서 제외한다. 기존 reset 3회와 재생성 1회를 warmup으로 제외한다. 각 trial에서 A와 B를 순서대로 측정하고 GPU 동기화 전후 wall-clock 시간을 기록한다. 물체와 sensor view 검사·한 step 진행은 시간 밖에 두되, 필요한 view 재등록·물성 복구는 B 시간에 포함한다. 모든 GPU 시험은 순차 실행했다.

native 배치/IK 난수는 연속 소비하므로 A/B의 에피소드 배치는 동일하지 않다. 배치 난도에 따른 reset 시간 편차를 원시 min/max와 별도 `native_reset_ms`로 보존한다. B의 native reset을 뺀 lifecycle overhead도 별도로 계산한다. 시간 배율은 이 측정의 중앙값 비율이며 모든 배치·하드웨어에 적용되는 상수가 아니다.

## 실행 중 직접 교체와 view 재연결 시험

1. **직접 삭제·재생성, 기존 view 재사용:** native 8환경에서 USD 교체 자체는 약 44.47ms였다. 그러나 `mass_cylinder/Geometry/Part_0` 삭제 시 PhysX가 simulationView를 무효화했다. 다음 reset의 선반 transform 쓰기부터 `Failed to set rigid body transforms in backend`로 실패했다. 이 44ms를 정상 리셋 시간으로 보고하지 않는다. [원시 JSON](../../../../outputs/reset_recreation_benchmark_20261211/hot_8.json), [로그](../../../../outputs/reset_recreation_benchmark_20261211/hot_8.log).
2. **정지 없이 simulation view와 모든 asset/sensor view를 재생성:** 설치된 SimulationManager의 내부 `_create_simulation_view`를 이용한 별도 실험은 rigid-object view 초기화 중 `CUDA error: an illegal memory access was encountered`로 실패했다. 실패 JSON을 저장한 후 종료가 멈춰 해당 실험 PID만 종료했다. 다른 학습/사용자 프로세스는 건드리지 않았다. 이 내부 API 경로의 실패로 모든 가능한 동적 재생성 구현이 불가능하다고 단정하지 않는다. [원시 JSON](../../../../outputs/reset_recreation_benchmark_20261211/rebind_8_all.json), [로그](../../../../outputs/reset_recreation_benchmark_20261211/rebind_8_all.log).
3. **정지 → 삭제·재생성 → 물리 재시작 → view/물성 복원:** native reset 및 다음 physics step까지 검증됐다. 아래 수치는 이 동작 확인된 구현이다. 앱이나 Gym 환경 전체를 매번 새로 띄운 시간이 아니다.

## 측정 결과

최종 집계는 [summary.json](../../../../outputs/reset_recreation_benchmark_20261211/summary.json), 모든 유효 trial 25개는 [trials.csv](../../../../outputs/reset_recreation_benchmark_20261211/trials.csv)에 기록했다. 모두 해당 병렬 환경 전체를 함께 reset한 1회의 wall-clock 시간이다.

| 병렬 환경 | 교체 범위 | 유효 반복 | 기존 reset 중앙값 | 재생성 reset 중앙값 | 중앙값 비율 |
| --- | --- | --- | --- | --- | --- |
| 64 | 전체 1,088개 | 12 | 0.367초 | 5.189초 | 14.14배 |
| 64 | 활성 물체만, 회당 225–306개 | 8 | 0.379초 | 5.026초 | 13.26배 |
| 256 | 전체 4,352개 | 5 | 0.440초 | 19.611초 | 44.56배 |

전체 교체의 측정 범위(min–max)는 64환경 기존 0.172–0.602초 대 재생성 4.906–7.544초, 256환경 기존 0.385–0.469초 대 재생성 19.103–20.814초였다. 이번 반복에서는 범위가 겹치지 않았다. 성공한 세 실험에서 warmup을 포함한 물성/위치/view/1step 검증을 총 59회 통과했다.

64환경 전체 교체의 구간별 중앙값은 정지 131ms, USD 삭제/생성 333ms, 물리 재시작 4,346ms, 물성/연결 복구 36ms, native reset 222ms다. 구간별 중앙값의 합은 전체 중앙값과 일치할 필요가 없다. 추가 lifecycle overhead의 중앙값은 4,889ms다. 활성 물체만 교체하면 USD 편집은 83ms로 줄지만 물리 재시작은 4,476ms이고 lifecycle overhead는 4,732ms였다. 이 구현에서는 전체 물리/센서 재초기화가 주된 추가 비용이다.

256환경에서는 USD 편집 1,370ms, 물리 재시작 17,692ms, 물성/연결 복구 77ms, native reset 417ms였고 lifecycle overhead는 19,389ms다. 8종 공유 형상이 이미 준비되어 있어도 개별 물리 객체와 센서 view의 재등록 비용은 남는다.

`physics_restart_ms`는 `raw.sim.reset()` 안의 PhysX 초기화, asset/sensor view 생성 및 기본 render warmup을 포함한다. 순수 PhysX kernel 시간만을 뜻하지 않는다. 동일 프로세스의 기존 scene을 stop/play하며 로봇/선반을 USD에서 다시 생성하지는 않지만, 그 물리 view와 센서도 다시 초기화한다.

## 검증과 구현 세부

검사 도구는 [benchmark.py](../../../../outputs/reset_recreation_benchmark_20261211/benchmark.py), 집계 도구는 [summarize.py](../../../../outputs/reset_recreation_benchmark_20261211/summarize.py)다. 환경 소스를 수정하거나 새 Gym task를 등록하지 않았다.

- 재생성 후 object collection의 body 수가 환경 수×17과 일치하는지 검사했다.
- 실제 PhysX readback의 질량·관성·material을 재생성 전과 비교했다. 물성은 Python 캐시의 요청값이 아니라 실제 native readback을 복원한다.
- 실제 물체 위치가 native reset의 생성 위치와 일치하는지, gravity flag가 활성 마스크와 일치하는지 검사했다.
- 모든 센서 초기화 여부와 contact force의 유한값을 검사했다. 이후 zero action 1step의 관측·보상 유한값, 목표 contact와 장애물 sensor validity를 검사했다. 접촉 응답의 장기 물리 동등성이나 학습 성능 검증은 아니다.
- 삭제된 prim의 callback이 해제되므로 필요한 timeline callback을 재등록했다. 재초기화된 물리 view에 mass/inertia/material을 복원하고 `ContactSamples`, `ObstacleProtection`, contact reset buffer 연결을 갱신했다.
- 매 성공 실행에서 활성 패키지 Python 593개 파일 SHA가 전후 동일했다. `logs/rsl_rl`과 체크포인트는 변경하지 않았다.

64환경 초기 preflight는 재생성 이전부터 Python material 캐시와 native readback의 일치 assertion에서 실패했다. 이 fixture 오류를 수정해 native material 값을 snapshot한 뒤 최종 측정을 새로 수행했다. 실패 산출물 `preflight_64_material_cache.json/.log`는 보존했고 최종 통계에서 제외했다. 초기 8환경 pilot은 보강된 검증 이전 결과라 위 최종 표에서 제외했다.

```bash
/home/min/miniconda3/envs/env_isaaclab/bin/python outputs/reset_recreation_benchmark_20261211/benchmark.py --headless --mode rebuild --num_envs 64 --repeats 12
/home/min/miniconda3/envs/env_isaaclab/bin/python outputs/reset_recreation_benchmark_20261211/benchmark.py --headless --mode rebuild --scope active --num_envs 64 --repeats 8
/home/min/miniconda3/envs/env_isaaclab/bin/python outputs/reset_recreation_benchmark_20261211/benchmark.py --headless --mode rebuild --num_envs 256 --repeats 5
python outputs/reset_recreation_benchmark_20261211/summarize.py
```

## 적용 판단과 미검증 범위

현재 GPU tensor view·접촉 센서 구조에서는 풀 재사용이 리셋 비용을 크게 줄인다. 단순 USD 참조 교체만의 시간은 사용 가능한 물리 리셋 시간과 다르다. 더 적은 body로 완전히 다시 설계한 동적 환경, 다른 PhysX 재등록 방식, 비동기 부분 reset 중 나머지 환경 보존, 2,048환경 실측, 장기 step 처리량·메모리 절감량은 검증하지 않았다. 이번 측정은 모든 환경을 함께 reset하는 경우이며 재시작 시 다른 환경까지 영향을 받을 수 있는 부분 reset의 대체 구현을 제공하지 않는다.

사용자 요청은 실측이므로 등록 환경/학습 설정을 변경하지 않았다. 산출물과 개발 기록만 추가한다. 문서 수식·상대 링크·diff 공백 검사를 수행하며 실제 문서 UI 렌더링은 검사하지 않는다.
