# -*- coding: utf-8 -*-
"""
한/영 전환 공용 모듈 (입력폼·대시보드 공용).

사용:
  from i18n import lang_selector, t
  ...
  st.set_page_config(...)
  apply_mobile_css()
  lang_selector()                 # 상단에 한/영 토글 렌더 + 언어 상태 저장
  st.title(t("한국어 제목", "English title"))

t(ko, en)는 현재 선택 언어에 따라 둘 중 하나를 반환한다.
lang_selector()는 t() 호출보다 먼저 실행되어야 한다(언어 상태를 먼저 정하므로).
"""
import streamlit as st

LANG_KEY = "_lang"


def current():
    """현재 언어 코드('ko' 또는 'en')."""
    return st.session_state.get(LANG_KEY, "ko")


def t(ko, en):
    """현재 언어에 맞는 문자열 반환."""
    return en if current() == "en" else ko


def lang_selector():
    """상단 우측에 한/영 토글을 그리고 선택 언어를 세션에 저장한다."""
    cols = st.columns([6, 1])
    with cols[1]:
        sel = st.radio(
            "language",
            ["한국어", "English"],
            horizontal=True,
            label_visibility="collapsed",
            key="_lang_widget",
        )
    st.session_state[LANG_KEY] = "en" if sel == "English" else "ko"
    return st.session_state[LANG_KEY]
