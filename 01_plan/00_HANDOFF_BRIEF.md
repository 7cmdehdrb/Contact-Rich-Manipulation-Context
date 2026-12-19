# 현재 개발 인계

2026-12-20 **Final-Final-v4 및 v4-TiltRate** 구현. 사용자 정정에 따라 타겟 14종 모두 밑면 이동 기준을 쓴다. 초기 기울기 비용과 비교용 기울기 각속도 비용은 타겟 6종만 해당한다. [실행](../02_implementation/environments/AFTER_FINAL_FINAL_V4.md) · [검증](../02_implementation/logs/2026-12-20_final_final_v4.md) · [명세](environments/2026-12-20_FINAL_FINAL_V4_SPEC.md)

2026-12-18 **Final-Final-v3**에 관측 비교용 환경 4개를 추가했다. [실험별 실행 ID](../02_implementation/environments/AFTER_FINAL_FINAL_V3.md#관측-제거-실험) · [대조와 검증](../02_implementation/logs/2026-12-18_final_final_v3_ablations.md)

2026-12-18 **Inspire-Sweep-After-Final-Final-v3** 추가. v1-Object의 10종을 유지하고 손 출발은 21,000회에서 멈추며 장애물 금지 반경은 31,000회부터 1.0r로 유지한다. [실행](../02_implementation/environments/AFTER_FINAL_FINAL_V3.md) · [검증](../02_implementation/logs/2026-12-18_final_final_v3.md)

2026-12-17 **Final-Final-v1-Object** 추가. 일반 v1에서 타겟과 장애물의 후보를 기존 8종과 텀블러·타원형 병까지 10종으로 확장했다. 타겟 1슬롯과 장애물 16슬롯을 유지한다. [실행](../02_implementation/environments/AFTER_FINAL_FINAL_V1.md#object-파생-환경) · [검증](../02_implementation/logs/2026-12-17_final_final_v1_object.md)

2026-12-16 **Inspire-Sweep-After-Final-Final-v1-Stablized** 추가. 일반 v1을 상속하고 CEM `g1_03`의 접촉 설정을 타겟·장애물 17슬롯과 Inspire 핸드 30링크에 적용했다. [실행](../02_implementation/environments/AFTER_FINAL_FINAL_V1.md#stablized-파생-환경) · [개발 및 검증](../02_implementation/logs/2026-12-16_final_final_v1_stablized.md)

2026-12-16 **Inspire-Sweep-After-Final-Final-v1** 추가. 일반 v0의 전진 방향을 실제 물체의 4스텝 XY 순이동으로 계산한다. 좌우 5,000회, Pull 6,000회, Push 7,000회부터 출발 범위를 연속 확장한다. [실행과 지표](../02_implementation/environments/AFTER_FINAL_FINAL_V1.md) · [개발 및 실측 기록](../02_implementation/logs/2026-12-16_final_final_v1_implementation.md)

2026-12-15 일반 **Final-Final-v0**, High-Freq, All, Stablized의 손목 종료 높이를 30 mm 미만으로 변경했다. 선반 실패 종료 시 높이·속도·변위 조건을 하나로 판정해 −75를 한 번 부과한다. [설명](../02_implementation/environments/AFTER_FINAL_FINAL_V0.md#손목-30-mm와-선반-실패-비용) · [개발 기록](../02_implementation/logs/2026-12-15_final_final_shelf30.md)

2026-12-15 **Inspire-Sweep-After-Final-Final-v0-Stablized** 추가. 일반 v0에 `tight_tgs/final_ex0`의 TGS 반복 설정과 타겟·장애물의 접촉 오프셋 및 침투 해소 속도를 적용했다. [환경 설명](../02_implementation/environments/AFTER_FINAL_FINAL_V0.md#stablized-파생-환경) · [개발 기록](../02_implementation/logs/2026-12-15_final_v0_stablized.md)

2026-12-15 **Inspire-Sweep-After-Final-Final-v0-All** 추가. 일반 v0의 좌우 목표에만 같은 쪽 손 시작을 최대 30% 확률로 요청한다. 손 전체 간격과 통로 검사, 같은 목표 반대쪽 대체를 포함한다. [환경 설명](../02_implementation/environments/AFTER_FINAL_FINAL_V0.md#all-파생-환경) · [개발 기록](../02_implementation/logs/2026-12-15_final_v0_all_implementation.md)

2026-12-15 **Inspire-Sweep-After-Final-Final-v0** 독립 EnvCfg 추가. After-Final-v1 전 방향 배치에 초기 +X ±15° Pull만 v6 접근 보상과 오른쪽 부채꼴을 적용한다. Fast, γ 0.995, 5,000~20,000회에 일곱 단계로 명령 변화 비용·금지 영역 검사 반경·장애물 접촉 및 변위 비용을 변경한다. [설정과 실행](../02_implementation/environments/AFTER_FINAL_FINAL_V0.md) · [성능과 검증](../02_implementation/logs/2026-12-15_after_final_final_v0.md)

2026-12-15 **Final-Fast-v1-Pull-v6·v7·v8** 추가. Fast v3-v0 → v6 → v7, Fast v4-v0 → v8이며 세 버전 모두 오프셋을 제거했다. v6은 후면 손끝 접근, v7·v8은 걸기 보상도 사용한다. [이전 평가](../02_implementation/logs/2026-12-15_fast_pull_diagnosis.md) · [구성 대조와 단기 검증](../02_implementation/logs/2026-12-15_fast_pull_v678.md)

2026-12-15 **Final-Fast-v1-Pull-v3-v0·v4-v0·v5-v0**를 각각 당일 After-Final의 같은 접미사 환경에서 파생했다. 4시 45분 Reaching과 10 cm 반경을 유지한다. 99ec289용 DRL cost 7개 적용, K·K2 등 공통 최적화와 Fast 전용 실행 조건을 구분한다. [범위와 검증](../02_implementation/logs/2026-12-15_final_fast_pull.md)

2026-12-15 **After-Final-v1-Pull-v3-v0·v4-v0·v5-v0**를 각 부모의 직계 자식으로 추가했다. 접근 기준점만 추적 OBB 중심에서 선반 4시 45분 방향 수평 8 cm, 위로 10 cm 이동했다. 접근 반경 10 cm 유지. [선정과 검증](../02_implementation/logs/2026-12-15_pull_reach_v0.md) · [부모 정책 실패 분석](../02_implementation/logs/2026-12-15_pull_diagnosis.md)

2026-12-14 **Inspire-Sweep-After-Final-v1-Pull-v3·v4·v5**는 오른쪽 120° 부채꼴과 왼쪽 선택 배치를 공유한다. 장애물 판정 반경은 2r에서 0.5r로 줄어든다. 세 버전은 [손 명령 변화 0.5배와 선반 종료 40mm·−75](../02_implementation/logs/2026-12-14_pull_shelf_update.md)를 공유한다. 나머지 항목은 v3에서 v1 보상, v4에서 조정된 가중치와 변위 1.5cm 이후 선형 비용, v5에서 v3 보상에 장애물 접촉·변위 계수 10%→100% 일정을 적용한다. 세 환경의 접근 반경은 10cm다. [구현과 검증](../02_implementation/logs/2026-12-14_pull_v345.md)

2026-12-13 **After-Final-v1-Pull-v0·v1·v2**는 Test-v2의 당기기와 장애물 일정을 유지한다. Reaching 반경과 PPO gamma는 각각 25cm·0.98, 10cm·0.995, 25cm·0.995다. [검증 기록](../02_implementation/logs/2026-12-13_after_final_v1_pull.md)

2026-12-13 **Inspire-Sweep-After-Final-v2**는 v1에서 금지 구역 침범 판정용 장애물 반경만 0~10,000 iteration에 걸쳐 1.5r에서 0.5r로 선형 감소시킨다. 2,048환경 8회 평균 7.05초, 최대 7.81초. [검증 기록](../02_implementation/logs/2026-12-13_after_final_v2.md)

2026-12-13 **After-Final-v1 분포 평가**에서 자연 초기화 51,200건과 model17900 종료 3,072건을 수집했다. 10°×10mm 전 구간에 표본이 있고 평균 명령 거리는 92.83mm다. [분포·검증·자료](../02_implementation/logs/2026-12-13_after_final_v1_distribution.md)

2026-12-13 **After-Final-v1 model17900 기존6배치 연속 호출 평가·녹화 완료**: 사용자 지정 체크포인트(SHA dcab3708…), V6 선별 원본1/3/5/7/9/11의 초기 물리/손/OSC 상태를 고정 재사용,2/3/4회 각2개·18계획 중14실행/8성공/4미실행·전체 연속 성공0/6. 차수별6/6,2/6,0/4,0/2·4회차 실제0개. 호출마다 새 v1 OBB/BASE-Y 슬롯·누락/교환,물리reset0. 초기 float차이≤2.98e-7·전환 controller보존·소스603/참조/모델SHA 보존. TopDown/HighAngle 원본12+합본6,5205frame·통계/grid/배치/HTML/CSV/26.8MiB ZIP 검증. 기존 V6 결과 선별 배치의 단일 사례 평가이며 새 정책 native 분포/인과 비교 아님. [결과·범위·영상·검증](../02_implementation/logs/2026-12-13_after_final_v1_sequential_evaluation.md).

2026-12-13 **Inspire-Sweep-After-Final-v1-Test-v2**는 v1의 보상을 유지하고 선반 +X 방향 ±15°로만 당긴다. 장애물 요청 상한은 5,000 iter부터 3,000 iter마다 2개씩 늘어 17,000 iter에 10개가 된다. [검증 기록](../02_implementation/logs/2026-12-13_after_final_v1_test_v2.md)

2026-12-12 **After-Final-v1-Test-v1**은 v1을 직접 상속한다. 장애물 접촉 −0.24, 변위 −3.0으로 두 가중치를 2배로 높이고 EEF 관측을 유지했다. [검증 기록](../02_implementation/logs/2026-12-12_after_final_v1_test_v1.md)

2026-12-12 **After-Final-v1-Test-v0**에서 Goal, Target, Obstacles만 로봇 BASE 기준으로 변경했다. Finger Poses, 손목 F/T와 이전 팔 상대 명령은 EEF 기준을 유지한다. [구현 및 검증](../02_implementation/logs/2026-12-12_after_final_v1_test_v0.md)

2026-12-12 **After-Final-v1**을 v0 자식으로 등록했다. 장애물은 0~10개를 요청하며 배치에 성공한 수만 사용한다. 지문 법선 Formation은 전진할 때만 최대 2배로 작용한다. 후퇴 가중치는 −200이다. [변경 및 검증](../02_implementation/logs/2026-12-12_after_final_v1.md)

2026-12-11 **After-Final-v0 (기존 GoalSpawn-v7) 독립 CFG 추가**: `envs/prof_final_goal_spawn_envs.py`,직접 ManagerBasedRLEnvCfg 구성. 사용자 지정4방향 배치·−X Hₓ<Sₓ/Y자유,12개 non-tip pad의 초기 visible-part OBB GT 중심 cos² 평균(weight0.85),장애물 force/displacement weight−0.12/−1.5(최초 V6 대비3배), V6-test-v2 LeakyReLU(.01) 인코더. 후속으로 장애물 슬롯을 BASE Y 오름차순·누락/인접 교환 각1%·유효 prefix/0 suffix로 변경했다. 기존 runtime·MDP 함수 재사용,공통 동작은 새 옵션에만 활성화. [계약](../02_implementation/environments/PROF_FINAL_GOAL_SPAWN_V7_ENVIRONMENT.md) · [실제2,048환경 학습 속도·native/CPU/실패 주입 검증](../02_implementation/logs/2026-12-11_goal_spawn_v7_implementation.md). 최종 학습 ID는 `Inspire-Sweep-After-Final-v0`,experiment는 `inspire_sweep_after_final_v0`이며 슬롯 초과는 작은 visible OBB 부피부터 제외한다. 최종GPU2048환경8회 평균7.52초/최대8.50초(권장7초 미달),회귀167개·native 검증 통과.

2026-12-11 **GoalSpawn-v6 인코더 실험 환경 추가**: v6 직접 자식 `-test-v1`은 장애물 MLP 없이 Flatten176+직접108=284D, `-test-v2`는 차원 유지·세 hidden ReLU→LeakyReLU(.01)다. 부모 설정·runtime·물리/보상 보존. model37100의 실제 native52장면에서 양쪽 encoder 소실을 재현하고 동일 가중치 활성화 개입으로52/52반응·gradient를 복원했다. CPU/CUDA80검사·native64환경·v2자동64episode reset·두 환경공식train.py각3iteration·학습후52/52피처/head반응·가중치/JIT검증통과. [계약·원인·최종 검증·한계](../02_implementation/logs/2026-12-11_goal_spawn_v6_encoder_tests.md).

2026-12-10 **Position 정책 밀기 중 간섭 다른 사례 녹화**: 기존 batch4/env25·slot13의 저장 Full/Position행0 제외 쌍을 추가 탐색 없이 선택. 중심150.808mm·보수적 형상 간격34.819mm, 대상65.315mm 이동 뒤0.50s 캔–손1.119N 접촉. 1s 캔 이동 Full0.0133/제외90.104mm. native실패2.24s 전1.98s까지 초점 비교·0.5배속과 TopDown/HighAngle 원본,9영상925frame/CSV/ZIP 검증. **이전 추가 Full replay에서 충돌→반복 대비 미확보인 단일 선별 사례**이며 인과/안정 회피 성능 근거 아님. 소스591·모델 보존. [배치·영상·구간·한계](../02_implementation/logs/2026-12-10_position_push_interference_recording.md).

2026-12-10 **Position 정책 Full/옆 물체 제외 단일 비교 녹화**: Relative-v3 model8700,선별batch4/env47·slot4의Position행0만0(유효2→1),실물유지. 기록Full 옆물체0.00143mm/0N 대 제외68.77593mm/2.87556N·1.54s 접촉,3초창·native물리실패없음. 목표도달성공자료아님. **추가쌍재실행에서대비일관재현안됨→안정적회피/관측제외인과효과증거로사용금지.** 저장pose TopDown/HighAngle원본4+합본2+비교/0.5배속,8영상900frame·CSV/ZIP·geometry동일·소스591/모델SHA보존검증. [영상·결과·재현한계](../02_implementation/logs/2026-12-10_position_policy_observation_avoidance_recording.md).

2026-12-10 **Position·OBB 부분 제거 인코더 재검증 완료**: 일부 장애물을 남긴28조합·행 압축/빈행·순서24개 포함53입력. 현재 V6 model37100은 입력/초기층 변화 후 마지막ReLU32개0으로출력차이0, V6model1000·GoalSpawnV2는변화. 이전 Position Holding900·Relative-v3_8700/v2.1_9700/IK4250 모두28/28부분제거 반응. 실제root점 좌표변환 공통fixture이며native성능/충돌회피입증아님. 실제클래스strict load·독립계산exact·모델SHA보존. [입력전후·수치·CSV·한계](../02_implementation/logs/2026-12-10_obstacle_encoder_partial_removal_audit.md).



2026-12-10 **우회 Case1 물병 OBB만 제외한 두 시점 녹화 완료**: 물리ID8 물병은 실제 활성·충돌·RGB에 유지하고 actor `obstacles` 176D의행2 valid+OBB11값만134step 모두0 처리, 다른 행 순서/입력과108D·접촉/F/T 유지. 기존 초기 관측·noise snapshot 복원, 원 관측 첫action exact·초기 손/제어 exact. 제거 후에도 큰 접근 곡선 유지·밀기 성공, 최종15.77mm·물병최대0.0815mm(기존14.56/5.95), 이탈97.83mm(기존97.97). 동일 pose Top Down/High Angle 각720×480·합본1440×544,25fps·각93frame. 독립 입력134step·영상279frame·소스591/참조15/정책SHA 검증. 단일 재실행이고 원 곡선을 물병 시각 회피의 인과 근거로 단정하지 않는다. [개입·영상·결과·검증](../02_implementation/logs/2026-12-10_v6_avoidance_case1_bottle_obb_removed.md).

2026-12-10 **기존 V6 장애물13,000회로 방향·거리·수량 3D 재집계**: 추가실행0. 사용자 지시에 따라45도8방위×거리3구간(<80/80–110/≥110mm)×장애물0–12개의312칸으로 넓혔다. 빈칸0,평균41.67/최소8/최대102회,20회 미만9칸은 마름모로 보존. 성공률/실패 포함 평균XY오차를3축+색으로 표현한 Times New Roman 3D PNG/PDF/SVG·회전/원형/단독수량/표본필터 가능한 독립HTML·CSV. 세부10도×10mm는평균3.06회로 비교용 보존. 원시SHA·조건별기존성공/평균/분산·독립312셀·HTML내장값 검증 통과. [구간·산출물·검증·한계](../02_implementation/logs/2026-12-10_v6_direction_distance_clutter_3d.md).

2026-12-10 **V6 물병 우회 접근 3개 배치 녹화 완료**: 선별 Sequential Ep3(원본 Ep5)의 첫 밀기 후 손/제어 상태를 재사용하고 다음 cracker box 접근 경로의 물병 위치 16개를 한 simulator에서 평가했다. 밀기 성공14개, 작은 물병 이동·우회 접근 조건6개 중3개 선택. 세 사례 최종오차14.56/14.47/12.25mm, 물병 최대이동5.95/0.25/0.25mm. 동일 물리 pose에서 Top Down+High Angle 원본6개/합본3개(각720×480·25fps), 갤러리·CSV·50Hz trace·25Hz pose·ZIP 저장. 학습 소스591개/정책 보존. 같은 손/대상/배경의 물병 위치 변형이며 사례1 약6mm 이동·사례3 손 여유 포함 직선 간섭 조건이므로 비접촉/인과 회피 성능으로 과장하지 않는다. [선정·조건·영상·검증·한계](../02_implementation/logs/2026-12-10_v6_obstacle_avoidance_recordings.md).

2026-12-10 **V6 좌우 교대 연속 호출12에피소드 평가·녹화 완료**: model37100,2/3/4회 각4개(기본6+반전6). 비격자 native 위치·종류/물성,4회 그룹은 대상4+보조1의 native 부분 집합·새 native 손. 후속 목표는 실제 대상 위치에서 상대 native 템플릿/기하 후보를 구현하며 호출 내 고정,좌우 교대·다른 target·5–15cm/경계/실제 다음 경로 검사. XY≤3cm 연속1초 또는 대상/손 정지3초(초기2초 guard),상한10초.36계획 중30실행·24성공,차수별 계획 성공률100/66.67/37.5/25%,전체 연속 성공3/12.4회차는 실제1건 성공14.41mm,표본 수에 주의. 최초 고정 목표12개와 실패 후보/초기화 문제 보존 후 커버리지 보완,최종12개 고정각1회. 합본12+원본24·CSV/50Hz trace/25Hz pose/배치PNG/SVG·ZIP. 독립 clock/범위/반전·물리/controller 보존·소스591개/정책·영상8,481프레임/CRC 검증 통과. [최종 표·조건·선정·보완 이력·산출물·한계](../02_implementation/logs/2026-12-10_v6_continuous_alternating_evaluation.md).

2026-12-10 **V6 신규 물체 4종 성공·실패 각1개 녹화 완료**: 직전52,000개 평가와 같은 model37100·정규화 형상/물성. 물체별 첫 배치의 접촉/이동 후보16개를 네 simulator에서 재실행해 성공4개·실패4개, Top Down+High Angle 합본8개/원본16개를 저장했다. 모든 선택 사례 native 접촉≥10step·대상 최대 XY 이동≥25mm, 실패 실제 이동29.83–94.60mm. 성공 오차0.34–1.38mm, 실패109.47–203.24mm. 초기 관측/관절 차이 모두0, 학습 코드/원 평가/정책 보존. [선정·실제 재실행 지표·영상·검증](../02_implementation/logs/2026-12-10_v6_unseen_success_failure_recordings.md).

2026-12-10 **V6 미학습4종×장애물0–12개 각1,000회 평가 완료**: 주전자·세정제·L자·일반 삼각 기둥의1.0높이를109.7516mm(기존8종 기준 높이 중앙값)로 맞추고0.9–1.5배·native 질량/마찰을 적용했다. model37100,원시60,000개 중52,000개 선택.367열 episode·559열 조건 통계·장애물312,000개·궤적약1,134만행,성공률/오차평균/분산3패널PNG/SVG/PDF·CSV·ZIP1.28GB. 균등13조건 통합 성공률은4종 순서54.80/47.58/61.13/35.94%.0–6개 학습 수량·7–12개 수량 일반화,실패 포함 오차·분산mm². 모든 cell1,000개·물성/높이·통계/궤적 독립 대조·소스591개/정책/과거자산 보존·archive CRC/전멤버SHA 검증 통과. 이전V0와 크기·수량 조건이 달라 정책만의 개선량으로 해석하지 않는다. [최종 결과·그림·CSV·검증·범위](../02_implementation/logs/2026-12-10_v6_unseen_obstacle_count_evaluation.md).

2026-12-10 **V6 장애물0–12개 각1,000회 수집·성공 큰 이동13장면 녹화 완료**: model37100,15,000개 정책 수행 중 실제 수 적합13,000개 선택. 국소 밀도/방향/거리 강제 없이 native 배치·핸드 규칙 보존.0–6개 학습 범위·7–12개 수량 확장.298열 episode·78,000행 장애물·약392만행 장애물 궤적,452열 조건 통계·CSV/그림/ZIP. 전체 독립 수치/궤적/소스591개/정책/hash 대조 통과. 시스템/네트워크 중단 후 완료분을 보존해 재개했고 수집 완료 뒤에만 녹화했다. 한 추가 simulator 실행으로13장면 모두 재실행 성공, 원본26개+두 시점13개(시점별720×480·25fps·10.04초), 관측/관절 초기 exact. 녹화 사례는 한 배치의 큰 이동 성공 후보에서 선정하며 실제 replay 지표를 별도 저장한다. [최종 결과·산출물·검증·선별 및 일반화 한계](../02_implementation/logs/2026-12-10_v6_obstacle_count_evaluation.md).

2026-12-10 **당기기 손목 회전·간섭 실패 사진8장 확보**: 최신V6 model37100·native seed28001 원래1,000장면 재현, 초기 joint/관측exact. 로봇 방향±30도 실패96개에서 접촉/가시성 기준4개 선정, 초기4장+실제접촉4장(1600×1200). env634는 wrist2 직접접촉15.09N·속도 -0.04779rad/s, 다른3개는 손가락 접촉. 인과관계 확정 아님.708열50Hz CSV·원시state/contact·ZIP, 소스591개/정책hash 보존. [선별·사진·접촉·검증·한계](../02_implementation/logs/2026-12-10_pull_wrist2_failure_photographs.md).

2026-12-10 **v0/v6 36방위×1cm 거리 자연 샘플 평가 완료**: native 각10,000개와 cross4,000개, 총24,000결과(기존 v0 hash 동일4,000개 재사용). 동일4,000장면 성공률 v0 70.675% 대 v6 81.725%, 평균오차2.7841 대2.1647cm로 model37100 선택. 중앙반경10cm/전체·성공률/평균/중앙오차/표본 수 원형 PNG/SVG/PDF, 261열 개별CSV·1,198,432행 궤적·정의·ZIP 보존. 강제방향/거리 샘플링 없음·빈 칸 결측. 초기입력4쌍exact·집계/원본/체크포인트/core348파일 hash·그림 검증 통과. [범위·결과·산출물·검증·형상군집 한계](../02_implementation/logs/2026-12-10_prof_final_direction_distance_heatmaps.md).

2026-12-09 **장애물 변위 표/그림 단위·집계 정정 완료**: 사용자 표18.4343은9+ 평균mm가 아니라 전체최대cm였다. 실제 전체최대184.3429mm, 에피소드별최대변위 평균11.1163mm. 기존 그림1.1116cm 계산은 맞음. `plot_obstacle_counts.py --extended --millimeters`로0–8/9+·성공률/오차IQR 유지한mm PNG/SVG/PDF와 정정CSV 저장. 원시6개peak배열과summary/CSV 독립대조·hash보존·렌더/문서검증통과. [정정 표·그림·정의·검증](../02_implementation/logs/2026-12-07_prof_final_v0_obstacle_band_evaluation.md#2026-12-09-정정-표의-최대값평균-및-cmmm-혼동).

2026-12-09 **15cm Sweeping·Pull 추가 녹화 완료**: 유형별30개 native 조건부 장면을 Final-v0 model12850/V6 model17200 각각 실행. 총120에피소드·240개 raw high/top 영상, 성공·실패 보존. Goal은 후처리 없이 USD 장면 내3cm 원/수직 마커. 격자·성공 선별 없음. [조건·결과·검증](../02_implementation/logs/2026-12-09_sweep15_pull_recordings.md).

2026-12-08 **좌우 벌리기→뒤 물체 노출→연속 밀기 완료**: 사용자 추가 설명을 반영해 원래 학습 스폰 배치에서2/3/4회 각3개를 다시 고정했다. LEFT↔RIGHT 바깥 벌리기와 뒤 물체 가시성 증가/앞 물체 반사실 검사를 요구하고, 같은 물체 같은 방향 연속2회도 허용한다. 정책 성공 기준 장면 교체 없음. 전체 성공 Final 0/9 대 V6 0/9, 단계 9/27 대 12/27. 선택 goalspawn_v6. 물리reset0·9쌍 입력exact, 가림 해소 실패도 보존. 이전 임의방향 실험은 현재 요구를 충족하지 않은 기록이다. [시나리오·가림 검증·영상·결과·한계](../02_implementation/logs/2026-12-08_reveal_alternating_continuous_push.md).


2026-12-08 **학습 스폰 배치 연속 밀기 재평가 완료**: 사용자 정정에 따라 이전 격자 시연을 대체했다. 원래 GoalSpawn-v6 reset 후보18개 중 물체 수/가시성/경로 조건으로9개를 정책 실행 전 고정하고, 물체·손 배치를 변경하지 않은 채2/3/4회 각3개를 두 최신 체크포인트로 비교·녹화했다. 전체 성공 Final-v0 0/9 대 V6 0/9, 단계 성공 6/27 대 11/27, 선택 goalspawn_v6. 실패·미실행 포함, 단계간 물리reset0. V6 native 배치 기준 비교이며 Final 고유 reset 분포 성능으로 해석하지 않는다. 기존 영상 링크도 새 결과로 연결했다. [새 결과·규칙·보존·검증·한계](../02_implementation/logs/2026-12-08_native_training_continuous_push.md).

2026-12-08 **정지 실패 관측 갱신 재호출 평가 완료**:Final-v0 model12850·seed1711 native1,000개 재현.정지 실패161개에10초 시점 고정목표/물리·제어 유지 후 추가10초.기존관측/노이즈만/현재배치 관측 성공2/2/6개;갱신 시 손1cm139개·타겟1cm35개,평균오차4.685→5.039cm.첨부4개는모두실패.A는추가3.07cm방향편차,B/C/D는타겟0.18–0.26mm.현재관측한번갱신은손동작을재개해도안정복구로이어지지않음.원자료·목표·소스/정책보존,초기/기구학/입력exact·접촉ulp별도기록. [실험·그림·표·한계](../02_implementation/logs/2026-12-08_stalled_policy_observation_recall.md).

2026-12-08 **고정9개 연속 밀기 평가·녹화 완료**:2/3/4회 각3개,Final-v0 model12850 대 GoalSpawn-v6 model17200.전체 연속 성공 3/9 대 5/9,단계 성공 16/27 대 18/27.선택 goalspawn_v6.실패/미실행 포함,배치 선별 없음.9쌍 초기물리/관측exact,reset0·소스/정책hash보존.선택9영상+횟수별모음과CSV/재생페이지 제공. [평가·영상·구조·한계](../02_implementation/logs/2026-12-08_continuous_multi_push_recordings.md).

2026-12-08 **Final-v0 미학습 물체별 궤적 비교 완료**: 기존 직선 삼각 포함4,000개 분해. 실패·순변위3cm 미만 주전자356/세정제31/L58/삼각45(각1,000개), 주전자 절대 종잔차평균3.48cm, L 수직편차평균1.85cm. 각 원래P90 근처709/892/547/812를 선정하고 중앙/오차1cm 성공 사례도 별도 저장. 같은seed 네1,000clone 재계측 성공447/728/595/623원본일치, 초기물리/관측 및12사례 기존 손·대상5Hz경로 차이0. 장애물50Hz실측 추가, 대상 실제메시 상면 투영으로2×2 PNG/SVG/PDF. 원자료/소스590/정책hash보존·독립통계/설정검증통과. 배치가 다른 목적선정 사례이며 형상만의 인과효과/접촉원인은 미입증. [그림·통계·검증·한계](../02_implementation/logs/2026-12-08_prof_final_v0_shape_trajectory_cases.md).

2026-12-08 **Final-v0 방향 편차 실패 4개 궤적 완료**: 기존 native4,000개 실패 중 seed1711 env893/791/103/286 선택. 목표 방향 진행량은 필요량의 약88–114%, 종방향 잔차 절댓값1cm 이하이나 수직 편차3.61–7.64cm로 timeout 실패. 기존 기록에 없던 장애물 경로는 동일 native1,000clone 재실행에서50Hz 실측. 초기 물리/관측 및 기존 손·대상5Hz 경로 차이0, 원자료/체크포인트/활성590파일hash 보존. 배치·OBB·손EEF·대상·장애물·3cm목표·수직편차 2×2 PNG/SVG/PDF와CSV 저장. 목적 선택 사례로 발생 비율/보상 인과 추론은 불가. [그림·통계·재현·검증](../02_implementation/logs/2026-12-08_prof_final_v0_lateral_failure_trajectories.md).

2026-12-08 **Final-v0 중앙 시작 8방위 분석 완료**: 기존 model12850 native4,000개 중 초기 실제 OBB 중심 shelf XY 반경10cm 이하1,234개. N=−X안쪽/E=+Y/S=+X로봇/W=−Y, 목표 ray를±22.5도씩8등분, 방향별148–165개. 전체1,082/1,234=87.6823%; 남쪽105/158=66.4557%·오차평균2.7472cm·중앙2.2845·P90 5.3542로 가장 불리. NE97.2973%,E96.1039%. 실패 포함 전체 오차, 표/원형 성공률·중앙값/IQR PNG/SVG·원자료 명세 저장. 독립 구간/통계/원자료·모델hash 검증 통과. 새 시뮬레이션·통제된 방향만 변경 실험은 아니다. [표·그림·정의·검증](../02_implementation/logs/2026-12-08_prof_final_v0_center_direction_accuracy.md).

2026-12-08 **미학습 삼각 기둥 직선형으로 교체·평가/영상 재생성 완료**: 비틀림45도/24조각→비틀림0/단일convexHull(6정점8삼각형). 반지름/높이·정규화·배율·물성·정책/보상/종료 유지. 같은 seed8914의 삼각1,000개 재평가 성공623=62.3%, XY 평균2.7129cm·중앙값2.2242·분산3.9663cm²·P90 5.3959cm. 다른3종3,000개는 원본hash 보존해 재사용, 새전체2,393/4,000=59.825%·평균2.9421cm. seed8217 각5개20환경 영상은 전체재실행, high/top 각200초·5,000프레임·텍스트없음. 통계/메시/물성/설정/소스590·모델·기존데이터/영상 보존 및 전체디코드 검증 통과. [최신 데이터·영상·검증](../02_implementation/logs/2026-12-08_prof_final_v0_straight_triangle_update.md).

2026-12-08 **미학습 물체 20환경 녹화 완료**: Final-v0 model12850·앞선 평가의 동일 메시/물성/크기, 주전자/세정제/L자/비틀린 삼각 각5개 새 장면(seed8217), 성공선별 없음. 한 시뮬레이터에서20환경 병렬 정책 실행 후 raw high/top 각각200초·1280×720·25fps·5,000프레임, 텍스트/합성없음. 종류별50초 순서. native 조기종료17번26step·20번68step은 종료자세 유지. 전체 디코드·궤적/순서·샘플 화면·소스590/모델/자산hash 검증 통과. [영상·시간표·검증](../02_implementation/logs/2026-12-08_prof_final_v0_unseen_shapes_recordings.md).

2026-12-08 **Final-v0 미학습 세로형 4종 평가 완료**: model12850 유지, 주전자/세정제/L자/비틀린 삼각 기둥 각1,000환경 총4,000개 첫 에피소드. 타겟만 교체, 기존 크기 정규화+배율0.9–1.5·질량/마찰·장애물0–6·정책/관측/제어/보상/종료 유지. 성공447/728/595/326, 전체2,096/4,000=52.4%, 전체 XY 평균3.4457cm·중앙값2.5965·분산6.5697cm²·P90 7.5759cm. 성공만/timeout만 및 장애물 전도·peak 변위도 저장. 원자료·독립 통계/좌표/물성/설정 대조·소스590/모델hash 보존 검증 통과. NVIDIA는 실제 메시 convex decomposition이며 기존 YCB 대용체와의 충돌 차이도 포함한다. [결과·정의·산출물·검증](../02_implementation/logs/2026-12-08_prof_final_v0_unseen_shapes_evaluation.md).

2026-12-08 **장애물 이동 P90 근처 30장면 녹화 완료**: 같은Final-v0 model12850, 실제0–8/9+각3장면. 기존6,000개의그룹P90기준으로재현된실제이동량을확인해선정. 독립high/top MP4각300초·1280×720·25fps·텍스트없음, 그룹당30초/클립10초. 0개는일반사례,9+실제9/10/9. 30개모두10초실행,초기물리해시/관측exact·P90선정/전체디코드·소스590/모델hash보존검증. 접촉후이동량은원래와완전동일하지않으며CSV에양쪽값기록. [영상·선정정의·실제값·검증](../02_implementation/logs/2026-12-08_prof_final_v0_obstacle_p90_recordings.md).

2026-12-08 **장애물 plot 9+/IQR/변위 추가 완료**: x축0–8,9+로6,000개 재집계. 성공률+평균XY오차+Q1–Q3음영+에피소드별 최대장애물XY변위의 평균. 0장애물 변위null,9+는실제9–12개1,000회. `plot_obstacle_counts.py --extended`, PNG/CSV/metadata 저장·직접시각확인·원본hash/사분위/peak대조 통과. [최종 그림·정의·수치](../02_implementation/logs/2026-12-07_prof_final_v0_obstacle_band_evaluation.md#최종-후속-9-통합iqr장애물-최대-변위-평균).

2026-12-08 **장애물 plot 실제 정수축 완료**: 기존6,000개 CSV `obstacles`로0–12개별 재집계·이중y축 PNG/집계CSV 저장. 11개n27·12개n1로 희소하며13–16개 없음. `plot_obstacle_counts.py --actual-counts`; 기존 구간그림보존. [정수축 그림·표본 수·검증](../02_implementation/logs/2026-12-07_prof_final_v0_obstacle_band_evaluation.md#최종-후속-실제-정수-개수별-재집계).

2026-12-08 **장애물 plot 최종 형식 변경**: 사용자 요청으로 `plt.plot`+`twinx` 통합 PNG1개. 왼쪽성공률 청록실선/원, 오른쪽평균 XY오차 주황점선/사각형. 같은6,000개·제목없음·Times New Roman·300dpi, 이전 막대파일보존. 데이터/선값/hash 대조 및 시각확인. [통합 그림·코드·검증](../02_implementation/logs/2026-12-07_prof_final_v0_obstacle_band_evaluation.md#최종-후속-이중-y축-선-그래프).

2026-12-08 **Final-v0 장애물 수별 plot 완료**: 기존6구간×1,000개 평가로 성공률/전체 평균 XY 오차 독립 PNG2개, x축0/1–2/3–4/5–6/7–8/9–16. 제목없이 축만·Times New Roman·300dpi. CSV/selected/summary 대조 및 원본hash 보존, 두 그림 시각 확인. 마지막 구간 실제9–12개이며 직전 녹화60장면 통계가 아님. [그림·재현·검증](../02_implementation/logs/2026-12-07_prof_final_v0_obstacle_band_evaluation.md#2026-12-08-후속-장애물-수별-성공률평균-xy-오차-그림).

2026-12-08 **Final-v0 장애물 수별 영상 완료**: 같은 model12850, 0/1–2/3–4/5–6/7–8/9–16 각10장면, 실제 마지막은9개10장면(강제스폰X). 병렬 정책 궤적60개를 기존 high/top 카메라로 재생하여 독립 MP4 각600초·1280×720·25fps, 텍스트/합성없음. 각 구간100초, 클립10초. 조기실패5개는 종료상태 유지. 두 영상15,000프레임 전체 디코드·순서·소스590/모델hash 보존·샘플 동작 확인. [영상·CSV·검증·한계](../02_implementation/logs/2026-12-08_prof_final_v0_obstacle_count_recordings.md).

2026-12-08 **4,000개 XY scatter 독립 이미지 후속 완료**: 제목/설명 제거·축/눈금/r=3cm만 유지, 실제 Times New Roman(times.ttf, fallback없음). 확대±8cm와 전체±70cm를 각각1950×1950·300dpi PNG로 저장. 원래4,000개/alpha.18/원본보존, 두 이미지 시각확인. [독립 파일·코드·검증](../02_implementation/logs/2026-12-08_prof_final_v0_4000_final_xy_scatter.md#후속-제목-제거times-new-roman독립-이미지).

2026-12-08 **Final-v0 기존4,000개 최종 XY scatter 완료**: model12850 원래 무필터 자료, 목표를 원점으로 옮긴 선반 XY(cm), r=3cm 원. 전체4,000점 alpha=.18·다운샘플링없음, 좌측±8cm 3,961점·우측±70cm에전체와이상치39점표시. 원시hash·유일키·거리대조·PNG 시각확인, 재평가·원본수정없음. [그림·코드·정의](../02_implementation/logs/2026-12-08_prof_final_v0_4000_final_xy_scatter.md).

2026-12-07 **Final-v0 장애물 개수별 평가 완료**: 같은 model12850, 실제 0/1–2/3–4/5–6/7–8/9–16 구간별1,000개(선정6,000개·원시6,768개). 성공854/796/831/812/725/676, 평균 XY1.7744/2.1260/1.8972/2.0065/2.3272/2.6333cm. 장애물 전도 실패0/0/2/9/11/13회. 9–16은 실제9개782/10개190/11개27/12개1회이며13–16개없음. 안전 간격·물체 크기 유지, 강제스폰X; 부족 장면은 제외 수를 기록하고 새 물체 pool로 보충, 초기 개수와 ID만으로 선정. 7+는 평가 전용16-slot best-effort 원형배치·17-source observer 확장, 정책입력16슬롯·native보상/관측/제어/종료 보존. Python590·모델hash·cfg대조·원시선정·좌표·독립통계검증 통과. [수치·단위·계측·원시자료·한계](../02_implementation/logs/2026-12-07_prof_final_v0_obstacle_band_evaluation.md).

2026-12-07 **Final-v0 무필터 4,000개 평가 완료**: 최신 model12850, native Final-v0/full sensor/deterministic inference, 4seed×1,000 첫 에피소드. 위치·방향·결과 조건 없이 전체 성공3,223/4,000=80.575%, 최종 XY 평균2.0295cm·중앙값1.4784cm·모집단 분산4.6825cm²·P90 4.1572cm. timeout3,885·조기종료115개를 모두 기본 통계에 포함. timeout만의 보충 평균1.8998cm. 최댓값67.134cm는 fall/tilt 조기종료이며 제외하지 않음. 전부 종료 전 좌표 대조·통계 독립 재계산 통과, Python590개·체크포인트 hash 보존. [정의·수치·원시 결과·검증](../02_implementation/logs/2026-12-07_prof_final_v0_4000_episode_evaluation.md).

2026-12-07 **Final-v0 두 물체 연속 영상2개 완료**:최신model12850·native ProfFinalEnv 기반.기존6물체랜덤종류고정XY/2타겟(8.4/9.391cm)과5×2그리드/원통5개/2타겟(각9cm),seed42.네단계모두성공:기존2.68/2.08cm,그리드1.20/1.89cm.각물리reset0·전환1회bufferexact,actions/observations/rewards·Python590파일·모델보존.최종사선+상단영상6.72/6.64초(처음2초/끝1초정지포함).그리드는Final학습거리5–10cm에맞춰축소,등록환경·기존도구수정/재학습없음. [영상·구성·검증](../02_implementation/logs/2026-12-07_prof_final_v0_two_object_recordings.md).

2026-12-07 **v5 model10100 → native Revision IK-v3-1 평가 완료**:2seed×256=512개,기존Revision14900과초기물리hash/저장tensor/관측exact.전체timeout496·평균2.5876cm·P90 4.5638cm.중앙반경10cm시작148개중timeout141(성공105/실패36),평균2.2316·중앙값2.0484·분산1.7721cm²·P90 4.0288cm.기존Revision의중앙timeout139개평균1.8057cm,양쪽공통timeout137개평균Revision1.7399/v5 2.2178cm.패키지590파일보존,환경/정책/학습로그수정·재학습없음. [실행·수치·검증](../02_implementation/logs/2026-12-07_v5_checkpoint_on_revision_timeout_error.md).

2026-12-07 **v5 중앙 시작 실패6개 영상 완료**: model10100·초기 중앙 반경10cm 이하,6종·횡오차/부족전진/과진행/목표진입후이탈을 선정.512clone×2seed에서 초기snapshot/관측exact·Python590개보존,녹화도6개전부실패(최종7.41/3.91/4.36/5.81/3.36/3.77cm). 사선+상단1920×648/25fps,모음78.24초·개별13.04초. 환경/정책/학습로그 변경없음. [영상·개별목록·검증](../02_implementation/logs/2026-12-07_goal_spawn_v5_central_failure_recording.md).

2026-12-07 **v5/v6 학습·교차 평가 완료**: 제공 v6 event2092까지, 동일1893–2092구간 v5/v6 성공49.47/40.37%, 최종4.03/4.96cm. 양쪽model2000을2스폰×512개(총2048)에 교차 적용하고 스폰별 초기 물리/관측tensor exact·Python590파일 보존을 확인했다. v6스폰에서 v5→v6정책 성공248→209, 횡오차실패115→55, 정상10초·실패·순이동3cm미만36→135(후자는 최대변위도전부3cm미만). 더 가파른 지수보다 부족전진/저이동·제동 보상 충돌을 우선 검토한다. v6상당p8은 기존 정확성공/큰옆오차 양의보상29.9/79.9%감소, p16은 양쪽추가삭감. 각도·완화·스폰이 함께 바뀐 중간1seed 결과라 각도 단독 인과/최종수렴은 미검증. 환경변경·재학습 없음. [수치·그래프·실행·검증](../02_implementation/logs/2026-12-07_goal_spawn_v5_v6_training_comparison.md).

2026-12-07 **v5 실제 이동 각도 보상 대체 감사**: 같은model10100을 world t-1/t 변위로 추가1,024개 계측. 초기/모델hash·설정·Python590파일 보존, 종료라벨은기존과99개달라이번결과로재분류(664성공,개선효과아님). 정확≤1cm150개/진입후실패81개/큰옆오차57개에서 이동각도(t-1목표)·완화없음의양의보상변화 -1.49/-10.29/-0.02%. 반대힘·전진·감속68step 보상유지율은힘완화79.20%,이동무완화78.88%(힘무완화22.66%). 제동보전+근거리구분후보이나큰오차개선근거아님. scalar1,024검증·모델/환경변경/재학습없음. [수식·비교·사례·재현성한계](../02_implementation/logs/2026-12-07_goal_spawn_v5_movement_angle_audit.md).

2026-12-07 **v5 근거리 각도 완화 효과 분리**: 기존1,024개 계측 경로에서 fade없는 보상만 재계산. 정확≤1cm140개/진입후실패90개/오차>5cm124개의 추가보상 +0.92/+1.15/+0.11(양의Sweep9.4/18.2/4.0%). 3cm안쪽은정확+0.75/진입실패+0.64,3–6cm는+0.17/+0.51. 정확의안쪽추가71.2%감속중;진입실패42.6%는빠른비정렬·감속없음에도지급. 진입후실패90개전부Sweep순보상음수이나평균-1.92→-1.40으로부정적평가27%완화. 제동지원존재·거리만의완화위험을구분,인과정확도/재학습은미실행. [정의·민감도·그림·검증](../02_implementation/logs/2026-12-07_goal_spawn_v5_near_angle_relaxation.md).

2026-12-07 **v5 힘 각도 보상 감사 완료**: model10100/원래2seed·1,024episode를 0.02초 힘·보상 계측으로 재실행, 모든 episode 결과 exact 일치·Python590파일 hash 보존. 정확≤1cm140개와 큰 옆오차>5cm65개 비교에서 각도 적용 후 보상 유지율96.53/63.12%, 먼≥6cm91.60/64.15%. 계산/센서 invalid 누락은 관측하지 않음. 선형cosine은45도에도70.7%를 남기는 설계 특성; 큰 옆오차65개는 모두3cm미진입·양의보상88.4%가≥6cm여서 근거리 완화가 주된 설명은 아님. 실제지급/독립수식/gate검증·기존CPU33통과, 변경·재학습은 미실행. [수식·정량·사례·한계](../02_implementation/logs/2026-12-07_goal_spawn_v5_force_angle_audit.md).

2026-12-07 **v5 부정확한 밀기 오차 분석**: 원래1,024회 중 정상10초/순이동≥3cm977개 비교. 손이 목표 쪽이면 평균오차4.36cm/5cm초과34.5%,반대편2.36cm/6.1%;목표쪽+12.5–15cm는6.37cm/66.7%(n30). 첫3cm방향오차<10도 성공91.4%,≥45도3.1%. 실패329개 중옆오차우세201(61.1%),5cm초과124개 중118개는3cm미진입. 초기위치/거리 관련성은2seed·방향거리대조/회귀에서도 유지되나 인과개입/개선학습은 미실행. [정의·상황·그림·검증](../02_implementation/logs/2026-12-07_goal_spawn_v5_precision_error_analysis.md).

2026-12-07 **v5 순이동3cm 미만 실패17개 영상 완료**: 원래17개 모두 제공(3개 기존Pull원본 재사용+14개 신규5batch). 같은model10100/초기물리hash·관측 exact, 실제녹화 조건유지13개/성공전환2개/실패지만3cm이상2개를 구분. 전체3분41.68초·조건유지13개2분49.52초, 처음2초/끝1초 정지화면 포함. Python590파일/모델hash 보존. [영상·조건차이·검증](../02_implementation/logs/2026-12-07_goal_spawn_v5_low_motion_recording.md).

2026-12-07 **v5 실패 중 순이동3cm 미만 집계**: model10100 원래 평가1,024개에서 실패AND초기/최종 추적OBB XY변위<3cm는17개,전체1.66%·실패375개 중4.53%. 16개는도중 최대변위도3cm미만,1개는움직였다귀환. 접촉 인식 없음은1개이므로 ‘시도 없음’과 동일시하지 않는다. [정의·seed별 결과·17개CSV](../02_implementation/logs/2026-12-07_goal_spawn_v5_failure_analysis.md#후속--실패-중-초기최종-순이동-거리-3cm-미만).

2026-12-07 **GoalSpawn-v5 Pull24개 녹화 완료**: 지정 model10100,6시±15도·8종×3크기/시작 위치. 원래2seed/512clone 재현,9batch 초기 물리/관측 exact·Python590파일/모델hash 보존. 사선+상단1920×648/25fps, 전체3분52.28초·종류별8모음·개별24개. 실제 성공4/실패20, 참조평가와22/24일치(녹화 실제결과 자막 사용). [영상·선정·검증](../02_implementation/logs/2026-12-07_goal_spawn_v5_pull_recording.md).

2026-12-07 **v6 6항목 동작 점검 완료**: 물성/크기·손 자세/조인트·EEF OSC/손6D 위치제어·가시 OBB/노이즈·장애물 mask·접촉/각도/근거리 보상을 실제64환경/16step과CPU87개로 확인했다. 환경 Python590개 hash 유지. 물성/크기는 startup 후 고정, 인증 손 자세 풀 재사용, 시각은 초기 snapshot/현재EEF 변환, 가시성은 초기 정면 XY 근사라는 적용 범위를 구분한다. [세부 계약·실측·한계](../02_implementation/logs/2026-12-07_goal_spawn_v6_contract_audit.md).

2026-12-07 **v6 목표 경계 완화 실제 반영 완료**: G의 추가 Y 여유4cm 제거, 목표 외접원만 선반 내부. 시작 S Y±35cm·거리5–15cm·기타 보존. CPU72·GPU128환경/520step/128자동episode·전체계약/부모 보존 통과. 공식2,048환경12회 평균7.7125초/최대8.32초로 전 반복10초 미만, 직전 평균7.7417초와 유사. 현재 v6 초기 top-down 원본30장+HTML 규칙 오버레이30장 저장,8종/내부20·외부10. [사진](../../../outputs/prof_final_goal_spawn_v6_goal_boundary/gallery/index.html) · [갱신 HTML](../../../outputs/visualizations/goal-spawn-v6-rules.html) · [근거·명령·한계](../02_implementation/logs/2026-12-07_goal_spawn_v6_goal_boundary.md).

2026-12-07 **GoalSpawn-v6 스폰 규칙 HTML 추가**: 이전 Revision의4단계 UI를 참고해 실제 v6 reset128개/8종을 S → G → 손 → 장애물 순서로 표시한다. S Y ±35cm 고정/G 기존 Y 유지, 외접원과 손 전체3mm, 장애물 내부0.5r·경계r을 구분했다. 요청371개 전부 배치·G가 시작 Y를 넘는10개·브라우저128표본/4단계 확인. 환경 Python590개와 이전 HTML hash 보존. [HTML](../../../outputs/visualizations/goal-spawn-v6-rules.html) · [근거·검증](../02_implementation/logs/2026-12-07_goal_spawn_v6_spawn_rules_html.md).

2026-12-07 **GoalSpawn-v6 실제 구현·검증 완료**: v5 직접 상속, X 외접원·S Y±35cm 고정/G 기존 범위·방향 완화3→1cm·각도8제곱. 공식2,048환경/36step/8epoch·4minibatch/12회 평균7.742초·최대8.19초로 필수10초 미만, 권장7초 미만은 미달. v6 전용 GPU aggregate pair 버퍼만4M으로 줄였고 원래 버퍼와 최종 Actor/Critic tensor exact 동일. 기존 코드 AST·v5/wo 환경 보존, 실제128환경 reset/520step·자동128episode/seed·부분reset 및 최종기본값16step 재검증. Actor/Critic·양쪽 encoder 갱신·유한 loss 확인. [환경 계약](../02_implementation/environments/PROF_FINAL_GOAL_SPAWN_V6_ENVIRONMENT.md) · [근거·명령·한계](../02_implementation/logs/2026-12-07_goal_spawn_v6_implementation.md) · [실제 reset 미리보기](../../../outputs/prof_final_goal_spawn_v6_validation/native-reset-preview.html).

2026-12-07 **GoalSpawn-v6 구현 전 계획 이력**: v5 부모 보존, X 별도 여유 제거/외접원 선반 내부, **시작 S 중심 Y만 ±35cm 고정(손 진입 공간), 목표 G는 기존 Y 범위 유지**, 방향 완화6→3cm를3→1cm로 변경(사용자 후속 정정), 각도 clipped cosine 8제곱을 제안했다. 아래 자료는 당시 계획이며 현재 구현은 위 계약/로그를 따른다. [개발 명세](2026-12-07_GOAL_SPAWN_V6_SPEC.md) · [계획 HTML](../../../outputs/visualizations/spawn-v6-plan/index.html) · [그래프](../../../outputs/visualizations/spawn-v6-plan/sweeping-angle-coefficients.png) · [계획 기록](../02_implementation/logs/2026-12-07_goal_spawn_v6_plan.md).

2026-12-07 **GoalSpawn-v5 단일 실행 실패 분석**: 지정 model10100, 네이티브 무작위 초기화·2 seed·1,024episode에서 649성공(63.4%). 초기 손이 목표 반대편이면72.6%, 목표 방향 쪽이면34.4%; Pull ±15도23.8%. 실패375개 중 이동 후 미도달245, 목표 진입 후 이탈90, 물리 실패30, 거의 이동하지 못함/접촉 인식 없음10. TensorBoard 약4cm는 시간 평균 거리이며 최종 거리와 다르다. 기반588파일·모델hash 보존, 환경/보상 수정 없음. [정의·통계·그림·검증](../02_implementation/logs/2026-12-07_goal_spawn_v5_failure_analysis.md).

2026-12-07 **격자 외곽을 전체 허용 영역과 일치**: 기본5×2를 원통0.9의 native root 영역 X ±12.4cm/Y ±42.4cm 전체에 균등 분할한다. 전체 좌우84.8cm×앞뒤24.8cm, 셀16.96cm×12.4cm. 물체 셀과우/좌/우 순서는 유지하되 한 칸이15cm를 넘으므로 각14.5cm 이동한다. CPU17검사·실제10step 초기화/영상/경계 일치 검사 통과. 전체3단계 정책 성능은 재평가하지 않았다. [변경·초기 배치·검증](../02_implementation/logs/2026-12-07_grid_full_workspace.md).

2026-12-07 **요청 그림형5×2 배치 반영**: 기본5물체,격자 X ±12cm/Y ±22.5cm.1번 앞줄c3→c4 우9cm,2번 앞줄c2→왼쪽 끝 셀 내부14.5cm,3번 뒷줄c1→c2 우9cm. 시작/목표와 이동거리 모두 학습 범위 통과. CPU17검사·GPU3단계 녹화 완료(reset0회):1번 성공2.48cm,2/3번 timeout5.10/9.96cm. [배치·좌표·영상·한계](../02_implementation/logs/2026-12-07_grid_requested_diagram.md).

2026-12-07 **격자를 v5 학습 workspace에 맞춤**: 기본2행×5열,X ±12cm/Y ±35cm, 이동7–9cm로 변경했다. 실제 cooked 형상/yaw와 edge2cm+학습 inset2cm를 반영해 격자 전체 및 단계 목표를 검사한다. 원통0.9 허용 root X ±12.4cm/Y ±42.4cm. CPU16검사와 GPU3단계 완료: 앞2개 성공(최종0.70/1.62cm),3번은8.35cm 남아10초 timeout. 기존 손 시작은 유지했다. [변경·검증·영상](../02_implementation/logs/2026-12-07_grid_training_workspace.md).

2026-12-07 **격자 시연 정지 전환 거리 제한**: 정지 전환은 목표 거리 **5cm 미만 AND 선/각속도 제한을 연속3초** 유지할 때만 허용한다. 거리/속도 이탈 시 타이머를 초기화한다. 목표3cm 진입+1초와10초 timeout은 유지한다. 기본 JSON에 `stationary_radius_m: 0.05` 추가, CPU14검사 통과. [수정·재녹화 결과](../02_implementation/logs/2026-12-07_grid_sequence_near_rest.md).

2026-12-07 **?? ?? ????? ???**: `scripts/play_grid_sequence.py`? JSON??1?17??/??5??, ????XY???+??, ?? ?? ?????? ??? ????. native GoalSpawn-v5 ????? model10100 ??. ??13?????5??50step/4?? reset0? ??. ?? ?? ??? ?2?? ?? ?3? ?? ???? ?? ????? ?? ??. [???/??/???](../02_implementation/logs/2026-12-07_grid_sequence_player.md).

2026-12-06 **GoalSpawn-v5/wo reset 속도 개선**: 공식 `train.py` 2,048환경 베이스 평균33.21→7.70초/iter, 최종12회 모두10초 미만(최대8.31초). woFT/woTactile/woFT-Tactile도 각각3회 평균7.58/7.61/7.23초, 전부10초 미만. 손 IK/자가충돌 후보 탐색 병목을 로봇 자세 공유 은행·현재 장면별 재검사·S/G 재추첨으로 줄였다. CPU76검사와 GPU128장면·실패40회 주입 통과. Linux/장기 수렴은 미검증. [개발 로그](../02_implementation/logs/2026-12-06_prof_final_goal_spawn_v5.md#후속--v5-초기화-병목-및-학습-반복-시간-개선).

2026-12-06 **GoalSpawn-v5/wo 배치 예외 최종 감사**: 목표점 경계 float32 오차에 따른 추가 RuntimeError를 재현하고 실패 행 재추첨으로 수정했다. CPU74검사·실제4,608reset·목표/핸드/장애물/가림40회 및 IK16회 실패 주입·520step/512episode 자동 reset 통과. 과거 유한 예산 예외는 v5에서 호출되지 않음을 trap으로 확인. [범위·검증·최신 누적5파일 ZIP](../02_implementation/logs/2026-12-06_prof_final_goal_spawn_v5.md#후속--배치-실패-예외-경로-최종-감사).

2026-12-06 **GoalSpawn-v5 타겟 가림 reset 중단 수정**: 기본/wo 공통 sampler에 실제 정면 가시성 검사를 추가하고 최종 snapshot 누락은 실패 행만 재배치한다. 기존 동작을 되살린 GPU2048/seed42에서 사용자와 같은env170 실패를 재현했다. [원인·수정·최종 검증](../02_implementation/logs/2026-12-06_prof_final_goal_spawn_v5.md#후속--타겟-가림에-따른-초기-reset-중단-수정). Revision14900 실패 회고는 사용자 요청으로 중단한 상태이며 기존512episode 자료까지만 확인했다.

2026-12-06 **GoalSpawn-v5 센서 관측 제외3종**: `woFT` / `woTactile` / `woFT-Tactile`를 기본v5 직접 상속으로 추가했다. Actor/Critic 직접 입력102/91/85D, OBB176D와 물리 센서·스폰·보상·제어는 유지하며 experiment_name은 각각 분리한다. [등록·명령·검증](../02_implementation/logs/2026-12-06_prof_final_goal_spawn_v5.md#후속--v5-센서-관측-ablation-3종).

2026-12-06 **GoalSpawn-v5 실제 구현·사진50장**: v4 EnvCfg/runtime/PPO 직접 상속, 스폰만 승인된 Revision 기반으로 교체. 타겟yaw 랜덤·S/G동일영역·목표5–15cm·장애물0–6·내부0.5r/선반1.0r·반대Y 손. CPU27·GPU128reset·16step·부분reset·동일seed exact·40회실패복구 통과. 내부Top-Down1600×1000/50장에 실제 Actor OBB와 S/G 오버레이,8종·내부32/외부18. 장기학습 없음. [계약·범위·검증](../02_implementation/logs/2026-12-06_prof_final_goal_spawn_v5.md) · [갤러리](../../../outputs/prof_final_goal_spawn_v5_validation/gallery/index.html).

2026-12-06 **Revision HTML 타겟 yaw 랜덤화**: −180~180도 후보에서 기존S/G/H의 경계·손 반대편 간격을 만족하는 yaw를 수락, OBB·공통S/G 허용영역·원점offset 갱신.128개 고유각도, 실제범위−178.98~179.93도. 장애물 내부0.5r/선반1.0r 유지·400개 모두 배치·선반돌출0. 실제환경 yaw는−90도 그대로이며 물리/IK 재실행 없음. [HTML](../../../outputs/visualizations/revision-ik-v3-1-spawn-view.html) · [범위·검증](../02_implementation/logs/2026-12-06_revision_spawn_visualization.md#후속-수정--타겟-yaw-랜덤화).

2026-12-06 **Revision HTML 선반 밖 금지영역 — 최종 정정**: 공통9.15cm 중심 사각형 제거. 선반 전체 후보에서 내부 이동 보호영역은0.5r, 선반 바깥은물체별1.0r로 검사.128장면 요청400개 전부 배치·작은 원 내부 침범0·큰 원 선반 돌출0·큰 원 내부 보호영역 중첩85개. S/G/H·물체 크기/회전·물체 간 간격·환경 코드 보존. [현재 HTML](../../../outputs/visualizations/revision-ik-v3-1-spawn-view.html) · [검증과 범위](../02_implementation/logs/2026-12-06_revision_spawn_visualization.md#최종-정정--선반-경계만-10r).

2026-12-06 **Revision HTML 장애물 규칙 완화**: 장애물 중심 범위를 현재 표본 최대r9.1538cm만큼 선반에서 줄인 공통 사각형으로 지정, 보호영역 판정은 동심원0.5r로 변경. S/G/H 보존하고 장애물만 기하 재배치.128장면399개 중 큰 원 중첩107개·작은 원 침범0개. 표본74는 요청6/표시5로 명시. 환경 구현·원시reset자료 보존, 실제 물리 검증 없음. [HTML](../../../outputs/visualizations/revision-ik-v3-1-spawn-view.html) · [변경·검증](../02_implementation/logs/2026-12-06_revision_spawn_visualization.md#후속-수정--장애물-중심-사각형과-보호-판정-반경-절반).

2026-12-06 **Revision 시각화 수정안**: [기존 HTML](../../../outputs/visualizations/revision-ik-v3-1-spawn-view.html)을 S=G 허용영역·목표5–15cm로 갱신. 시각화 실행에서만 S추가여백6→0cm·최대목표10→15cm 임시 적용해 실제128reset 재생성, 원본 HTML 별도 보존.8종·목표5.0012–14.9712cm·외부61/128, 소스582개와 GoalSpawnHTML 보존 검증. 환경 구현 변경·학습 없음. [변경·검증](../02_implementation/logs/2026-12-06_revision_spawn_visualization.md#후속-수정--s와-g-동일-범위-목표-515cm).

2026-12-06 **Revision IK-v3-1 생성 시각화**: 실제reset128개·8종의 S/G/H·손 외피·장애물을4단계로 표시하는 [HTML](../../../outputs/visualizations/revision-ik-v3-1-spawn-view.html)을 추가했다. 목표5–10cm, S추가여백6cm, 목표Y반대편 손·전체손3mm간격을 실제자료로 검증. 최초외부20%지만 내부실패→외부fallback으로 이번최종54/128(42.2%). 소스582개·기존GoalSpawnHTML 보존. [규칙·원시자료·검증](../02_implementation/logs/2026-12-06_revision_spawn_visualization.md).

2026-12-06 **v3 정책 고정 v3/v4 비교**: model9450으로 각환경1,024episode 새 평가. v3 457/1024(44.63%)→v4 646/1024(63.09%), +18.46%p. 비Pull46.95→69.88%. v4 model9550 기존결과60.25%보다 고정9450이2.83%p 높으며 초기 물리·관측은 두seed 모두exact. 개선은 추가학습 없이 환경변경만으로 발생했다. 정렬/여백/목표거리 효과는 아직 분리하지 않았고 물리적 불가능성은 미검증. 소스582개·모델 보존. [방법·방향별 결과·한계](../02_implementation/logs/2026-12-06_goal_spawn_v3_fixed_policy_v3_v4.md).

2026-12-06 **v4 Pull20개 실제 녹화**: model9550의 원래 평가 배치를 재실행해 목표 쪽 손 실패8개(8종,내부4/외부4)·반대쪽 실패6개·성공6개를 사선/상단으로 촬영했다. 전체200.8초·1920×648/25fps, 실제 종료 결과/손끝축 기울기/바닥간격 자막 포함. 초기 물리·관측 exact, 선택20개 종료 판정 일치, 코드/모델 보존. 물체 들어 운반한 사례는 없고 성공 목표는5.16–6.56cm라 큰 크기/간섭 페널티 가설의 인과 검증은 아니다. [영상·범위·검증](../02_implementation/logs/2026-12-06_goal_spawn_v4_pull_recording.md).

2026-12-06 **v4 재개 학습 실패 분석**: 지정run/model9550의 두seed·1,024episode 결정론 평가617성공(60.25%), 실패407개. Pull6/111, 특히 손이 목표 방향 쪽이면0/79(두seed 모두0). 실패201개는 최종3–5cm,92개는 진입 후 이탈. 비-Pull 외부54.32%/내부69.64%, 크래커 상자51.18%/기타69.47%. 비-Pull의 목표 가장자리 여유5cm 전후는66.96/66.92%로 유사. 코드·모델·학습 로그 보존, 재구성 실패12개. [정의·공통점·근거·제한](../02_implementation/logs/2026-12-06_goal_spawn_v4_resumed_failure_analysis.md).

2026-12-06 **v4 배치 탐색 예산 중단 방지**: v4만 `goal_spawn_retry_until_found=True`. 장면32+4회 및 빈 손 후보 풀8batch 소진 후에도 새 후보로 계속 복구한다. 외부20%·모든 스폰/안전 규칙·기존 버전 보존. CPU32검사, GPU1,024reset 및 실패40회/빈 풀9batch 강제 주입 후520step·64episode 자동reset 통과. [재현·수정·검증](../02_implementation/logs/2026-12-06_prof_final_goal_spawn_v4.md#후속--탐색-예산-소진에-따른-학습-중단-경로-제거).

2026-12-06 **v4 베이스 방향 완화 후 검증**: 초기 중심 +X 상한만2cm 확장(추가 여백6→4cm), 다른 세 경계와 목표 영역 유지. 실제1,024reset 중 외부212회(20.703%), 손 전체 Y±43.5cm 위반0개. 기존100장/HTML은 완화 전 자료다. [근거·변경·실측](../02_implementation/logs/2026-12-06_prof_final_goal_spawn_v4.md).

2026-12-06 **GoalSpawn-v4 추가·실제100장 촬영**: v3 직접 상속, 목표5–15cm·초기 타겟 추가 여백6cm·비-Pull 손 위치 접근각≤45도/횡≤10cm. Pull/관측/보상/제어/PPO 유지, experiment만v4. CPU28검사·실제2,048reset·seed/부분reset·v3 물리/관측 exact 보존 확인. 방향별25장/내부80·외부20,8종 포함. HTML은 그대로이며 학습/성공률 개선은 미검증. [계약·검증·명령](../02_implementation/logs/2026-12-06_prof_final_goal_spawn_v4.md) · [100장 갤러리](../../../outputs/prof_final_goal_spawn_v4_validation/gallery/index.html).

2026-12-05 **v3 센서 관측 제외3종 추가**: 기본v3 직접 상속, `woFT` / `woTactile` / `woFT-Tactile` 각각 Actor/Critic 직접 관측102/91/85D. OBB176D·실제 센서·스폰/보상/제어/PPO는 유지하고 실험명만 분리한다. [task·명령·검증](../02_implementation/logs/2026-12-05_prof_final_goal_spawn_v3.md#후속--v3-센서-관측-ablation-3종).

2026-12-05 **GoalSpawn-v3 추가**: v2 직접 상속, 목표7–15cm·v1 타겟 시작·v2 손 배치/거리/외부/금지 영역 유지. 장애물 요청0–10개, Final-v0 손가락 굽힘, 낮은/v0 높이 후보50:50 혼합이며 굽힌 실제 손 형상으로 높이/외부 여유를 계산한다. 실제1,536reset 통과·평균4.415개/실제최대10개·외부19.01%,24장면/48장 오버레이 촬영. v0/v1/v2 설정 보존과 변경 전후 v2 실제 reset/관측 exact 일치를 확인했다. RTX4070/2048환경/PPO12회 평균7.579초·최대8.523초로 모두10초 미만이나 권장7초는 초과했다. [갤러리](../../../outputs/prof_final_goal_spawn_v3_validation/gallery/index.html) · [구현/검증/명령](../02_implementation/logs/2026-12-05_prof_final_goal_spawn_v3.md).

2026-12-05 **전체 센서 Final-v0 Pull 전용60초 녹화 완료**: model12850·seed1711, 중앙 OBB 타겟과+X Pull7/10cm를 reset마다교대했다. 사선/내부Top-Down 각1280×720·50fps·3000frame 원본과 자막 MP4를 보존했다. 완료6장면(성공3/실패3)은 시연이며 앞선 평가성공률을 대체하지 않는다. Top-Down의+X베이스는화면위쪽이다. 프로덕션345파일/모델hash불변·실제디코드·좌표/목표교대·자막 렌더검사를 통과했다. [영상·장면별 시간/오차](../../../outputs/pull_only_recording/full_v0_center_pull_60s/README.md) · [녹화 방법·검증](../02_implementation/logs/2026-12-05_prof_final_pull_only_recording.md).

2026-12-05 **전체 센서 Final-v0도 중앙 Pull 약함**: 지정TEMP12/4의 최신model12850을 같은 중앙 고정24목표/두seed에서768episode 추가 평가했다. 공통7/10cm Pull18/64(28.1%), 나머지7방향368/448(82.1%)다. Pull7cm15/32·10cm3/32, 접촉64/64였다. 기존 두 v0 관측 제외 정책과 초기 물리/장애물 관측4쌍 exact 일치·프로덕션345파일/모델hash 불변을 확인했다. 서로 다른 학습run/iteration이므로 센서 단독 인과 효과는 미검증이다. [보고서·전체 센서 목표별 그림](../02_implementation/experiments/2026-12-05_prof_final_full_sensor_center_pull.md) · [작업 기록](../02_implementation/logs/2026-12-05_prof_final_full_sensor_center_pull.md).

2026-12-05 **중앙 타겟 고정·목표점별 평가 완료**: 타겟 OBB 중심을 shelf XY=(0,0)에 고정하고8방향×7/10/15cm×두seed×네정책으로3,072episode를 실행했다. 공통7/10cm의 v1은 woFT241/485(49.7%), 둘 다 제외268/485(55.3%); Pull은0/64·10/64다. 전체거리 형상 제외는 정책당74개이며 v1은 안전한 행 중 외부 손32회 초기화 예산 소진41개를 추가 제외했다. 초기화 실패 포함 성공률도 분리 공개한다. 15cm의12/6시 목표는 안전 배치0개로N/A다. 프로덕션345파일·checkpoint5개hash불변. [목표점별 표·성공률 지도](../02_implementation/experiments/2026-12-05_prof_final_center_fixed_goal_success.md) · [방법·초기화 제외·검증](../02_implementation/logs/2026-12-05_prof_final_center_fixed_goal_success.md).

2026-12-05 **Prof-Final v0 / GoalSpawn-v1 성공률 분석**: 같은 관측 조건의 TensorBoard checkpoint 직전100회 timeout 성공률은 woFT75.4→42.0%, woFT-Tactile87.5→47.6%다. 최신4정책·두환경·두seed의 실제4,096episode에서 v1은 횡방향 접근 어긋남≥10cm 구간에 실패86.6%/81.0%가 집중됐고 Pull은1/40·3/40성공이었다. 추가 목표10cm 민감도512episode는 원래 짧은 목표도 일부 결과가 달라 순수 인과 대조로 해석하지 않는다. 환경/PPO345파일과 원본checkpoint5개 hash를 보존했다. [분석 보고서·표·실제 OBB/궤적](../02_implementation/experiments/2026-12-05_prof_final_v0_v1_layout_failure_analysis.md) · [작업/검증 로그](../02_implementation/logs/2026-12-05_prof_final_v0_v1_failure_analysis.md). v2성공률·장기재학습·여러학습seed는 미검증이다.

2026-12-05 **v2 리셋 예산 소진 수정**: 약600iteration 중단을 실제 GPU sampler에서 재현했다. v2 bank는 손 전체 안전 띠를 확인한 뒤 유지하며, 기존32회 실패 시 남은 행만64명령×최대4회로 복구한다. 외부20%·거리10~30cm·목표7~15cm·기존 Manager/PPO와 v0/v1은 보존한다. [원인·수정·검증](../02_implementation/logs/2026-12-04_prof_final_goal_spawn_v2.md#후속-2026-12-05--학습-중-외부-핸드-탐색-예산-소진-수정).

수정 후 GPU128,000장면·실제1,024reset 검사와 `model_600.pt`의2048환경600~639 총40회 재개 학습을 통과했다. iteration평균7.636초·최대8.874초로 모두10초 미만이나 권장7초는 초과한다. 원본 체크포인트/로그와 기존 Manager/PPO 계약은 보존했다. [실측·전체 설정 대조](../../../outputs/goal_spawn_v2_ik_exhaustion/iteration_timing.json).

2026-12-04 **v2 손 안전 띠·거리10~30cm 반영**: 손 전체 FK 형상이 안전 Y띠±.435m에 머물고 타겟 중심 S–EEF H의 XY 거리가.10~.30m여야 한다. 외부의 목표 반대쪽 Y 고정 조건을 양쪽10~18cm 후보로 바꾸되 기존 목표 반평면/IK/충돌은 유지한다. 현재 v2만 적용하며 v1/v0/센서 ablation·목표7~15cm·관측/보상/제어/PPO는 보존했다. 실제2,048reset 거리10.035~29.989cm·손 안전 띠/금지 영역 검사 통과, 방향별10장/총40장(내부32·외부8)을 촬영했다. [최신 사진](../../../outputs/prof_final_goal_spawn_v2_hand_bounds_40/gallery/index.html) · [상세 계약/검증](../02_implementation/logs/2026-12-04_prof_final_goal_spawn_v2.md).

2026-12-04 **현재 v2(7~15cm) Top-Down100장 완료**: 실제 GPU5,632reset 검증·새 금지 영역 위반0, 네 방향 각25장의 오버레이+정책 OBB 사진을 저장했다. 손 내부81/외부19장·목표 실제7.002~14.960cm다. 첫 seed의 사진 quota94장을 두 번째 seed의 Push6장으로 보충했고 원본 검증 상태/출처를 보존했다. [100장 갤러리](../../../outputs/prof_final_goal_spawn_v2_goal_7_15_topdown_100/gallery/index.html) · [촬영/산출물 검증](../02_implementation/logs/2026-12-04_prof_final_goal_spawn_v2.md#후속--수정된715cm-환경의-top-down100장).

2026-12-04 **v2 목표 거리만7~15cm로 변경**: v2의 `max_goal_distance`만.20→.15m로 override했다. 최소.07m와 다른 모든 구성은 유지하며 v1·v0·v1 센서 ablation은7~20cm를 보존한다. 아래 v2의 기존 사진·속도·512reset 결과는 변경 전7~20cm 기록이다. [후속 변경·검증](../02_implementation/logs/2026-12-04_prof_final_goal_spawn_v2.md#후속--v2만-목표-거리715cm).

2026-12-04 **GoalSpawn-v2 추가**: v1 EnvCfg/runtime/PPO 직접 상속. 손10cm·타겟8cm 선분의 H→S/S→G 이동 면적을 정면까지 확장한 추가 금지 영역을 장애물 스폰에 적용한다. 기존 형상/충돌·손/타겟 초기화·보상·관측·제어·PPO는 보존한다. 기하/회귀40검사·GPU512reset·새 영역 실제 OBB 간격·부분 reset·16step을 통과했고 동일 seed S/G/H·요청/외부 flag512개가 v1과 exact 일치했다. [정확한 계약·사진·실행·속도](../02_implementation/logs/2026-12-04_prof_final_goal_spawn_v2.md).

2026-12-04 **GoalSpawn-v1 센서 관측 ablation3종 추가**: v1 EnvCfg/PPO를 직접 상속하고 runtime은 그대로 공유한다. `-GoalSpawn-woFT-v1`/`-GoalSpawn-woTactile-v1`/`-GoalSpawn-woFT-Tactile-v1`은 Actor와 Critic의 직접 관측만102/91/85D로 줄인다. OBB176D·실제50센서·보상·스폰·제어·PPO는 유지한다.4환경 설정 대조·GPU64환경×16step·같은 seed 초기 물리 일치·양쪽 모델 입력/PPO 갱신·CPU15검사를 통과했다. [정확한 task·차원·실행](../02_implementation/environments/PROF_FINAL_GOAL_SPAWN_V0.md#v1-센서-관측-ablation) · [개발 로그](../02_implementation/logs/2026-12-04_prof_final_goal_spawn_v0.md#후속-추가-7--goalspawn-v1-센서-관측-ablation3종).

2026-12-04 **학습용 GoalSpawn-v1 추가**: 기존 `inspire_sweep_prof_final_v0`의 EnvCfg/runtime/PPO를 직접 상속한다. 목표 기반 스폰·7~20cm·외부20%를 유지하고 요청 장애물0~5개를 사용한다. 실제1024reset 평균2.449개·요청 전부 배치92.480%·실제 상한5개와 기하/관측·seed/부분reset/step·CPU36검사를 통과했다. 기존345파일 중341개 byte동일,4개는 새 코드 뒤 추가만 하여 Final·GoalSpawn-v0를 보존했다.2048환경/PPO12회 평균6.800초·최대7.823초(첫 회), 이후11회 최대6.902초로 모두7초 미만이었다. [v1 계약·사진·학습 명령](../02_implementation/environments/PROF_FINAL_GOAL_SPAWN_V0.md#학습용-v1--실제-배치-수를-고려한-장애물05개) · [개발 로그](../02_implementation/logs/2026-12-04_prof_final_goal_spawn_v0.md#후속-추가-6--final을-직접-상속하는-goalspawn-v1). v1 실험명은 `inspire_sweep_prof_final_goal_spawn_v1`이다.

2026-12-04 **GoalSpawn 목표7~20cm·사진 갱신**: 사용자 요청으로 타겟 시작→목표 XY 거리를5~15→7~20cm로 변경했다. 외부 시작20%·자세·장애물/경계·부모/PPO는 보존한다. 실제1024reset 거리7.003~19.936cm·15cm 초과253장면·외부212회, 방향별 내부4+외부1의20장면/정책 OBB를 재촬영했다. 관련 CPU21검사·기하/관측·seed/부분reset/step·부모 보존 대조를 통과했다. 새 범위의 RTX4070/2048/PPO12회는 평균6.887초·최대7.952초로 모두10초 미만·10회7초 미만이다. [최신 사진·검증·실측](../02_implementation/environments/PROF_FINAL_GOAL_SPAWN_V0.md#최신-검증--목표720cm). 아래는 이전 단계 기록이다.

2026-12-04 **GoalSpawn 외부 시작20% 추가**: 실제 손 전체가 정면 밖에 놓이도록 형상별 EEF X를 계산하고 참조 환경의 외부 확률·목표 Y 반대편10~18cm 규칙을 적용했다. 내부/외부 구분은 재시도에도 유지한다.1024reset에서 외부212회(20.703%)·기하/관측 검사 통과, 방향별 내부4+외부1의20장면을 정책 OBB와 함께 촬영했다. CPU36검사·부모 보존 대조 통과, RTX4070/2048/PPO12회 평균6.984초·최대7.656초로 모두10초 미만·8회7초 미만이다. [당시 계약·사진·실측](../02_implementation/environments/PROF_FINAL_GOAL_SPAWN_V0.md#이전-검증--외부-시작20와-정책-obb). 아래는 이전 단계 기록이다.

2026-12-04 **GoalSpawn 최신 3항목 반영 완료**: 기본 손끝−X·손바닥왼쪽−Y·손등+Y, 실제 손 최하단 바닥 위1~2cm, 물체 전체 기둥 안쪽2cm 여유, 목표5~15cm를 적용했다. 실제 메시 기반512reset 검사 위반0건·CPU49개 통과, 직교 탑뷰/낮춘 사선으로16장면을 재촬영했다. RTX4070/2048/PPO12회 평균6.573초·첫 회7.442초·이후 최대6.637초로 전체10초 미만·첫 회 이후7초 미만이다. [최신 계약·사진·검증](../02_implementation/environments/PROF_FINAL_GOAL_SPAWN_V0.md). 아래는 이전 단계 기록이다.

2026-12-04 **GoalSpawn 손끝 방향 정정·재촬영 완료**: 사용자 뜻은 베이스→선반 안쪽(−X)이다. GoalSpawn 전용 기준 자세를 Z축180° 수정했고 부모와 스폰 기하·PPO는 보존했다. 실제512reset 방향·기하 검사 통과, S/G각각512개·H458개, 사진16장면·64PNG를 재촬영했다. 초기 미사용 CUDA 캐시를 한 번 반환하여 최종2048환경12회 평균6.655초·최대7.167초, 전체10초 미만·10/12회7초 미만이다. 캐시 반환 전후512개 기하 row도 정확히 일치했다. [현재 사진·상세 기록](../02_implementation/logs/2026-12-04_prof_final_goal_spawn_v0.md#후속-정정--손끝은-베이스에서-선반-안쪽). 아래 최초 구현 수치는 정정 전 기록이다.

2026-12-04 **Prof-Final GoalSpawn 상속 환경 구현·검증 완료**: 새 task `inspire_sweep_baseline/Inspire-Sweep-Prof-Final-GoalSpawn-v0`는 기존 Final의 설정·동작을 보존하면서 목표 방향별 손 영역과 두 평행 확장 장애물 금지 영역, 최대16개 부분 배치를 구현한다. 전체 장면 재사용 없이512reset의 S/G가 모두 달랐고 기하 위반0건, CPU47개 검사를 통과했다. RTX4070·2048환경·기존 PPO12iteration 전체 평균6.504초, 첫 회7.387초, 이후 최대6.683초로 전체10초 미만·첫 회 이후7초 미만이다. [환경 계약·학습 명령](../02_implementation/environments/PROF_FINAL_GOAL_SPAWN_V0.md) · [실제16장면 사진·전체 실측·부모 보존 대조](../02_implementation/logs/2026-12-04_prof_final_goal_spawn_v0.md). 장기 학습 수렴·성공률은 미검증이다.

2026-12-04 **목표 방향별 스폰 고도화 의견·미구현**: 사용자는 환경 수정 없이 정리/시각화를 요청했다. Pull6시±15°는 내부 전체, Push12시±15°/나머지좌우는 S를 지나는 목표 수직선의 반대 반평면. 접근H→S와 이동S→G를 선반 정면 경계까지 베이스 방향으로 평행 확장한 합집합을 장애물 금지로 해석했으며 평행 확장 방식은 사용자가 확인했다. 실제 폭/margin/IK는 미적용. [제안 기록·검사·미결정](../02_implementation/logs/2026-12-04_spawn_rule_proposal_visualization.md).

2026-12-04 **새 두 시점 녹화기**: `scripts/record_two_views.py`가 high_angle/inside_top_down만 녹화한다. 기본 새seed와 녹화용 인증 장면/손 자세 재사용 해제, `--target-kind`8종/native/random, 초기 배치 metadata 추가. 기존 three-view·학습환경은 보존. v3/seed42 GPU8reset 고유배치4→8개, mug22초·CPU23검사 통과. 후속 `logs/TEMP/2026-12-04`의 최신 Final12850/woFT7100/woFT-Tactile11600 각각60초 녹화 완료(총6영상·모델별7/7고유배치·입력hash보존). 출력 `outputs/two_view_recordings/20261204_115934_prof_final_three_60s`. [명령·검증·출력·한계](../02_implementation/logs/2026-12-04_two_view_recording.md).

2026-12-03 **Prof-Final 독립 계통·센서 ablation**: ik-v3-1의 최종 구성을 독립 EnvCfg/runtime으로 선언했다. base yaw만 noisy·XY/크기 noise 유지·Z/h 연동으로 밑면 오차 최대0.9mm, Fast4종 활성화. 관측만 제거한 woFT/woTactile/woFT-Tactile은 새 환경 직접 상속. F/T 관측 부재 시 같은 물리 보상 reader를 유지한다. CPU89개·4종CUDA64환경검증 통과, RTX4070/2048/36step/PPO8iteration5.62–6.65초(평균6.17초). [환경 계약](../02_implementation/environments/PROF_FINAL_V0.md) · [검증·임의 해석 메모](../02_implementation/logs/2026-12-03_prof_final_v0_implementation.md).

2026-12-03 **두 물체 정리 재녹화**: 실행기에 `--task … --match-training` opt-in 추가. v3/v3-1/v4 native 설정·scale0.9–1.5·학습 범위 exterior 시작·8.4/9.39cm 목표·v3-1 단계별 noisy OBB 적용. 기존 학습 환경과 기본 시연은 보존. 동일 초기 관절/물체에서 v3 성공/성공, v3-1 성공/timeout, v4 timeout/성공. 물리 reset0·전환 상태 보존·영상9개 검증. [조건·경로·실행·한계](../02_implementation/logs/2026-12-03_clutter_clear_training_matched_recording.md).

2026-12-02 **Hard-IK 원본 복원·Fast 분리**: 기존 원본/v1/v2/v3/v3-1/v4의 EnvCfg·runtime·등록을 최적화 전으로 복원했다. 최적화는 각 부모를 직접 상속하는 `-Fast` 6환경에서만 활성화한다. 목표·관측·행동·보상·종료·PPO 설정값은 부모와 같고 학습 폴더만 `-fast`로 분리한다. 실제6부모 전체 설정 차이0개 및 부모/Fast 전체 계약 대조 통과. [전체ID·상속·검증·실행](../02_implementation/logs/2026-12-02_prof_revision_hard_ik_fast_isolation.md).

2026-12-01 **Hard-v0_3_4-IK-v3-1 추가**: v3 직접상속, 타겟8종/기존scale0.9–1.5, 초기 타겟·장애물OBB에 리셋별 고정 인식노이즈(위치σ3mm/크기σ3%/회전벡터 성분σ2°, ±3σ). 정책 입력만 noisy buffer를 사용하고 깨끗한 가시OBB 중심 기반 보상·성공은 유지한다. 전체ID `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v3-1`. CPU86개·실제GPU64환경8종/전체·부분reset/20step 통과. 장기학습·2048성능 미검증. [전체계약·검증·학습명령](../02_implementation/logs/2026-12-01_prof_revision_hard_v0_3_4_ik_v3_1_implementation.md).

2026-12-01 **장애물 간섭 평가 완료**: model37750/seed42/128×20을 동일 조건으로 재생, 누적 배치 장애물7,647개·raw3,748,444행. 장애물당 최종XY 변위 평균1.522mm. episode별 진행 중 최대XY 변위 평균4.034mm/p95 28.384mm/관측최대273.985mm, 단일 장애물 최대 정상 하중 평균1.618N/p95 8.524N/관측최대517.013N. 접촉episode298개(11.64%). 기존 타겟1,262,054행 전필드bitwise일치, 설정은log_dir만다름, 기존85개입력·SVG불변. 힘은손–장애물 normal matrix load만포함하며마찰·팔·물체간힘제외. 원본환경·학습불변,CSV와배치별데이터저장. [정의·전체/조건부 통계·재현·검증](../02_implementation/logs/2026-12-01_prof_revision_obstacle_impact_evaluation.md).

2026-12-01 **방향별 정확도 차이 진단**: model37750의 현재 그림 중앙값Q1 1.73/Q2 .88/Q3 1.68/Q4 7.34mm. 핵심은 좌우 행동 비대칭으로 Q1 내부도 왼쪽1.21/오른쪽6.65mm. Q4는 약1.58초에 접촉 종료, 약7mm 횡방향 잔차를 남긴 뒤 정지한다. 첫128episode 읽기 전용 재생63,136행이원본과bitwise일치; Q4는약지 링크 중심, Q2는검지·엄지 중심 접촉. 고정 초기 손 방향과 frozen 초기OBB관측이 유력 기전이나 자세 변경 대조 실험은 미수행. 환경·정책·기존그림 불변. [계산·손 재생·해석·검증](../02_implementation/logs/2026-12-01_prof_revision_direction_accuracy_diagnosis.md).

2026-12-01 **위치 차분 접촉 유지 기준 4패널 SVG 재출력**: 사용자 요청에 따라 v0_3_4 model37750 publication의 접촉 막대를 실제 추적점 위치 차분≥1mm/s 기준으로 갱신했다. Q1 98.4/Q2 98.9/Q3 97.6/Q4 92.9%, 전체98.13%. 4분할·Times New Roman·(a)~(d) 유지, 이전 publication 백업. 원본85개 입력 해시·비접촉 통계·표본 불변, 독립 raw 진단과 집계 일치, 렌더 검사 통과. 재현 옵션 `--contact-speed-source position-delta`. [현재 SVG·재현·검증](../02_implementation/logs/2026-12-01_prof_revision_contact_ratio_diagnosis.md#후속-요청-위치-차분-기준-4패널-svg-재출력).

2026-12-01 **접촉률 육안 불일치 원인 확인**: v0_3_4 model37750의기존59.17%/Q4 11.58%는순간COM속력≥1mm/s가거의정지한구간을움직임분모에포함해낮아졌다. 같은raw의실제추적점위치차분≥1mm/s 기준은전체98.13%/Q1 98.43/Q2 98.87/Q3 97.56/Q4 92.85%.128환경첫500step재생63,136행이기존과bitwise일치,대표영상·force matrix대조통과. 원시85개입력·환경·기존출판그림보존,진단비교자료별도저장. 기존접촉률을실제이동중접촉률로인용하지않도록주의. [근거·재현·영상·제한](../02_implementation/logs/2026-12-01_prof_revision_contact_ratio_diagnosis.md).

2026-12-01 **일반 v0_3_4 model37750 사분면 평가·45도 정정 완료**: 지정TEMP 최신checkpoint로128환경×20회=2,560episode/seed42를평가했다. Native성공93.59%,timeout오차중앙값1.78mm,MovingContact59.17%. 사용자정정으로초기타겟중심 **Q1=12/Q2=9/Q3=6/Q4=3시 중심**(경계1:30/4:30/7:30/10:30)으로회전해재집계했다. Times New Roman16pt(작은패널11pt)의PNG/PDF/SVG,상단Tukey제외208개박스및전체버전을저장했다. 원시·추출85개입력해시불변,1,292episode그룹변경,raw전수대조불일치0건/CPU47개/렌더검증통과. 환경·학습로그불변. [현재결과·이전이력·그림·검증](../02_implementation/logs/2026-12-01_prof_revision_v0_3_4_quadrant_evaluation.md).

2026-12-01 **Hard-IK-v4 추가**: 원본 Hard-v0_3_4-IK 직접 상속.사용자 후속에 따라 힘 비용은 v2·v3와 동일한 `ObstacleProtection` 전체 접촉 load/weight−.04를 직접 재사용한다. 변위 비용은 원본의 현재3D변위 제곱합/weight−300/raw cap.04 유지. 물체 배치·scale.9–1.5·목표5–10cm·손 반대편 시작/외부 전환·센서·runtime·캐시복구는 v3 동일. 공통 Warp커널 인자 `static`의 CPU컴파일 충돌은 `static_load`로 이름만 수정했다. 실제설정 대조·CPU119개·CUDA16환경reset/4step/부분reset·팔 단독 접촉 검증 통과. PPO/2048성능/장기행동 미검증. [계약·실행·검증](../02_implementation/logs/2026-12-01_prof_revision_hard_v0_3_4_ik_v4_implementation.md).

2026-12-01 **v3 손 시작 방향 수정·새 시드 사진20개**: 내부/외부 모두 실제 손 전체가 타겟의 밀기 반대쪽 Y에3mm 이상 떨어져 시작한다. 내부 실패 시 동일command/장애물로 외부를 먼저 시도하고 자세/scene캐시도 재검사한다. 최종 외부비율은 최초20%보다 높아질 수 있다. 새seed647199179·CUDA64후보 방향위반0개·최소간격3.458mm·외부전환9개, 무작위20개 재촬영. CPU77개 및 부모보존감사 통과. [현재계약·새사진·검증](../02_implementation/logs/2026-12-01_prof_revision_hard_v0_3_4_ik_v3_implementation.md#후속--밀기-반대편-손-시작과-외부-전환새-랜덤-사진20개).

2026-12-01 **Hard-v0_3_4-IK-v3 추가·초기화사진20개**: v2 직접상속, 전체접촉력 유지·변위weight−.5(가중후episode최대비용50), 외부IK는 일반v0_3_4의X.28–.30m/타겟Y기준반대쪽.10–.18m, 전체물체scale.9–1.5. 실제bounds기반Z/배치규칙 유지, 외부캐시후보재검사. 실제reset에서큰물체의고정주차간격실패발견→v3만비활성주차간격자동확장. CPU71개·부모보존대조·CUDA64환경reset/렌더통과, 내부16/외부4개를두시점촬영. 물리rollout/PPO/장기학습미검증. [계약·수정·사진·검증·실행](../02_implementation/logs/2026-12-01_prof_revision_hard_v0_3_4_ik_v3_implementation.md).

2026-11-30 **Hard-v0_3_4-IK-v2 추가**: IK-v1 상속, 장애물 변위 허용 거리만 1cm→0. 정규화 기준1cm/weight−1, 에피소드 전체 변위비용 상한100. runtime·나머지 설정은 부모 재사용. CPU65개 통과, GPU·학습 미검증. [구현·수식·실행](../02_implementation/logs/2026-11-30_prof_revision_hard_v0_3_4_ik_v2_implementation.md).

2026-11-30 **Hard-v0_3_4-IK-v1 구현·GPU검증 완료**: 전체task ID `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK-v1`. 부모Hard-IK 직접상속, 목표5–10cm∩선반경계, 전체장애물접촉load 및 초기유효가시OBB 중심의 최대변위 증가비용(weight−8/허용1cm), 도달후보상은유지한다. 안팎각2개 손후보재검사·재사용, 인증scene이있으면신규IK1batch/scene2round 소진시인증scene복구.2048headless 전체reset최초4.68초/이후약.42초, 강제복구.22초, PPO12iteration7.63–9.34초(권장5초미달·최소10초충족),61회귀검사통과. 정적메시force는GPU제약으로normal잔차이며마찰·상쇄한계가있다. 장기성능개선미검증. [명세](environments/2026-11-30_PROF_REVISION_HARD_V0_3_4_IK_V1_SPEC.md) · [구현·수식·실측·제약](../02_implementation/logs/2026-11-30_prof_revision_hard_v0_3_4_ik_v1_implementation.md).

2026-11-30 **Hard-v0_3_4-IK 정책 랜덤 평가 완료**: model11250을8seed×64환경×4완료episode(2,048회)로실제Play했다. 최종안전성공80.2%,성공오차평균10.8mm,장애물존재1,748회중1cm이상이동67회(3.8%). 미달/횡오차289회중283회는마지막3초5mm범위정체. seed1003동일재생에서팔측48N/장애물114.1mm이동·손접촉0·접촉비용0,변위비용−29.44를확인했다. native환경/보상/정책은수정하지않았다. [수치·공간지도·원시·개선실험](../02_implementation/experiments/2026-11-30_prof_revision_hard_v0_3_4_ik_policy_analysis.md) · [구현·검증](../02_implementation/logs/2026-11-30_prof_revision_hard_v0_3_4_ik_policy_analysis.md).

2026-11-30 최신 후속: **당기기 없는 장애물4개 추가 시연**은 `play_three_cylinder_sequence.py --scenario clutter-clear --headless --record`다. 원통6개 중앞2개만왼쪽→오른쪽 정리,2초 도달/10초 미달 전환 유지. 두 밀기/시작 접근 경로에 물체 반경·간격 외 손 여유8cm를 확보한다. model11250/seed42 실제2/2 성공(18.3/14.1mm),6.46초, 물리 reset0, 주변 장애물 최대이동약0.05mm. 이전3단계 모드는 유지한다. [배치·실행·검증](../02_implementation/logs/2026-11-28_three_cylinder_sequence.md#추가-후속--당기기-제거주변-장애물-추가).

2026-11-30 추가 후속: Hard-IK clear-and-pull 시연은 **미달이어도 단계 시작10초 후 완료 취급으로 다음 타겟 전환**한다. XY≤3cm 연속2초면 조기 전환한다. 마지막 단계는10초에서 전체 완료하고, 기존 물리 실패 중단은 유지한다. 이전30초 미달 중단과 아래 녹화 결과는 변경 전 이력이다. [현행 전환·검증](../02_implementation/logs/2026-11-28_three_cylinder_sequence.md#추가-후속--미달이어도10초-후-자동-전환).

2026-11-30 **Hard-IK 정리 후 당기기 시연**: `play_three_cylinder_sequence.py --scenario clear-and-pull`은 model11250으로 원통3개 중 앞2개를 왼쪽/오른쪽으로 치운 뒤 뒤 중앙 원통을 앞으로 당긴다. 사용자 후속에 따라 그림 모양 대신 통로 확보와 당기기에 집중한다. XY≤3cm 연속2초, 단계당30초 미달 시 중단, 단계 사이 물리/action/OSC 보존. 기존 두 원통 기본 모드와 학습 환경은 유지한다. 최초 손 후보는 고정 배치의 접근 충돌을 줄이도록 앞쪽 중앙으로 한정한다. [현재 배치·실행·검증](../02_implementation/logs/2026-11-28_three_cylinder_sequence.md#2026-11-30-후속-hard-ik-앞쪽-정리-후-안쪽-물체-당기기).

최종 model11250/seed42 녹화는 앞2개 정리 성공(16.8/10.0mm), 뒤 당기기는30초/149.6mm timeout이었다. 총36.44초, 물리 reset0, 두 전환 각55개 buffer 보존. 현재3단계 성공 시연을 확보한 상태가 아니며 강제 전환으로 숨기지 않는다.

2026-11-29 **두 원통 연속 시연 갱신**: 동일 IK-v1 task ID와 실행기를 유지하고 기본 checkpoint를11-29폴더의model33650으로 변경했다. 양쪽 목표 거리6→10cm, 현재 OBB–목표 XY거리3cm 미만 연속3초에서 조기 전환/완료한다. 범위 이탈 시 타이머0, 미달 시 기존 단계10초 제한·물리 실패 우선 중단·물리/action/controller 상태 보존 유지. 학습 환경의 설정/성공/보상은 수정하지 않았다. [현재 조건·실행·검증](../02_implementation/logs/2026-11-28_three_cylinder_sequence.md).

2026-11-29 후속: **Hard-v0_3_4-IK 외부 시작 확률20%·타겟 시각 Bounding Box**. 외부50%→20%, 내부80%로 변경했다. 실제 타겟의 전체 bounds를 따라가는 주황색 테두리만 추가하며 충돌·질량은 없다. 실제96후보에서 내부24/외부6을 사선·Top View로 촬영했다. [변경·검증·사진](../02_implementation/logs/2026-11-29_prof_revision_hard_v0_3_4_ik_hand_aware_spawn.md).

2026-11-29 **Hard-v0_3_4-IK 손·타겟·목표 결합 스폰**: 손을 먼저IK/FK 검사하고 실제 손크기를 포함한3점 convex hull 및초기팔 점유공간을 장애물 금지구역으로 예약한다. 내부와 고정외부EEF창(X+25~+50cm,12≤abs(Y)≤45cm)을80:20(외부20%) 혼합하며, 손전체는선반끝~base−5cm 안에둔다. condition≤80/관절여유0.05rad와선반턱·기둥 통과를검사한다. 인구/ID/yaw는유지하고 불가능한행의타겟·목표는같은영역에서재추첨하므로목표분포에조건부편향이생길수있다. 논리10,240장면·실제64환경내외부/부분/자동reset·model14400재개PPO1회 통과. [구현·영역·검증·제한](../02_implementation/logs/2026-11-29_prof_revision_hard_v0_3_4_ik_hand_aware_spawn.md).

2026-11-29 **Hard-v0_3_4-IK Circle reset 복구 적용**: 기본5mm 실패 행만2.5mm→1.25mm 인증셀에서각최대256회 재배치한다. start/goal/count/선택ID/크기/여유/yaw를유지하고 예산소진시형상·난수dump를저장한다. 오류기하GPU256행·논리2048×100배치·실제64환경강제복구/부분/자동reset·model14400 재개PPO1회 통과. 기본경로 출력/RNG 및ProfRevision Cfg는수정전과일치했다. 장기학습·실제2048 PhysX는미검증. [변경·검증·재개](../02_implementation/logs/2026-11-29_prof_revision_hard_v0_3_4_ik_adaptive_reset.md).

2026-11-28 후속: **Hard-v0_3_4-IK 초기 타겟 영역만 축소**. 선반 끝의 물체를 밀기 위해 손이 바깥으로 나가는 배치를 줄이도록 `target_spawn_extra_inset_m=.06`을 추가했다. 반지름4cm 기준 초기 X±6/Y±36cm, 물체 표면–테두리 최소10cm. 목표 X±12/Y±42cm·최소6cm 이동·IK/보상은 유지한다. 관련26검사와 실제64환경×6회 초기화·부분8행 reset 통과, 측정 최소 간격10.02cm. [변경 대조·검증](../02_implementation/logs/2026-11-28_prof_revision_hard_v0_3_4_ik_implementation.md#후속--초기-타겟-스폰-영역-축소).

2026-11-28 **Hard-v0_3_4-IK 구현**: 초기 제안명v0_3_5를 사용자 지정명 `Inspire-Sweep-Prof-Revision-Hard-v0_3_4-IK`로 대체했다. v0_3_4 직접 상속·보상14항/관측/제어/종료/PPO 수치 유지, 원통·장애물0–6개. 실제 크기 기반 넓은 시작/목표 영역, 목표 최소6cm~안전 경계, EEF X−20~+30/Y±45cm, roll±10°/pitch±5°/yaw±15°·합성 tilt≤10°. 실제 손 FK 확인 후 네 손가락 최대50–55%·엄지 굽힘30%/대립15%와 초기 자체 충돌 검사를 적용했다. 사용자 선택에 따라 기존 넓은 RED 예약을 실제 밀기 경로+시작 접근 공간으로 축소하고 여유·count/goal을 보존한다. 실제64환경1,424reset/부분reset/finite 및 PPO1회 update 통과, 실제64형상 기반2048행×100배치(204,800장면) 배치/IK 통과. 장기 학습·실제2048 PhysX clone·연속 조작 개선은 미검증. [최종 명세](environments/2026-11-28_PROF_REVISION_V0_3_5_SPEC.md) · [구현·검증·명령](../02_implementation/logs/2026-11-28_prof_revision_hard_v0_3_4_ik_implementation.md).

2026-11-28 추가 후속: **두 원통 시연의 손 시작 자세를 일반 v0_3_3 기준으로 변경**. IK-v1 checkpoint는 유지하고 실행기에서 일반 task의 `object_spawn.ik_params`만 복사한다. IK-v1의 shelf_area_v1 시작 분포 대신 일반 환경의 선반 앞 시작 분포를 사용한다. 단계 전환 시에는 손을 되돌리지 않는다. [현재 계약·검증](../02_implementation/logs/2026-11-28_three_cylinder_sequence.md).

2026-11-28 후속: **원통 시연을 2개로 간소화**. 현재 `play_three_cylinder_sequence.py`는 두 원통을 왼쪽→오른쪽으로 연속 실행한다. 시작 shelf XY는 (+0.035,−0.05), (−0.035,+0.05)m, 목표 Y는 −0.11/+0.11m다. 물리·action·OSC 상태 보존과 각 10초 종료 규칙은 유지한다. 이전 3개 결과는 아래 이력이며 현재 구현과 구분한다. [현재 실행·검증](../02_implementation/logs/2026-11-28_three_cylinder_sequence.md).

2026-11-28 **IK-v1 원통 3개 연속 Play 구현**: `play_three_cylinder_sequence.py`가 `model_16750.pt` 하나로 가까운 물체부터 왼쪽→오른쪽→왼쪽을 실행한다. 선반 중앙의 앞뒤 ±6.5cm·좌우 ±5cm에서 시작하여 각각 옆으로 6cm 이동을 목표로 한다. 단계별 10초 종료 시 target/goal/관측만 갱신하고 물리·action·OSC 상태는 보존한다. 최종 배치 비녹화 실행은 30초/1500step, 물리 reset 0회, 두 전환 buffer 동일성 검사를 통과했지만 성공은 1/3회다. 부모 학습 환경·보상·PPO는 보존한다. [실행·검증·정책 한계](../02_implementation/logs/2026-11-28_three_cylinder_sequence.md).

2026-11-27 **Hard v0_3_3 wrist_3 물리 급증 후속 조사**: 급증 직전 OSC 특이점/초기 토크 폭주 근거 없음(J 최소특이값0.17665,wrist_3 토크0.05004Nm). 팔 관성의 최소 모드는 거의wrist_3 회전(약0.001kg·m²). 실제 자산·OSC·PhysX와 복원 머그 접촉1000개 스트레스 시험에서최대9.020rad/s, wrist_3 armature0.01 진단 개입 시2.735rad/s·3.2초과151→0. **접촉과 작은 회전 관성이 속도 초과를 만드는 경로는 확인했지만 원본−71.735 사건의 정확한 접촉은 미확정**. 원본 물체 현재 상태/substep 토크·접촉 미저장, 초기 관통 포함 가능한 시험. dt축소·외력반복ON은 일관된 개선 없음. 환경/PPO변경0. [물리 근거·제한](../02_implementation/experiments/2026-11-27_prof_revision_hard_v0_3_3_numerical_failure.md#후속-조사-wrist_3-자체의-속도가-급증한-이유) · [작업 기록](../02_implementation/logs/2026-11-27_prof_revision_hard_v0_3_3_numerical_diagnosis.md#후속-wrist_3-물리-급증-경로-조사).

2026-11-27 **Hard v0_3_3 iteration26441 수치 오류 원인 확인**: 실패dump step11/env1824의무제한팔속도관측 `wrist_3_joint=-71.735rad/s` →critic338,463 →GAE전파 →value loss1,575,920. 실제PPO재생1,575,920.252로동일중단. 관측±5clip고정trajectory시험은1/73,728행만변경,MSE≈0.18643. 손목F/T·장애물경로아님. 관측clip·원시속도감시·update전loss검사를제안했으며 **환경/PPO수정미적용**. 최신model26400포함36checkpointfinite,물리적속도급증원인은원시substep자료부재로미확정. [근거·수정안](../02_implementation/experiments/2026-11-27_prof_revision_hard_v0_3_3_numerical_failure.md) · [검증기록](../02_implementation/logs/2026-11-27_prof_revision_hard_v0_3_3_numerical_diagnosis.md).

2026-11-27: **Prof Revision v0_3_4 추가**. 일반 v0_3_3 직접 상속. retreat−100, 팔/손 비용을 action_rate·joint_velocity로 각각 통합(그룹별cap100 보존), 방향 계산의 별도1N 조건 제거, 장애물 허용5N·손목 변화5N/0.3Nm 적용. 아래 v0_3_3 Play 제안 중 이번 요청의 항목만 적용했으며 장애물 변위−300·접촉−0.04·손목−0.1 계수와 비용 수식은 유지한다. [계약·학습](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-v0_3_4) · [변경·검증](../02_implementation/logs/2026-11-27_prof_revision_v0_3_4_implementation.md).

2026-11-27 **v0_3_3/model8600 충격·장애물 이동 Play 평가**: seed42·43/64환경/최초4완료episode,477/512성공. 장애물 존재452회 중1cm 이상 이동34회(17성공),접촉 비용0step·손목 변화 비용2step. 허용5N·변화5N/0.3Nm와 최대 이탈 즉시 비용을 첫 실험 후보로 제안했으며 적용·재학습 없음. 큰 타겟 접촉1,161N/동시 보정F/T 거의0인 누락이 있어 손목 임계값만으로 충격 억제 불가. [결과·후보·한계](../02_implementation/experiments/2026-11-27_prof_revision_v0_3_3_impact_analysis.md) · [계측·검증](../02_implementation/logs/2026-11-27_prof_revision_v0_3_3_impact_analysis.md).

2026-11-27 후속: **Prof Revision IK-v1 reset 후보 소진 수정**. 기존14후보가 모두 충돌할 때만 승인된 동일 범위의 양측9×9×3 격자를 최대3회 batch로 검사한다. 보상·Scene·EEF 범위와 기존IK 보존. 재현 회귀·2,097,152장면 후보 검사·실제128환경 검증 통과. [원인·수정·검증](../02_implementation/logs/2026-11-27_prof_revision_v0_3_3_ik_v1_implementation.md).

2026-11-27: **Prof Revision v0_3_3-IK-v1 추가**. 일반 v0_3_3 직접 상속, 승인된 EEF 시작창 X−0.20~+0.30m/Y±0.25m의 reset만 변경. Reward 전체·Scene·관측·제어·종료·PPO 수치와 기존IK 보존. Gym 이름 충돌을 피하는 전체ID는 `inspire_sweep_baseline/Inspire-Sweep-Prof-Revision-v0_3_3-IK-v1`. [계약·실행](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-v0_3_3-ik-v1) · [검증·성능](../02_implementation/logs/2026-11-27_prof_revision_v0_3_3_ik_v1_implementation.md).

2026-11-26: **Prof Revision v0_3_3-IK 추가**. 일반 v0_3_3 직접 상속, 시작 Joint State를 선반 전면 안팎의 연속 영역으로 확대했다. 기존 RED/외부 IK 위치를 포함하며 높이·손 방향은 유지한다. 실제 충돌 형상·GPU batch·Warp IK와 제한된 후보 수를 사용하며 보상·Scene 분포는 유지한다. [계약](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-v0_3_3-ik) · [검증·성능](../02_implementation/logs/2026-11-26_prof_revision_v0_3_3_ik_implementation.md).

2026-11-26: **Prof Revision Hard v0_3_3 추가**. v0_3_3 직접 상속, 보상 전체(역방향−120)·관측·제어·종료·PPO 수치 보존. 기존 Hard v0_3의 타겟8종·목표최소5cm/선반 내부까지·장애물0–10개·배치/reset 조건만 재사용. [계약·학습](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-hard-v0_3_3) · [검증](../02_implementation/logs/2026-11-26_prof_revision_hard_v0_3_3_implementation.md).

2026-11-26: **Prof Revision v0_3_3 추가**. v0_3_2 직접 상속, 역방향 `sweep_retreat` weight만 −40→−120. 진행+100·나머지 전체 구성·runtime·PPO 수치 보존, 실험명 `inspire_sweep_prof_revision_v0_3_3`. [계약·학습](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-v0_3_3) · [변경·검증](../02_implementation/logs/2026-11-26_prof_revision_v0_3_3_implementation.md).

2026-11-26: **Contact Formation 사진 환경** 추가. `src/inspire_sweep_baseline/scripts/photograph_contact_formation.py`는 v0_3_2 손 자산·손가락별 OBB 거리 정의를 사용해 지문면이 물체를 향하는 감싸쥐기 직전 정적 자세를 만든다. 사용자가 뷰포트를 조작해 직접 캡처한다. 기존 RL 환경·학습 로그 변경 없음. [실행·검증](../02_implementation/logs/2026-11-26_contact_formation_photography.md). 후속: 위·옆 접근 × 가까움·6cm 추가 이격의4개 자세를 버튼으로 선택한다(`--pose`, `--retreat-cm`).

2026-11-26 **Prof Revision v0_3_2 구현·등록 완료**: v0_3_1 직접 상속, 힘 영향3–6cm smoothstep 완화·H 거리 민감도 중심 최대2배, Sweep100/이탈−40·Reach9.8·Formation0.1715·장애물변위−300(raw cap0.04). 성공3cm·TCP4m/s·관측·과업·PPO 보존. CPU60개, 실제16환경101step/부모model15550·보상 독립 검산·부분reset/terminal 로그,16환경PPO1회·checkpoint132개 tensor finite 통과. 기존8개 환경 전체Cfg/PPO·등록/정의 보존 확인. 장기 행동 개선 미검증. [계약·학습 명령](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-v0_3_2) · [검증·미검증 범위](../02_implementation/logs/2026-11-26_prof_revision_v0_3_2_implementation.md). 아래 명세 작성 단계의 '구현 전'은 이력이다.

2026-11-26 **정밀 도달 개발명세 후속 수정**: v0_3_1 상속 새 환경·성공3cm 유지·이름v0_3_2 제안. 거리 전환/H는 유지하되 최신 사용자 지시에 따라 Reach4.9→9.8,Formation0.245→0.1715,이탈−20→−40(이전 제안−100 폐기). 장애물 원시cap0.04에254,165step 중 도달0·최대21%여서weight−150→−300,cap유지. 최신512episode 순보상12.477→13.549,진입 후 실패도11.801→12.215. +100/−40은왕복 합≤0 보장 없음. **환경 구현·새 학습 전**. [최신 개발명세·cap 조사](environments/2026-11-26_PROF_REVISION_V0_3_2_SPEC.md) · [변경 이력·검증](../02_implementation/logs/2026-11-26_prof_revision_precision_spec.md).

2026-11-26 **v0_3_1 힘→OBB 이동 방향 보상 재평가 완료**: model15550의 기존 실제 Play512episode를 같은 궤적으로 재계산. Sweep6.734→각도만 교체6.938(+3.0%)→수평 힘1N 조건 제거7.266(+7.9%). 보상은 충분히 발생하지만 진입 후 실패157건도 순보상11.801→12.422, Formation 양의 비중44.6%·Sweep 첫2초99.0%로 정착 문제 해결 근거는 아님. 환경 수정·새 Play·재학습 없음. 전체step 독립 scalar 재검산 및 원본 재구성 통과. [식·방향·구간·대안 비교](../02_implementation/experiments/2026-11-26_prof_revision_motion_alignment.md) · [작업 기록](../02_implementation/logs/2026-11-26_prof_revision_motion_alignment.md).

2026-11-26 **Prof Revision v0_3_1/model_15550 방향별 실제 Play 분석 완료**: seed42·43/64환경/첫4완료episode로334/512성공(65.23%, cluster95%60.55–69.92%). −X83.87%,+Y73.01%,+X51.11%,−Y54.82%.491건 목표 진입 중157건 최종 실패,−Y는165진입·74최종 실패로 목표 유지/overshoot가 주요 검토 대상. 이동 접촉96.29%·순이동 각도 오차8.12°지만 초기1초/근거리 힘 오차18.47°/86.54°. Formation은+6.853(양의 예산46.2%)·비접촉 지급22.3%, 손가락 실제 접촉과 기여 순위 불일치. **환경·계수 수정 없음**, 수식·raw terminal 재검산·원본20step 계측 동등성 통과. [최종 보고서·방향별 위치/16항 timeline/손가락](../02_implementation/experiments/2026-11-26_prof_revision_v0_3_1_play_analysis.md) · [계측·검증](../02_implementation/logs/2026-11-26_prof_revision_v0_3_1_play_analysis.md).

2026-11-25 후속: **Hard-v0_3 배치 편향 수정**. 사용자가 지적한 코너·바둑판/일렬 패턴은 한 방향 극값부터 채우는 점수에서 재현했다. 객체별 무작위 셀 우선순위로 변경, 밀기 최소 공간·상호/벽1cm·0–10개·목표·yaw·형상·보상·PPO 보존. 실제 형상 전후 각각206,848배치 실패0, sparse 내부 비율0→77.8%,2048행2.72→2.74ms.37개 검사·64환경20reset/100step 통과. [비교 그림·현재 계약](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-hard-v0_3) · [최종 대조·검증](../02_implementation/logs/2026-11-25_prof_revision_hard_v0_3_implementation.md#후속-장애물-분산-배치-수정).

2026-11-25 **Prof Revision 3개 checkpoint의 장애물 변위 비용 분석 완료**: v0_1/13850·v0_2/15200·v0_3/7650을 새로 headless Play 각256episode(총768)·학습 로그 대조. v0_3에서1cm 이상 이동25/224건 중13성공.1–5cm 구간은 평균 비용−0.452/양의 보상+6.070(7.45%)인 반면5cm 이상5건은−10.189/+4.887. 현재 제곱 변위×시간 비용은 큰 지속 이탈에 강하지만 작은·짧은·늦은 이동에 약하다. 수식 재계산 오차≤6.23e−9, cap 도달0, 손–장애물 접촉 비용도 새 Play에서0. 즉시 최대 이탈 증가 비용 보완을 권고했으며 **환경·보상 계수는 변경하지 않았다**. [최종 보고서·timeline·원시 근거](../02_implementation/experiments/2026-11-25_prof_revision_obstacle_displacement_analysis.md) · [수집·검증 기록](../02_implementation/logs/2026-11-25_prof_revision_obstacle_displacement_analysis.md).

2026-11-25 **최신 학습 상태·연구 방침 확정**: v0_1은 당기는 동작 부재, v0_2는 접촉 시 Joint 급증을 피하는 물체 옆 접근·정지·순간 급이동 반복으로 원하는 수준에 미달하여 사용자 의도적으로 학습 중단. **v0_3는 학습 지속**하며 Joint Velocity 강제 종료 대신 EEF/TCP 선속도 종료로 전환하기로 확정했다. v0_3를 계승해 **Hard-v0_3는 고난도에서 기본 구성의 유효성**, **v0_3_1은 손가락 자세 개선**을 각각 검증한다. 사용자 보고이며 원격 프로세스 확인은 하지 않았다. [최신 계통·학습 기록](../02_implementation/environments/PROF_REVISION_FAMILY.md).

2026-11-25 **Prof Revision v0_3_1 추가**. v0_3 직접 상속, 실제 v1의 손가락별 거리×양방향 cos² 합산만 활성화했다. weight0.245 유지, v1 관절 종료 사건 비용·weight0.3675 미도입. 원통·목표6–12cm·장애물0–6개·TCP4m/s·나머지 부모 전체 보존.32개 검사·4환경 live·16환경 PPO1회 업데이트 통과, 장기 개선 미검증. [계약](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-v0_3_1) · [검증](../02_implementation/logs/2026-11-25_prof_revision_v0_3_1_implementation.md).

2026-11-25 **Prof Revision Hard v0_3 구현·검증 완료**. v0_3 직접 상속, 목표 최소5cm·인위적 상한 제거, 장애물0–10개, 환경 생성 시8종 타겟 선택. 부모 전체 구성·PPO 대조,36개 자동 검사·64환경20회 reset/510step·204,800개 sampler stress 통과.2048행 sampler 중앙값 부모16.36ms/Hard2.46ms. 타겟 형상은 reset 때 바꾸지 않으며 장기 학습 성공률은 미검증. [계약·실행](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-hard-v0_3) · [기록](../02_implementation/logs/2026-11-25_prof_revision_hard_v0_3_implementation.md).

2026-11-25 **Prof Revision v0_3 `model_7650` 실제 Play 분석 완료**: seed42·43/64환경/첫4episode,389/512성공(75.98%), 구역3은39.33%. 이동 접촉96.60%지만 Sweep99.86%가 초기2초에 집중·목표 진입 후 최종 실패62회·약지 중심 자세. 동일 trajectory에서 target3.37kN/whole-hand normal3.29kN인데 raw mount9.73N/pure F/T거의0인 사례 재현. **F/T 물리적 충실도와 raw incoming-joint-wrench 경로는 미해결**이며 원인 확정·환경 수정은 하지 않았다. 보상·성공 수식 일치와 센서 물리 검증을 구분한다. [최종 보고서·전체 데이터](../02_implementation/experiments/2026-11-25_prof_revision_v0_3_play_analysis.md) · [계측·검증](../02_implementation/logs/2026-11-25_prof_revision_v0_3_play_analysis.md). 아래 학습 현황은 마지막 사용자 보고이며 이번 평가로 원격 학습 상태를 확인한 것은 아니다.

2026-11-24 **과거 학습 현황(위2026-11-25 보고로 대체)**: 현재 `.30`=v0_3, `.180`=v0_2, `.250`=v0_1만 학습 중이며 나머지는 사용자가 직접 종료했다. v0은 약6000iter에 우회 Joint 종료 원인 조사로 중단, Reach5cm는 v0과 결과 차이가 없어 같은 이유로 중단·향후 사용 안 함. v0_1은 매우 느리지만 성공률 조금씩 상승(사용자는 경험상 실패 가능성을 높게 평가). v1은 예상보다 학습이 양호했으나 Joint 문제 우선 해결을 위해 중단했다. 당시에는 이전 v1 학습 중 보고를 대체했으며 원격 프로세스 확인은 하지 않았다. [계통·서버·결과](../02_implementation/environments/PROF_REVISION_FAMILY.md).

[Prof Revision 계통 설명·학습 위치·결과 메모](../02_implementation/environments/PROF_REVISION_FAMILY.md) — v0와 직접 자식5개·Hard 및 v0_3_1 파생의 구성 및 실험 기록 진입점.

2026-11-24 후속: **Prof Revision v0_3** 추가. v0 직접 자식, 면 계수1 통일·팔 관절 속도 종료 제거·UR5e 마지막 링크 `wrist_3_link` 원점의 선속도 >=4m/s 실패 종료. EEF offset 속도와 구분하며 새로운 비용은 추가하지 않는다. 나머지 부모 구성 보존. [계약](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-v0_3) · [검증](../02_implementation/logs/2026-11-24_prof_revision_v0_3_implementation.md).

2026-11-24 후속: **Prof Revision v0_2 구현·등록 완료**. v0 직접 자식으로 면 계수1 통일·팔 속도0.8 초과 연속 제곱 비용·속도 종료 사건−3을 적용한다. Formation·종료·관측·제어·PPO 수치 보존. 장기 행동 개선은 미검증. [명세](environments/2026-11-24_PROF_REVISION_V0_2_SPEC.md) · [구현·검증](../02_implementation/logs/2026-11-24_prof_revision_v0_2_implementation.md).

2026-11-24 후속: **Prof Revision v0_1 추가**. `Inspire-Sweep-Prof-Revision-v0_1`은 v0 직접 자식으로 `arm_joint_failure` 일회−3.0만 추가한다. Formation 식·weight0.245·Reach10cm·관측·제어·종료·PPO 수치를 보존한다. 로그 `inspire_sweep_prof_revision_v0_1`. [계약·실행](../02_implementation/environments/PROF_REVISION_V0.md#prof-revision-v0_1) · [검증 기록](../02_implementation/logs/2026-11-24_prof_revision_v0_1_implementation.md).

2026-11-24 후속: **Prof Revision v1 구현·등록 완료**. Prof Revision v0 직접 자식으로 팔 속도 종료 사건 비용 `arm_joint_failure` 일회−3.0을 추가하고, Formation을 손가락별 거리 점수×지문 Normal의 양방향 코사인 제곱의 합으로 변경했다. weight0.245→0.3675, raw 범위0–5이며 평균화하지 않는다. Reach10cm·기존 면 선호·관측·종료·물리·PPO 보존. CPU58개·GPU4환경 smoke·16환경 PPO1회 업데이트 통과, 실제 팔 속도 종료4건에서 각각−3.0 확인. 장기 자세·종료율·성공률 개선과2048환경 collection은 미검증이다. [개발 명세](environments/2026-11-24_PROF_REVISION_V1_SPEC.md) · [구현·검증](../02_implementation/logs/2026-11-24_prof_revision_v1_implementation.md).

2026-11-24: **`Inspire-Sweep-Prof-Revision-Reach5cm-v0` 추가**. Prof Revision v0 직접 자식으로 `reach_near_radius`만0.10→0.05m로 변경했다. Reach식·weight4.9·목표점·관측·Formation·Sweep·종료·물리·제어·PPO 수치를 모두 상속한다. PPO 로그 이름만 분리했으며 부모 코드와 기존 등록은 보존했다. 사용자 요청으로 GPU·Isaac Sim·학습 없이 표준 라이브러리 정적 검사만 수행했다. [계약](../02_implementation/environments/PROF_REVISION_V0.md#reach5cm-v0) · [기록](../02_implementation/logs/2026-11-23_prof_revision_v0_implementation.md).

2026-11-24 후속: **Prof Revision v0 관측 정정 완료**. `Inspire-Sweep-Prof-Revision-v0`에 기존 손 관절6D를 복원하여 EEF→손 관절→Finger Pose 순서로 두고 타겟·장애물 OBB 방향을 full3D xyzw quaternion으로 변경했다. policy108D·obstacles176D·encoder176→128→64→32→16·본체124D·export284D다. 초기 snapshot/추적 분리·가장 넓은 타겟 조각·Formation0.245·가시 중심 보상/성공·공통 손끝 Frame 규칙은 유지한다. CPU202개·4환경GPU smoke 통과,2048환경×36step×32회 collection 평균5.7823초·최대6.609초로 모두10초 미만(권장5초 미달). loss/모델/optimizer/checkpoint 유한·양쪽 encoder 갱신 확인, 장기 성공률은 미검증이며 이전99/128D checkpoint와 호환되지 않는다. [환경 안내](../02_implementation/environments/PROF_REVISION_V0.md) · [명세](environments/2026-11-23_PROF_REVISION_V0_SPEC.md) · [후속 변경·검증](../02_implementation/logs/2026-11-23_prof_revision_v0_implementation.md).

2026-11-23: **Single Contact Zone3 v0 추가**. `Inspire-Sweep-Single-Contact-Zone3-v0`는 Single Contact v0 직접 자식이다. 목표 방향만 Zone3(선반 +X/6시 ±30°)로 제한하고 Sweep 진행50→100·후퇴−10→−20을 적용했다. 초기 타겟 원판·거리6–12cm·배치/IK·접촉·중심 Reach·관측·제어·종료·PPO는 부모 보존, 로그 `inspire_sweep_single_contact_zone3_v0`. CPU66개·전체 설정 대조·기존 정의/등록 AST 보존 검사 통과. 사용자 요청으로 GPU·Isaac Sim·학습 미실행, 실제 reset/장기 성능 미검증. [환경 계약](../02_implementation/environments/SWEEP_V0.md#single-contact-zone3-v0) · [개발·검증](../02_implementation/logs/2026-11-23_single_contact_zone3_v0.md).

2026-11-22: **Sweep v0·Single Contact v0/v1 공통 action 안정화**. `SweepEnvCfg`에서만 손6D를 [0,1] 비율(0펼침·1굽힘)로 매핑, 손 속도 weight −0.01→−0.03, Arm/Hand action-rate raw cap100, action-limit weight −3.0·raw cap10을 적용했다. 계통 밖 기본 동작·PPO는 보존한다. 기존 rad 출력 checkpoint와 손 의미가 달라 새 학습 기준이다. [계약](../02_implementation/environments/SWEEP_V0.md#행동과-제어) · [변경·검증](../02_implementation/logs/2026-11-22_sweep_action_stability.md).

2026-11-21 후속 **Single Contact v1 구현·등록 완료**. 아래 명세 작성 당시의 미구현 상태를 갱신한다. `Inspire-Sweep-Single-Contact-v1`는 v0 직접 자식이며 Reach5cm/4.9·구역3 +15° 고정점·수평 signed 방향30°/p4·팔 종료−3을 구현했다. 기존 물리 step 루프·부모 함수19개 정의·기존 등록 보존, 전체 Cfg 대조에서 요청한 보상3개 외 차이 없음. CPU196개·RTX4070 GPU4환경11step·부분/자동reset·16환경 PPO1회 업데이트 통과. trace/초기 world pose/모델은 `outputs/sweep_single_contact_v1`, 기존 `logs/rsl_rl` 불변. 성공률·장기 학습 개선은 미검증. [구현 계약](../02_implementation/environments/SWEEP_V0.md#single-contact-v1) · [개발·검증·실행](../02_implementation/logs/2026-11-21_single_contact_v1_implementation.md).

2026-11-21 **Single Contact v1 개발 명세만 작성, 미구현**. v0 직접 상속 예정. 최신 정정으로 Reaching은 이동 접근점까지**5cm** 초과 거리의 대칭 변화·weight**4.9**(기존 성공82개 재계산 약29.84:70.16), 일반 구역1/2/4 접근점은 외접 원 반대편이다. **예외는 구역3(당기기) 전체이며,12시에서 시계방향+15도 단일점을 사용한다. 구역1 예외가 아니다. 접근 방향/반경은 물체 회전에 영향받지 않고 중심 이동만 따라간다.** 면 계수1.5/0.7/중립1 유지, signed 방향30도/p4, Joint 종료 일회-3.0. 거리별 결합·감속·주먹 강제는 제외. [최종 명세](environments/2026-11-21_SINGLE_CONTACT_V1_SPEC.md) · [산정·검증 한계](../02_implementation/logs/2026-11-21_single_contact_v1_spec.md). 환경 등록·소스 수정·학습은 하지 않았다.

2026-11-21 사용자 보상 수정안 정정(미구현): Reaching은 실시간 손–물체 거리의10cm 초과분 감소/증가를 대칭 보상/비용으로 평가하며 최소기록 방식은 폐기한다. Joint 속도 종료 일회−3.0, 손끝/주먹 강제 없음. 거리별 방향·정밀도 결합은 보류. 좌우120도 구역의 오른쪽 손등/왼쪽 손바닥 설정을 코드·13방향 probe로 확인했고 음수 방향 함수 후보 그래프/CSV를 저장했다. [제안·그래프·검증 범위](../02_implementation/logs/2026-11-21_reward_revision_proposal.md).

2026-11-21 후속: **교수님 지시 기반 보상 timeline**. Single Contact 동일128개 초기 scene/관측 bank로0·1000·4000·8000·12000·15800의768episode를 현재 보상으로 재평가했다. 성공률0/29.69/50.00/44.53/50.78/64.06%.15,800 평균 Reach7.012·Sweep3.251·전체9.543, 목표 밖 정지 중 양의 순보상 지속을 확인했다. 원값·가중 rate·dt 적용값·문턱 입력·초기 상태·해시·소스312개 snapshot과약231MiB trace를 `outputs/reward_timeline/model15800_family`에 보관했다. 최종 `reviewed_analysis`. 환경·보상·가중치·학습 로그 불변. [분석·교수님 지시 대조](../02_implementation/experiments/2026-11-21_single_contact_reward_timeline.md) · [계측 변경·검증 한계](../02_implementation/logs/2026-11-21_reward_timeline_instrumentation.md).

2026-11-21: **Single Contact `model_15800` 실제 Play 평가**. wr8/2026-11-20_20-56-01 체크포인트, seed42·43 각64환경의 첫5episode 총640회에서432회 성공(67.50%). 구역별 성공률1/2/3/4=80.00/70.45/6.48/89.40%. 실패는 팔 속도80회·목표 밖 timeout128회, 낙하/전도·선반 실패0회. 구역1은 손등 의도와 달리 분류된 접촉의 손바닥 하중95.98%; 다만 이동 접촉72.42% 미분류. 구역3은 성공7회뿐이며 성공 시 힘 각도34.36°·실패 시65.64°. 환경·보상·학습 로그 불변, 분석기만 확장. 별도20초3시점 영상 포함. [측정 정의·전체 결과·한계](../02_implementation/logs/2026-11-21_single_contact_model15800_play.md).

2026-11-20 최신 사용자 보고: **`.180`: `Inspire-Sweep-v0`, `.250`: `Inspire-Sweep-Single-Contact-v0`(약칭 Contact-v0) 학습 중**. 이전 환경은 Pull/Push 외에서 상당히 성공했지만 손등으로만 밀려는 편향이 관찰되어 방향별 손바닥/손등 선호를 추가했다. 기존 관찰은 사용자 보고이며 새 환경의 편향 개선·최신 성공률은 미확인이다. [Sweep 계통·비교·학습 현황](../02_implementation/environments/SWEEP_FAMILY.md) · [Sweep-v0 상세](../02_implementation/environments/SWEEP_V0.md). 아래의 개발 당시 학습 미실행 및 이전 서버 배치 기록과 구분한다.

2026-11-20 후속: **`Inspire-Sweep-Single-Contact-v0`** 추가. Sweep v0 직접 자식, 최근3 policy step 중2회 인정 여부를 boolean으로 판정, 보상 계수1/0. 후속 정정으로 count20/0 표현도 제거했고 자식 state에는 contact_count 필드가 없다. 부모 누적 방식·높이·현재 힘 조건·모든 설정 보존, PPO는 로그 이름 `inspire_sweep_single_contact_v0`만 변경. CPU110개·GPU4환경8step/부분reset/이력probe 통과, 학습 미실행. [계약](../02_implementation/environments/SWEEP_V0.md#single-contact-파생-환경) · [개발·검증](../02_implementation/logs/2026-11-20_sweep_single_contact.md).

2026-11-20 후속: **독립 `Inspire-Sweep-v0`** 추가. EnvCfg/PPO Cfg는 Isaac Lab 기반 직접 상속, 별도 runtime 진입점·공통 lifecycle 재사용. v2-Test-ActionPenalty-LinearReach 기능 기준, 구역1/2 손등·3/4 손바닥1.5/반대0.7, Deadzone0°·Pull/Push60°·좌우120°, 활성5개 커리큘럼 삭제·50N/-0.04/30N/3Nm/-0.1 고정, 관측만 F/T clip÷한계로 [-1,1]. 물리 reward 보존. CPU116개·RTX3090 GPU4환경8step/부분reset 통과, 학습 미실행. 로그 `inspire_sweep_v0`. [계약](../02_implementation/environments/SWEEP_V0.md) · [개발·검증](../02_implementation/logs/2026-11-20_sweep_v0.md).

2026-11-20 후속: `Inspire-Sweep-Only-v2-Test-ActionPenalty-LinearReach` 추가. v2-Test-ActionPenalty 직접 상속, Reach만 weight0.8·10cm plateau·45cm에서0인 선형식으로 교체했다. 초기 거리·episode 길이 배율 제거, Sweep50/−10/count÷20·Deadzone0°·ActionPenalty·나머지 구성 유지. 로그 `inspire_sweep_only_v2_test_action_penalty_linear_reach`. CPU108개·RTX3090 GPU4환경8step·부분reset/추가step 통과, 학습 미실행. [계약](../02_implementation/environments/SWEEP_ONLY_FAMILY.md#linearreach-파생-환경) · [개발·검증](../02_implementation/logs/2026-11-20_sweep_only_v2_test_action_penalty_linear_reach.md).

2026-11-20: `Inspire-Sweep-Only-v1-ActionPenalty` 추가. v0 직접 상속, 물체 옆 IK·Reach 없음·Deadzone30° 유지, Sweep50/−10/count÷20과 공통 ActionPenalty 적용. 로그 `inspire_sweep_only_v1_action_penalty`. 기존 ID·서버별 학습 현황은 그대로다. [변경·검증](../02_implementation/logs/2026-11-20_sweep_only_v1_ik_action_penalty.md).

2026-11-20 최종 학습 배치: **`.250`은 `Inspire-Sweep-Only-v2-Test-ActionPenalty`, `.180`은 `Inspire-Sweep-Only-v1-Test-ActionPenalty` 학습 중, `.30`은 학습 없음**. 계수·카운트 변경(v1_2)의 효과가 없다고 잠정 가정하고 두 실행 모두 progress50·retreat−10·count/20을 사용한다. 효과 부재의 확정이나 새 성공률 보고는 아니다. [최신 상태](../02_implementation/environments/SWEEP_ONLY_FAMILY.md#현재-학습-현황-2026-11-20-사용자-보고).

2026-11-20 이전 사용자 학습 보고(후속 배치로 갱신): **`.180` v1_2-Test는 중단 없이 성공률20% 미만, `.250` v2-Test는 약10k에서50% 수준을 기록했으나 중단, `.30` v1-Test는 약5k에서20% 수준을 기록했으나 중단**. v1의 추가 상승은 사용자 기대이며 미검증이다. 기존 환경 실행 결과이며 새 ActionPenalty의 결과가 아니다. 기존11월19일 실행 중 기록보다 이 상태가 우선한다. [관찰·원인 가설·검증 경계](../02_implementation/logs/2026-11-20_sweep_only_training_status.md).

2026-11-20: Sweep Only 기존 6종 각각에 `-ActionPenalty` 직접 파생 환경을 추가했다. 원본 ID 보존, wrapper clip 해제 후 팔 ±π/2·손 URDF 한계는 Action term에서 실행 제한한다. 원본 출력의 팔/손 범위 초과 비용 각 −0.03 추가, 기존 Action 변화 L2는 원본 이력으로 계산한다. Last Action 관측은 기존 ±π/2 유지, 모델·IsaacLab·Sweep 보상·Deadzone 불변. [변경·검증](../02_implementation/logs/2026-11-20_sweep_only_action_penalty.md).

2026-11-19 최종 사용자 학습 현황: **`.30`에서 v1-Test, `.180`에서 v1_2-Test, `.250`에서 v2-Test를 모두 학습 중**이다. v2는 처음 실패한 것으로 판단했으나 약 2000 iteration부터 성공률 상승 경향이 보여 컴퓨터를 바꿔 시도 중이다. 이전 Deadzone 제거 실험 보류 방침과 v1_2 학습 예정 상태는 이 보고로 갱신한다. v1의 약 20%는 이전 보고값이며 최신 수치는 미보고다. 원격 로그 재검증이나 실행 없이 사용자 보고로 기록했다. [계열·버전·학습 현황 안내](../02_implementation/environments/SWEEP_ONLY_FAMILY.md).

2026-11-19: `Inspire-Sweep-Only-v2_2-Test`는 v1_2-Test 직접 자식으로 Deadzone만 **0° 고정**이다. 보상 100/−25·원시 접촉 카운트와 나머지 조건 유지, 로그 `inspire_sweep_only_v2_2_test`. GPU·Isaac Sim 없이 표준 라이브러리 기반 코드 검사를 통과했다.

2026-11-19: `Inspire-Sweep-Only-v1_2-Test`는 v1-Test 직접 자식이다. 접촉 카운트 정규화를 끄고 정방향 100·역방향 −25로 설정하여 동일 상태에서 v1 대비 정방향 40배·역방향 2.5배다. Deadzone 30°와 나머지 조건은 유지하며 로그 이름은 `inspire_sweep_only_v1_2_test`다. CPU 코드 검사만 수행했고 GPU·Isaac Sim·학습은 실행하지 않았다.

2026-11-19: `Inspire-Sweep-Only-v2-Test`는 v1-Test 직접 자식으로 목표 방향 Deadzone만 **0° 고정**이다. 보상 50/−10 및 나머지 구성 유지, 로그 `inspire_sweep_only_v2_test`. 학습 중인 GPU 보호 요청에 따라 GPU·Isaac Sim 실행 없이 CPU 정적 검사만 수행했다.

2026-11-19 후속: `--heavy-occlusion`으로 거의 가려진 물체가 있는 정면 사진24장을 `outputs/shelf_front_heavy_24`에 추가했다. 각 장면에2개씩 총48개 물체의 가시 면적이0.55–7.72%(92.28–99.45% 가림)임을 실제 mask로 확인했다. 기존48장은 보존했다. [강한 가림 검증](../02_implementation/logs/2026-11-19_shelf_front_photography.md#후속-거의-보이지-않는-강한-가림24장).

2026-11-19 후속: `photograph_shelf_front.py --occlusion`으로 물체8개의 부분 가림 정면 이미지24장을 `outputs/shelf_front_occluded_24`에 추가했다. 장면마다 실제 mask로2–4쌍의 부분 가림을 확인했으며 기존 무가림24장은 보존했다. [후속 검증](../02_implementation/logs/2026-11-19_shelf_front_photography.md#후속-부분-가림-사진24장-추가).

2026-11-19: 로봇 없는 선반·물체8개 정면 사진24장을 `outputs/shelf_front_24`에 생성했다. 현재 source8종·scale 범위를 재사용하고 촬영용 가림 방지 배치·수평 직교 카메라를 사용한다. 기존 학습 환경은 변경하지 않았다. [촬영 실행기·검증](../02_implementation/logs/2026-11-19_shelf_front_photography.md).

2026-11-19: UR5e–Axia80–오른손 RH56E2의 비학습 촬영 실행기 `scripts/photograph_robot.py`를 추가했다. Sweep Only와 같은 로봇 factory를 재사용하며5개 PNG 구도·수동 뷰포트 촬영·정적 USD를 제공한다. 기존 학습 환경은 유지한다. [실행·검증 기록](../02_implementation/logs/2026-11-19_robot_photography.md).

2026-11-19: `Inspire-Sweep-Only-v1-Test`를 `Inspire-Sweep-Only-v0-Test` 직접 자식으로 추가했다. `sweep_progress=50`, `sweep_retreat=−10`만 변경하며 로그 이름은 `inspire_sweep_only_v1_test`다. 부모의 30/−20과 나머지 환경은 유지한다.

2026-11-19 후속: Sweep Only 일반·Test의 `sweep_retreat` weight를 −38.91에서 **−20**으로 변경했다. 정방향 weight 30과 거리 식은 유지하고 Stabilize 두 환경은 기존 −38.91을 유지한다.

2026-11-19 후속: **Sweep Only 일반·Test에서 Phase 관측과 압착 페널티를 제거**했다. Phase는 내부 상태만 유지하고 Actor·Critic 직접 입력은 66D, obstacle 64D, export 130D다. Stabilize 두 환경은 변경하지 않았다. 기존 67D 모델 체크포인트는 직접 호환되지 않는다. [변경·검증](../02_implementation/logs/2026-11-19_stabilize_family_audit.md#sweep-only-phase-관측압착-페널티-삭제).

2026-11-19 **Stabilize/Sweep Only 네 환경 조건 검토·공통 코드 정리 완료**: 사용자 확인대로 `clip_actions=π/2`를 유지하고 미사용 14cm 필드를 실제 계산에 연결된 `sweep_contact_height_limit=0.12`로 정리했다. 상태 생성·초기 표면점 저장을 공통화했으며 CPU 211개와 네 ID 각각 GPU 4환경 reset·step·부분 reset 검사를 통과했다. Test도 단일 IK를 사용하며 초기 로봇 점유 공간 제외는 미적용이다. mask 대표점과 bbox 중앙점, 팔 전용 속도 종료 등은 [조건별 검토·변경·검증](../02_implementation/logs/2026-11-19_stabilize_family_audit.md)에 구분했다. [일반 Sweep Only 상세 설명](../02_implementation/environments/SWEEP_ONLY.md)을 추가했으며 이번 정리 후 2048환경 학습 성능은 재측정하지 않았다.

2026-11-19 **일반 Sweep Only 물체 옆 초기화 성능 개선 완료**: `Inspire-Sweep-Only-v0`가 RTX3090·2048환경·headless·seed42·32회 전부 collection10초 미만(collection 중앙값8.322초·최대9.579초)을 기록했다. 실제 hull의 GPU 분리 증명+기존 LP fallback, 경계 재검사를 포함한 GPU SAT·FK·채택 FK 재사용, 로봇 점유 검사와 장애물 셀 선택의 GPU 처리를 적용했다. 손의 밀기 반대편 위치·RED·로봇 비겹침·분포·관측·보상·PPO를 유지했다. 일반 Stabilize도 공통 초기화 계산을 사용하며 Stabilize 보상 자체는 이번 범위가 아니다. Test 경로는 보존한다. [병목·변경·실제 배치·측정·한계](../02_implementation/logs/2026-11-19_sweep_only_ik_performance.md).

2026-11-19: 두 Stabilize/Sweep Only `-Test`에 GUI 대표 표면점 빨간 마커를 추가했다. 초기 관측 위치에 고정되며 물리 속성이 없다. 일반 headless에서는 생성하지 않는다. [비활성 물체 간섭 검토와 검증](../02_implementation/logs/2026-11-19_stabilize_surface_markers.md).

2026-11-19 **일반 IK 환경에도 공통 성능 개선 적용**: `Inspire-Stabilize-Sweep-v0`와 `Inspire-Sweep-Only-v0`에 대표점 GPU 배치·고정 COM cache·비활성 XY 주차·중복 native 기록 생략을 연결했다. 일반 배치는 로봇 점유 공간 검사를 유지한32행 처리/fused RED이며,4후보 IK·충돌 메쉬·실패 행8회 추가 재추출·손 방향/높이·보상/PPO는 유지한다. Test 초기화 경로는 보존한다. CPU132개·일반 Stabilize GPU4환경 실패 주입·Sweep Only GPU64환경8seed 통과. 아래 Test의10초 미만 수치는 일반 환경의 측정값이 아니다. [후속 변경·검증](../02_implementation/logs/2026-11-19_stabilize_parent_performance.md).

2026-11-19 **Stabilize/Sweep Only Test 성능 개선 완료**: 두 `-Test`만 대표점 GPU 배치 처리·배치 셀 선택·고정 COM cache·중복 reset 생략을 적용하고 비활성 물체 주차를 작업 영역 밖 XY 격자로 옮겼다. RTX3090에서 각각2048환경·headless·seed42·32회가 모두10초 미만이었다. Stabilize 중앙값8.81/최대9.44초, Sweep Only8.69/9.18초. 관측1mm·활성 배치/RNG·보상/Gate·horizon36·PPO8×4 유지, CPU131개·양쪽 GPU64환경 검증 통과. 최초 시뮬레이터 생성은 시간 지표에서 제외하며 장기 행동 평가는 미완료다. [변경·실행·검증·한계](../02_implementation/logs/2026-11-18_stabilize_sweep_performance.md).

2026-11-18 **Finger 초기화 Test2종 추가**: `Inspire-Stabilize-Sweep-v0-Test`와 `Inspire-Sweep-Only-v0-Test`가 각각 원본을 상속한다. 사용자 선택에 따라 Finger 공통 원형 배치·기본 방향 단일 Warp IK를 재사용하고 대표 표면점 관측은 유지한다. 후속 요청으로 Test에만 Finger Reach(weight30)를 추가했다. 나머지 보상/Gate 및 기존 두 환경은 보존한다. Test는 원본의5mm 초기 높이·충돌 hull/4후보/8회 복구를 사용하지 않는다. [차이·실행·검증 범위](../02_implementation/environments/STABILIZE_SWEEP.md#finger-초기화-test-환경).

2026-11-18 **Sweep Only 파생 환경 추가**: `Inspire-Sweep-Only-v0`는 Stabilize 부모를 상속하고 안정화 점수·초기 이동/회전 비용·Gate를 제거한다. 초기 관측부터 Sweep(phase1), 압착 및 모든 나머지 보상·초기화 복구·관측·제어·종료는 유지한다. 별도 PPO 로그 이름 `inspire_sweep_only_v0`. CPU43개·GPU4환경 검증 통과, 장기 학습 미실행. [차이·실행·검증](../02_implementation/environments/STABILIZE_SWEEP.md#sweep-only-파생-환경).

2026-11-18 **독립 Stabilize → Sweep 구현·검증**: 후속 `$implement` 지시로 `Inspire-Stabilize-Sweep-v0`를 추가했다. 초기 표면점 관측, 제한된 reset, 실제 COM 접촉 계측,30sample Gate, 단계별 보상·timeout과 독립 PPO를 연결했다. 초기 자세 변경 후, 사용자가 **IK 실패 행만 다른 배치로 복구**하도록 요청했다. 후속 방향·높이 정정으로 손바닥은 항상 로봇 기준 왼쪽을 향하고 오른쪽 밀기는 손등을 사용한다. 손 하단은 실제 충돌 정점 기준 상판 위5mm에 맞추며 손목 고도각0°/+2°를 최대4후보로 검사한다. 좌우 목표 분포는 유지하되4후보 실패 행만 타겟·목표를 최대8회 추가 재추출한다. 성공 행을 보존하고 정책 Termination·보상에 초기화 실패를 섞지 않는다. 최초 포함9배치가 모두 실패하면 진단 오류로 중단한다. 검증 범위는 상세 설명·개발 로그를 따른다. Ticket10 행동 평가는 여전히 미완료다. [상세 환경 설명](../02_implementation/environments/STABILIZE_SWEEP.md) · [명세](environments/2026-11-18_stabilize_sweep_spec.md) · [구현·검증·한계](../02_implementation/logs/2026-11-18_stabilize_sweep_implementation.md).

2026-11-18 **실제 가시 메쉬 표면점으로 수정·사용자 확인 완료**: `surface_point` 뷰어 기본을 OBB 근사에서 실제 USD 시각 메쉬의 GPU 광선 질의로 변경했다. 기본 1 mm, 가시 mask 면적 중심 대표점 및 bbox 중앙 비교 옵션. 사선 원근·자유 검토 카메라와 고정 관측 분리, 실제 mask 창 추가. 사용자가 현재 결과를 수용하고 기록을 요청했다. 이전 박스 근사 설명은 과거 방식이며 최종 환경에는 아직 연결하지 않았다. [변경·원리·검증·후속 기준](../02_implementation/logs/2026-11-18_surface_point_mesh.md).

2026-11-18 **정면 대표 표면점 벤치**: 별도 `src/surface_point`에서 유한 높이 정면 노출 영역의 대표 표면점을 기존 관측 OBB·원본 OBB와 비교한다. 이미지 없이 박스 근사 기하를 사용하며 실제 메쉬 표면은 미측정. Simple/fixture GPU 검증 및 CPU 29개 테스트 통과. [변경·수치·실행](../02_implementation/logs/2026-11-18_surface_point_bench.md).

2026-11-18 **OBB 중심 Gaussian 원리 문서**: 현재 조회 방식의 입력·사전 표·후보 재관측·가중치·평균/공분산·예외·확률 해석을 코드 참조 없이 읽는 [독립 설명](../02_implementation/environments/OBB_CENTROID_GAUSSIAN_METHOD.md)에 정리했다. 계산 동작 변경 없음.

2026-11-18 **Gaussian 조회 가속**: 8종 사전 기하 표와 최대 16개 후보 검증을 뷰어 기본값으로 적용했다. RTX 3090 반복 Reset부터 전체 표시까지 중앙값 238 ms(9회), 첫 렌더 Reset 1.43초. 기존 추정기는 비교용으로 유지한다. 미보정 근사 모델이며 최종 환경 미연결. [변경·측정·한계](../02_implementation/logs/2026-11-18_centroid_lookup_acceleration.md).

2026-11-18 **Gaussian 가시성 보완**: 얇은 타원만 표시하던 뷰어에 밀도 색상 mesh·90% 경계와 관측별 확대 XY 밀도 패널을 추가했다. 계산 대기/ON/OFF를 명시하고 실제 공분산은 보존한다. [변경·검증](../02_implementation/logs/2026-11-18_gaussian_density_visibility.md).

2026-11-18 **Gaussian 뷰어 버튼 수정**: 계산 중 New placement·재관측을 막던 처리를 삭제했다. 이전 계산을 후보 평가 단계에서 취소하고 최신 요청만 실행하며 stale 결과를 폐기한다. CPU49개·GPU 실제 버튼 검증. [원인·검증](../02_implementation/logs/2026-11-18_centroid_viewer_buttons.md).

2026-11-18 **관측 OBB + Gaussian GPU 뷰어**: `src/centroid_belief/scripts/show.py`에서 기존 Simple 정지 장면의 관측별 Gaussian 평균·90% 타원을 비충돌 표시한다. 실제 RTX 3090 데스크톱에서 실행했으며 추정은 백그라운드로 진행한다. 기존 baseline/관측 코드는 보존하고 최종 환경 미연결이다. [변경·검증](../02_implementation/logs/2026-11-18_centroid_gaussian_viewer.md).

2026-11-18 **중심 확률 단일 Gaussian 출력**: `src/centroid_belief` 기본 API를 평균 2개·공분산 3개의 5값 출력으로 변경했다. 완전 관측 후보군을 먼저 재관측하여 템플릿 부분 관측 후보군과 함께 평가한다. 초기 비중 0.5와 3 mm 허용 오차는 미보정 모델 설정이다. 이전 KDE 결과는 보존하며 최종 환경 미연결이다. [실험·계약](../02_implementation/experiments/2026-11-18_obb_centroid_gaussian.md) · [변경 기록](../02_implementation/logs/2026-11-18_centroid_gaussian.md).

2026-11-18 **OBB 기반 전체 중심 확률 추정**: 별도 `src/centroid_belief`에서 관측 OBB만 입력받는 CPU 기하 추정기를 구현했다. 8종 OBB 근사 템플릿·중요도 표집·KDE를 사용하며 물리 시뮬레이션·학습·최종 환경 연결은 없다. 실제 YCB 치수와 확률 보정은 미검증이다. [실험 및 한계](../02_implementation/experiments/2026-11-18_obb_centroid_belief.md) · [변경·검증](../02_implementation/logs/2026-11-18_centroid_belief.md).

2026-11-18 **초기 부분 관측 OBB 통합 인계**: 독립 검토 패키지의 관측 계약·무제한 뷰어·가림 후보 선택·좌표 및 reset 연결·미확정 정책 입력을 [별도 인계](../02_implementation/environments/OBSERVED_OBB_INTEGRATION.md)에 정리했다. 최종 환경 미연결, GPU 라이브 검증 미완료. 검토용 배치 조건과 뷰어 무제한 실행을 학습 배치·episode 계약으로 자동 확대하지 않는다.

2026-11-13 **Simple17환경 EEF 높이12cm 통일·ForceDirection cosine**: 활성 보상 eef_height_limit를 모두0.12로 고정. Finger-ForceDirection-v0만 힘 방향 원점수를 signed cosine(정방향+1·직각0·반대−1)으로 변경했다.1cm 방향/접촉 예외·성공3cm·가중치0.33 유지. Semi-Prof 방향식·충돌/후퇴 높이는 유지. [변경·검증](../02_implementation/logs/2026-11-13_simple_height_cosine.md).

2026-11-13 **Finger-ForceDirection-v0 추가**: Finger-v0-Test 직접 자식. 기존 힘 방향 보상0.33 추가(방향 무시1cm·실제 접촉/수평1N 필요), 목표 내 접촉 간주3→1cm. 성공 종료/메트릭3cm·Clip·Last Action·PPO·기존 보상 보존. 장기 학습 개시 보고 없음. [계약·리뷰·검증](../02_implementation/logs/2026-11-13_finger_test_force_direction.md).

2026-11-13 **Simple 학습 현황 정정(사용자 보고)**: 기존 Finger-v1/v2·Semi-Prof-v0는 실패·방안 잠정 폐기. 과도한 손 동작 대응을 우선하며 현재 .180에서 Finger-v0-Test, .250에서 Prof-v2 학습 중. v1 실패 후 Test를 수정한 네이밍 혼선은 기록만 보존한다. 실제 Prof 변경 대상은 Prof-v1 자식 Prof-v2이며 Prof-v0 직접 수정이 아니다. [상태·경위](../02_implementation/environments/SWEEP_SIMPLE_ENVIRONMENTS.md#학습-현황과-후속-방향).

2026-11-13 **Prof-v2 손6축 후속 변경**: 해당 ID에만 Finger와 같은 drive6관절 관측·절대 rad 제어를 적용했다. 액션12D·policy66D+obstacles64D, PPO 모델·action-rate 손6채널·zero-radian reset 연동. Runner Clip±π/2·raw Last Action·팔1rad/s 종료·접촉 높이12cm 유지. Prof-v1/Finger 유지, 구8D Prof-v2 checkpoint 직접 재개 불가. [변경·검증](../02_implementation/logs/2026-11-13_sweep_simple_prof_v2.md#후속-변경-prof-v2-손6차원-관측제어).

2026-11-13 **Simple Prof-v2 추가**: Prof-v1 직접 상속. 팔 속도 종료1.0rad/s 고정·해당 커리큘럼 제거, Runner `clip_actions=π/2`, 접촉 조건부 Goal Distance/방향 비용의 EEF 높이15→12cm. Last Action은 Clip 후 raw 입력·tanh 제거, 보상식/계수 보존. CPU69개·GPU64환경/2iterations 검증, 장기 행동 개선 미검증. [변경·검증](../02_implementation/logs/2026-11-13_sweep_simple_prof_v2.md).

2026-11-13 **Finger-v0-Test Runner Clip**: 해당 ID에만 `clip_actions=π/2`를 적용한다. 12축 공통 Clip은 OSC scale 전이며, Last Action은 manager 입력 그대로(tanh·추가 Clip 없음), action-rate는 Clip 후 current/previous 값의 제곱합·cap 없음. 부모·v1·Wrench 유지. [변경·검증](../02_implementation/logs/2026-11-13_finger_v0_test_runner_clip.md).

2026-11-11 **전체 환경 Action 변화 비용 상한 제거**: 활성 inspire_sweep_baseline 전 계열의 action-rate 출력 cap과 관련 설정 제거. 가중치·입력 처리·다른 비용 상한 유지. 과거 문서의 action-rate cap100 설명보다 이번 계약이 우선한다. [기록](../02_implementation/logs/2026-11-11_action_rate_uncapped.md).

2026-11-11 **Finger-v1 속도 조건 변경**: 팔 속도 종료1.0rad/s 고정·해당 커리큘럼 제거·팔 비용−0.03. v2/Semi-Prof 및 세 Raw 자식에도 상속. 액션·Last Action·PPO 및 다른 일정 유지. [기록](../02_implementation/logs/2026-11-11_finger_v1_fixed_velocity.md).

2026-11-11 **Wrench 실행·관측 Clip 적용**: 참고 예제와 같은 센서 범위 Clip→Scale→모멘트 보정, 손6축 URDF Raw Clip, Last Action은 tanh 없이 Clip된 Raw12D. PPO 원본 샘플·기존 action-rate·고정1rad/s 종료 유지. [계약·검증](../02_implementation/logs/2026-11-11_finger_wrench_action_clipping.md).

2026-11-11 **Wrench 팔 속도 종료 수정**: 기존 Finger-v0-Wrench ID의 임계값을1.0rad/s 고정으로 변경하고 해당 커리큘럼만 비활성화했다. 부모·제어기·보상·다른 일정 보존. [후속 기록](../02_implementation/logs/2026-11-11_finger_v0_wrench_osc.md#후속-변경-팔-속도-종료10rads-고정).

2026-11-11 **Simple 최종 환경 문서 갱신**: Test/Wrench를 포함한15개 ID와 Finger 제어·종료 비교표, 프레임 차이 및 검증 범위를 정리했다. 코드 변경 없음. [기록](../02_implementation/logs/2026-11-11_sweep_simple_final_documentation.md).

2026-11-11 **Finger-v0-Wrench 추가**: Finger-v0 직접 상속, 팔 액션만 AXIA80 센서 원점·축 기준 wrench_abs OSC로 변경. 힘10N/모멘트1N·m scale, 중력 보상·기존 effort 방어 유지, native 모멘트 원점 보정. 손·관측·보상·종료·커리큘럼 보존. CPU67개 통과, GPU 미검증. [계약·검증](../02_implementation/logs/2026-11-11_finger_v0_wrench_osc.md).

2026-11-11 **Finger-v0-Test 추가**: Finger-v0 직접 상속, 팔 절댓값 관절 속도>1.0rad/s 실패 종료를 고정 적용하고 해당 임계값 커리큘럼만 제거했다. 나머지 구성·다른 커리큘럼·부모 환경 보존. CPU65개 통과, GPU/PhysX·학습 미검증. [변경·검증](../02_implementation/logs/2026-11-11_finger_v0_test_velocity_termination.md).

2026-11-11 **현재 계약: 원환경 롤백·Raw ID 분리**. 기존 Finger-v1/v2·Semi-Prof-v0를 실행 Clip·Clip된 Last Action·팔 비용−0.06으로 복원해 기존 ID로 play한다. Clip 제거·tanh Last Action·비용−0.03은 각 부모를 직접 상속한 Finger-Raw-v1/Finger-Raw-v2/Semi-Prof-Raw-v0로 분리했다. 속도 터미네이션 유지, Semi-Prof5% 상한 제거는 원환경에도 유지. [ID·play·대조·검증](../02_implementation/logs/2026-11-11_finger_raw_environment_split.md). 아래 직접 수정 이력은 이 결정으로 대체된다.

2026-11-11 **최종 후속 변경: Finger-v1/v2·Semi-Prof-v0**. 팔 Joint Velocity 비용−0.06→−0.03, 추가 Raw Action Clip 삭제, Last Action은 tanh(raw action)으로 복원했다. 제어·PPO·action-rate는 원본 Raw Action. 일반 Gaussian·초기 분포·속도 종료2→1rad/s(2000–5000/250)·Semi-Prof5% 상한 제거는 유지. 과거 bounded 정책 복원 아님. [변경·검증](../02_implementation/logs/2026-11-11_finger_raw_action_restore.md). 아래 동일 날짜의 사건 기록보다 이 계약이 우선한다.

2026-11-11 **Semi-Prof 중대 이슈 후속 수정**: 양의 `force_direction`이 부모 `wrench_change` 뒤에 배치되어 Wrench 활성화 시 순서 검사로 중단됐다. 사용자 후속 지시로 Semi-Prof의 양의 보상 연동5% 상한과 순서 의존을 제거했다. Wrench 변화량·가중치·일정·Gaussian 정책은 유지한다. 실제 RewardManager/커리큘럼 CPU 회귀와 관련92개 검사 통과, GPU 학습 미검증. [원인·검증 누락·수정](../02_implementation/logs/2026-11-11_semi_prof_reward_order_incident.md).

2026-11-11 **중대 이슈: Finger-v1/v2·Semi-Prof PPO gradient 비유한값**. 공유 tanh→atanh 정책의 포화·역복원 경로에서 동일 오류를 CPU 재현했다. 일반 Gaussian + 실행 직전 clip으로 수정: PPO 원본 샘플 보존, Last Action/action-rate는 clip 후 raw 값, 정규화 없음. 축별 초기 분포와 진단을 적용하고 구 tanh checkpoint 직접 Resume를 거부한다. 원격 실패 dump 미확보·GPU 장기 학습 미검증. [사건·근거·검증](../02_implementation/logs/2026-11-11_gaussian_action_clipping_incident.md). 아래 초기 구현 기록보다 이 수정 계약이 우선한다.

2026-11-11 **물체 스폰 영역 시각화 삭제**: 사용자 요청으로 Simple 베이스와 Relative-IK v0_2_2_4의 표시 구현·설정·전용 분류 함수·train/play 활성화 코드를 모두 제거했다. 실제 RED/WHITE 배치·IK·보상·종료는 유지한다. [범위·검증](../02_implementation/logs/2026-11-11_remove_spawn_region_visualization.md).

2026-11-11 **Simple Semi-Prof-v0**: Finger-v1 직접 파생. 손6축·bounded OSC/Last Action·속도 일정 보존. 현재 Reach30, 접촉2-of-3+현재 EEF15cm 미만 조건부 로그 Distance120(불인정 개선분 소급 없음), 접촉 유지 삭제, 멀어짐−31.128. 방향0.33은 현재 물체→목표 XY(Z=0)와 법선+마찰3D 합력 비교. 수평1N 이상·실제 접촉 필요, XY<1cm이면 방향 점수1이고 재이탈하면 각도 계산 복귀.3cm latch 없음.1cm 내부에서는 수직 힘 감점도 우회. CPU 검증·GPU 미검증 범위는 [개발 로그](../02_implementation/logs/2026-11-11_sweep_simple_semi_prof.md), 전체 계약은 [환경 안내](../02_implementation/environments/SWEEP_SIMPLE_ENVIRONMENTS.md#semi-prof-v0-접촉-조건부-정밀-이동과-힘-방향).

2026-11-11 **Simple 학습 현황(사용자 보고)**: Prof-v1·Finger-v0 학습 종료. Prof-v1은 목표 근처에서 물체를 위에서 누르며 빠르게 왕복하는 현상이 관찰되어 거리 보상 구조 개선 환경을 계획한다. Finger-v0의 정확도·과속 문제에 대응하는 v1/v2는 구현 완료이며 효과는 후속 학습에서 확인한다. Simple-Hard-v0는 결과 확인 중이고 후속 연구는 Finger 중심으로 진행할 예정이다. [관찰·판단·후속 방향](../02_implementation/environments/SWEEP_SIMPLE_ENVIRONMENTS.md#학습-현황과-후속-방향).

2026-11-11 **Simple Finger-v1/v2**: v0→v1→v2 직접 상속. v1은 정책 출력/입력/Last Action raw clip(팔±0.5/±π/2, 손 URDF6축), Last Action tanh 제거, 팔속도 비용−0.06 및 종료2→1rad/s(2000–5000/250). v2는 면적 일치 로그 Distance·중심까지 접근, XY<2cm 연속3초 후 영구 gate, 목표에서 초기 물체 방향5cm·선반 위8cm의 후퇴 Reach(최대 보상 반경2cm), gate 기반 Contact/timeout success. 부모 보존. CPU110개 통과·2개 skip, GPU/PhysX·학습 미검증. [계약·검증](../02_implementation/logs/2026-11-11_sweep_simple_finger_v1_v2.md).

2026-11-10 **Finger model3000 evaluation complete**: 128 envs x20 episodes, seed42; timeout2470 / early90. Timeout <=3cm79.84%, median1.71cm, moving Contact88.12%. Final pastel/Times New Roman plots, 200-point-per-quadrant scatter alpha0.65, Q1-Q4 box0-7cm, theoretical goal region saved under `outputs/sweep_evaluation/finger_3000_seed42/analysis/plots`. Raw reconciliation zero mismatches; CPU30 passed. [Results](../02_implementation/experiments/2026-11-10_finger_model3000_evaluation.md).

2026-11-10 **오차 박스 서식만 갱신**: 사용자 요청으로 현재 `analysis/plots2`의 종합오차그림2개만 재렌더링. Times New Roman 실제times.ttf 적용, Y축0–7cm, all 집계항목 제거(Q1–Q4의 평균마커 유지), 박스 간격0.5→0.22 축소. `--error-only`로 기존box CSV를 사용해 다른42개 그림/CSV 해시불변 확인. [실행 안내](../02_implementation/environments/SWEEP_EVALUATION.md).

2026-11-10 **박스 플롯 큰 오차 제외**: 사용자 요청으로 공통 상위Q3+1.5IQR(6.198785cm) 초과144개를 오차 통계에서 제외,2,299개로 박스/평균/극값 재계산. 주축0–10cm, 잔존최대6.183cm여서 이번엔 break 불필요. 잔존10cm 초과 시 상단+물결 축 생략 지원. 원본85개 파일 불변, 제외목록CSV 보존. [결과](../02_implementation/experiments/2026-11-10_finger_model1200_evaluation.md).

2026-11-10 **오차 통계 박스 플롯**: 사용자 요청으로 기존 error 통계Bar를 box plot으로 대체. 상자25–75%·중앙값선·평균마름모·실제최소–최대 수염, 전체+GT Q1–Q4와 개별이미지 재생성. `error_boxplot.png` 및 기존 `error_statistics.png`에 저장. 입력85개 해시 불변·검사28개 통과. [결과](../02_implementation/experiments/2026-11-10_finger_model1200_evaluation.md).

2026-11-10 **GT 사분면 플롯 정정**: 사용자 확인으로 선반 원점 GT의 X/Y 부호(Q1–Q4)로 모든 플롯을 재분류, 축은 선반X/Y, 중심 확대±5cm로 변경했다. 기존 절대 GT 위치를 초기→목표 sector로 색칠해115/2,560개가 경계를 넘어 보였음. GT값은 수정하지 않음. 오차 중앙값·평균·최소·최대 Bar Plot과 최소 caption 적용, 종합6장+개별30장. 원시/추출85개 파일 불변, 검사27개 통과. [현재 결과](../02_implementation/experiments/2026-11-10_finger_model1200_evaluation.md) · [실행 안내](../02_implementation/environments/SWEEP_EVALUATION.md).

2026-11-10 **평가 플롯 후속**: 사용자 요청으로 재수집/재추출 없이 기존 model1200 결과를 다시 그렸다. 없는11–1/5–7시를 생략하고 전체+유효4방향만 표시한다. `plot_sweep_results.py --individual`로 종합5장+개별25장 저장, raw/추출85개 입력 해시 불변, 평가 검사16개 통과. [재실행 안내](../02_implementation/environments/SWEEP_EVALUATION.md) · [결과](../02_implementation/experiments/2026-11-10_finger_model1200_evaluation.md).

2026-11-10 **Finger model1200 실제 평가**: 사용자 요청으로128환경×각20개 완료 에피소드(2,560개)를 순차 수집→추출→플롯했다. Timeout2,443/조기 종료117, 목표3cm 이내69.05%(전체 에피소드 기준65.90%), 오차 중앙값2.20cm/P90 4.89cm, moving Contact84.42%. 11–1/5–7시는30도 DeadZone으로0샘플. 원시1,224,661행 접촉 판정 독립 대조 불일치0. 전체 범위+±10cm 확대 플롯 제공. [정량 결과·그림·근거](../02_implementation/experiments/2026-11-10_finger_model1200_evaluation.md).

2026-11-10 **병렬 정책 결과 수집**: 환경/학습 계약 변경 없이 `collect_sweep_results.py` → `extract_sweep_results.py` → `plot_sweep_results.py` 추가. Timeout 최종 오차·실제 생성 목표를 전체/6방향으로, 속력>=0.001m/s인 policy step의 실제 Contact 인정 비율을 집계한다. 목표 내부 보상20과 실제 Contact 구분, reset 전 capture, 환경당 완료 quota·빈 방향·부분 에피소드 표시. CPU44개 통과, 제공 Finger model1200으로2환경×500step 실제 수집·추출·플롯 완료. [사용·데이터 계약](../02_implementation/environments/SWEEP_EVALUATION.md) · [개발·검증](../02_implementation/logs/2026-11-10_sweep_evaluation.md).

2026-11-10 **Simple Finger-v0**: `Inspire-Sweep-Simple-Finger-v0`는 Simple-v1 직접 상속. 손 관측은 실제 drive6관절(rad), 액션은 독립 절대 목표6관절(rad), 순서는 엄지 굽힘→검지→중지→약지→소지→엄지 대립. Last Action tanh 유지. policy66+obstacles64, 전체action12; 모델·action-rate·reset 차원 대응. 나머지 부모 계약 보존. CPU86개 통과·2개 skip, GPU/PhysX·학습 미검증. [개발·검증](../02_implementation/logs/2026-11-10_sweep_simple_finger.md).

2026-11-10 **Simple 목표 내부 풀 카운트**: Simple-v0의 접촉 유지 term을 변경했다. 목표 XY 거리<3cm이면 접촉·이력·EEF 높이와 무관하게 count/reward20. 밖에서는 기존 +1/−2·불인정 보상0. Simple-v1/Hard-v0에 상속, Prof와 과거 Relative-IK 환경은 보존. [변경·검증](../02_implementation/logs/2026-11-10_simple_goal_full_contact.md).

2026-11-10 **Simple 계열 종합 설명서**: 베이스 환경의 전체 Manager 구성·관측/액션·보상·종료·커리큘럼·메트릭·PPO와 파생 환경별 변경/실험 의도를 정리했다. 환경 코드는 변경하지 않았다. [설명서](../02_implementation/environments/SWEEP_SIMPLE_ENVIRONMENTS.md) · [문서화 기록](../02_implementation/logs/2026-11-10_sweep_simple_documentation.md).

2026-11-10 **Simple Hard 계열**: `Inspire-Sweep-Simple-Hard-v0`는 Simple-v1, `Inspire-Sweep-Simple-Prof-Hard-v0`는 Simple-Prof-v1 직접 상속. 목표7–15cm·전방향 DeadZone0도 고정, 방향별 최대 가능 거리가15cm 미만이면 그 최대 거리(7cm 미만 포함)를 선택한다. 안전 root 경계 startup 캐시·reset에서 직접 교점 산출, 방향 재추출 없음. 나머지 부모 계약 유지. CPU78개 통과·2개 skip, GPU/학습 미검증. [계약](../02_implementation/environments/SWEEP_SIMPLE_ENVIRONMENTS.md#hard-v0-공통-변경) · [개발·검증](../02_implementation/logs/2026-11-10_sweep_simple_hard.md).

2026-11-10 **Sweep Simple 독립 계열**: `Inspire-Sweep-Simple-v0`는 현재 Relative-IK v0_2_2_4와 동등한 독립 EnvCfg/runtime이다. Simple-Prof-v0는 v0_2_2_5 보상, Simple-v1는 v0_2_2_6 Reach, Prof-v1는 Prof-v0에서 Reach만 변경한다. 기존 환경 보존·Fast reset 유지. CPU71개 통과, GPU/PhysX·렌더·학습 미검증. [환경 계약](../02_implementation/environments/SWEEP_SIMPLE_ENVIRONMENTS.md) · [개발·검증](../02_implementation/logs/2026-11-10_sweep_simple_family.md).

2026-11-09 **Relative-IK-v0_2_2_6**: v0_2_2_4 직접 상속(v0_2_2_5 아님), Reach만 현재 타겟3D BBOX 중심–EEF 거리의 완화된 역수 보상으로 교체.10cm 이내 최대, 지속 근접/추종 유도. weight30 유지·기존 초기 Reach 최대예산을10초로 나누어 규모 보정. Goal Distance100·접촉 카운트 보상 등 부모 계약 유지. CPU56개 통과, GPU/학습 미검증. [계약·검증](../02_implementation/logs/2026-11-09_relative_ik_v0_2_2_6.md).

2026-11-09 **최근 에피소드 집계 적용**: 카운터 최초 도입 환경 v0_2_2_4의 runtime부터 직접 수정했다. 최근 완료 에피소드N개(기본10,000·설정 가능, 조기실패 포함) 안에서 timeout/success count와 rate를 계산한다. v0_2_2_5 및 새 v0_2_2_6도 상속한다. 성공 판정·종료·보상 의미는 보존한다. [변경·검증](../02_implementation/logs/2026-11-09_relative_ik_v0_2_2_6.md).

2026-11-09 **Relative-IK-v0_2_2_5**: v0_2_2_4 직접 상속. 현재 타겟 접촉·EEF15cm 미만 조건으로 policy step 접근 보상120·고정 지시 방향 이탈 비용−6. 기존 후퇴−25.94 유지, 접촉 카운트 보상 삭제. physics 누적 없음, Holding/가속도 복원 없음. 나머지 부모 계약 보존. CPU53개 통과, GPU/학습 미검증. [계약·검증](../02_implementation/logs/2026-11-09_relative_ik_v0_2_2_5.md).

2026-11-09 **Relative-IK-v0_2_2_4**: v0_2_2_3-Fast-Test 직접 상속. play 전용 RED/WHITE·장애물 점유 표시(기본4환경), 물체 가속도 비용/관련 일정2개 제거.10초 timeout에서 XY 거리<3cm이고 동시 실패가 없으면 success 분류; timeout bootstrap 유지. 최초 구현은 세션 누적이었으며 현재 최근N개 집계로 변경됨(위 최신 기록 참조). CPU47개 통과, GPU/play 렌더·학습 미검증. [계약·검증](../02_implementation/logs/2026-11-09_relative_ik_v0_2_2_4.md).

2026-11-09 **Relative-IK-v0_2_2_3-Fast-Test**: v0_2_2_2-Fast-Test 직접 상속. 접촉 카운트 상한20, 최종 불인정마다−2(하한0). 최종 불인정 step 보상0, 재접촉 인정 시 잔여 카운트+1로 지급 재개. 높이15cm 이상도 보상0. Holding 보상 goal_hold 및 커리큘럼 goal_speed_scale 제거. 나머지 부모 계약 보존. CPU43개 통과, GPU/학습 미실행. [계약·검증](../02_implementation/logs/2026-11-09_relative_ik_v0_2_2_3_fast.md).

2026-11-09 **Relative-IK-v0_2_2_2-Fast-Test 구현**: 사용자 후속 지시에 따라 v0_2_2_2-Test를 직접 상속한 새 환경에만 적용했다. 부모 보존. GRAY 삭제·장애물0–6 균등분포·외접원 RED/WHITE·5mm 안전 셀·Warp IK·IK 박스 기본 OFF·기하 캐시/중복 쓰기 제거. CPU 회귀156개 통과, 합성 배치100,000개 실패0, 실제 로봇 USD 기반 IK2048개 대조 통과. **GPU/PhysX·실제 물체 배치·Collection 개선은 미검증**. [환경·실행](../02_implementation/environments/WRENCH_REFACTOR_RELATIVE_IK_FAST_TEST_ENVIRONMENT.md) · [개발·검증](../02_implementation/logs/2026-11-09_relative_ik_fast_test.md).

2026-11-09 **Relative-IK-v0_2_2_2-Test**: v0_2_2_1-Test 직접 상속. 목표 XY 거리 증가량에만 부과하는 `target_inverse_distance` 추가, 참조 weight -12.97의 두 배인 -25.94. Contact 및 나머지 설정 유지. [계약·검증](../02_implementation/logs/2026-11-09_relative_ik_v0_2_2_2_inverse_distance.md).

2026-11-09 **Relative-IK-v0_2_2_1-Test**: v0_2_2-Test 직접 상속. Contact의 2-of-3 인정은 유지하고, 1회 불인정 시 누적 카운트를 즉시 초기화한다(부모는 5회). 높이 15cm 미만·상한 10·weight 0.1 및 나머지 설정 유지. 사용자 관찰인 “후반에 멈춘 뒤 물체가 추가로 밀리는 현상”을 줄이려는 의도로 접촉 유지 요구를 강화했다. [계약·검증](../02_implementation/logs/2026-11-09_relative_ik_v0_2_2_1_contact.md).

2026-11-09 **Relative-IK 실험 의도**: 기본 환경에서 원하는 방향의 밀기를 확인 → 일부 페널티를 제거해 지나친 구속 완화 → 접촉 불유지·방향 오류·목표 지나침을 사용자 관찰 → v0_2_2의 접촉 유지 보상으로 천천히 미는 행동을 유도. EEF 높이 15cm 조건은 위에서 누르기를 억제하려는 의도다. 최종적으로 필수 구속만 남기는 것이 방향이며, **현재 행동을 확인한 뒤 Distance 보상을 변경할 예정**이다. 구체적인 Distance 변경은 미정이고 접촉 보상 효과는 아직 검증할 가설이다. [사용자 사고 흐름 기록](../02_implementation/logs/2026-11-09_relative_ik_v0_2_2_contact.md#사용자가-명시한-실험-의도와-다음-판단-순서).

2026-11-09 **Relative-IK-v0_2_2-Test**: 일반 v0_2_1-Test 직접 상속. Contact만 타겟 전용2-of-3 카운트로 변경(상한10·5회 연속 불인정 초기화·weight0.1), 후속 수정으로 Contact의 EEF 높이를 초기 선반 표면 위15cm 미만으로 제한, 목표 점유 우회 없음. 속도 초과 비용은 계속 없음. [계약·검증](../02_implementation/logs/2026-11-09_relative_ik_v0_2_2_contact.md).

2026-11-09 **Relative-IK-v0_2_1-Reset-Test — 잠정 보류**: 사용자 비교에서 효과가 크지 않아 후속 실험에 적용하지 않는다. 기존 코드·로그는 보존한다. v0_2_1-Test 직접 상속.16개 크기 그룹, 그룹당8개 초기 배치·목표·IK 공유/재사용, 목록 충전 뒤32회마다1개 교체. 질량·관성·마찰은 매 reset 독립 추첨. 보상·관측·제어·종료·커리큘럼 유지. [검증·실행](../02_implementation/logs/2026-11-09_relative_ik_reset_test.md).

2026-11-09 **Relative-IK-v0_2_1-Test**: v0_2-Test 직접 상속, object를 tilt/장애물 변위로 동등 분리, EEF·타겟 속도 비용/일정 제거. 부모·자식 공통 목표 거리·속도 Metrics8개 수집을 복구하고 장애물 개수 Metrics 제거. [계약·성능 검증](../02_implementation/logs/2026-11-09_relative_ik_v0_2_1_metrics.md).

2026-11-09 **Relative-IK-v0_2-Test 독립 환경**: IK-v0_1 Scene·EEF OSC·대칭 관측·실패 종료와 Holding OSC v2 보상을 결합. 반경3cm 고정·성공 종료 삭제·장애물 증가 없음·느린 방향/팔 종료 일정 유지. 후속 요청으로 `arm_speed_excess`/`arm_free_speed` 삭제, 팔 제한은 IK-v0_1 유지, 손은 원본 URDF의10Nm·1rad/s 명시. [환경 계약](../02_implementation/environments/WRENCH_REFACTOR_RELATIVE_IK_V0_2_TEST_ENVIRONMENT.md) · [검증 기록](../02_implementation/logs/2026-11-09_relative_ik_v0_2_test.md).

2026-11-09 **Relative-IK-v0_1**: direct IK-v0 child; only first-entry bonus disabled. Other environment and PPO settings preserved. [Contract and validation](../02_implementation/logs/2026-11-09_relative_ik_v0_1.md).

2026-11-08 **Collection 최적화**: 환경 구성 변경 없이 reset 작은 배치의 IK(≤128)·Refactor OBB search(≤8)를 CPU로 계산한다. CUDA 난수 순서와 검색/수렴 계약은 유지한다. [프로파일·성능·동등성 검증](../02_implementation/logs/2026-11-08_collection_profile.md).

2026-11-08 **Relative-IK-v0/v1 최종**: 공통 초기 물체 관측, 양쪽 비물리 IK 박스. 사전86,722개 후보 검사로 전면 바깥8–10cm·물체 좌우10–18cm·기본 높이−1~+3cm로 확정했다. reset SVD·재추출은 비활성화하며 후보1개/IK1회 호출이다. v1의 접촉 조건부 누적 cosine Distance(weight5), 보상4개·3초 성공 종료 제거 및 일반10초 Timeout은 유지한다. [계약](../02_implementation/environments/WRENCH_REFACTOR_RELATIVE_IK_ENVIRONMENTS.md) · [비교 실험·검증](../02_implementation/logs/2026-11-08_relative_ik_family.md).

2026-11-08 **Relative-v2_7**: direct v2_1 child; goal-conditioned IK initial Arm pose, opposite target side, outside shelf, default orientation preserved. CPU91 and GPU reset/IK checks passed. [Contract and validation](../02_implementation/logs/2026-11-08_relative_v2_7.md).

2026-11-08 **Relative-v2_6**: direct v2_1 child; only goal distribution changes to a fixed 9cm straight-left offset. [Contract and validation](../02_implementation/logs/2026-11-08_relative_v2_6.md).

2026-11-08 **Relative-v2_5**: direct v2_4 child; Contact reward disabled, all other environment settings preserved. [Contract and validation](../02_implementation/logs/2026-11-08_relative_v2_5.md).

2026-11-08 **Relative-v2_4 ??**: v2_1 ?? ??, EEF14cm ?? ??? ??? ?? XY ?? ???(weight100), cosine??? ?? ?? ??. Contact ? ?? ?? ??. [?????](../02_implementation/logs/2026-11-08_relative_v2_4.md).

2026-11-08 **Relative-v2_3 추가**: v2_1 직접 상속, Contact 유지. Reaching을 현재 물체의 목표 반대쪽 XY5cm·높이 중간점으로 변경하고 접근 반경도5cm로 설정. [계약·검증](../02_implementation/logs/2026-11-08_relative_v2_3.md).

2026-11-08 **Relative-v2_2 추가**: v2_1 직접 상속, `rewards.target_contact = None`만 적용. GPU 스모크는 사용자 요청으로 생략. [변경·정적 검증](../02_implementation/logs/2026-11-08_relative_v2_2.md).

2026-11-08 **Relative-v2_1/v3 방향별 Test 8개 추가**: 각 부모 직접 상속, Right/Pull/Left/Push 목표 각도만 제한. [환경 계약 및 8개 순차 녹화 명령](../02_implementation/logs/2026-11-08_relative_direction_tests.md).

2026-11-07 **Relative-v2_1 추가**: v2 직접 상속, 거리 항만 시작→목표와 시작→현재의 XY 누적 변위 cosine으로 교체한다. weight5·scale0.05·높이 gate·거리 증가 페널티−12.97 및 나머지 v2 전체 계약 보존. v0/v2/v3 기존 동작은 변경하지 않는다. [환경 계약](../02_implementation/environments/WRENCH_REFACTOR_RELATIVE_V2_ENVIRONMENT.md#relative-v2_1-시작점-기준-누적-변위-cosine) · [개발·검증](../02_implementation/logs/2026-11-07_relative_v2_1.md).

2026-11-07 **Relative 공통 실시간 이동 보상**: v0의 cosine을 현재→목표와 저장 기준점→현재의 XY 방향 비교로 변경했다. 매step 평가 후1mm 이상 이동한 환경만 기준점을 갱신한다. 별도 매step 거리 증가 페널티 `target_inverse_distance`는 실제 `−12.97×max(d_t−d_(t−1),0)`이며 v2/v3도 동일 상속한다. v3는 최초 진입·Hold·성공 보상과 성공 종료를 제거한다. 실패가 없으면10초 timeout까지 진행한다. CPU85개, 버전별GPU2환경180step, v3 PPO32환경2iteration 통과. [설계·계수·검증·제약](../02_implementation/logs/2026-11-07_relative_motion_rewards.md).

2026-11-07 **Relative-v0 관측·Action Rate 한도 구현**: v0의 공통 설정으로 v2/v3에도 전파한다. 질량·관성 보정과 EEF 변환, noise를 거친 최종 F/T 관측을 힘 각 축±150N·모멘트 각 축±8N·m로 제한한다. raw Arm/기존 clamp Hand action-rate는 그룹별 제곱합 cap100을 적용한다. 공통 센서 보정·보상/진단용 wrench·다른 Refactor 환경은 보존한다. [변경·검증 및 미검증 범위](../02_implementation/logs/2026-11-07_relative_observation_action_limits.md).

2026-11-06 **현재 Relative 계약**: 활성 환경은v0·v2·v3, v1은 코드·등록·runner를 삭제했다. Axia는 v0부터280g 공통이다. v0/v3는 Actor·Critic 모두 초기 타겟, v2는 **Actor 초기 / Critic 현재**다. 모두 EEF 좌표이며 EEF pose만 Base다. v3는 v0 직접 상속으로 접촉 유지 보상을 없애고 현재 접촉 조건부 cosine 거리(weight25)를 사용한다. 물리 속도3.14rad/s·effort150/150/150/28/28/28Nm·종료4→2 커리큘럼은 유지한다. [최종 변경·검증](../02_implementation/logs/2026-11-06_relative_family_280g_v3.md) · [v3 계약](../02_implementation/environments/WRENCH_REFACTOR_RELATIVE_V3_ENVIRONMENT.md).

아래 날짜별 항목은 이전 작업 이력이다. Relative의 질량·v2 관측 역할·v1 활성 여부는 위 현재 계약을 우선한다.

2026-11-06 최종: Relative-v0/v1/v2의 Arm6축 물리 속도3.14rad/s, effort150/150/150/28/28/28Nm. 종료 임계값4.0을10,000까지 유지하고10,250부터250iteration마다0.05 감소하여20,000부터2.0 유지. 진단 print 롤백·속도 종료 활성. **사용자 정정으로 Relative-v1 Axia280g 유지**, v0/v2 질량은 기존값. [변경·검증](../02_implementation/logs/2026-11-06_relative_joint_limits_curriculum.md).

2026-11-06 후속: Relative-v1에만 Axia 질량 0.280 kg 적용. F/T 측정 경계 위쪽 하우징이므로 하위 손 보정식 유지. CPU86개·4환경 PhysX 보정 시험 통과. model_400/seed42/400step 비교에서 wrist3 종료11→13회로 완화 확인 안 됨. v0/v2·공통 질량 상수는 보존.

2026-11-06 후속: Relative-v1에만 arm joint velocity 종료 진단 출력 활성화. 초과 관절명·속도·env ID·3 rad/s 임계값 출력, 종료 판정과 다른 환경은 보존. CPU 79개 통과, Sim·Lab 실행 생략.

2026-11-06: **Inspire-Wrench-Refactor-Relative-v2** 추가. v0 직접 상속, Actor 타겟만 현재 위치로 변경하고 Critic은 초기 위치를 유지한다. 둘 다 EEF 기준이며 장애물도 v0의 EEF snapshot이다. CPU 검사만 실행; 사용자 요청으로 Sim·Lab·학습 검증 생략. [계약](../02_implementation/environments/WRENCH_REFACTOR_RELATIVE_V2_ENVIRONMENT.md) · [검증](../02_implementation/logs/2026-11-06_wrench_refactor_relative_v2.md).

2026-11-06: **Inspire-Wrench-Refactor-Relative-v1** 추가. Relative-v0 직접 상속, 장애물 입력만 EEF→Base 초기 snapshot으로 변경한다. Refactor Actor와 동일 함수이며 다른 환경·encoder·공통 Actor/Critic 입력은 보존한다. [계약](../02_implementation/environments/WRENCH_REFACTOR_RELATIVE_V1_ENVIRONMENT.md) · [검증](../02_implementation/logs/2026-11-06_wrench_refactor_relative_v1.md).

2026-11-06: **Inspire-Wrench-Refactor-Relative-v0** 추가. v3_1 직접 상속, Actor/Critic 공통 EEF 상대 초기 관측·goal XYZ·촉각17D, URDF Hand effort10Nm, 최초 진입+10. 부모 스폰/reset/기타 보상 보존. [계약](../02_implementation/environments/WRENCH_REFACTOR_RELATIVE_V0_ENVIRONMENT.md) · [검증 기록](../02_implementation/logs/2026-11-06_wrench_refactor_relative_v0.md).

2026-11-06: **Refactor v0 기반 수동 조작**은 `scripts/manual_wrench_refactor.py`다. world XYZ/RPY + 기존 Hand2D, 전체/선반/로봇 reset·선반 상태 snapshot 저장/복원. 부모 환경 파일·Gym·PPO는 보존한다. [실행·검증 기록](../02_implementation/logs/2026-11-06_wrench_refactor_manual.md).

2026-11-06: **Refactor v0_1/v1_1/v2_1/v3_1** 추가. 각 원본v0/v1/v2/v3 직접 상속, Action Rate를raw정책출력변화로변경·Arm cap제거·계수0.03유지. [계약](../02_implementation/environments/WRENCH_REFACTOR_POLICY_RATE_ENVIRONMENTS.md).

2026-11-06: **Inspire-Wrench-Refactor-v3-Test** 임시 환경 추가. v3 직접 상속, 왼쪽(world −Y) 목표만 생성; 나머지 환경·PPO 수치 보존. [계약·검증](../02_implementation/logs/2026-11-06_wrench_refactor_v3_test_left.md).

2026-11-06 수치 후속: Refactor 공통 목표 거리는 **6–12cm**다. 기존5–10cm에서 수치만 바꾸고 방향·샘플링·OSC·보상은 유지했다.

2026-11-06 후속: **Refactor v0 및 모든 파생 환경 목표 거리를5–10cm로 제한**. 방위/조건부 거리 균등과 방향 deadzone 커리큘럼 유지. [최종 영역·검증](../02_implementation/logs/2026-11-06_wrench_refactor_goal_annulus.md).

2026-11-06 정정: **v2←v0**(별도 접촉 보상·거리weight5×누적변위 cosine, root OSC), **v3←v2**(EEF task-space OSC). v0/v1 보존. [v3 계약](../02_implementation/environments/WRENCH_REFACTOR_V3_ENVIRONMENT.md) · [검증](../02_implementation/logs/2026-11-06_wrench_refactor_v2_fix_v3.md).

2026-11-06 후속: **Refactor-v0 기반 직접 수정**. OSC를 Final·Revision 공통 root-frame 구현으로 전환하고 목표 중심은 시작점에서5cm 이상 떨어진 곳만 샘플링한다. 오른손 USD·EEF offset·Hand·F/T는 보존하며 v1/v2도 상속한다. [변경·검증](../02_implementation/logs/2026-11-06_wrench_refactor_root_osc_min_goal.md).

2026-11-06: **Inspire-Wrench-Refactor-v2**는 사용자 정정으로 v0 직접 상속. 별도 접촉 보상·거리weight5를 유지하고 거리 항에 XY signed cosine을 곱한다. [계약](../02_implementation/environments/WRENCH_REFACTOR_V2_ENVIRONMENT.md).

2026-11-06: **Inspire-Wrench-Refactor-v1** 추가. v0직접상속,접촉유지보상제거·현재step접촉조건부거리보상weight25. [계약](../02_implementation/environments/WRENCH_REFACTOR_V1_ENVIRONMENT.md).

2026-11-06 후속: Refactor의 Hand 관절속도 페널티는 원본 URDF 독립 구동6축만 합산하며 미믹6축을 제외한다. 계수·Arm비용·동작제어·관측·종료·커리큘럼은 유지한다.

2026-11-06 **Refactor GUI32환경 검증 완료**: startup event 인자 오류·주차 물체 중력 갱신/wake 오류 수정. 최종7168배치에서 공중낙하 없음, 주차 drift3.82µm,140만goal방위 편향 검출 없음. 사용자 후속으로 Wrist3−π/2·Arm속도종료3rad/s. 최종32/32목표도달,21/32안정유지성공,실패0. 왼쪽앞면ch0/오른쪽뒷면ch17·접촉F/T약1.2N을확인했다. [시험·실패 이력](../02_implementation/logs/2026-11-06_wrench_refactor_gui_validation.md). 초기 “GPU driver부재”는 sandbox 접근 제한 오판으로 정정한다.

2026-11-05 Refactor 후속: 선반30kg MassAPI 생성 순서 수정, 오른손 공식 촉각형 총790g에 mass/inertia 비례 보정, EEF task frame·Jacobian·velocity 통일, tactile.05N. CPU159개 및 문서에서114파일 복원/import/USD 검사 통과. GPU물리 미검증. [상세 명세](../02_implementation/environments/WRENCH_REFACTOR_V0_ENVIRONMENT.md) · [변경/검증 기록](../02_implementation/logs/2026-11-05_wrench_refactor_mass_eef_spec.md).

2026-11-05: **`Inspire-Wrench-Refactor-v0` 독립 CFG/runtime 추가**. 오른손 ZIP 원본·실제17물체(8종×2장애물+원통타겟), 초기 물성 고정/높이 캐시·reset0–3/0–3, 방향/조건부 거리 균등, 앞뒤 tactile34, Actor/Critic raw74/MLP90을 구성했다. 출력 토크 정규화·목표 내부도 EEF14cm 제한·거리weight5·진입+15·speed/acceleration 제거를 반영했다. CPU/오른손USD/실제 설정 import 통과, GPU driver 부재로 PhysX/학습 미검증. [전체 계약](../02_implementation/environments/WRENCH_REFACTOR_V0_ENVIRONMENT.md) · [검증 로그](../02_implementation/logs/2026-11-05_wrench_refactor_v0_implementation.md).

2026-11-05: [**Wrench v0 계열 상세 명세**](../02_implementation/environments/WRENCH_V0_FAMILY_ENVIRONMENTS.md)를 작성했다. v0~v0_4의 상속·Scene/reset·관측·pose OSC·전체 보상·커리큘럼·종료·PPO·로그 해석을 현재 코드로 대조했다. 접촉 weight0.1, Hand raw rate, 정규화 OSC 토크 rate의 상한/기대값 차이를 명시한다. 문서 작업이며 환경 코드·검증 상태는 변경하지 않았다.

2026-11-05: **Inspire-Wrench-v0_3 → v0_4 추가**. v0_2→v0_3→v0_4 직접 상속. v0_3은 Gray/White 각각0–4 균등 reset·population/free-speed 커리큘럼 제거·속도 기준0.02m/s·EEF14cm·OSC 출력 토크 정규화 변화량·최초 진입 무감쇠4cm/s다. v0_4는 높이 조건을 둔 Holding 최단 거리 개선량으로 교체하며 weight3.7을 유지한다. 실제 부모 접촉 weight0.1도 보존했다. CPU103개 통과, GPU/학습 미실행. [환경·검증 계약](../02_implementation/environments/WRENCH_V0_3_V0_4_ENVIRONMENTS.md).

2026-11-05 후속: Wrench-v0_2 Contact Count를 최대10으로 제한하고 임시 print 블록 전체를 주석 처리했다. 접촉 인정·불인정5회 초기화 조건과 weight1.45는 유지한다. 기본dt0.02초에서 접촉 보상 상한은 step당0.29다. CPU89개 통과, GPU/play 미실행.

2026-11-05: **Inspire-Wrench-v0_2** 추가. v0 직접 상속, 접촉 조건 없는 cosine 거리 보상(3cm 미만1), 2-of-3 누적 접촉·불인정5회 초기화, −1/−1 장애물 기준에서2k 시작3k 교대·reset±1 랜덤화. CPU87개 통과, GPU/학습 미검증. [환경·검증 계약](../02_implementation/environments/WRENCH_V0_2_ENVIRONMENT.md).

2026-11-04: **Inspire-Wrench-v0_1** 추가. v0 직접 상속, 독립 contact 보상 제거·거리 보상에 연속 접촉과 signed cosine 적용. 사용자 후속 지시로 거리3cm 미만 alpha=1, 기존 높이/계수 유지. Deadzone40° 고정·목표 허용 거리4.0–7.5cm. CPU78개 통과, GPU/학습 미검증. [환경 계약](../02_implementation/environments/WRENCH_V0_1_ENVIRONMENT.md) · [개발 기록](../02_implementation/logs/2026-11-04_wrench_v0_1_implementation.md).

2026-11-04: **Inspire-Wrench-v2** 추가. v1 직접 상속, Arm 목표 ±10N/±0.5Nm·보정 후 제한 ±12N/±0.6Nm로1/10 축소. 범위 정규화 action-rate와 Hand/나머지 환경은 상속한다. CPU46개 통과, GPU 미검증. [v2 계약](../02_implementation/environments/WRENCH_V0_V1_ENVIRONMENT.md#13-inspire-wrench-v2-v1의-arm-범위를110로-축소).

2026-11-04 문서 통합: [Wrench-v0 전체 명세와 v1 변경점](../02_implementation/environments/WRENCH_V0_V1_ENVIRONMENT.md). 현재 코드 기준 랜덤화·관측·액션·15개 보상·커리큘럼·종료·PPO 및 sensor wrench 제어와 정규화 action-rate를 한 문서에 정리했다. 문서 작업이며 환경 코드 변경 없음.

2026-11-04 후속: Wrench-v1의 robot_action_rate_penalty는 Arm Desired Wrench를 정책 목표 범위로 정규화한 [-1,1] 변화량을 사용한다. Hand raw 계산과 계수는 유지하며 CPU44개 통과. v0는 보존했다.

2026-11-04: **`Inspire-Wrench-v1` 추가, v0 보존**. v0 직접 상속, OSC만 sensor-center6축 closed-loop wrench로 변경했다. `wrench_abs`, motion0/wrench1, P gain0.2, 목표 ±100N/±5Nm, 보정 후 명령 제한 ±120N/±6Nm, gravity True. 기본 Isaac OSC의 force3D-only 제한 때문에 full6D F/T feedback/J-transpose 경로를 로컬 구현했다. 기존 Scene·관측/보상 EEF frame·PPO 수치는 유지한다. CPU80개 통과, GPU 접촉 추종/학습·gain 안정성은 미검증. [환경·참고 구현·파라미터](../02_implementation/environments/WRENCH_V1_ENVIRONMENT.md) · [개발 기록](../02_implementation/logs/2026-11-04_wrench_v1_osc.md).

2026-11-04: **`Inspire-Wrench-v0` 독립 환경 추가**. Test-v2를 의미론적 기준으로 삼되 EnvCfg/runtime/Scene/Manager/PPO 설정 상속은 끊었다. EEF120mm·3cm/0.005m/s 연속3초 success termination/+75, RED20mm 확장·후방 Gray20mm 후퇴, startup 배치 bank·물성 고정, Dead Zone10k 첫−5°/이후3k 간격이다. CPU82개 통과·CUDA4개 skip. GPU 드라이버 불가로 실제 초기화/rollout/PPO와 collection1~2초는 미검증. [환경 계약](../02_implementation/environments/WRENCH_V0_ENVIRONMENT.md) · [구현·검증 로그](../02_implementation/logs/2026-11-04_wrench_v0_implementation.md).

2026-11-04: `Revision-Test-v2`에 임시 종료 원인 print를 추가했다. `runtime/revision.py`의 `_reset_idx` TEMP 블록에서 환경 ID·step·발동 term 전체를 출력하며, Test-v2-GT·부모 환경은 제외한다. 종료 판정은 유지한다. 후속으로 `shelf_failure`·`object_fall_or_tilt` 함수의 TEMP 블록에서 매 제어 step 현재 값·임계값·개별 판정을 출력한다. 기존 play 프로세스를 재시작하면 적용된다.

- 2026-11-03 **Test-v1 임시 계측 비활성화**: EEF 높이 print 설정·분기,90/95/100mm 시각화 생성 호출·helper 전체를 주석 처리했다. v2·Test-v2·Test-v2-GT에는 활성 출력·면 생성 코드가 없다. 보상 계산은 보존했으며 CPU회귀20개 통과. [기록](../02_implementation/logs/2026-11-02_revision_v1_implementation.md#2026-11-03-임시-높이-계측-주석-처리).

- 2026-11-03 **Test-v2-GT 추가**: `Isaac-Inspire-Revision-Test-v2-GT`, Test-v2 직접 상속. Actor에 기존 Critic의 noise-free root-frame 타겟 XYZ3D를 추가한다. Actor 초기 장애물·초기 타겟 정보와 Critic·보상·PPO는 유지한다. Actor 원시124D·MLP76D, GT 전용 새 학습용이다. CPU33개, GPU64 env32step·부분reset·JIT, PPO2iterations·checkpoint·GT 입력 가중치 갱신을 확인했다. [구현 계약](../02_implementation/environments/REVISION_V2_ENVIRONMENT.md#test-v2-gt-실시간-타겟-위치-대조-실험) · [검증 상태](../02_implementation/logs/2026-11-03_revision_v2_gt_implementation.md).

- 2026-11-03 **Revision-v2 / Test-v2 구현·smoke 완료**: [구현 계약](../02_implementation/environments/REVISION_V2_ENVIRONMENT.md). v1→v2→Test 직접 상속, 거리·Hold·접촉 EEF95mm 미만, Hold weight10·2.5~3.5cm Smoothstep·속도 감쇠 제거, 최초 진입 최대+25×속도 감쇠(free0.01·scale0.02m/s, 높이 무관), timeout+75, free acceleration15m/s²다. 최초 진입은 지급액과 무관하게 기회를 소진한다. 기존 속도 커리큘럼·PPO gamma0.98·부모 정의를 유지했다. Test는 타겟만 원통이며 임시 높이 출력·면은 포함하지 않는다. CPU86개, v2 GPU64/2048·Test64 rollout/부분reset, 실제 EEF·접촉·Hold 지급액, train.py PPO2iterations(v2 2048/Test64)와 유한 checkpoint·두 encoder 갱신 검증을 통과했다. 실제 검증 상태·명령·산출물은 [개발 로그](../02_implementation/logs/2026-11-03_revision_v2_implementation.md)를 따른다. 장기 성능은 미검증.

- 2026-11-02 **Revision-v1 독립 상세 문서 확장**: [환경 상세](../02_implementation/environments/REVISION_V1_ENVIRONMENT.md)에 Actor/Critic 관측 채널·noise·frame, 8D 제어, 형상/물성/reset, 15개 보상 수식·dt·경계, 종료·커리큘럼·PPO를 완결적으로 정리했다. 코드 변경·추가 GPU 실행 없음. [작성 기록](../02_implementation/logs/2026-11-02_revision_v1_standalone_document.md).

- 2026-11-02 **Revision-v1 / Revision-Test-v1 구현·리뷰·smoke 완료**: [구현 계약](../02_implementation/environments/REVISION_V1_ENVIRONMENT.md). v0→v1→Test 직접 상속, object 비용3분리, wrist budget 제거·cap 유지, 7개 schedule 정확한10k 값 고정, 장애물3/3→10k3/4→12k4/4→14k4/5, 3cm 내부 Gaussian Hold·5cm/s 무감쇠, 최초 진입+30/timeout+40을 구현했다. Test는 타겟 kind만 cylinder이며 scale·장애물 난수열을 보존했다. CPU111개, v1 GPU64/2048·Test64 초기화/rollout/부분reset, 실제70/40/30 지급·자동reset, train.py PPO2iterations(v1 2048/Test64)를 통과했다. 두 축 리뷰 잔여 지적0건. [개발·검증 기록](../02_implementation/logs/2026-11-02_revision_v1_implementation.md). 장기 성공률·정밀정지 개선은 미검증. `play.py`는 실행하지 않았고 `logs/rsl_rl`은 보존했다. [기존 개발 명세·그래프](environments/2026-11-02_REVISION_V1_SPEC.md)의 미구현 표기는 설계 당시 상태다.

- 2026-11-01 **독립 Revision-v0 구현**: 최신 사용자 지시에 따라 `Isaac-Inspire-Revision-v0`를 새로 등록했다. 기능 기준은 v0_2이며 기존 Final/Holding CFG·runtime 상속 없이 직접 구성했다. 기존 환경은 보존했다. [Revision 명세](../02_implementation/environments/REVISION_V0_ENVIRONMENT.md) · [구현·리뷰·검증 로그](../02_implementation/logs/2026-11-01_revision_v0_implementation.md).
- 중앙 크기 기준 단일 ±10%, 물리 물체 10개, Gray 65mm 고정 OBB 배치, Actor121D/Critic124D(별도 실시간 장애물), 성공3cm/Hold8cm, 실제 접촉 AND 고정 EEF 높이120mm를 적용했다. 120mm는 8종 기준 높이 평균118.1546mm 및 실제 손 collider의 바닥 여유를 기준으로 정했다. 종류·크기는 생성 시 고정하고 reset마다 배치·활성 구성을 바꾼다.
- CPU20개, 64 env의 8종×정확한 크기 양끝, 2048 env 초기화·sparse/dense35step·부분reset6회, `train.py` 2048 env PPO2iterations 및 유한 체크포인트·두 인코더 갱신 검증을 통과했다. PhysX found/lost aggregate pair 버퍼를 `2**28`에서 기본 `2**25`로 조정했다. 실제 PhysX 접촉 fixture도 EEF 약97~98mm에서 보상1, 약148.5mm에서 보상0을 확인했고 낮은 자세의 손 바닥 여유는 약37mm였다. 학습 후 상부 누르기 감소·장기 성능은 검증하지 않았다. 실험 범위와 재현 명령은 위 개발 로그를 따른다. 산출물은 `outputs/revision_validation`, `outputs/revision_training`에 있으며 `logs/rsl_rl`은 수정하지 않았다.

아래는 Revision 구현 전 요구 확정과 기존 환경의 이력이다.

- 2026-11-01 **최종 8항목 대조·계획 정정, 코드 미반영**: [통합 수정 예정](FINAL_YCB_SIZE_RANDOMIZATION_FIX.md)을 사용자 최종 의도에 맞춰 재작성했다. **v0_2 기준·v0_2_1 구현 참고 금지**는 유지한다. 이전 계획의 원통 알고리즘·size_fraction=1.0 기준·필수 1/8 균등/매 reset 전부 재추출·고정 125 mm 임계값은 이번 정정으로 대체한다.
- 배치 기준은 `outputs/bbox_scene_layout`의 **OBB 기반 텐서 배치**, 독립 구현 `mdp/common/bbox_scene_layout.py`다. `wrist_downward_v2`는 선행 원통 알고리즘이며 적용 대상으로 잘못 특정했던 설명을 정정했다. **Gray 패딩 65 mm 고정·패딩 커리큘럼 삭제**, 장애물 개수 커리큘럼 Gray 1~4 / White 1~5는 유지한다.
- 크기는 기존 YCB 3단계 0.8/0.9/1.0의 **중앙 0.9를 새 기준 크기**로 삼고 Mesh·에셋 모두 각 기준 대비 U(0.9,1.1)을 한 번 적용한다. 타겟·장애물 모두 8종 사용 가능하며 특별한 reset 방식은 강제하지 않는다. 다양한 종류·크기·배치 경험과 scale 반영 바닥 정렬을 검증한다.
- 관측은 조인트→EEF→초기 타겟→목표→이전 행동→센서→장애물 순서, 실제 Arm 값·Hand 2D·16슬롯을 유지한다. Critic은 현재 타겟 3D와 **실제 배치된 활성 장애물만** 현재 좌표로 관측한다. 미사용·주차 후보 제외, 가시성 필터/반전 없음. 기존 정렬·10% 인접 교환 유지, Critic 노이즈/갱신 주기는 구현 시 명시한다.
- 성공 3 cm·Hold 외곽 8 cm·접촉 AND 고정 EEF 높이 제한 계획을 유지한다. **높이는 중앙 크기 반영 후 평균을 재계산하고 바닥 충돌/상부 누르기를 함께 확인해 확정**한다. 공중 스폰·발사·비타겟 bbox 표시·과다 사전 등록을 재발 방지 항목으로 기록했다. **실제 2048 env 초기화·reset·rollout·짧은 학습 검증**이 필요하며 layout benchmark로 대체하지 않는다. 과거 구현 이력은 아래에 보존한다.

- 2026-10-31 추가: [GoalAccuracy v0_2_2](../02_implementation/environments/FINAL_GOAL_ACCURACY_V0_2_2_ENVIRONMENT.md)는 v0_2_1의 새 직계 파생이다. 물리 객체 36→12, prototype cache·전역 물리 재질 공유·텐서 역할 재할당을 사용한다. 기존 환경 정의 42개는 AST 대조로 보존을 확인했다. 보상·관측·OBB 규칙·Gray 4/White 5 일정은 유지하지만 환경별 초기 보유 형상이 고정되어 reset 간 종류 분포의 상관은 달라진다. CPU 109개 및 GPU 4/64 env 반복 reset 검증 통과. 원래 선반 서버가 응답하지 않아 GPU 실행은 로컬 대체 선반을 사용했으며 학습·대규모 collection은 미검증이다. [구현·비교 기록](../02_implementation/logs/2026-10-31_final_v0_2_2_compact_scene.md).

- 2026-10-31 후속 적용: 사용자 요청으로 [OBB 배치 규칙](../02_implementation/environments/BBOX_SCENE_LAYOUT.md)을 **FinalGoalAccuracyV0_2_1EnvCfg reset에 연결**했다. Gray 2500 / White 2000부터 각 1000마다 증가, 4/5 상한 유지. 최소 간격 20mm, Gray 바깥 padding 60→69mm. 주석 처리된 타겟 풀 Scene도 runtime 계약에 맞춰 복원했다. 회귀·기하 106개와 GPU 2 env의 부분 reset 40회·타겟 16종 검사 통과. 다른 환경은 유지하며 학습·대규모 collection은 미검증. [연결·검증 기록](../02_implementation/logs/2026-10-31_final_v0_2_1_obb_reset.md).

- 2026-10-31 구현: [GoalAccuracy v0_2_1 계약](../02_implementation/environments/FINAL_GOAL_ACCURACY_V0_2_1_ENVIRONMENT.md). v0_2 직계 파생으로 실제 타겟 접촉만 보상, timeout +75(2cm 경계 포함), 매 reset 기존 분포에서 타겟 종류를 재추첨한다. CPU 78개 및 GPU 2 env / 부분 reset 40회 / 전체 16후보 검사 통과. 고정 풀 때문에 물리 물체가 21→36개로 증가한다. 비선택 후보는 원격 배치·중력 해제·논리 제외하며 collider flag는 유지한다. 대규모 성능과 학습은 미검증. [개발·검증 기록](../02_implementation/logs/2026-10-31_final_goal_accuracy_v0_2_1_implementation.md).

[환경 안내](../02_implementation/08_ACTIVE_ENVIRONMENTS.md) · [개발 지침](../00_guidelines/09_DEVELOPMENT_GUIDE.md)

2026-10-27 사용자 지정 범위: **`src/inspire_sweep_baseline`이 기반 패키지이며 Holding → Final 계열이 최신 중점 환경**이다. 

- 과업: 선반 위 타겟을 목표 XY 위치로 밀며 촉각·손목 F/T를 사용하는 조작 정책을 학습한다. 초기 장면 정보와 실행 중 현재 상태의 Actor/Critic·보상 사용 범위는 대상 버전에서 확인한다.
- 개발 흐름: Holding → Holding OSC → Holding OSC ObjectRandom의 구성을 바탕으로 Final을 개발했다. 이는 개발 흐름이며 모두 직접 Python 상속 관계라는 뜻은 아니다. Final v0는 독립 구성이고, Final v1과 그 파생 환경이 현재 핵심 비교 대상이다.
- 요청 대상: Final-v1, v1-1, Test-v1, GoalAccuracy-v0, v2/Test-v2 등을 서로 혼동하지 않는다. 등록 ID와 부모를 실제 코드에서 확인한다.
- 2026-10-27 추가: [GoalAccuracy-v1](../02_implementation/environments/FINAL_GOAL_ACCURACY_V1_ENVIRONMENT.md)은 Accuracy v0를 상속해 1cm 고정 반경을 유지하며 외곽 goal_hold·goal_speed_scale을 복원한다. object_free_speed는 v0에서도 활성이다. Final v1과의 잔여 차이·검증 범위는 해당 명세를 따른다.
- 계약: 목표 도달은 `d <= r`. 직접 수정 요청은 해당 버전에 적용하고 새 파생 요청은 부모를 보존한다. 완료 전 모든 설정·함수·커리큘럼·로그 차이를 요청과 대조한다.
- 실행: `scripts/train.py`와 `scripts/play.py`를 사용한다. 검증 상태·상세 명령은 대상 환경 설명과 해당 개발 로그에서 확인한다.

- 2026-10-30 후속: [Accuracy 물체 수 상한 변경](../02_implementation/logs/2026-10-30_goal_accuracy_population_cap.md). 공통 부모 및 모든 하위 환경(v0·v1·v0_1·v0_2·v0_3)의 최종 장애물 요청 수를 **Gray 4·White 5**로 고정했다. 5000 iteration까지 기존 일정, 이후 추가 증가 없음. 물체 용량·관측 슬롯·Gray padding 등 다른 설정은 유지한다.

- 2026-10-30: 수락된 [Accuracy v0_3 개발 명세](environments/2026-10-30_FINAL_GOAL_ACCURACY_V0_3_SPEC.md)대로 v0_2를 직접 상속하여 구현했다. 접촉 OR 목표 점유 유지·weight 1/4, 최단 거리 갱신 보상·허용 거리 0·weight 100, timeout +100, 목표 반경 3cm다. [구현 계약](../02_implementation/environments/FINAL_GOAL_ACCURACY_V0_3_ENVIRONMENT.md)에 CPU·실제 설정 검증과 독립 리뷰 결과를 기록했다. GPU 부재로 실제 물리·학습은 미검증이다. Reaching은 현재 부모 코드 10cm를 보존한다.

- 2026-10-28: [Accuracy v0_1 구현 계약](../02_implementation/environments/FINAL_GOAL_ACCURACY_V0_1_ENVIRONMENT.md)을 추가했다. v0를 상속하여 2cm 목표, 타겟 Contact, 고정 20cm Reaching, 6cm 외곽 Hold, 지수 거리 weight 3.7, 0.06×0.08×0.10m 큐브 타겟을 적용한다. 기존 ±10% 크기 랜덤화와 reset은 유지한다. Manager 이름은 [개발 사양 8.3절](environments/2026-10-28_FINAL_GOAL_ACCURACY_V0_1_REWARD_SPEC.md)의 대상별 명칭으로 교정했다. 기존 v0/v1은 Gym ID의 Accuacy→Accuracy 이름만 교정하고 동작은 보존했다. 설정·USD·CPU 검증과 미완료 물리 검증을 구현 로그에서 구분한다.
