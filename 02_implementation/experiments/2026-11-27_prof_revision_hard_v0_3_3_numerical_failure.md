# Hard v0_3_3 value loss 급증 진단

## 결론

오류 iteration26441의 rollout에서 환경index1824·시간index11(둘 다0부터)의 `policy[11]`, 즉 `wrist_3_joint` 속도 관측이−71.7354736rad/s로 급증했다. `arm_joint_velocities`는 실제 joint_vel을 그대로 반환하고 해당ObsTerm은clip/scale/noise가 없으므로 이 값이Actor/Critic에 그대로 들어갔다. 해당 관측의 저장critic값은338,462.5625, 이전/다음 스텝은8.24049/6.43259다. 전체73,728개 샘플 중 이 한 샘플이 업데이트 전 제곱오차의98.5923%를 차지한다.

실패덤프의 실제 모델·rollout을 설치된NumericalPPO에 재생하여 `loss/value: 1575920.2516479492`로 같은중단을 재현했다. 원래오류는 `1575920.6379394531`이다. 업데이트 전부터 MSE1,575,523.16으로1e6상한을 넘으므로 이번optimizer update가 최초원인은 아니다. 한 관절 속도만 직전값으로 교체하면 critic≈−0.895,Actor 최대절댓값≈2.513으로 내려간다. 관측 경로는 확인되었지만 속도급증을 만든 물리적원인까지는 이 덤프로 확정하지 못한다.

## 자료와 재현 범위

- Run: workspace `logs/TEMP/2026-11-27/inspire_sweep_prof_revision_hard_v0_3_3/2026-11-26_21-30-46`.
- 저장 학습commit: `35bfcc2e273cc919c5f6b0abb8b62bea1d7a5f22`. 해당run의git diff는문서submodule pointer만변경했다.
- 분석workspace HEAD: `545b03610e47f0fedaf756862caf579bf5ed262b`. 수치PPO·모델·관측선언·속도관측함수·종료선언·OSC clamp파일은학습commit과동일함을git diff로확인했다.
- 실패 `numerical_failure.pt` SHA256: `7de1da5bfc3a087d3f238c9780c5b848d012072027242b9549aedd094266792b`.
- 조사: 실패전후state·optimizer·rollout,checkpoint36개,TensorBoard scalar전체,params/env.yaml·agent.yaml.
- 재생: Python `C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe`, CPU4threads,seed42. 실제ProfRevisionModel과NumericalPPO를파일에서import하고실제RSL-RL PPO.update를호출했다. Isaac Sim새실행·추가학습은없다.
- 실패덤프에는old logprob/distribution params와minibatch RNG가없어저장된업데이트전Actor로복원했다. CPU/GPU·설치환경의수치차이와순서차이가있으므로원본bitwise재생이라고하지않는다. 같은증상·비슷한loss를두번재현했다.

로컬진단자료는 `outputs/hard_v033_numerical_diagnosis/`에보존한다. `replay.py`, `replay.log`, `replay_summary.json`, `analyze.py`, `analysis.json`, `tensorboard_tail.csv`, `tensorboard_tags.json`이있다. 이디렉터리는Git미추적진단출력이다.

```powershell
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u outputs/hard_v033_numerical_diagnosis/replay.py --update
& 'C:/Users/3cmde/miniconda3/envs/env_isaaclab/python.exe' -u outputs/hard_v033_numerical_diagnosis/analyze.py
```

첫명령의명확한실패신호는 `VALUE_LOSS_GUARD REJECT`, `UPDATE_REJECTED loss/value: 1575920.2516479492`다. 원본환경·학습로그·checkpoint는읽기전용으로취급했다.

## 관측과 값의 경로

| 항목 | 실패rollout의사실 |
| --- | --- |
| 크기 |36step×2048env=73,728transition |
| 실패 위치 |step11/env1824/policy열11=팔마지막관절속도 |
| 해당행 팔6속도 |−0.41962,0.79151,−1.17766,3.47961,−5.36484,−71.73547rad/s |
| 마지막관절 전후 |step10:−2.14694 →step11:−71.73547 →step12:+2.07429 |
| 팔속도99.99분위 |절댓값3.139633rad/s;5rad/s초과관측행은1개 |
| 저장critic |8.24049 →338,462.5625 →6.43259 |
| 다른모든행critic절댓값최대 |15.148582 |
| 원본action절댓값최대 |40,307.890625;같은step11/env1824 |
| 해당행stored reward |−1.34012;전체rollout절댓값최대3.40217 |
| 해당환경done |36step모두0;문제직전과직후에도종료없음 |
| 해당환경step10return |16,587.8652 |
| 전체관측별절댓값최대 |관절위치5.112,관절속도71.735,EEF pose0.996,손관절1.438,손가락pose0.718,타겟OBB0.987,목표0.572,이전action1.571,촉각2.0,F/T0.9024,장애물1.0 |

