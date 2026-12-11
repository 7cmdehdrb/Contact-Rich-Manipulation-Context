# GoalSpawn-v6 물체 형상 공유와 USD composition 검토

2026-12-11. 사용자 요청: 8종 물체를 미리 준비하고 Reference 등으로 공유하는 구조인지 확인하고, Isaac Lab 스폰의 composition arc 대응과 추가 개선 가능성을 검토한다. **환경 구현 변경 없이 코드·공식 문서·native GPU stage를 검사했다.** 대상은 현재 `Inspire-Sweep-Prof-Final-GoalSpawn-v6`이며 최신 `-test-v1`, `-test-v2`는 동일 환경 구성을 상속한다.

후속 사용자 요청의 실제 GPU reset 시간 비교는 [풀 재사용 대 물체 재생성 벤치마크](2026-12-11_reset_recreation_benchmark.md)에 기록한다. 이 문서의 형상 공유 검사와 후속 lifecycle 시간 측정의 범위를 구분한다.

## 결론

이미 **8종 원형 캐시 + 수정 가능한 개별 rigid-body root + Reference/instanceable 형상 자식** 구조다. 물체마다 무거운 mesh를 새로 생성하는 방식이 아니다. `Sdf.CopySpec`은 남아 있지만 환경별로 복사하는 대상은 형상 전체가 아니라 공유 참조를 가진 얇은 root template이다. Reference를 새로 도입하는 것만으로 얻을 추가 절감은 없다.

형상 공유와 물리 객체 pooling은 별개다. 환경마다 목표 1개와 장애물 8종×2개, 총 17개의 물리 객체를 미리 등록한다. reset은 기존 객체를 배치·주차하고 상태를 갱신한다. 공유 원형은 8종이어도 body 개수는 17×환경 수이며, 기본 2,048환경이면 물체 body만 34,816개다.

## 현재 구현과 근거

- [revision_spawners.py](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/revision_spawners.py)의 `_prototypes`는 현재 stage별로 8종을 한 번 준비한다. 종류는 cylinder, cube, mug, bottle, cracker box, sugar box, tomato soup can, master chef can이다.
- 전체 형상은 anonymous `revision_geometry.usda`, 얇은 root template은 `revision_roots.usda`에 보관한다. 임시 `/World/RevisionObjectTemplates`는 준비 후 제거하므로 추가 시뮬레이션 body로 남지 않는다. 이 캐시는 현재 프로세스/stage 범위이며 여러 학습 프로세스 간 GPU 자원 공유를 뜻하지 않는다.
- root template의 직접 자식마다 `AddReference(full_layer.identifier, child_path)`와 `SetInstanceable(True)`를 적용한다. 개별 목적지에는 이 얇은 root template을 `Sdf.CopySpec`으로 복사한다.
- 위치·회전·uniform scale·질량/관성·물리 material binding은 수정 가능한 root/개별 물리 상태에 둔다. [Final 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/prof_final_envs.py)은 scale 0.9–1.5, 목표 종류 무작위이며 원형 geometry를 크기별로 다시 생성하지 않는다.
- [scene 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/scenes/prof_revision.py)은 17-body roster와 개별 접촉 센서를 준비한다. [reset 경로](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/wrench_refactor_relative_ik_test.py)는 기존 객체 상태를 기록하고 중력 플래그·wake 상태를 갱신한다. 주차된 물체도 등록된 body/collider는 남는다.
- YCB 준비 단계의 [spawn_prop](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/contact_sweep_clutter_fusion_holding_osc_object_random_spawners.py)은 원본 USD를 Reference로 가져온 뒤 기존 물리를 비활성화하기 위해 내부 instance를 잠시 해제한다. 이후 위 `_prototypes`가 바깥 `Geometry`/`Collision`을 다시 instance로 공유한다. 내부 `SetInstanceable(False)`만 보고 최종 공유가 없다고 판단하면 안 된다.

```text
공유 형상 layer: Shape_0 … Shape_7
        ↑ Reference + instanceable
env_i / object_j                 ← 개별 rigid body, pose, scale, 물성
        ├─ Geometry 또는 geometry ← 공유 형상
        └─ Collision              ← YCB 4종의 별도 공유 collider
```

