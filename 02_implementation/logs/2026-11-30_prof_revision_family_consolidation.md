# Prof Revision 계통 문서의 학습 서버 통합과 새 환경 반영

작성일: 2026-11-30 KST. 사용자는 `PROF_REVISION_FAMILY.md`의 흩어진 학습 위치 보고를 종합하고 추가된 환경 정보를 포함하도록 요청했다. 문서 저장소 기준 HEAD는 `34bbb831a3ae89fa39c4c874f6f7153f8f6da3f7`, 작업 전 문서 작업트리는 깨끗했다.

## 변경 의도·전후

| 항목 | 변경 전 | 변경 후 |
| --- | --- | --- |
| 서버 보고 | 상단 과거 표·서버별3개 표·기존 학습 표에 반복 | 5절에 서버·환경·마지막 상태·성과·메모를17행 단일표로 통합 |
| 시점 | 과거 진행 중과 최신 보고가 여러 위치에 섞임 | 마지막 사용자 서버 보고일11-29를 명시, 원격 현재 가동 여부와 구분 |
| 경로 | 기본 실험명과 과거 보관 경로 중심 | 원본 절대 경로·로컬 TEMP 보관본·검증 출력 경로를 별도 표로 구분 |
| 환경 | 15개 | Hard-IK-v1/v2 추가로17개, 상속도·task/EnvCfg/runtime·차이·실험명·명령·검증 상태 반영 |
| v2 현행 설정 | 미기재 | free0/scale.01/weight−1/전체 OBB 합산 에피소드 잠재 비용cap100 |
| 평가 | 11-29 보고까지 | Hard-IK/model11250의11-30 별도 평가80.2%를출처와 함께 추가 |

기존15개 환경의 서버 대응, 성공률, 기대치와 중단 사유를 유지했다. 새 v1/v2의 서버 배정은 미보고로 남겼다. v1의 Win11/RTX4070 구현 검증을 특정 학습 서버에 귀속시키지 않았고 v2 실행 명령 안내를 학습 시작으로 바꾸지 않았다. 기존 행동 해석·개발 의도와 과거 checkpoint 평가 기록은 본문에 보존했다.

Hard-IK 로컬 보관본은 `logs/TEMP/2026-11-30/inspire_sweep_prof_revision_hard_v0_3_4_ik/`의 두 run을 확인했다. `params/env.yaml`의 `log_dir`에서 원본 `/home/ssu/Desktop/Contact-Rich-Manipulation/logs/rsl_rl/...`를 읽었다. `.180` 대응 근거는 기존 사용자 배정 보고와 `docs/SSH.md`의 다운로드 명령이며 SSH 원격 확인은 아니다.

## 원문 보존

문서 구조 지침에 따라 재구성 전에 원문을 byte 그대로 [백업](../history/2026-11-30_prof_revision_family/PROF_REVISION_FAMILY.md.txt)했다.

- 원래 경로: `02_implementation/environments/PROF_REVISION_FAMILY.md`
- 원본 SHA256: `01418bc9056ffa0b9f06fa21fd229384f32708371ed899ae16ddfc934105c354`
- 복원: 백업 파일 내용을 원래 경로에 복사하면 작업 전 문서와 동일하다. 텍스트 확장자는 원래 상대 링크를 새 위치에서 유효 링크로 오해하지 않도록 선택했다.

## 최종 대조·검증

실제 `__init__.py`의17개 등록과 문서 task ID를 대조했다. EnvCfg 직접 부모, PPO experiment_name을 AST로 비교하여17개 모두 일치했다. 서버 통합표도 각 환경이 정확히 한 번씩17행으로 존재함을 확인했다. v1/v2 수치와 검증 범위는 현재 코드 및 각 구현 로그와 대조했다.

```bash
python 00_guidelines/scripts/check_markdown_math.py 02_implementation/environments/PROF_REVISION_FAMILY.md 02_implementation/logs/2026-11-30_prof_revision_family_consolidation.md
python 00_guidelines/scripts/check_document_links.py --check-external 02_implementation/environments/PROF_REVISION_FAMILY.md 02_implementation/logs/2026-11-30_prof_revision_family_consolidation.md
git diff --check
```

수식 검사2개 파일, 링크 검사46개(internal32/external14) 오류0, `git diff --check` 통과. 초기 대조 스크립트가 비정적 등록 표현식까지 literal_eval하여 실패한 뒤, 정적 Prof Revision 등록만 추출하도록 범위를 고쳐17개 전체 대조를 통과했다. 환경 소스·학습 로그·서브모듈 commit은 변경하지 않았다. 원격 프로세스·GPU·현재 학습 상태, Isaac Sim·PPO 실행, Markdown/Mermaid 실제 렌더링은 이번 문서 작업에서 검증하지 않았다.


## 후속 — 사용자 서버 배정·학습 방향 전환 보고

2026-11-30 사용자 후속: Hard-v0_3_4-IK-v1은 `.250`, v2는 `.30`에서 학습 중이다. 두 컴퓨터의 기존 학습은 충분한 성과를 거두었으나 더 개선되지 않아 환경 다양화로 전환했다. 기존 통합표에서 두 서버의 직전 진행 환경은 각각 일반 v0_3_3-IK-v1과 일반 v0_3_4이므로 해당 행을 기존 학습 종료·후속 환경 전환으로 갱신했다.

상단 기준일·5절 통합표·원본/보관 위치·보고 이력·6절 연구 방향과 검증 상태를 함께 정리했다. 신규 행은 각 서버 그룹 안으로 이동하여17개 환경이 한 번씩 나타나도록 유지했다. 기존 약90%/96%는11-29 수치로 보존했고 종료 시점의 새 성과로 쓰지 않았다. `.180` 및 다른 환경의 상태·중단 사유는 유지한다.

이 후속은 사용자 보고 반영이며 원격 조회나 학습 실행이 아니다. 신규 run 경로·GPU·PID·checkpoint·성공률은 미보고다. 최초 정리의 서버 미보고와 구현 당시GPU 미검증은 위 기록의 당시 상태이며, 현재 학습 진행 보고와 구분한다. 코드 등록/상속/실험명 및17행 대조, 변경 문서2개 수식·링크·공백 검사를 재실행한다.