오류시점 `observations`최종스냅샷은정상이며 `rollout/observations`의중간스텝에만이상이있다. 최종스냅샷만검사하면이번원인을놓친다. 모든관측·값·return·action은finite였으며NaN/Inf실패가아니다.

실제경로는 `robot.data.joint_vel` → `mdp/observation_functions/revision.py:arm_joint_velocities` → `ProfRevisionObservationsCfg.PolicyCfg.joint_vel` → policy108D의[6:12] → Actor/Critic MLP →critic이상값 →GAE →value loss다. 양모델은동일한policy관측을받으며obs_normalization은false다. 별도장애물encoder입력을교체할필요없이팔속도만교체하면문제가사라진다.

### GAE 전파

gamma0.98·lambda0.95에서문제다음상태값의영향이직전return에남는계수는 `gamma*(1-lambda)=0.049`다. 따라서step10return에약16,584.67이추가되고그앞으로 `gamma*lambda=0.931`배로전파된다. step0return도8,117.59까지커졌다. 문제step11자신의return은3.625다. 즉직전스텝의큰return은큰환경보상이아니라다음critic이상값에서생겼다.

PPO의clipped value loss는출력자체를작은범위로제한하지않는다. 원래V와target의차이가이미큰상태에서원래V±0.2를쓴제곱오차와새제곱오차중큰쪽을사용하므로이번이상을해결하지못한다.

## 입력 한 부분씩 교체한 검증

동일실패전state·동일관측에서지정한부분만교체했다. 아래는CPU출력이며원래GPU저장값과약0.013%차이가있다.

| 조작 | Critic 출력 | Actor 평균 최대절댓값 |
| --- | ---: | ---: |
| 원본관측 |338,418.97 |40,295.68 |
| 팔속도6개만직전값 |8.10868 |3.77798 |
| wrist_3속도하나만직전값 |−0.89512 |2.51258 |
| 손목F/T만직전값 |338,168.44 |40,292.67 |
| 이전action만직전값 |337,545.84 |39,546.79 |
| 팔속도만±3.14clip |1.06300 |3.43353 |
| 팔속도만±5clip |−0.32571 |2.63628 |
| 팔속도만±10clip |−2.27854 |143.62776 |
| 팔속도만±20clip |23,913.16 |2,690.98 |

6개속도중다른한개만직전값으로교체하면critic310,776–341,787수준으로남았다. 관절위치·EEF pose·손관절·손가락pose·타겟·목표·촉각을각각교체해도큰값이유지됐다. 직접원인특정의근거다.

관측clip을전체저장rollout에적용하고실제critic로V를다시평가한뒤동일한GAE공식으로return을재계산했다. 물리reward·done·기록action은고정했다. 이는실제clip정책으로재학습/새물리실행한결과가아니다.

| 관측clip | 변경된관측행 | 새V절댓값최대 | 새return절댓값최대 | 업데이트전MSE |
| --- | ---: | ---: | ---: | ---: |
| 없음 |0 |338,419.03 |16,585.74 |1,575,517.47 |
| ±3.14rad/s |31 |15.14600 |15.60833 |0.18626 |
| ±5rad/s |1 |15.14600 |15.60833 |0.18643 |
| ±10rad/s |1 |15.14600 |15.60833 |0.18677 |

±10에서critic MSE는낮아져도Actor평균143.6이남으므로critic지표만으로clip선택하지않는다. ±5는이덤프의정상행을보존하며두모델의큰응답을제거하는첫수정후보다.

## 기존 방어를 통과한 이유

