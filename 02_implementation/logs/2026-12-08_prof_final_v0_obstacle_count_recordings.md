# Final-v0 장애물 개수별 60장면 raw 녹화

[장애물 구간 평가 정의](2026-12-07_prof_final_v0_obstacle_band_evaluation.md) · [Final-v0 계약](../environments/PROF_FINAL_V0.md)

## 요청·출력·효율화

사용자는 장애물 0 / 1–2 / 3–4 / 5–6 / 7–8 / 9개 이상의 6구간에서 각 10환경, 합계 60환경의 영상을 요청했다. 선호 출력은 high view와 top-down view의 독립 영상 각각 10초×60=600초이며, 같은 장애물 구간끼리 연속 배치해 사용자가 나중에 편집하기 쉬워야 한다. 영상 텍스트·캔버스·합성·타이틀은 넣지 않는다. 마지막 구간은 앞선 사용자 지시의 9–16개·가능한 만큼·강제 스폰 X를 유지한다.

현재 [단일 실행 드라이버](../../../../outputs/prof_final_v0_obstacle_videos/run.py)와 [녹화 코드](../../../../outputs/prof_final_v0_obstacle_videos/record.py)는 outputs 아래의 평가 전용 도구다. 기존 환경·학습·체크포인트 원본을 수정하지 않는다. 같은 Final-v0 model12850, SHA256 `4a226186599e68cba3df1bb2ca0d55a8327db1b9dc8cc808d41cc7578fbfe146`를 사용한다.

시뮬레이터를 한 번만 실행한다. 구간당 64개, 총 384개의 물리 clone에서 기존 평가의 16-slot bounded best-effort circle 배치와 17-source 관측기 확장을 사용해 초기 개수 조건에 맞는 후보를 확보한다. 구간마다 적격 env ID 오름차순 첫 10개를 선택하며 정책 성공/실패로 선별하지 않는다. 공간 부족 장면은 최대 8회 안전한 새 배치를 찾고 부족한 상태를 강제로 채우지 않는다. 구간별 10개 미만이면 명시적으로 중단하며 서로 다른 개수 구간으로 잘못 보고하지 않는다.

384개의 정책을 병렬로 500 control step(10초) 실행하면서 선택한 60개 환경의 실제 로봇 root/joint·물체 link state·선반 root 궤적을 0.04초 간격으로 저장한다. 이후 물리 step을 더 진행하지 않고 저장된 상태로 FK·Fabric을 갱신하여 같은 두 카메라로 RGB를 얻는다. 카메라 120개를 동시 생성하지 않아 VRAM 사용과 render-product 초기화 비용을 줄인다. 새 정책이나 수작업 이동 경로로 대체하지 않는다.

## 카메라·프레임·조기 종료

카메라 구성은 활성 `scripts/record_two_views.py`를 따른다. 두 시점은 서로 다른 영상이다.

| 시점 | eye / target (env origin 기준 world) | focal length |
| --- | --- | ---: |
| high view | `(0,-.95,1.95)` / `(-.78,.03,1.08)` | 18mm |
| top-down | 초기 `(-.72,0,1.48)` / `(-.72,0,1.05)`, 재생 시 현재 선반 frame의 높이1.48m와 원래 OpenGL roll 유지 | 7.5mm |

horizontal aperture 24mm, clipping .01–100m, RGB 1280×720, 25fps. 각 장면은 t=0부터9.96초의 250프레임이며 재생시간10초다. 각 시점15,000프레임·600초를 같은 writer에 순서대로 저장한다. 영상 프레임에는 camera RGB만 쓰며 PIL/canvas/text 합성 경로가 없다. 원래 scene의 debug axes/goal/box drawing도 꺼서 떠 있는 다른 clone의 marker가 보이지 않게 한다.

원래 환경이 10초 전에 물리 실패로 종료하면 해당 에피소드의 종료 직전 실제 상태를 저장한 뒤 남은 프레임은 같은 상태로 촬영한다. 뒤 에피소드의 reset 장면을 끼워 넣지 않는다. 이 처리는 10초 클립 길이 보존을 위한 것이며 실패 후에도 정책이 계속 실행됐다는 의미가 아니다. 사용자는 이 방식을 사전 진행 안내로 전달받았다. 종료 step·원인·결과는 영상 외부 CSV/metadata에 저장한다.

## 순서와 파일

| 영상 시간 | 장애물 수 구간 | 장면 |
| --- | --- | --- |
| 0–100초 | 0 | 1–10 |
| 100–200초 | 1–2 | 11–20 |
| 200–300초 | 3–4 | 21–30 |
| 300–400초 | 5–6 | 31–40 |
| 400–500초 | 7–8 | 41–50 |
| 500–600초 | 9–16, 실제 가능한 개수 | 51–60 |

저장 폴더는 `videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/obstacle_counts_60_model12850`이다. 별도 `clips.csv`에 각10초 클립의 구간·실제 개수·env ID·목표 종류/크기·원래 종료시점·성공 여부·오차를 기록한다. 영상 안에는 이 정보를 넣지 않는다. `trajectories.pt`는 병렬 실행의 실제 상태 저장본으로, 환경 자산이 같은지 확인한 뒤 `--render-only`로 카메라 재생만 재개할 수 있다.

