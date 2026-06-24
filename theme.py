# -*- coding: utf-8 -*-
"""
Nocturnal Heritage 디자인 테마 CSS 주입 (입력폼·조회·대시보드 공용).

stitch San Pellegrino 시안의 디자인 시스템을 Streamlit에 입힌다:
- 컬러: 딥 네이비 배경 + 시그니처 레드 + 골드 포인트
- 폰트: 제목 Source Serif 4(+한글 명조) / 본문 Inter(+한글 고딕)
- 컴포넌트: 입력창·버튼·카드·메트릭·알림·구분선 스타일링

사용: st.set_page_config(...) 다음, apply_mobile_css() 와 함께 apply_theme() 호출.
※ 기본 컬러는 .streamlit/config.toml 에서, 세부 스타일은 이 파일에서 담당.
"""
import streamlit as st

# 디자인 토큰 (DESIGN.md 기준)
NAVY_0 = "#001229"   # 배경 (Level 0)
NAVY_1 = "#001B3D"   # 카드/입력 (Level 1)
NAVY_2 = "#08274F"   # 오버레이/칩 (Level 2)
STROKE = "#1A365D"   # 1px 경계
RED = "#E31837"      # 시그니처 레드
GOLD = "#B89B5E"     # 골드 포인트
HEADING = "#F8F9FA"  # 제목 오프화이트
BODY = "#CBD5E0"     # 본문 쿨그레이

_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&family=Inter:wght@400;500;600;700&family=Nanum+Myeongjo:wght@400;700;800&family=Noto+Sans+KR:wght@400;500;700&display=swap');

/* ===== 배경 & 본문 폰트 ===== */
.stApp {{
  background:
    radial-gradient(1200px 600px at 80% -10%, rgba(26,54,93,0.45), transparent 60%),
    linear-gradient(180deg, {NAVY_0} 0%, #00060F 100%);
  background-attachment: fixed;
  color: {BODY};
  font-family: 'Inter','Noto Sans KR',sans-serif;
}}
.stApp, .stMarkdown, p, label, span, div {{
  font-family: 'Inter','Noto Sans KR',sans-serif;
}}

/* ===== 제목: Source Serif 4 + 한글 명조 ===== */
h1, h2, h3, h4 {{
  font-family: 'Source Serif 4','Nanum Myeongjo',serif !important;
  color: {HEADING} !important;
  letter-spacing: -0.01em;
  font-weight: 600 !important;
}}
h1 {{
  font-weight: 700 !important;
  padding-bottom: 0.35rem;
  border-bottom: 2px solid {GOLD};
  display: inline-block;
}}
/* st.subheader → 섹션 헤더: 골드 좌측 악센트 */
h3 {{
  padding-left: 0.6rem;
  border-left: 3px solid {GOLD};
}}

/* ===== 캡션 ===== */
[data-testid="stCaptionContainer"], .stCaption, [data-testid="stCaptionContainer"] p {{
  color: {GOLD} !important;
  letter-spacing: 0.02em;
}}

/* ===== 입력창 (text/number/textarea) ===== */
.stTextInput input, .stNumberInput input, .stTextArea textarea, .stDateInput input {{
  background-color: {NAVY_0} !important;
  color: {HEADING} !important;
  border: 1px solid {STROKE} !important;
  border-radius: 4px !important;
}}
.stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus, .stDateInput input:focus {{
  border-color: {GOLD} !important;
  box-shadow: 0 0 0 1px {GOLD} !important;
}}
/* selectbox (BaseWeb) */
div[data-baseweb="select"] > div {{
  background-color: {NAVY_0} !important;
  border: 1px solid {STROKE} !important;
  border-radius: 4px !important;
}}
div[data-baseweb="select"] > div:focus-within {{
  border-color: {GOLD} !important;
}}
/* 입력 라벨 */
.stTextInput label, .stNumberInput label, .stTextArea label, .stSelectbox label,
.stDateInput label, .stCheckbox label, .stFileUploader label {{
  color: {BODY} !important;
  font-weight: 600 !important;
  letter-spacing: 0.03em;
}}

/* ===== 버튼 ===== */
.stButton > button, .stDownloadButton > button {{
  border-radius: 4px !important;
  font-weight: 600 !important;
  letter-spacing: 0.03em;
  transition: all 0.15s ease;
}}
/* 보조 버튼 = 고스트(골드 1px 테두리) */
.stButton > button[kind="secondary"], .stDownloadButton > button {{
  background: transparent !important;
  border: 1px solid {GOLD} !important;
  color: {GOLD} !important;
}}
.stButton > button[kind="secondary"]:hover, .stDownloadButton > button:hover {{
  background: rgba(184,155,94,0.10) !important;
  border-color: {GOLD} !important;
  color: {HEADING} !important;
}}
/* 주요 버튼 = 시그니처 레드 */
.stButton > button[kind="primary"] {{
  background: {RED} !important;
  border: 1px solid {RED} !important;
  color: #ffffff !important;
}}
.stButton > button[kind="primary"]:hover {{
  background: #c5132f !important;
  box-shadow: 0 4px 16px rgba(227,24,55,0.35) !important;
}}

/* ===== 카드형 컨테이너 (st.container(border=True)) ===== */
div[data-testid="stVerticalBlockBorderWrapper"] {{
  background: {NAVY_1};
  border: 1px solid {STROKE} !important;
  border-radius: 8px;
}}

/* ===== 메트릭 (KPI) ===== */
[data-testid="stMetric"] {{
  background: {NAVY_1};
  border: 1px solid {STROKE};
  border-radius: 8px;
  padding: 0.8rem 1rem;
}}
[data-testid="stMetricValue"] {{ color: {HEADING} !important; }}
[data-testid="stMetricLabel"] {{ color: {GOLD} !important; }}

/* ===== 알림 박스 (info/success/warning/error) ===== */
[data-testid="stAlert"] {{
  border-radius: 6px;
  border-left: 4px solid {GOLD};
  background: {NAVY_1} !important;
}}

/* ===== 탭 ===== */
button[data-baseweb="tab"][aria-selected="true"] {{
  color: {HEADING} !important;
}}
div[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] ~ div {{
  background-color: {RED} !important;
}}

/* ===== 확장 패널 ===== */
.stExpander {{
  border: 1px solid {STROKE} !important;
  border-radius: 6px;
  background: {NAVY_1};
}}

/* ===== 링크 & 구분선 ===== */
a, a:visited {{ color: {RED} !important; }}
hr {{ border-color: {STROKE} !important; opacity: 0.6; }}

/* ===== 사이드바 ===== */
section[data-testid="stSidebar"] {{
  background: {NAVY_1};
  border-right: 1px solid {STROKE};
}}

/* 데이터프레임/에디터 살짝 다듬기 */
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {{
  border: 1px solid {STROKE};
  border-radius: 6px;
}}
</style>
"""


def apply_theme():
    """Nocturnal Heritage 테마 CSS를 현재 페이지에 주입한다."""
    st.markdown(_CSS, unsafe_allow_html=True)
