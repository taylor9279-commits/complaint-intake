# -*- coding: utf-8 -*-
"""Supabase 연결 + 컴플레인 데이터 액세스 (공개앱/로컬 공용).

- 공개앱(입력폼·조회페이지): publishable 키 사용 — 공개돼도 안전. 보안은 DB의 RLS로.
- 로컬 관리(대시보드): 환경변수 SUPABASE_SERVICE_KEY 가 있으면 전체권한(service_role) 사용.
  ※ service_role 비밀키는 절대 코드/저장소에 두지 말 것 (로컬 환경변수로만).
"""
import os
import random
import string
import mimetypes
from datetime import date

from supabase import create_client, Client

SUPABASE_URL = "https://bjilufljytyqddntlnkw.supabase.co"
# publishable 키 — Supabase가 "브라우저에서 안전" 이라고 명시한 공개키. 보안은 RLS가 담당.
SUPABASE_PUBLISHABLE_KEY = "sb_publishable_2y1ljLqQ2Gc8BcMnV5SJzA_NW8iVrqO"

PHOTO_BUCKET = "complaint-photos"
REPORT_BUCKET = "reports"


def get_client() -> Client:
    """공개앱은 publishable 키. 로컬 관리툴은 SUPABASE_SERVICE_KEY(전체권한)가 있으면 그것."""
    key = os.environ.get("SUPABASE_SERVICE_KEY") or SUPABASE_PUBLISHABLE_KEY
    return create_client(SUPABASE_URL, key)


def make_code() -> str:
    """영업사원이 진행상황 조회에 쓰는 사람이 읽기 쉬운 코드. 예: SP-260624-7K2QF"""
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return f"SP-{date.today().strftime('%y%m%d')}-{suffix}"


def upload_photo(code: str, idx: int, blob: bytes, ext: str) -> str:
    """사진을 complaint-photos 버킷에 업로드하고 저장 경로 반환."""
    ext = ext if ext.startswith(".") else "." + ext
    path = f"{code}/photo{idx}{ext}"
    ct = mimetypes.types_map.get(ext.lower(), "application/octet-stream")
    sb = get_client()
    sb.storage.from_(PHOTO_BUCKET).upload(path, blob, {"content-type": ct})
    return path


def create_complaint(record: dict) -> str:
    """RPC(create_complaint)로 컴플레인 1건 생성. 발급된 code 반환."""
    sb = get_client()
    sb.rpc("create_complaint", {"payload": record}).execute()
    return record["code"]


def get_by_code(code: str):
    """조회 코드로 단건 조회 (RPC). 없으면 None."""
    sb = get_client()
    res = sb.rpc("get_complaint_by_code", {"p_code": code}).execute()
    rows = res.data or []
    return rows[0] if rows else None
