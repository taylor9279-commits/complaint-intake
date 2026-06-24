# -*- coding: utf-8 -*-
"""
모바일 호환 CSS 주입 (입력폼·대시보드 공용).

Streamlit의 st.columns()는 좁은 화면에서 자동으로 세로로 쌓이지 않고
가로로 찌그러진다. 미디어쿼리로 600px 이하에서 컬럼을 100% 너비로 쌓고,
여백·터치영역·표 가로스크롤을 모바일에 맞게 조정한다.

사용: st.set_page_config(...) 바로 다음 줄에서 apply_mobile_css() 호출.
"""
import streamlit as st

_CSS = """
<style>
/* ===== 모바일 (가로 600px 이하) ===== */
@media (max-width: 600px) {
  /* 본문 좌우 여백 축소 — 좁은 화면 공간 확보 */
  .block-container {
    padding-left: 0.8rem !important;
    padding-right: 0.8rem !important;
    padding-top: 2.5rem !important;
  }

  /* st.columns 가로블록을 줄바꿈 허용 → 각 컬럼 100% 너비로 세로 적층 */
  div[data-testid="stHorizontalBlock"] {
    flex-wrap: wrap !important;
    gap: 0.5rem !important;
  }
  div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"],
  div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
    flex: 1 1 100% !important;
    width: 100% !important;
    min-width: 100% !important;
  }

  /* KPI metric 값 글자 살짝 축소 (overflow 방지) */
  div[data-testid="stMetricValue"] {
    font-size: 1.6rem !important;
  }

  /* 제목 글자 크기 정돈 */
  h1 { font-size: 1.5rem !important; }
  h2 { font-size: 1.25rem !important; }
  h3 { font-size: 1.1rem !important; }

  /* 버튼·다운로드버튼 풀폭 + 터치영역 확보 */
  div[data-testid="stButton"] > button,
  div[data-testid="stDownloadButton"] > button {
    width: 100% !important;
    min-height: 2.75rem !important;
  }

  /* 표/데이터에디터는 가로로 길면 컨테이너 안에서 스크롤 */
  div[data-testid="stDataFrame"],
  div[data-testid="stDataEditor"] {
    overflow-x: auto !important;
  }

  /* 탭 라벨이 넘치면 가로 스크롤 (잘리지 않게) */
  div[data-baseweb="tab-list"] {
    overflow-x: auto !important;
    flex-wrap: nowrap !important;
  }
}
</style>
"""


def apply_mobile_css():
    """모바일 반응형 CSS를 현재 페이지에 주입한다."""
    st.markdown(_CSS, unsafe_allow_html=True)
