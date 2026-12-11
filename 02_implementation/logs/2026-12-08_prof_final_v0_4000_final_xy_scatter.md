# Final-v0 기존 4,000개 최종 XY scatter

[원래 평가·지표 정의](2026-12-07_prof_final_v0_4000_episode_evaluation.md)

사용자는 앞선 4,000개 평가 데이터로 최종 XY 위치 scatter와 반경 3의 원을 요청했고, 투명도 조절 또는 다운샘플링을 허용했다. 장애물 구간별 6,000개나 성공 3,223개만의 데이터가 아니라 원래 무필터 4,000개 전체를 사용했다. 환경·평가 재실행 없이 기존 원시 JSON만 읽었다.

에피소드마다 목표가 다르므로 목표를 원점으로 옮긴 `100 × (final_target_xyz[:2] − goal_xyz[:2])`를 cm 단위로 그렸다. X/Y는 선반 좌표 방향을 유지하며 이동 방향에 맞춰 회전시키지 않았다. 원점에서 r=3cm인 원은 거리 기준이며 물리 실패 조건까지 표현하는 성공 분류 그림은 아니다.

- [그림](../../../../outputs/prof_final_v0_evaluation_4000/final_xy_scatter.png): 2816×1496 PNG, 같은 축척의 XY 축, 전체 4,000점을 alpha=0.18로 표시, 다운샘플링 없음.
- 왼쪽은 ±8cm 확대 창으로 3,961점이 보이고, 창 밖 39점은 오른쪽 ±70cm 전체 범위 패널에 그대로 포함한다. 오른쪽 점선 사각형은 왼쪽 창 범위다.
- [생성 코드](../../../../outputs/prof_final_v0_evaluation_4000/plot_final_xy.py) · [좌표·표본·범위 검증 메타데이터](../../../../outputs/prof_final_v0_evaluation_4000/final_xy_scatter_metadata.json).

검증: 네 원시 JSON의 audit SHA256 일치, `(seed, env_id)` 유일 키 4,000개, 좌표 유한성·기존 성공 수3,223개 일치, 각 점의 원점 거리와 기록된 최종 XY 오차 일치. 실제 PNG를 열어 원·밀집도·축·글자·범위 설명이 보이고 잘림이 없음을 확인했다. 원본 데이터·체크포인트·환경·학습 로그는 변경하지 않았다. 그림은 종료 직전 추적점 기준이며 실제 물체 중심이나 초기 위치 scatter가 아니다.

## 후속: 제목 제거·Times New Roman·독립 이미지

사용자 후속 요청으로 제목·부제·패널 제목·하단 설명문을 제거하고 `X error (cm)`·`Y error (cm)`·눈금·`r = 3 cm`만 남겼다. 비교 창 사각형도 제거했다. 원래 2-panel 이미지는 보존하고 확대도와 전체 범위를 각각 별도 파일로 만들었다.

- [확대도 ±8cm](../../../../outputs/prof_final_v0_evaluation_4000/final_xy_scatter_zoom_times.png)
- [전체 범위 ±70cm](../../../../outputs/prof_final_v0_evaluation_4000/final_xy_scatter_full_times.png)
- [독립 이미지 생성 코드](../../../../outputs/prof_final_v0_evaluation_4000/plot_final_xy_clean.py) · [폰트·범위 검증](../../../../outputs/prof_final_v0_evaluation_4000/final_xy_scatter_clean_metadata.json)

각 PNG는 1950×1950·300dpi이다. Windows의 `C:/Windows/Fonts/times.ttf`를 직접 등록하고 font fallback 없이 Times New Roman이 선택됐는지 확인했다. 축 라벨·모든 눈금·원 반경 주석의 font family를 검사했으며 제목·figure text 부재를 확인했다. 같은 원시 hash·4,000개 좌표·반경3cm·alpha=.18·다운샘플링 없음 조건을 유지했다. 두 PNG를 실제 열어 글꼴·원·축·독립 구성이 정상이고 잘림이 없음을 시각 확인했다.
