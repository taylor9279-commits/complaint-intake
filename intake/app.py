# -*- coding: utf-8 -*-
r"""
영업사원 컴플레인 입력 폼 (Streamlit) — 공개 배포용.
입력 → 사진 첨부(자동 4MB 압축) → BML 추적 미리보기 → Supabase 저장 + 조회 코드 발급.

저장된 컴플레인은 소정님 PC의 대시보드가 받아 포털 제출·보고서 생성으로 이어집니다.

로컬 실행:
  ..\.venv\Scripts\streamlit run app.py
"""
import csv
import io
import re
import sys
from datetime import date
from pathlib import Path

import streamlit as st
from PIL import Image

HERE = Path(__file__).parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT))
from translate import to_english  # noqa: E402
from supa import make_code, upload_photo, create_complaint  # noqa: E402

BML_CSV = PROJECT / "bml_master.csv"

# FORM_SPEC.md에서 가져온 Issue category (value→라벨)
ISSUE_TYPES = {"PRODUCT ISSUE (제품)": "1",
               "PACKAGING ISSUE (포장)": "13",
               "PALLET ISSUE (파렛트)": "14"}
ISSUE_CATEGORIES = {
    "1": {
        "15": "냄새 (Smell/Odour)", "16": "맛 (Taste)",
        "17": "탄산 부족 (Not enough carbonation)",
        "22": "탄산 과다 (Too much carbonation)",
        "23": "외관 (Appearance/Aspect)", "24": "빈 병 (Empty)",
        "25": "충전 부족 (Underfilling)", "26": "과충전 (Overfilling)",
        "27": "이물질 (Foreign bodies)", "28": "곰팡이 (mould)",
        "29": "건강이상 (Health/Injury)",
    },
    "13": {
        "18": "파손/누액 (Broken/Leaking)", "31": "녹슨 캔 (Rusty can)",
        "32": "찌그러짐/찢김 (Dented/torn)", "33": "포장 손상 (Damaged pack)",
        "34": "변형 (Mis-formed)", "35": "오염 (Dirty)",
        "38": "포장내 이물 (Foreign Mat. in Pack)",
        "39": "오제품 라벨 (Label Wrong Product)", "40": "라벨 누락 (Missing label)",
        "41": "문구 오류 (Wording Error)", "43": "오제품 (Pack Wrong Product)",
        "44": "정보 누락 (Pack Missing Info)", "45": "코딩 누락 (Coding missing)",
        "46": "코딩 가독성 (Coding readability)", "47": "개봉·밀폐 (Opening-Closing)",
        "48": "라벨 정보누락 (Label Missing info)",
    },
    "14": {
        "51": "파렛트 파손 (broken wooden pallet)", "52": "제품 손상 (damaged product)",
        "53": "필름 손상 (damaged film)", "56": "제품 누락 (missing product)",
    },
}
CONTAINERS = {"유리병 (Glass)": "GLASS", "캔 (Can)": "CAN", "페트 (PET)": "PET"}
VOLUMES = ["200ml", "250ml", "330ml", "500ml", "750ml", "1L"]
LEVELS = {"each (낱개)": "each", "case (박스)": "case", "pallet (파렛트)": "pallet"}
BRANDS = {"S.Pellegrino (SPE)": "SPE", "Acqua Panna (PAN)": "PAN"}


def bml_lookup(lot, prod, cont, vol):
    if not BML_CSV.exists():
        return None
    rows = list(csv.DictReader(open(BML_CSV, encoding="utf-8-sig")))
    if lot:
        hits = [r for r in rows if r["batch_code"] == lot.strip()]
    elif prod:
        hits = [r for r in rows if r["prod_date"] == prod
                and (not cont or r["container"] == cont)
                and (not vol or vol.lower() in (r["volume"] or "").lower())]
    else:
        return None
    pos = sorted(set(r["customer_po"] for r in hits if r["customer_po"]))
    pds = sorted(set(r["prod_date"] for r in hits if r["prod_date"]))
    return {"hits": len(hits), "pos": pos, "prod_dates": pds}


def compress_image(uploaded, max_bytes=4 * 1024 * 1024):
    """업로드 이미지를 4MB 이하 JPG로 압축. 반환: (bytes, ext)"""
    data = uploaded.getvalue()
    name = uploaded.name.lower()
    # 비이미지(pdf/zip/docx/xlsx)는 그대로 (4MB 체크만)
    if not name.endswith((".jpg", ".jpeg", ".png")):
        return data, Path(uploaded.name).suffix
    img = Image.open(io.BytesIO(data))
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    q = 90
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=q)
    # 너무 크면 화질·크기 점진 축소
    while buf.tell() > max_bytes and q > 35:
        q -= 10
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=q)
    while buf.tell() > max_bytes:
        img = img.resize((int(img.width * 0.8), int(img.height * 0.8)))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=q)
    return buf.getvalue(), ".jpg"


