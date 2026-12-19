# 2026-12-19 Final-Final-v3 확장 출발 2뷰 녹화

[재생과 장면 선택](../../../../outputs/two_view_recordings/2026-12-19%20-%20Inspire-Sweep-After-Final-Final-v3%20-%20Expanded%2015400/index.html) · [합본](../../../../outputs/two_view_recordings/2026-12-19%20-%20Inspire-Sweep-After-Final-Final-v3%20-%20Expanded%2015400/two_view.mp4) · [물체별 영상](../../../../outputs/two_view_recordings/2026-12-19%20-%20Inspire-Sweep-After-Final-Final-v3%20-%20Expanded%2015400/objects/) · [전체 묶음](../../../../outputs/two_view_recordings/2026-12-19%20-%20Inspire-Sweep-After-Final-Final-v3%20-%20Expanded%2015400/v3_15400_expanded_two_view.zip)

## 요청과 조건

[선반 중앙 평가](2026-12-19_v3_center_evaluation.md)의 출발 영역 중 확장 영역에서 10종별 Left, Right, Pull, Push 동작을 비교한다. 기존 자료는 확장 Pull이 13건이고 물병과 설탕 상자는 없었다. 이전 녹화와 학습 로그는 그대로 보존하고 [별도 작업 폴더](../../../../outputs/dual_v3_expanded_20261219/)에서 네 방향을 종류마다 고르게 배정해 다시 실행했다.

- [일반 v3 정책](../../../../logs/TEMP/2026-12-19/inspire_sweep_after_final_final_v3/2026-12-18_17-52-35/model_15400.pt)의 평균 행동을 사용했다. 커밋 94c7af7, SHA-256 `0c9b979c09070f7e8be09de5a10c2243ee65c40ee346fd6f4ef89279bd6cd9f2`이다. 자산 시드 61923, 장면 시드 20261219, 손 출발·장애물 반경은 15,400회 설정이다.
- [수집기](../../../../outputs/dual_v3_expanded_20261219/capture.py)는 첫 리셋 동안에만 타겟의 전체 경계 상자 중심을 선반 중앙 기준 각 축 ±40 mm로 제한하고, 원래 손 배치 검사에 출발 깊이가 양수인 조건을 추가했다. 재추첨할 때마다 50~80, 80~110, 110~150 mm 구간을 다시 뽑았다. 허용 경계, 역기구학, 물체 간 여유, 가림, 관측, 행동, 물리, 종료 판정은 유지했다. 환경 소스와 학습 가중치는 변경하지 않았다.
- [출발 기하](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_directions.py)의 중간 영역은 좌우·당기기 1,203건, 반대편 영역은 밀기 397건이다. 31,000회 완전 개방 조건은 포함하지 않았다. 각 조합은 37~43건이다. 확장 자세가 나올 때까지 후보를 재추첨하므로 이전 평가에서 자연스럽게 확장 영역에 해당한 표본과 분포가 다르다.

## 성능과 영상 해석

[수집 전체 1,600건](../../../../outputs/two_view_recordings/2026-12-19%20-%20Inspire-Sweep-After-Final-Final-v3%20-%20Expanded%2015400/episodes.csv)에서 970건이 성공했고, 374건은 목표 밖, 256건은 낙하·기울기로 종료했다. [조합별 성공률과 평균 오차](../../../../outputs/two_view_recordings/2026-12-19%20-%20Inspire-Sweep-After-Final-Final-v3%20-%20Expanded%2015400/rates.csv)는 모든 시도를 사용한다.

| 타겟 | Left | Right | Pull | Push | 전체 |
|---|---:|---:|---:|---:|---:|
| 기본 8종 | 261/321 | 233/324 | 214/320 | 194/318 | 902/1,283 |
| 텀블러 | 15/40 | 15/41 | 3/40 | 15/40 | 48/161 |
| 타원형 병 | 7/39 | 7/39 | 1/39 | 5/39 | 20/156 |