## 실행·검증

완료. 아래 최종 결과를 참고한다. 재생 영상의 최댓값 등이 기존 정량 평가와 동일하다고 주장하지 않으며, 별도 seed8217의 새로운 실제 정책 궤적이다.

### 준비 단계 오류와 재개

첫 실행은 병렬 500-step 실행 이후 저장 시 CPU NumPy 종류 배열을 CUDA env ID tensor로 조회해 중단됐다. `.as_tensor(..., device=raw.device)[ids].cpu()`로 종류·scale 저장 및 재개 확인을 통일했다. 첫 실패 로그와 config·metadata를 `initial_attempt1`로 보존했다. 정책·물체 구성·seed는 바꾸지 않았다.

두 번째 실행은 실제 60개 궤적 저장까지 완료했으나, 카메라 재생에서 inference tensor를 inference mode 밖에서 갱신해 중단됐다. 재생 전체를 `torch.inference_mode()` 안에서 수행하도록 수정하고, 저장된 `trajectories.pt`를 사용하는 `--render-only`로 재개했다. 두 번째의 로그·metadata도 `initial_attempt2`로 보존했다. 드라이버는 Isaac 종료가 return code 0을 반환하더라도 `metadata.status == complete`를 추가 확인하도록 고쳤다.

따라서 준비 실패를 포함한 실제 simulator 프로세스 실행은 현재까지 3회다. 정상 처리 경로 자체는 단일 프로세스에서 병렬 물리 실행+두 카메라 재생을 수행하며 60개 장면마다 재시작하지 않는다. 세 번째는 정책을 재계산하지 않았다. 재개 시 startup 물체 종류·scale이 저장된 궤적과 exact equality인지를 확인했다. 카메라용 메모리 확보를 위해 미사용 Torch cache도 재생 전에 반환한다.

첫 high/top-down 프리뷰를 실제 열어 1280×720의 원래 카메라 구도·활성 타겟·손·선반이 보이고 텍스트/캔버스가 없음을 확인했다. high view는 기존 코드 그대로이므로 선반 구조물에 의한 자연스러운 일부 가림도 유지된다. top-down은 물체/손의 평면 배치가 보인다.

### 최종 산출물과 대조

- [high view MP4](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/obstacle_counts_60_model12850/high_view.mp4): 72,573,839 bytes.
- [top-down MP4](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/obstacle_counts_60_model12850/top_down_view.mp4): 66,411,925 bytes.
- [10초 단위 편집 목록](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/obstacle_counts_60_model12850/clips.csv), [전체 검증 결과](../../../../videos/2026-12-08/Inspire-Sweep-Prof-Final-v0/obstacle_counts_60_model12850/verification.json), [검증 코드](../../../../outputs/prof_final_v0_obstacle_videos/verify.py).

각 영상은 1280×720, 25fps, 정확히15,000프레임·600.0초이다. 두 MP4 전체를 FFmpeg로 디코드했으며 오류가 없었다. 60개 env ID가 중복되지 않고 각 구간10개·각 클립250프레임·구간100초·전체600초인지 확인했다. 실제 장애물 개수는 0개10장면, 1개4/2개6장면, 3개7/4개3장면, 5개7/6개3장면, 7개7/8개3장면, 마지막9개10장면이다. 마지막 구간의 목표 범위는9–16이나 이번 선별의 실제 개수는 전부9이며, 10–16개가 녹화됐다고 주장하지 않는다. 강제 스폰·크기 축소·간격 완화는 하지 않았다.

원래 실패로 조기 종료한 클립6/11/49/52/53은 각각1.32/1.52/1.30/1.28/.94초 이후 종료 상태를 유지한다. 저장된 모든 state가 유한하고, 초기 활성 개수와 CSV가 일치하며, 종료 이후 state가 정확히 고정되는 것을 확인했다. 나머지55개는500 control step을 수행했다. 기존4,000개 에피소드의 재녹화나 성공률 추정용 표본은 아니다.

0개·5–6개·9개 구간의 두 시점 원본 프리뷰를 열어 확인했다. 완성 MP4의0/4/504초 프레임도 추출했고, 첫 장면0초와4초의 평균 RGB 차이는 high14.958/top24.215로 실제 동작이 영상에 반영됐다. 4초의 두 시점과504초 top-down을 직접 열어 구도와 이동을 확인했다. 영상 전체를 실시간으로 시청하지는 않았으나 모든 프레임은 디코드했다. 텍스트·레이블·합성·캔버스는 없고 camera RGB만 저장했다.

성공한 render-only 실행은508.754초(그 실행의 startup 포함)였다. 두 번의 준비 오류를 포함한 전체 simulator 시작은3회이며, 장면마다 재시작하지 않았다. Python590개와 체크포인트 SHA256은 실행 전후 및 별도 검증에서 일치했다. 운영 환경·보상·정책·학습 로그는 변경하지 않았으며 추가 코드는 outputs 하위 녹화/검증 도구뿐이다. 네 도구의 syntax compile, 변경 문서2개의 수식/링크 검사와 root/submodule git diff whitespace 검사를 통과했다. 링크 검사는 오류0개였다.