# ---------------- UI ----------------
# (set_page_config는 통합 진입점 streamlit_app.py에서 1회 호출 — 여기선 생략)
from mobile import apply_mobile_css  # noqa: E402
from theme import apply_theme  # noqa: E402
from i18n import lang_selector, t  # noqa: E402
apply_mobile_css()
apply_theme()
lang_selector()
st.title(t("📋 고객 컴플레인 접수", "📋 Customer Complaint Intake"))
st.caption(t(
    "산펠레그리노 / 아쿠아파나 — 입력 후 [접수하기]를 누르면 접수되고 조회 코드가 발급됩니다.",
    "S.Pellegrino / Acqua Panna — fill in and press [Submit]; you'll get a tracking code."))

col1, col2 = st.columns(2)
with col1:
    occur_date = st.date_input(t("발생일자", "Occurrence date"), value=date.today())
    client = st.text_input(t("고객명 (거래처)", "Client name"))
    reporter = st.text_input(t("보고자 (영업사원) 이름", "Reporter (sales rep) name"))
    brand_label = st.selectbox(t("브랜드", "Brand"), list(BRANDS.keys()))
    container_label = st.selectbox(t("용기", "Container"), list(CONTAINERS.keys()))
with col2:
    volume = st.selectbox(t("용량", "Volume"), VOLUMES, index=1)
    quantity = st.number_input(t("불량 수량", "Defect quantity"), min_value=1, value=1)
    level_label = st.selectbox(t("단위", "Level"), list(LEVELS.keys()))

container = CONTAINERS[container_label]

st.divider()
st.subheader(t("로트 정보", "Lot information"))
lot, prod_date, bbe = "", "", ""
if container == "CAN":
    st.info(t("캔은 바닥에 **로트 10자리**가 있습니다. 그 숫자를 입력하세요.",
              "Cans have a **10-digit lot code** on the bottom. Enter that number."))
    lot = st.text_input(t("로트번호 (10자리, 캔 바닥)", "Lot code (10 digits, can bottom)"))
else:
    st.info(t("유리병/페트는 로트번호가 없습니다. **생산일(PRD)** 과 **소비기한(BBE)** 을 입력하세요.",
              "Glass/PET have no lot code. Enter the **production date (PRD)** and **best-before (BBE)**."))
    c1, c2 = st.columns(2)
    prod_date = c1.text_input(t("생산일 PRD (DD.MM.YYYY)", "Production date PRD (DD.MM.YYYY)"),
                              placeholder="08.05.2026")
    bbe = c2.text_input(t("소비기한 BBE (년.월)", "Best-before BBE (YYYY.MM)"), placeholder="2028.11")

# BML 추적 미리보기 (BML 마스터표가 동봉된 경우에만 — 공개앱엔 미동봉이라 자동 생략)
if (lot or prod_date) and BML_CSV.exists():
    res = bml_lookup(lot, prod_date, container, volume)
    if res is None:
        pass
    elif res["hits"] == 0:
        st.error(t("❌ BML에서 못 찾음 — 로트/생산일 재확인 필요 (오타·신규선적 가능)",
                   "❌ Not found in BML — recheck lot/production date (typo or new shipment)."))
    else:
        po = res["pos"]
        if len(po) == 1:
            st.success(t(f"✅ 발주 추적됨 → Customer PO **{po[0]}** / 생산일 {', '.join(res['prod_dates'])}",
                         f"✅ Order traced → Customer PO **{po[0]}** / prod. date {', '.join(res['prod_dates'])}"))
        else:
            st.success(t(f"✅ {res['hits']}건 매칭 — 발주 {len(po)}개 분산 → 포털 Order번호는 비움 (후보: {', '.join(po)})",
                         f"✅ {res['hits']} matches across {len(po)} orders → leave portal Order number blank (candidates: {', '.join(po)})"))

st.divider()
st.subheader(t("불량 내용", "Defect details"))
issue_type_label = st.selectbox(t("불량 유형", "Issue type"), list(ISSUE_TYPES.keys()))
issue_type = ISSUE_TYPES[issue_type_label]
cat_map = ISSUE_CATEGORIES[issue_type]
cat_label = st.selectbox(t("세부 카테고리", "Issue category"), list(cat_map.values()))
issue = [k for k, v in cat_map.items() if v == cat_label][0]
desc_ko = st.text_area(t("불량 설명 (한글)", "Defect description (Korean)"), key="desc_ko",
                       placeholder=t("예: 고객이 유리병 목 부분이 깨져서 누액된 제품을 발견함",
                                     "e.g. Customer found a glass bottle cracked at the neck and leaking"))
