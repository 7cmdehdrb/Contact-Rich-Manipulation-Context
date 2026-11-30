# Hard-v0_3_4-IK 랜덤 Play 성능 분석과 계측 확장

2026-11-30 · 대상 `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK` · 완료

## 요청과 범위

고정된 연속 시연이 아니라 원래 랜덤 reset에서 시작·목표 위치별 성공/정확도, 주변 물체 간섭, 방향·접촉 유지를 분석하라는 요청이다. 최신 실행 `2026-11-29_16-32-58/model_11250.pt`를 사용했다. 정책·native 환경·보상·종료·PPO·학습 로그는 수정하지 않았다. [최종 보고서](../experiments/2026-11-30_prof_revision_hard_v0_3_4_ik_policy_analysis.md)가 수치·그림·해석의 기준이다.

## 수정 전후와 영향

- 기존 `collect_prof_revision_play.py`는 terminal 직전 reward tap, 접촉/보상/관절/물체 데이터를 수집한다. 선택 옵션 `--spatial-diagnostics`로 각 reset 직후 타겟/목표/EEF/손 내외부/선반 회전을 자체 clone buffer에 저장하고 이후 행에 복사하도록 확장했다. 원래 reset과 reward는 각각1회만 호출한다.
- 선택 옵션 `--arm-contact-diagnostics`는 평가용 Cfg에 object→UR5팔/손목/axia80 reporter를 추가한다. 기본값은off다. 원래 hand-only 센서와 정책 관측·보상은 그대로다. 기존 `--impact-diagnostics`와 조합해 physics substep별 normal load를 기록한다.
- 새 `analyze_hard_ik_policy.py`는 완전 episode만 포함해 선반 좌표 변환, 시작·목표 셀/조합, 거리·방향·초기 손 교차 집계, 접촉·각도·간섭·보상·정체 상태를 계산한다. 정상0과 해당 없음, geometry `<30mm`와 native `≤30mm`, 성공 조건부 오차를 구분한다.
- 기존 시연 수정 파일·submodule HEAD·사용자 변경은 보존했다. 이번 작업은 native runtime/MDP/자산 파일을 편집하지 않았다. 각 seed의 source snapshot/manifest는 동일했다. 분석용 helper·원시·결과는 workspace의 `outputs/hard_ik_policy_analysis_20261130`에 있다.

## 실제 실행과 결과

seed1001–1008 ×64환경 ×처음4개 완료 episode = **2,048개**를 headless로 실행했다. 원래10초와 observation noise를 유지했다. 조기 실패도 포함하고5번째 이후/미완료는 제외했다. 성공은 1642/2,048(80.2%), 성공 조건부 오차 평균 10.78mm다. 원래 native 성공 1642회와 순수기하 성공 1647회도 별도 집계했다.

장애물 존재 1748회 중1cm 이상 이동 67회, 최대 114.10mm다. 목표 밖 이동 중 접촉 92.7%; 미달/횡오차 289회 중 마지막3초5mm 안에 정체 283회다. 비용 cap 도달은 0/1001206step이다. 모든 수치는 보고서/CSV를 기준으로 재생성 가능하다.

seed1003 최초64episode를 팔측 reporter와 재생했다.64환경×500step의 동작·상태·보상 등이 native trace와 정확히 일치했다. 장애물 이동114.10mm/16.38mm의 두 사례에서 손 load0, 팔측 load peak48.05N/11.22N을 확인했다. native obstacle_contact는 모두0, displacement는−29.4375/−0.7100이었다. 손 전용 접촉 비용의 측정 범위이며 전체 간섭을 팔 원인으로 일반화하지 않았다. 이 재생은2,048개 분모에 추가하지 않았다.

## 최종 대조와 검증

1. checkpoint SHA-256 `6d59270fc78e8d5d88c466ea5064d6446dd08e2e5a149bc1e7c0f435dee61553`를 매 run 전후 확인했다. 학습 기록 commit은`ede16c4`, 현재source HEAD는`ae1b9f6`다. 변경은 시연용3개 파일이며 native4클래스와 성공/속도3함수의 AST는 학습 commit과 같다.7개 Manager 설정도 모두 같다. 전체 설정 차이5개는 경로2개·환경수·seed·PhysX buffer다.
2. 모든 포함 episode의 step 연속성·terminal1회·초기조건 불변·goal 불변·finite를 검사했다. included 1,001,206행에서 거리·성공·접촉력 정렬·장애물 비용을 물리 상태로 재계산하고 보상 합계를 대조했다. 보상 합 최대 오차 2.4e-07다.
3. 별도 `validate_analysis.py`가 float64 terminal 거리·활성 장애물 최대 변위·전체 reward·유일키·그룹 분모·양음 예산을 독립 재검산한다. 원시파일 해시는 `data_receipt.json`에 저장한다.
4. seed1001 계측 없는 첫20step의 관측/reward/done/관절/물체 위치가 모두 정확히 같다. 팔측 추가 reporter는 위64×500step을 추가 대조했다. 기본 계측 전체2,048회와 비계측 전체를 대조한 검사는 아니다.
5. 수집기/분석기와 helper Python compile 및 그림 실제 시각 검사를 수행한다. 변경 Markdown의 math/링크 및 양 저장소 diff 검사는 최종 실행 결과를 아래에 덧붙인다.

## 해석과 미검증 범위

지도는 탐색적이며 작거나 빈 조합은 검증된 취약/강건 구역으로 단정하지 않는다. 전체CI는8seed bootstrap, 셀CI는Wilson이며 같은 의미가 아니다. native 배치는 초기 팔과 손→타겟→목표 경로를 예약하므로 이전 단계 이후의 연속 상태를 대표하지 않는다. 현재Win11/IsaacSim의 결과이며 Linux solver 동등성·원격 shelf의 과거 자산 내용·실물 성능·다른 checkpoint는 미검증이다. 개선 권고는 재학습 대조 제안이며 이번 작업에서 학습/보상 변경을 실행하지 않았다.

## 최종 검사 결과

- 실제 주표본8run 모두 정상 완료, 독립 재검산2,048개 unique key와1,001,206행·모든 그룹 분모·양음 reward budget 일치. target contact invalid0행이다.
- 변경 Python compile 통과. 보고서8개PNG를 열어 축·단위·분모·주요 표식·가독성을 확인했다. 사례 시간축의 범례가 타겟을 가리지 않도록 패널 밖 공통 범례로 조정했다.
- 변경 저장소Markdown3개 math 통과. 문서 전체715개/내부5920링크·dataset CSV10개와XLSX5개 검사 오류0. 변경4문서(원시README포함)의 외부workspace36링크·내부254링크 검사 오류0.
- source/docs `git diff --check` 모두 통과. 실행 전 source HEAD `ae1b9f609b591e707612b17a66dd0889a6373114`, docs HEAD `be85eccc3aee7c70a1bf2b661e05e20c73570319`는 유지했다. 기존 dirty 파일은 보존했으며 이번 새 변경은 수집기·분석기·해당 보고서/로그와 인계 항목이다.
