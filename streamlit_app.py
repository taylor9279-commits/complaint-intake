# -*- coding: utf-8 -*-
r"""
공개 통합 앱 (Streamlit Community Cloud 단일 배포 진입점).

사이드바에서 [컴플레인 접수] / [진행상황 조회] 페이지를 전환한다.
※ Community Cloud 무료는 비공개 저장소당 앱 1개 제한 → 두 기능을 한 앱으로 묶음.

배포 시 Main file path = streamlit_app.py
로컬 실행: ..\.venv\Scripts\streamlit run streamlit_app.py
"""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

# set_page_config는 반드시 첫 st 명령으로 1회만 (각 페이지에서는 호출 안 함)
st.set_page_config(page_title="컴플레인 시스템", page_icon="📋", layout="centered")

from theme import apply_theme        # noqa: E402
from mobile import apply_mobile_css  # noqa: E402
apply_mobile_css()
apply_theme()

pages = st.navigation([
    st.Page("intake/app.py", title="컴플레인 접수", icon="📋", default=True),
    st.Page("status_view.py", title="진행상황 조회", icon="🔎"),
])
pages.run()
