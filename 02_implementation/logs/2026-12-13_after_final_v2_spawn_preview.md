# After-Final-v2 장애물 배치 커리큘럼 미리보기

사용자가 v1을 바탕으로 장애물 금지 구역 여유만 1.5r에서 0.5r로 줄이는 구상을 요청했다. [독립 HTML](../../../../outputs/visualizations/after-final-v2/index.html)과 [화면](../../../../outputs/visualizations/after-final-v2/preview.png)을 추가했다. 환경 등록과 학습 코드는 변경하지 않았다.

같은 폴더의 capture.py가 실제 v1 reset 96개(seed 8131)의 pack_circles 입력과 반환을 수집했다. 최종 시작 중심과 활성 마스크를 대조했다. build.py는 records.pt와 template.html을 결합한다. 대상 경로, 손의 세 이동 삼각형, 로봇 투영 사각형의 세 검사에서만 계수를 바꾼다. 선반 경계는 r, 물체 간격은 저장된 expanded와 cell_margin을 쓴다. 동일한 4096개 후보를 순서대로 검사하고 첫 실패에서 멈춘다. 배경은 2mm 격자로 표시하며 실제 판정은 후보점 좌표 기준이다.

Chrome에서 0.5r의 활성 슬롯 및 중심 좌표가 허용차 1e-6m 이내로 96/96 일치했다. 초기·최종 버튼과 장면 전환을 확인했다. 차이가 보이도록 장면 16을 기본 표시했다. 8개 요청에서 1.5r는 5개, 0.5r는 7개다. 변경 후 가시성 검사·재추첨·시뮬레이션은 포함하지 않았다. 선형 재생은 예시이며 학습 일정은 미정이다.
