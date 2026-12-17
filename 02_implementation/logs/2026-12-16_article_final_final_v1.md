# 2026-12-16 | 12월 9일 원고의 Final-Final-v1 반영

[보존 원본](../../04_article/1209%282%29/원고%2040cbd3c55e1b80be8118cb2b9e24f4eb.md) · [수정본](../../04_article/1209%282%29/원고_20261216_Final-Final-v1.md) · [주요 변경점](../../04_article/1209%282%29/주요_변경점_20261216_Final-Final-v1.md)

## 요청과 범위

사용자는 `04_article/1209(2)`의 최신 원고를 보존한 채 복사본의 본문을 일반 `inspire_sweep_after_final_final_v1`에 맞추고, 문체와 수식 수준을 유지하여 주요 변경점을 별도 문서로 작성하도록 요청했다. 작업 시작 시 메인 저장소는 `d117b96`, 문서 저장소는 `e56c47b`였다. 원고 폴더 전체는 문서 저장소에서 추적되지 않은 사용자 파일이었다. 해당 경로의 유일한 Markdown 원고를 복사하여 바이트 일치를 확인한 후 사본만 편집했다. 환경 코드, 기존 원고, 그림 파일, 학습 로그, Git 인덱스와 커밋에는 손대지 않았다.

## 근거와 변경 전후

- [등록부](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/__init__.py), [환경 구성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/envs/after_final_final_envs.py), [런타임](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/runtime/after_final_final.py), [PPO](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/after_final_final_ppo_cfg.py)와 [실행용 설정](../../../../outputs/final_v1_20261216/v1.json)을 대조했다. 일반 v1만 적용했고 Stablized 및 다른 실험의 설정은 제외했다.
- [장면 생성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_revision_spawn.py), [방향별 출발](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_final_spawn_directions.py), [물성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/event_functions/wrench_refactor.py), [커리큘럼](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/curricula/after_final_final.py)에 맞추어 거리 7~20 cm를 5~15 cm로, 고정 20% 외부 시작을 방향별 후보 면적 추출로 바꿨다. 장애물 16개 후보와 실제 0~10개, 가시 구간 16슬롯을 구분했다. 표 1은 [에셋 생성](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/revision_spawners.py)과 [크기 조정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/assets/contact_sweep_clutter_fusion_holding_osc_object_random_geometry.py) 및 [저장된 외곽 형상](../../../../src/inspire_sweep_baseline/tests/fixtures/prof_revision_ik_v1_budget.json)의 9~16번 형상 비율로 YCB 각각 두 건을 환산했다.
- [초기 관측](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observation_functions/prof_final.py), [관측 설정](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/observations/prof_revision.py), [제어](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/actions/prof_revision.py), [신경망](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/agent/prof_final_models.py)을 확인했다. 관측과 특권 정보의 혼동을 바로잡고 양면 촉각, 상대 좌표, 같은 관측을 쓰는 두 신경망과 별도 인코더, Leaky ReLU, 할인 계수 0.995를 반영했다.
- [보상 정의](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/rewards/after_final_final.py), [거리·방향](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_state.py), [손가락 기하](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_geometry.py), [장애물 비용](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/common/prof_revision_obstacle_protection.py), [종료](../../../../src/inspire_sweep_baseline/inspire_sweep_baseline/mdp/termination_functions/prof_revision.py)를 대조했다. 이전 힘 방향 보상을 4스텝 실이동 방향과 한 스텝 가중 거리 증감으로 교체하고, 접촉 조건, 손가락 자세의 전진 배율, 후면 최단 거리 갱신, 전체 14개 항의 시간 단위와 가중치, 선반 실패 −75 한 번과 만료 성공 조건을 명시했다.
- 실험의 역할을 재확인하여 양쪽 초록과 실험·결론을 함께 수정했다. [기준 조건](../../../../outputs/prof_final_v0_evaluation_4000/episodes.csv), [중앙 표본](../../../../outputs/prof_final_v0_center_directions/selected_episodes.csv), [수량별 평가](../../../../outputs/prof_final_v0_obstacle_bands/episodes.csv), [새 대상 물체](../../../../outputs/prof_final_v0_generalization_straight_4000/episodes.csv)의 정책은 Prof-Final-v0의 `model_12850.pt`였다. 네 summary.json의 체크포인트 SHA-256이 일치했다. 방향 좌표, 표본 중복, 변위 집계 분모, 일반화 실험의 대상과 분산 단위를 바로잡았다. 일반 v1은 [배치 기록](../../../../outputs/final_v1_20261216/audit.log)과 [단기 학습 기록](../../../../outputs/final_v1_20261216/final2048.log)에서 확인한 결과만 별도로 제시하였다.

## 최종 대조와 검증

- 원본 76,999바이트의 SHA-256은 작업 전후 `58f6cf6cb401b29a7386603b7b71f85a4159887f502fe4d64dce42a0b2135c7e`이다. PNG·SVG 15개 파일의 해시를 대조했고, 참고문헌 18건을 보존했다.
- 표 6~9의 숫자는 에피소드 CSV에서 다시 집계해 표의 각 자릿수와 비교했다. 4,000건 중 3,223건 성공, 그중 선반 중앙 조건에 해당하는 전체 표본 1,234건 중 1,082건 성공, 수량 실험 6,000건 및 새 대상 실험 4,000건 중 2,393건 성공을 확인했다. 일반화 실험의 개별 결과 4종 각 1,000건은 신규 대상 식별값 8을 사용했다. 표 10의 전체 4,864건 중 기본 3,625건, 확장 1,239건과 최종 코드의 학습 재개 15회 평균 8.418초를 로그에서 독립적으로 합산했다.
- 문서 저장소에서 새 Markdown 3개를 지정한 수식 검사와 외부 작업공간 링크 검사, 전체 문서 링크 검사 및 `git diff --check`를 실행했다. 미추적 파일은 별도로 각 파일과 빈 파일의 차이를 검사했다. Markdown 표 10개 및 그림 번호 1~14의 연속성을 확인했다. Pandoc으로 본문 수식만 추출하여 MathML로 변환해 구문을 확인했다.

## 미검증 범위와 인계

정책 학습이나 평가를 새로 실행하지 않았다. 일반 v1 장기 학습의 성공률이나 선행 정책 대비 개선량, 실물 전이, 참고문헌의 외부 사실 관계는 검증 대상에서 제외했다. 원본 USD를 다시 실측하지 않았다. 수식 검사는 논문 조판 프로그램의 최종 렌더링과 별개이다. 원본 그림은 수정하지 않았고 기존 보상 도식과 신경망 그림은 본문 수식·표와 신경망 경로로 교체했다. 그림 3·5·6의 구표기 및 선행 장면의 사용 범위는 캡션과 주요 변경점에 명시했다.
