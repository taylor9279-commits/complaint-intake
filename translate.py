# -*- coding: utf-8 -*-
r"""
한글 → 영어 번역 (컴플레인 설명용).
1순위: Claude Haiku 4.5 (API 키 있으면 — 자연스러운 비즈니스 영어)
2순위: Google 번역 (무료, 키 불필요 — 키 없어도 작동)

API 키: 환경변수 ANTHROPIC_API_KEY, 또는 이 폴더의 translate.local.env 파일
  (translate.local.env 내용 예)  ANTHROPIC_API_KEY=sk-ant-...

사용:
  from translate import to_english
  en, method = to_english("유리병 목이 깨져 누액됨")

CLI 테스트:
  python translate.py "유리병 목이 깨져 누액됨"
"""
import os
import sys
import re
from pathlib import Path

HERE = Path(__file__).parent

SYSTEM_PROMPT = (
    "You translate Korean customer-complaint descriptions for Shindong "
    "Corporation, the Korean importer of San Pellegrino and Acqua Panna, into "
    "clear, professional business English for a supplier quality complaint "
    "report sent to the factory in Italy.\n\n"
    "Rules:\n"
    "- Output ONLY the English translation — no preamble, quotes, or notes.\n"
    "- Keep all lot/batch codes, BBE/production dates, and quantities exactly "
    "as written.\n"
    "- Use precise, concise factory-complaint vocabulary, not literal/casual "
    "wording.\n\n"
    "Glossary (Korean → English):\n"
    "산펠레그리노→S.Pellegrino · 아쿠아파나→Acqua Panna · 유리병→glass bottle · "
    "캔→can · 페트→PET bottle · 탄산수→sparkling water · 생수→still water · "
    "누액/새는→leaking · 파손/깨짐→broken/cracked · 찌그러짐→dented · "
    "라벨 불량→label defect · 라벨 누락→missing label · 이물질→foreign matter · "
    "곰팡이→mould · 탄산 부족→insufficient carbonation · 맛 이상→off-taste · "
    "유통기한→best before (BBE) · 생산일자→production date · 로트번호→lot/batch code · "
    "거래처→customer/client · 불량→defect."
)


def _load_api_key():
    key = os.environ.get("ANTHROPIC_API_KEY")
    if key:
        return key.strip()
    f = HERE / "translate.local.env"
    if f.exists():
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and line.startswith("ANTHROPIC_API_KEY="):
                v = line.split("=", 1)[1].strip()
                if v:
                    return v
    return None


SYSTEM_PROMPT_KO = (
    "You translate a beverage supplier's (Sanpellegrino) official quality "
    "complaint feedback from English into clear, natural Korean business "
    "report language, suitable for sharing with Korean sales staff.\n\n"
    "Rules:\n"
    "- Output ONLY the Korean translation — no preamble or notes.\n"
    "- Keep all batch/lot codes, dates, quantities, and company/person names "
    "as in the original.\n"
    "- 정중하고 명확한 보고서체(합니다체)로 번역."
)


def _looks_english(text):
    """한글이 거의 없으면 이미 영어로 간주 → (한→영) 번역 생략"""
    hangul = len(re.findall(r"[가-힣]", text))
    return hangul == 0


def _looks_korean(text):
    """한글이 충분히 많으면 이미 한국어로 간주 → (영→한) 번역 생략"""
    hangul = len(re.findall(r"[가-힣]", text))
    return hangul > len(text) * 0.3


def translate_with_claude(text, key):
    import anthropic
    client = anthropic.Anthropic(api_key=key)
    resp = client.messages.create(
        model="claude-haiku-4-5",   # 저렴한 번역용
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": text}],
    )
    return next((b.text for b in resp.content if b.type == "text"), "").strip()


def translate_with_google(text):
    from deep_translator import GoogleTranslator
    return GoogleTranslator(source="ko", target="en").translate(text)


def to_english(text):
    """한글 → 영어. 반환: (영문, 방법) — 방법 ∈ claude/google/skip/empty/failed"""
    text = (text or "").strip()
    if not text:
        return "", "empty"
    if _looks_english(text):
        return text, "skip"
    key = _load_api_key()
    if key:
        try:
            out = translate_with_claude(text, key)
            if out:
                return out, "claude"
        except Exception:
            pass
    try:
        out = translate_with_google(text)
        if out:
            return out, "google"
    except Exception as e:
        return text, f"failed:{e}"
    return text, "failed"


def translate_ko_with_claude(text, key):
    import anthropic
    client = anthropic.Anthropic(api_key=key)
    resp = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        system=SYSTEM_PROMPT_KO,
        messages=[{"role": "user", "content": text}],
    )
    return next((b.text for b in resp.content if b.type == "text"), "").strip()


def to_korean(text):
    """영어 → 한국어. 반환: (한글, 방법)"""
    text = (text or "").strip()
    if not text:
        return "", "empty"
    if _looks_korean(text):
        return text, "skip"
    key = _load_api_key()
    if key:
        try:
            out = translate_ko_with_claude(text, key)
            if out:
                return out, "claude"
        except Exception:
            pass
    try:
        from deep_translator import GoogleTranslator
        # Google은 5000자 제한 → 청크 분할
        chunks = [text[i:i + 4500] for i in range(0, len(text), 4500)]
        out = " ".join(GoogleTranslator(source="en", target="ko").translate(ch) for ch in chunks)
        if out:
            return out, "google"
    except Exception as e:
        return text, f"failed:{e}"
    return text, "failed"


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if len(sys.argv) < 2:
        print("사용법: python translate.py \"번역할 텍스트\"  [--ko]")
        sys.exit(1)
    to_ko = "--ko" in sys.argv
    parts = [a for a in sys.argv[1:] if a != "--ko"]
    txt = " ".join(parts)
    out, method = to_korean(txt) if to_ko else to_english(txt)
    print(f"[{method}] {out}")
