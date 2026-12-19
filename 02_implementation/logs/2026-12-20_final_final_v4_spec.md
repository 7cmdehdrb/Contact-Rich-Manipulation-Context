# 2026-12-20 Final-Final-v4 개발 전 명세와 v3 계측

[개발 명세](../../01_plan/environments/2026-12-20_FINAL_FINAL_V4_SPEC.md) · [v3 실행 계약](../environments/AFTER_FINAL_FINAL_V3.md) · [기존 확장 장면](2026-12-19_v3_expanded_two_view.md)

## 변경 의도와 범위

사용자 요청에 따라 전도 취약 **타겟 한정**의 v4와 기울기 증가 속도만 추가하는 파생 환경의 명세를 작성했다. 현재 인계의 첫 항목에 구현 전 상태로 연결했다. 기존 v3의 타겟 10종과 실시간 OBB 기반 전진·후퇴, 활성 물체 공통 기울기 비용을 기준으로, 타겟 14종·선택된 여섯 형상의 밑면 변위·초기 기울기 비용으로 바꾸는 계획이다. 선반 제약은 검토 후 유지한다. 접촉 높이 강제, Sweep 안정성 계수, 일회성 전도 비용 및 PPO 변경은 제외한다. 설계 근거·식·구현 위치·검증 조건은 명세에 모았다.

작업공간 main `94c7af7`, 문서 저장소 `3f4014d`에서 시작했다. 기존 IsaacLab과 문서 저장소의 미추적 기록 4개를 유지했다. 활성 패키지와 v3 등록, 환경·러너 설정, 가중치, 학습 로그는 수정하지 않았다. 이번 작업의 추가 파일은 문서와 `outputs/v4_spec_20261220/`의 재생·분석용 산출물이다. v4 두 ID는 아직 등록하지 않았다.

## 다시 측정한 이유와 절차

기존 영상용 자세는 25 Hz이며 가상점 비용, 실제 접촉점, 인정된 접촉과 전진액을 직접 포함하지 않는다. [기존 수집기](../../../../outputs/dual_v3_expanded_20261219/capture.py)의 배치와 추론을 사용하고 별도 [재생기](../../../../outputs/v4_spec_20261220/probe.py)에서 50 Hz 데이터를 첫 종료 직전까지 수집했다. 실행은 작업공간 루트 기준이다. 재실행 시 같은 이름의 계측 결과를 쓰므로 기존 결과를 보존하려면 같은 깊이의 별도 출력 폴더를 쓴다.

```powershell
$d = "outputs/v4_spec_20261220"
$py = "$HOME/miniconda3/envs/env_isaaclab/python.exe"
& $py "$d/probe.py" --headless --version_id 4
python "$d/analysis.py" | Tee-Object -FilePath "$d/summary.txt"
```

- `--version_id 4`는 수집기 인자다. [실행 기록](../../../../outputs/v4_spec_20261220/play.log)의 실제 task는 `Inspire-Sweep-After-Final-Final-v3`, 런타임은 `AfterFinalFinalV1Env`, 설정은 `AfterFinalFinalV3EnvCfg`와 `AfterFinalFinalV3PPORunnerCfg`다. 가중치는 [model_15400.pt](../../../../logs/TEMP/2026-12-19/inspire_sweep_after_final_final_v3/2026-12-18_17-52-35/model_15400.pt)이며 SHA-256은 `0c9b979c09070f7e8be09de5a10c2243ee65c40ee346fd6f4ef89279bd6cd9f2`다. 자산 seed 61923, 장면 seed 20261219, 1,600개 환경의 첫 에피소드, 평균 행동이다.
- 첫 시도에서 기본 Grid USD를 열지 못해 네트워크 접근이 가능한 실행으로 재시도했다. 원래 `omniverse://192.168.0.13/Library/Shelf/Arena/Collected_speedrack_shape/speedrack_shape.usd`와 원래 물체 자산으로 완료했다. 대체 선반은 사용하지 않았다.
- 법선 접촉 reduction의 동일 입력을 읽어 유효 하중과 국소 높이의 가중합을 구했다. 접촉 처리나 물리 상태는 변경하지 않았다. 보상 매니저가 계산한 직후 자동 리셋 전에 위치·기울기·각속도 성분·선반 상태·각 항의 실제 스텝 보상을 저장했다. [원자료](../../../../outputs/v4_spec_20261220/probe.npz)에서 `live`가 참인 행만 사용한다.
- [분석기](../../../../outputs/v4_spec_20261220/analysis.py)는 [이전 원자료](../../../../outputs/dual_v3_expanded_20261219/raw2.npz)와 대조하고, v3 계산을 재구성한 뒤 동일 궤적을 새 식으로 평가한다. [요약](../../../../outputs/v4_spec_20261220/summary.txt)과 [원본 2종 317건 CSV](../../../../outputs/v4_spec_20261220/per_target.csv)를 남겼다. 비용은 절댓값, 순액과 총보상은 부호를 포함한 비할인 누적합이다.

## 대조와 한계

- 이전 기록과 1,600건의 물체 종류, 첫 접촉 스텝, 종료 스텝, 최종 OBB 거리, 성공 여부가 모두 일치했다. 성공 970건, 선반 실패 0건이다. 317건에서는 타겟 자체 전도 224건이 기존 개별 타겟 실패 플래그와 모두 일치했다. 기본 8종에는 0.9 rad에 이르지 않은 낙하 3건이 있어 전체 낙하 플래그를 기울기만으로 대체할 수 없다.
- 원본 2종의 실제 접촉 306건과 하중 집계가 일치했다. 재구성한 기존 스텝 전진·후퇴 보상의 최대 절대 오차는 각각 2.39e−6, 2.99e−6 이내, 선반 비용 4.89e−9 이내다. 타겟 단독 32건의 기울기 비용 오차는 1.20e−7 이내다. 저장 자세의 근사 적분과 달리 종료 스텝까지 50 Hz로 계산한 타겟 전도군 비용 중앙값은 2.125다.
- 타겟 전도군의 전진액 중앙값 7.24 → 2.03, 15° 첫 도달 이전 기울기 비용 중앙값 0.035 → 0.212가 설계 근거다. 첫 접촉 하단 40%의 44건에서 가상 손가락 근접 완화 시 최초 0.2초 절감액 중앙값은 0.018이다. 선반 제약이 다른 접근 자세에서도 영향이 없다고 단정할 수 없다.
- 기존 정책의 관측 결과와 식의 재계산까지 확인했다. 신규 형상 생성·난이도 순서·새 보상으로 바뀐 행동·학습·기본 8종 보존·접촉 회피는 구현 후 검증 대상이다. 설계 문서에 제시한 계수와 경보선은 초기 실험 기준이다.
- 문서 저장소에서 이번 명세·로그·인계 3개에 `python 00_guidelines/scripts/check_markdown_math.py`와 `python 00_guidelines/scripts/check_document_links.py --check-external`을 실행했다. 수식 통과, 링크 오류 0건이다. 전체 `python 00_guidelines/scripts/check_document_links.py`는 Markdown 927개에서 오류 0건, `git diff --check`는 공백 오류 없이 기존 인계 문서의 줄바꿈 경고만 표시했다. 실제 브라우저 수식 렌더링은 검사하지 않았다.