if st.button(t("🌐 한글 → 영어 자동 번역", "🌐 Auto-translate Korean → English")):
    if desc_ko.strip():
        with st.spinner(t("번역 중...", "Translating...")):
            en, method = to_english(desc_ko)
        st.session_state["desc_en"] = en
        st.caption(t(f"✅ 번역 완료 ({'Claude' if method=='claude' else 'Google' if method=='google' else method})",
                     f"✅ Translated ({'Claude' if method=='claude' else 'Google' if method=='google' else method})"))
    else:
        st.warning(t("먼저 한글 설명을 입력하세요.", "Enter the Korean description first."))
desc_en = st.text_area(t("영문 설명 (위 버튼으로 자동 번역 — 수정 가능. 비우면 한글이 들어갑니다)",
                         "English description (auto-translate above — editable. If blank, Korean is used)"),
                       key="desc_en",
                       placeholder="Customer found a broken glass bottle, cracked at the neck, leaking.")
sample = st.checkbox(t("샘플 수거 가능", "Sample collectable"), value=False)

st.divider()
st.subheader(t("사진 증빙", "Photo evidence"))
st.caption(t("① 불량 부분 ② 로트번호 찍힌 부분 — 최대 4장 (자동으로 4MB 이하 압축)",
             "① defect area ② lot code area — up to 4 photos (auto-compressed under 4MB)"))
photos = st.file_uploader(t("사진 업로드", "Upload photos"),
                          type=["jpg", "jpeg", "png", "pdf", "zip", "docx", "xlsx"],
                          accept_multiple_files=True)

if st.button(t("✅ 접수하기", "✅ Submit"), type="primary", use_container_width=True):
    errors = []
    if not client:
        errors.append(t("고객명", "Client name"))
    if container == "CAN" and not lot:
        errors.append(t("로트번호", "Lot code"))
    if container != "CAN" and not prod_date:
        errors.append(t("생산일", "Production date"))
    if not desc_ko and not desc_en:
        errors.append(t("불량 설명", "Defect description"))
    if errors:
        st.error(t("필수 항목 누락: ", "Missing required fields: ") + ", ".join(errors))
    else:
        with st.spinner(t("접수 중...", "Submitting...")):
            code = make_code()
            # 사진 업로드 (Supabase Storage)
            photo_paths = []
            for i, ph in enumerate((photos or [])[:4]):
                blob, ext = compress_image(ph)
                try:
                    photo_paths.append(upload_photo(code, i + 1, blob, ext))
                except Exception as e:  # 사진 실패는 접수를 막지 않음
                    st.warning(t(f"사진 {i+1} 업로드 실패(접수는 계속됩니다): {e}",
                                 f"Photo {i+1} upload failed (submission continues): {e}"))
            # BML 추적 요약
            res = bml_lookup(lot, prod_date, container, volume)
            po_info = ""
            if res and res.get("hits"):
                pos = res["pos"]
                po_info = (f"PO {pos[0]}" if len(pos) == 1
                           else f"{res['hits']}건 / PO {len(pos)}개: {', '.join(pos)}")
            record = {
                "code": code,
                "occur_date": occur_date.isoformat(),
                "client_name": client,
                "reporter_name": reporter,
                "brand": BRANDS[brand_label],
                "container": container,
                "volume": volume,
                "quantity": int(quantity),
                "level": LEVELS[level_label],
                "lot": lot,
                "prod_date": prod_date,
                "bbe": bbe,
                "issue_type": int(issue_type),
                "issue": int(issue),
                "issue_label": cat_label,
                "description_ko": desc_ko,
                "description_en": desc_en or desc_ko,
                "sample_available": bool(sample),
                "po_info": po_info,
                "photo_paths": photo_paths,
            }
            try:
                create_complaint(record)
            except Exception as e:
                st.error(t("접수 저장에 실패했습니다 — 잠시 후 다시 시도하거나 담당자에게 알려주세요.",
                           "Failed to save — please retry shortly or contact the admin."))
                st.code(str(e)[:800])
                st.stop()
        st.success(t("✅ 접수가 완료되었습니다!", "✅ Your complaint has been submitted!"))
        st.info(t(
            f"🔑 **조회 코드: {code}**\n\n이 코드로 진행상황과 결과 보고서를 조회할 수 있습니다. **꼭 메모해 두세요!**",
            f"🔑 **Tracking code: {code}**\n\nUse this code to check status and download the result report. **Please save it!**"))
        with st.expander(t("접수 내용 보기", "View submission")):
            st.write({k: v for k, v in record.items() if k != "photo_paths"})
            if photo_paths:
                st.caption(t(f"사진 {len(photo_paths)}장 첨부됨", f"{len(photo_paths)} photo(s) attached"))