[선별](../../../../outputs/dual_v3_expanded_20261219/choose.py)에서 물체와 방향의 40개 조합마다 성공과 실패를 한 건씩 선택했다. 결과별 중앙 오차에 가깝고 이동 방향과 거리, 접촉 과정을 읽기 쉬운 장면을 우선했다. 두 사례는 장면과 명령이 다르며 영상의 40/80은 성능 추정치로 사용하지 않는다. 실패 장면은 반경 밖 30건과 타겟 낙하·기울기 10건이다. 타원형 병 Pull의 성공 장면은 39회 중 유일한 성공이다.

[두 시점 렌더링](../../../../outputs/dual_v3_expanded_20261219/render.py)은 녹화한 관절·물체·선반 상태를 재생했다. 상단 화면은 Right가 오른쪽, Pull이 아래쪽이며 청록색 점이 추적 중심이고 노란 원은 목표 반경 30 mm다. START DEPTH는 출발 경계를 넘어간 깊이와 상한으로, 손과 물체 사이의 거리와 구분한다. 사선 화면은 손과 물체의 접촉과 기울기를 보여 준다. 일부 구간에서는 손이나 장애물이 타겟을 가릴 수 있다.


## 검증과 한계

- [선별표와 프레임 검사](../../../../outputs/dual_v3_expanded_20261219/verify_videos.py)에서 80개 장면이 중복 없이 모든 물체·방향·결과 조합을 채웠다. 원본 체크포인트, 출발 깊이, 초기 타겟의 중앙 제한, 오차, 성공과 실패 조건을 대조했다. [기울기 검산](../../../../outputs/dual_v3_expanded_20261219/tilt_check.py)에서 선반 상대 각도의 표시 오차는 최대 0.0005°였다. 실패 중 9건의 마지막 타겟 기울기가 0.9 rad 이상이었다. 58번은 10.125°로 낙하·기울기 종료를 모두 전도로 해석할 수 없다.
- 50 Hz 동작에서 첫 종료 직전 자세를 저장하고 자동 리셋 뒤 프레임은 제외했다. 25 fps 재생에서 10초 장면은 2.68초 또는 3.64초까지 1배속, 이후 4배속이다. 조기 실패는 1배속 뒤 마지막 자세를 0.4초 유지한다. 두 묶음을 [성공·실패 순서로 결합](../../../../outputs/dual_v3_expanded_20261219/combine.py)하고 [자막과 장면 번호를 추가](../../../../outputs/dual_v3_expanded_20261219/package_videos.py)했다.
- [전체 영상 검증](../../../../outputs/dual_v3_expanded_20261219/video_audit0.json)에서 359.36초 합본 1920×672와 단독 시점 각각 1280×720의 8,984프레임, 챕터 80개, 자막 시각, 두 패널 동기화 및 원본 표본 468건을 확인했다.
- [물체별 분리](../../../../outputs/dual_v3_expanded_20261219/split.py) 후 10개 파일의 모든 비디오 패킷 해시를 합본의 해당 구간과 대조했다. [배포 검증](../../../../outputs/dual_v3_expanded_20261219/archive.py)에서 개별 영상의 8개 챕터와 ZIP 내부 파일 20개의 원본 일치를 확인했다. Chrome에서 40번 장면 직접 이동, 8개 장면의 재생·다시 보기·종료 자세와 모바일 폭 390 px에서의 장면 이동을 확인했다. 다른 브라우저와 실물 로봇은 미검증이다.

재실행할 때는 작업공간 루트에서 아래 순서를 사용한다. 기존 중간 렌더를 재사용하므로 다른 데이터로 재생성할 때는 새 작업 폴더와 출력 경로가 필요하다.

```powershell
$o = "outputs/dual_v3_expanded_20261219"
$py = "$HOME/miniconda3/envs/env_isaaclab/python.exe"
& $py "$o/capture.py" --headless --version_id 2
& $py "$o/choose.py" 2 1
& $py "$o/combine.py"
& $py "$o/tilt_check.py"
& $py "$o/render.py" --headless --version_id 2
& $py "$o/render.py" --headless --version_id 1
& $py "$o/package_videos.py" 0
& $py "$o/summary.py"
& $py "$o/split.py"
& $py "$o/verify_videos.py" 0
& $py "$o/archive.py"
```