1. 손목F/T clip은해당6D에만적용한다. 관절속도ObsTerm은 `clip:null`, `scale:null`, `noise:null`이다.
2. joint velocity reward의cap100은비용상한이다. 입력관측을clamp하지않는다.
3. raw action은실제실행전에OSC에서clamp되지만그앞에서이미Actor/Critic이큰속도입력을받는다. 이전action관측도제한되어있어action이관측으로그대로되먹임된사건이아니다.
4. v0_3계열은관절속도종료를제거하고 `wrist_3_link`원점선속도4m/s종료를사용한다. 관절회전속도를포괄하는검사가아니며문제환경은done0이었다. TensorBoard의TCP종료로그도기록된전체iteration에서0이다.
5. `velocity_limit_sim=3.14`설정과별개로실제관측에−71.7이기록됐다. 이사건은물리설정이네트워크입력범위보장을대체하지못함을보인다. 왜초과했는지solver·충돌·제어원인을정하려면substep원시상태가필요하다.
6. NumericalPPO의입력·값·return허용상한은각1e6이다.71.7·338,463·16,588은통과하며제곱오차평균이1e6을넘은후중단했다. `_fail`은업데이트전state를보존하고복구하지만loss검사시점은모든minibatch업데이트뒤다.

## 체크포인트와 학습 로그

36개checkpoint의각132개tensor(model·optimizer포함)가모두finite다. 최신저장본은 `model_26400.pt`,std는0.3923–0.8651이다. 마지막TensorBoard는iteration26440으로value loss0.159704,직전60회최대0.254737이다. 누적기록의최대value loss는iteration20952의28,989.375이며같은원인인지단정할원시자료는없다. 실패iteration26441은update에서중단되어TensorBoard scalar에기록되지않았다.

동일실패관측을여러checkpoint에넣으면critic값은4000에서3,626,12000에서75,286,24000에서165,293,26400에서333,450이다. 정상범위밖입력에대한큰응답은최종update전부터존재했다. 모델finite는이런입력에대한안정성을보장하지않으며checkpoint만뒤로돌려도입력구멍은남는다. model26400을재개후보로쓸수있지만보호적용후별도검증이필요하다. 실패덤프의current_state는실패update후상태이므로정상resume모델로선택하지않는다.

## 수정 제안 — 미적용

1. **해당환경의팔속도관측clip을우선추가한다.** EnvCfg에서 `self.observations.policy.joint_vel.clip = (-5.0, 5.0)`를설정해Actor/Critic이동일하게제한된입력을받게한다. scale은그대로1로두어기존정상입력의의미와checkpoint형태를유지한다. 이번덤프에서5rad/s는경험적으로검증한후보이며물리적안전속도라는뜻은아니다. ±3.14도대안이나정상경계의미세초과행도변경된다. 공유 `arm_joint_velocities`를전역변경하지말고승인된환경범위의ObsTerm에적용한다.
2. **clip이전원시값을계속감시한다.** 관절별max·초과행수·실제속도·직전속도·episode/step을기록하고예컨대20rad/s이상의극단치는별도물리이상으로처리할것을검토한다. 임계값은추가물리검증전의후보다. 종료를추가한다면모델입력에이상값이도달하기전에실패종료하고timeout bootstrap을하지않도록해야한다. 예전1rad/s과업종료를단순복원하는것과목적이다르다.
3. **PPO진단시점을앞당긴다.** rollout완료후optimizer진입전실제stored V/return의제곱오차를검사하고문제step/env/관측열을함께저장하면현재사건을update전에거절할수있다. minibatch의loss·gradient norm도step전에검사하는방안을제안한다. 입력clip을대체하는기능은아니며limit1e6을올려통과시키는수정은권하지않는다.
4. 물리원인추적은별도범위다. 원시substep별q/dq·joint effort·OSC목표/명령·접촉점/힘·리셋플래그를짧은ring buffer로보존하면충돌impulse·solver상태·제어기응답을구분할수있다. 이번dump에는해당자료가없다.

현재v0_3_4도팔속도관측을상속하고있으므로이번입력경로는동일하다. 최근수정한접촉허용5N·손목변화5N/0.3Nm·방향gate는이관측구멍을막지않는다. 사용자는수정방안제시를요청했으므로환경·PPO코드는변경하지않았다.

## 후속 조사: wrist_3 자체의 속도가 급증한 이유

사용자 후속 요청에 따라 실제 로봇 USD, OSC action, PhysX로 저장된 관절 상태와 명령을 복원했다. **접촉 충격과 제약 해석이 작은 wrist_3 회전 관성을 통해 속도 초과를 만드는 경로는 재현했지만, 원본 −71.735rad/s 사건의 정확한 충돌 상대·접촉점은 확정하지 못했다.** 아래 스트레스 시험을 원본 물리 궤적의 완전 재현으로 해석하지 않는다.

### 원본에서 확인되는 시간 순서