OpenUSD에서 같은 layer에 대한 Reference는 원본 layer를 한 번 보관하지만 각 참조의 prim 합성 구조까지 자동으로 하나가 되지는 않는다. `instanceable`을 함께 사용하면 동일 composition의 하위 scenegraph를 prototype으로 공유한다. instance 하위 prim의 개별 수정에는 제한이 있으므로 현재처럼 개별 상태는 root에, 동일 형상은 자식에 두는 분리가 적절하다. [Reference 공식 문서](https://openusd.org/release/api/class_usd_references.html), [Scenegraph Instancing 공식 문서](https://openusd.org/release/api/_usd__page__scenegraph_instancing.html).

## 실제 GPU stage 검사

원래 Nucleus 자산, RTX 3090, CUDA, native v6, seed 42, 8환경을 생성하고 reset한 직후 검사했다. 학습이나 성능 benchmark는 수행하지 않았다.

| 검사 | 결과 |
| --- | --- |
| 캐시의 Shape root 수 | 8 |
| 개별 물체 root | 136 = 8×17, 모두 독립 rigid body |
| 직접 형상/충돌 자식 | 201, 전부 `IsInstance() == True` |
| 이 자식들이 사용하는 고유 USD prototype | 12 |
| 동일 종류·자식 이름별 prototype | 각 1개, 다른 물체/환경에서도 공유 |
| 물체 경로 root layer에 직접 authored된 `points` 속성 | 0 |
| PhysX object collection body 수 | 136 |
| 임시 template prim 잔존 | 없음 |
| 활성 패키지 Python 파일 SHA 전후 비교 | 593개 동일 |

12는 전체 stage의 모든 prototype 수가 아니라 **검사 대상 물체 직접 자식의 고유 prototype 수**다. cylinder/cube/mug/bottle 각 1개와 YCB 4종의 Geometry/Collision 각 2개로 총 12개다. 8종이라는 의미와 모순되지 않는다. scale이 서로 달라도 같은 종류/자식의 USD prototype은 공유됐다. collider가 잎 prim인 경우 instance root 자체의 비용은 여전히 남으며, prototype 수만으로 메모리 절감률을 계산할 수 없다.

검사 코드: [audit_stage.py](../../../../outputs/usd_composition_review_20261211/audit_stage.py). 전체 물체·자식·prototype 대응: [stage_audit.json](../../../../outputs/usd_composition_review_20261211/stage_audit.json). 실행 기록: [native.log](../../../../outputs/usd_composition_review_20261211/native.log).

```bash
/home/min/miniconda3/envs/env_isaaclab/bin/python outputs/usd_composition_review_20261211/audit_stage.py --headless > outputs/usd_composition_review_20261211/native.log 2>&1
```

첫 검사 스크립트는 `cli_args` 검색 경로 누락으로 앱 생성 전에 실패했다. 검사 도구의 `sys.path`에 기존 scripts 경로를 추가한 뒤 재실행했으며 최종 JSON은 `passed`다. native 실행에는 기존 시각화 PointInstancer/Fabric 및 임시 material 경로 제거 경고가 있었고 대상 object instance 검사는 모두 통과했다. 공식 문서 조사에 배정한 background agent는 도구 접근 불가로 자료를 직접 검증하지 못했으므로, 위 공식 출처는 부모 에이전트가 직접 열어 확인했다.

## Isaac Lab 스폰과 composition arc 대응

설치된 Isaac Lab/Isaac Sim 소스를 우선 기준으로 확인했다. 스폰 전체를 하나의 arc라고 부를 수 없다.

| 경로/설정 | 실제 동작 | 변경 지점 |
| --- | --- | --- |
| `UsdFileCfg` / `spawn_from_usd` | 대상 prim에서 USD asset을 Reference | USD 파일/자산의 instanceable 구성, custom `func` |
| Cuboid/Sphere 등 primitive | Xform/geometry prim·속성을 직접 author, 그 자체로 composition arc 없음 | custom spawner에서 공통 형상 reference/instance 구성 |
| 일반 `@clone`, `copy_from_source=True` | `Sdf.CopySpec`, arc가 아니라 authored spec 복사 | 일반 SpawnerCfg 기본값 True |
| 일반 `@clone`, `copy_from_source=False` | `inheritPathList.Prepend(source_prim_path)`, 즉 Inherit arc | 일반 spawner의 `copy_from_source` |
| 현재 `spawn_revision_objects` | 얇은 root CopySpec + 자식 Reference/instanceable | custom 함수의 구현 |
| `replicate_physics` | PhysX 파싱/등록 복제 최적화 | scene 설정, 환경 구조 조건 검토 필요 |

근거: [USD file spawner](../../../../IsaacLab/source/isaaclab/isaaclab/sim/spawners/from_files/from_files.py)의 `_spawn_from_usd_file`, [prim 유틸리티](../../../../IsaacLab/source/isaaclab/isaaclab/sim/utils/prims.py)의 `create_prim`·`add_usd_reference`·`clone`, [SpawnerCfg](../../../../IsaacLab/source/isaaclab/isaaclab/sim/spawners/spawner_cfg.py), [primitive spawner](../../../../IsaacLab/source/isaaclab/isaaclab/sim/spawners/shapes/shapes.py), [InteractiveScene](../../../../IsaacLab/source/isaaclab/isaaclab/scene/interactive_scene.py).

설치된 Cloner의 `.../site-packages/isaacsim/exts/isaacsim.core.cloner/isaacsim/core/cloner/impl/cloner.py` 367–372행에서도 True의 CopySpec과 False의 inheritPathList를 확인했다. Cloner 자체 기본값은 False지만 Isaac Lab의 일반 SpawnerCfg 기본값은 True다. [NVIDIA Cloner 공식 API](https://docs.isaacsim.omniverse.nvidia.com/latest/py/source/extensions/isaacsim.core.cloner/docs/index.html)도 copy와 inherit의 차이, physics replication의 파싱 최적화를 명시한다.

CopySpec이 사용됐다고 반드시 mesh 정점까지 매번 deep copy하는 것은 아니다. 원본 spec이 Reference를 갖고 있으면 그 참조 spec이 복사된다. 또한 Reference/Inherit는 native instancing 자체와 구별된다.

현재 custom spawner는 `@clone`을 사용하지 않고 정규식 경로를 직접 처리하며 `cfg.copy_from_source`를 읽지 않는다. **이 환경의 물체에 `copy_from_source=False`만 설정해도 구현은 바뀌지 않는다.** 변경하려면 custom spawner를 수정해야 한다. 현재 `replicate_physics=False`는 종류/scale이 다른 환경을 허용하는 구성이고, Isaac Lab도 multi-assets와 physics replication의 동시 사용에 경고한다. 단순히 True로 전환하는 개선은 권하지 않는다.

## 추가 개선 검토와 우선순위

1. **현재 공유 구조 유지, 남은 비용 계측 우선.** CPU RSS, GPU 사용량, stage 준비/PhysX 초기화/reset/step 시간, 접촉 센서 버퍼를 환경 수별로 분리 측정한다. 이번 확인은 구조 검증이며 RAM/VRAM 절감률 실측은 아니다.
2. **얇은 root도 Reference로 바꾸는 후보.** 현재 root CopySpec을 root template Reference로 대체하고 개별 root override만 author하면 중복된 root property spec을 줄일 여지는 있다. 무거운 geometry는 이미 공유하므로 효과가 작거나 합성 비용과 상쇄될 수 있다. 전체 rigid root를 무조건 instanceable로 만드는 것과는 다른 변경이다. material binding·관성·센서·metadata 수집·seed 분포를 보존한 A/B가 필요하다.
3. **17-body pool/접촉 센서 비용 축소는 별도 설계.** 실제 활성 수는 목표 1+장애물 최대 6이다. 후보 pool을 줄이면 물리 등록/버퍼를 줄일 여지가 있지만 8종×2개 선택 가능성과 reset 중 재생성 회피를 함께 보존하기 어렵다. reset에서 Reference만 바꿔 PhysX 형상이 무료로 갱신된다고 볼 수 없다. 학습 분포·body view 고정 구조·cook/등록 비용까지 검증해야 한다.
4. **8종 준비 결과의 디스크 캐시.** anonymous layer 대신 버전/자산 해시가 있는 USD 파일로 보관하면 다음 실행의 준비 비용을 줄일 후보가 된다. 현재 실행의 body 수나 GPU 메모리가 자동으로 줄어드는 것은 아니다. anonymous layer identifier를 그대로 파일에 쓰는 방식 대신 참조 경로를 정상적인 파일 경로로 정리해야 한다.

Payload는 필요할 때 load/unload하는 용도이며 이 고정 물리 pool의 대체 수단으로 바로 적합하지 않다. Inherit로 변경하는 것만으로 현재 Reference+instanceable보다 공유가 강화된다고 볼 근거도 없다.

## 변경·검증 범위

환경/학습 코드, 부모/자식 설정, 모델, `logs/rsl_rl`은 변경하지 않았다. 추가한 것은 outputs의 검사 도구/증거와 이 검토 문서다. GPU 결과는 USD 형상 공유와 개별 body 수를 입증한다. PhysX 내부 cooked mesh allocation의 실제 공유율, renderer GPU buffer 공유율, 전체 메모리 절감량, 2,048환경 성능, 개선안의 성능 효과는 미검증이다. 문서의 상대 링크·Markdown 수식 검사·diff 공백 검사를 완료하며 실제 문서 UI 렌더링 검사는 수행하지 않는다.
