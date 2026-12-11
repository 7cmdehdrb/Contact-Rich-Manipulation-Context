# Final-v0 수직 방향 편차가 큰 실패 4개 사례

## 목적과 기준

사용자는 기존 4,000개 평가의 실패 중 충분히 이동했으나 목표 방향에서 벗어난 사례를 찾아 초기 배치, 대상 물체, 손, 장애물의 실제 경로를 그리도록 요청했다. 기존 실패 777개의 XY 오차 평균은 4.93897cm, P90은 7.50298cm이다. 최종 거리만으로 방향 편차와 진행량 부족을 구분할 수 없으므로 초기 tracked point에서 목표로 향하는 단위 벡터에 실제 순변위를 투영했다. 진행량에서 필요한 목표 거리를 뺀 값이 종방향 잔차이며, 직교 성분의 절댓값이 수직 편차이다. 최종 XY 오차의 제곱은 두 잔차 제곱의 합이다.

원본은 [native Final-v0 4,000개 평가](2026-12-07_prof_final_v0_4000_episode_evaluation.md)이며 model12850 SHA256은 `4a226186599e68cba3df1bb2ca0d55a8327db1b9dc8cc808d41cc7578fbfe146`이다. 중앙 시작 필터는 이번 요청에 적용하지 않았다. timeout 실패, 목표 거리의 80% 이상 진행, 종방향 잔차 절댓값 2.5cm 이하, 수직 편차 3.5cm 이상, 수직 성분의 제곱오차 비중 80% 이상, contact_steps 5 초과로 후보 116개를 찾았다. 이 중 seed1711 후보는 38개이다. 최종 사례는 손의 초기 위치가 선반 안에 있고 장애물 1–4개이며 3cm 목표 영역에 진입하지 않은 사례 중 선택했다. 이는 방향 편차의 존재를 보여주는 목적 선택이며 발생 비율 추정이 아니다.

## 실제 장애물 경로 추가 계측

기존 기록에는 손/대상 궤적만 있고 장애물 경로는 없었다. 기존 평가 코드를 복사한 `worker.py`에 읽기 전용 `trajectory_capture.py` 계측을 추가하여 원래의 seed1711, native 1,000개 clone, 동일 체크포인트를 재실행했다. 환경/보상/관측/정책/초기화 조건은 바꾸지 않았다. 38개 후보의 실제 OBB 중심과 quaternion, 대상 tracked point, 손 EEF를 초기 shelf 좌표계에서 50Hz로 저장했다. 초기와 종료 포함 501개 샘플이며 종료 후 reset 경로가 섞이지 않도록 완료 에피소드를 고정했다. 재실행은 성공 797/1,000, timeout 968/1,000으로 기존 seed 결과와 일치했다.

## 결과

모든 사례는 seed1711이며 timeout 실패이다. 단위는 cm, 종방향 잔차는 양수가 초과 진행이다.

| 패널 | env_id | 물체 | 장애물 | 목표 거리 | 목표 방향 진행량 | 종방향 잔차 | 수직 편차 | 최종 XY 오차 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 893 | cracker box | 4 | 8.5314 | 8.5364 | 0.0050 | 4.0418 | 4.0418 |
| B | 791 | master chef can | 4 | 6.2736 | 7.1777 | 0.9041 | 7.6358 | 7.6892 |
| C | 103 | mug | 1 | 8.5228 | 7.5275 | -0.9952 | 3.9951 | 4.1172 |
| D | 286 | tomato soup can | 2 | 7.2010 | 7.1645 | -0.0364 | 3.6112 | 3.6114 |

목표 방향 진행량은 필요한 거리의 약 88–114%이며 종방향 잔차 절댓값은 약 1cm 이하이다. 반면 수직 편차는 3.61–7.64cm이다. 수직 성분은 최종 제곱오차의 94.16–100%를 차지한다. 이는 방향 이탈이 지배적인 실패가 실제 존재함을 보여주지만 전체 실패 중 비중이나 보상/힘 각도의 인과관계를 입증하지 않는다. 이동 경로에는 곡률과 회전이 포함되며 직선의 일정 방향 이동으로 가정하지 않았다.

## 그림과 재현

- [2×2 PNG](../../../../outputs/prof_final_v0_direction_failure_cases/direction_failure_cases.png), [SVG](../../../../outputs/prof_final_v0_direction_failure_cases/direction_failure_cases.svg), [PDF](../../../../outputs/prof_final_v0_direction_failure_cases/direction_failure_cases.pdf).
- [사례 통계 CSV](../../../../outputs/prof_final_v0_direction_failure_cases/case_statistics.csv), [사례 명세](../../../../outputs/prof_final_v0_direction_failure_cases/case_manifest.json).
- [실제 경로 텐서](../../../../outputs/prof_final_v0_direction_failure_cases/measured_paths.pt), [검증 결과](../../../../outputs/prof_final_v0_direction_failure_cases/verification.json).
- [렌더링 코드](../../../../outputs/prof_final_v0_direction_failure_cases/plot_cases.py), [독립 검증 코드](../../../../outputs/prof_final_v0_direction_failure_cases/verify.py).

그림은 가로 shelf +Y, 세로 shelf −X, cm 단위이며 Times New Roman, PNG 300dpi이다. 주황색은 대상 tracked point, 파랑은 손 EEF, 초록은 실제 장애물 중심의 경로이다. 검정 점선 화살표는 의도한 시작→목표 방향, 별은 목표, 점선 원은 반경 3cm, 보라 점선은 최종 수직 편차이다. 채워진 다각형은 초기, 점선 외곽은 최종 OBB의 XY 투영이며 실제 mesh 실루엣이 아니다. 손은 EEF 점 경로이며 손가락 전체가 아니다. 장애물 최대 변위는 사례별 0.0246/0.8062/0.0274/0.0263cm로 작으며 확대하지 않았다.

초기 물리 텐서와 관측이 원본과 완전히 일치하고 네 사례의 기존 5Hz 대상/EEF 경로 최대 절대 차이가 모두 0, 최종 오차도 동일함을 확인했다. 설정 차이는 출력 `log_dir`뿐이다. 원본 4개 JSON, 정책 체크포인트, 활성 Python 590개 파일의 해시는 보존됐다. 통계 분해와 finite 샘플도 독립 검증했다. 최종 그림을 열어 배치/색/범례/잘림을 확인했다. 코드는 컴파일 검사하고 변경 문서 서식/링크 및 diff 공백을 검사했다. 실제 로봇, 다른 seed 재현, 실패 유형별 발생 비율, 힘/보상의 인과관계는 검증하지 않았다.