| 원본 rollout 행 | wrist_3 각도(rad) | wrist_3 속도(rad/s) |
| --- | ---: | ---: |
| 10: 급증 직전 | −2.048210 | −2.146936 |
| 11: 문제 관측 | −2.044285 | −71.735474 |
| 12: 다음 관측 | −1.999982 | +2.074289 |

관측 간격은20ms이며, 문제 구간의 각도 변화는+0.003925rad다. −71.7rad/s로20ms 내내 회전한 궤적이 아니다. 끝부분의 충격이나 solver 속도 갱신과 양립하는 일시적인 신호다. **40,307의 정책 출력은 행11의 속도 이상을 입력받은 뒤 발생했다.** 해당 이상을 처음 만든 구간은 행10 명령이 실행되는 두 물리 substep이다. 저장된36행에 해당 환경의done은없다.

### 제어·관절 제한 가설 확인

진단 실행기는 `outputs/hard_v033_numerical_diagnosis/physics_probe.py`다. 관절 각도/속도는 원본을 사용하고, 나머지 손가락 관절6개는 저장된5개 fingertip pose와 drive angle을 통해 역으로 맞췄다. 복원한 pose 성분의 최대 잔차는약6.6e−6 이하다. 손가락 속도는20ms 유한차분 추정이며 원본 substep 속도와 동일하다고 보장하지 않는다.

- 급증 직전 자세의 Jacobian 최소 특이값은0.17665, 최대값/최소값은약10.92였다. 이 자세가 운동학적 특이점이라는 근거는 없다. 복원 첫 substep의 wrist_3 OSC 토크는+0.05004Nm로28Nm 포화 한계와도 멀다. 원본 두 번째 substep의 실제 토크는 미저장 상태다.
- wrist_3 각도−2.048rad는 실제±6.283rad 제한에서 멀다. 팔의 다른 관절도 위치 제한에 닿지 않았다.
- OSC가 사용하는6×6 팔 질량 행렬의 최소 고유값은0.00097449kg·m²이며, 그 고유벡터의 wrist_3 성분은0.999741이다. wrist_3 대각 성분은0.00100053kg·m²다. **손가락 접촉에 따른 회전 충격에 wrist_3가 민감할 구조적 이유**가 있다. 이 값은 팔 부분 행렬에 대한 결과이며, 움직이는 모든 손가락까지 포함한 전체 계의 유효 관성과 동일하다는 뜻은 아니다.
- `velocity_limit_sim=3.14`는 관측값의 사후 clamp가 아니다. IsaacLab의 `actuators/actuator_base_cfg.py` 설명대로 제한을 초과한 관절을 solver가 제동하는 제약이며, 수렴 문제로 초과할 수 있다. 실제 접촉 시험에서도 제한 초과가 관측됐다.

### 접촉 경로 분리

자유 공간과 선반만 있는 장면을 비교했다. 저장된 행9를 시작점으로 한 선반 조건에서 다음 wrist_3 속도는약−2.146rad/s로 원본 행10의−2.147rad/s와 가까웠다. 새끼손가락 끝 링크 `inspire_left_little_2`와 선반 사이에는약4N 접촉이 있었다. 이것은 복원 시험에서 확인한 접촉이며 원본 당시의 접촉 기록은 아니다.

가까운 장애물의 관측 크기(0.091802,0.06362515,0.09089307m)는 현재 procedural mug의(0.101,0.07,0.10m)에0.9089307을 곱한 값과 일치한다. 초기 OBB 중심은환경 원점 기준(−0.566856,−0.179642,1.095446)m, 회전은약−90°다. 동일한 원본 머그 geometry를 복원했지만, 저장된 OBB는 **초기 관측**이므로 사건 시점의 실제 물체 자세를 알려주지 않는다.

행10의 로봇 상태·명령을 고정하고, 복원 머그의XY 위치만 초기 관측 위치에서각±2cm 범위로 바꾼1000개 접촉 시험을 수행했다(seed72211, 동일 위치 목록). 일부 배치는 초기 관통을 만들 수 있으므로 정상 Play 발생률이나 현실 충격 크기를 추정하는 시험이 아니다.

기본 설정의 trial749에서는 첫10ms 후 wrist_3가+9.0197rad/s가 됐다. 명령 토크는+0.05004Nm였으며, 엄지 말단과 두 tactile body의 접촉 normal force 크기는각191.9,384.7,469.0N이었다. 다음 substep에는−0.284rad/s로 돌아왔다. 머그 이동량은(+17.89,+15.21,0)mm다. **큰 정책 명령이나 OSC 특이점 없이 접촉만으로 순간 속도 초과가 생기는 경로**는 확인했다. 원본과 속도 크기·부호·접촉 상태가 일치한다는 주장은 하지 않는다.

