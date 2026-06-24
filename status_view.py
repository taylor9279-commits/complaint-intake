# -*- coding: utf-8 -*-
r"""
공개 조회 페이지 (Streamlit) — 영업사원이 조회 코드로 진행상황 + 결과 보고서 확인/다운로드.

로컬 실행:
  ..\.venv\Scripts\streamlit run status_view.py
"""
import sys
from pathlib import Path

import streamlit as st

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from supa import get_by_code, SUPABASE_URL, REPORT_BUCKET  # noqa: E402

# (set_page_config는 통합 진입점 streamlit_app.py에서 1회 호출 — 여기선 생략)
from mobile import apply_mobile_css  # noqa: E402
from theme import apply_theme  # noqa: E402
from i18n import lang_selector, t  # noqa: E402
apply_mobile_css()
apply_theme()
lang_selector()

# 상태 표시용
STATUS_FLOW = ["접수", "포털제출", "공급사회신", "종결"]
STATUS_EMOJI = {"접수": "📥", "포털제출": "📤", "공급사회신": "📩",
                "메일발송": "✉️", "종결": "✅"}
CONTAINER_KO = {"GLASS": "유리병", "CAN": "캔", "PET": "페트"}

st.title(t("🔎 컴플레인 진행상황 조회", "🔎 Complaint Status Lookup"))
st.caption(t("접수할 때 받은 조회 코드(SP-…)를 입력하세요.",
             "Enter the tracking code (SP-…) you received at submission."))

code_in = st.text_input(t("조회 코드", "Tracking code"), placeholder="SP-260624-7K2QF")

if st.button(t("조회", "Look up"), type="primary", use_container_width=True):
    code = (code_in or "").strip().upper()
    if not code:
        st.warning(t("조회 코드를 입력하세요.", "Please enter a tracking code."))
        st.stop()
    with st.spinner(t("조회 중...", "Looking up...")):
        try:
            c = get_by_code(code)
        except Exception as e:
            st.error(t("조회 중 오류가 발생했습니다. 잠시 후 다시 시도하세요.",
                       "An error occurred. Please try again shortly."))
            st.code(str(e)[:600])
            st.stop()
    if not c:
        st.error(t("해당 코드의 컴플레인을 찾지 못했습니다. 코드를 다시 확인하세요.",
                   "No complaint found for this code. Please double-check it."))
        st.stop()

    status = c.get("status") or "접수"
    st.divider()
    st.subheader(f"{STATUS_EMOJI.get(status, '•')} "
                 + t(f"현재 상태: {status}", f"Status: {status}"))

    # 진행 단계 표시
    try:
        idx = STATUS_FLOW.index(status)
        bar = " → ".join(
            (f"**{s}**" if i == idx else s) for i, s in enumerate(STATUS_FLOW))
        st.caption(bar)
    except ValueError:
        pass

    col = st.columns(2)
    col[0].metric(t("발생일", "Occurred"), c.get("occur_date") or "-")
    col[1].metric(t("고객", "Client"), c.get("client_name") or "-")

    cont = CONTAINER_KO.get(c.get("container", ""), c.get("container", ""))
    st.write(t(f"**제품**: {c.get('brand','')} {c.get('volume','')} {cont}",
               f"**Product**: {c.get('brand','')} {c.get('volume','')} {c.get('container','')}"))
    st.write(t(f"**불량**: {c.get('issue_label','')} — 수량 {c.get('quantity','')} {c.get('level','')}",
               f"**Defect**: {c.get('issue_label','')} — qty {c.get('quantity','')} {c.get('level','')}"))
    if c.get("claim_no"):
        st.write(t(f"**공급사 클레임 번호**: {c['claim_no']}",
                   f"**Supplier claim no.**: {c['claim_no']}"))

    st.divider()
    if c.get("feedback_ko"):
        st.markdown("### " + t("📩 공급사 회신", "📩 Supplier response"))
        st.info(c["feedback_ko"])
    else:
        st.caption(t("아직 공급사 회신 전입니다. 처리되면 이곳에 표시됩니다.",
                     "No supplier response yet. It will appear here once available."))

    if c.get("report_path"):
        url = f"{SUPABASE_URL}/storage/v1/object/public/{REPORT_BUCKET}/{c['report_path']}"
        st.markdown("### " + t("📄 결과 보고서", "📄 Result report"))
        st.markdown(t(f"[⬇️ 보고서 PDF 다운로드]({url})",
                      f"[⬇️ Download report PDF]({url})"))