| 진단 조건 | 최대 wrist_3 절댓값(rad/s) | 5rad/s 초과 trial/1000 |
| --- | ---: | ---: |
| dt10ms, velocity iteration1, 외력 반복 OFF |9.020 |4 |
| velocity iteration만4로 증가 |5.311 |2 |
| 외력 반복 적용만ON |9.398 |3 |
| dt만5ms, 정책 주기는20ms 유지 |28.863 |15 |
| wrist_3 armature만0.01kg·m²로 설정 |2.735 |0 |

반복 수 증가는 이 시험의 극단값을 줄였지만3.2rad/s 초과 trial은151→167로 증가했다. 따라서 단순한 단조 개선도, 원본 사건 해결도 입증하지 않는다. 외력 반복ON 또는dt 축소를 검증된 해결책으로 제안할 근거가 없다. 조건별 raw trace와 집계는 `physics_search_*.json`, `physics_summary.json`에 저장했다.

**wrist_3 관성 개입 시험:** 다른 조건을 그대로 두고 해당 관절의armature만0.01kg·m²로 설정하자1000개 시험에서3.2rad/s 초과가151→0, 최대 속도가9.020→2.735rad/s가 됐다. baseline trial749와 같은 배치의 첫 substep 속도는+9.020→−0.423rad/s였고 첫 OSC 토크는여전히+0.05004Nm였다. 이는 단순한 관측값 clip이 아니라 물리적 속도 응답을 줄인 개입이다. 작은 회전 관성이 접촉 속도 초과를 키우는 경로를 뒷받침한다. 다만0.01은 진단용 값이며 실제 모터의 반사 관성을 측정한 값도, 최종 환경에 권장 확정한 값도 아니다. 이를 채택하면 기존 정책의 가속·접촉 거동이 달라지므로 실제 자산 사양과 Play 성능을 별도로 검증해야 한다.

**재현성 한계 추가 확인:** trial749의XY 이동량만 고정해 새 프로세스에서100회 반복했을 때 최대 절댓값은3.467rad/s였고51회가3.2rad/s를 넘었다. 9.020rad/s라는 최대값 자체는 이 단독 시험에서 재현되지 않았다. 앞선 접촉 이력·solver 내부 상태까지 같게 복원한 실험이 아니므로, 단일XY 위치가 항상9rad/s를 만든다고 주장할 수 없다. 기본 로봇의 실제 팔armature는 여섯 관절 모두0임을 이 실행에서 확인했다. 해당 결과는 `physics_search_v1_dt0.01_ext0_fixed.json`에 보존했다.

주요 실행 명령(Isaac Lab Python, `--headless` 사용):

```powershell
python outputs/hard_v033_numerical_diagnosis/physics_probe.py --headless --fit-hand --mug --search-count 1000
python outputs/hard_v033_numerical_diagnosis/physics_probe.py --headless --fit-hand --mug --search-count 1000 --wrist-armature 0.01
python outputs/hard_v033_numerical_diagnosis/summarize_physics.py
```

### 현재 판단과 필요한 추가 증거

가장 유력한 경로는 **손가락의 장애물/선반 접촉 → 접촉 충격 또는 solver의 속도 제약 해석 → 작은 wrist_3 회전 관성 방향으로 속도 급증 → 무제한 관절 속도 관측 → 네트워크 출력 폭증**이다. 원본에 저장되지 않은 당시 물체 상태, 접촉점·normal/friction impulse, 실제 substep 토크, 손가락 속도, solver 내부 상태 때문에 최초의−71.735rad/s 충격을 특정 접촉으로 확정할 수 없다. 원본은Linux 학습이며 재생은Windows Isaac Sim5.1/GPU 환경이므로 완전한 수치 재현도 아니다.

관측 clip은 학습 오염 방지책이고 물리 원인 제거책과 구분한다. 다음 원인 확정에 필요한 계측은 physics substep별raw q/dq, 모든 joint effort, OSC 포화 전후 토크, 접촉 상대·점·normal/friction impulse, 물체/shelf pose·velocity를 사건 전후 ring buffer로 저장하는 것이다. 이 후속 조사에서는 **production 환경·PPO·학습 로그·체크포인트를 수정하지 않았다.**

[검증·인계 기록](../logs/2026-11-27_prof_revision_hard_v0_3_3_numerical_diagnosis.md)
