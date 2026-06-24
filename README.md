# 고객 컴플레인 — 공개 접수/조회 앱

신동 산펠레그리노/아쿠아파나 고객 컴플레인의 **영업사원용 공개 화면**.
Streamlit Community Cloud에서 **로그인 없이 누구나 접근**할 수 있도록 공개 저장소로 운영한다.

- `streamlit_app.py` — 통합 진입점 (사이드바: 접수 / 진행조회)
- `intake/app.py` — 컴플레인 접수 폼 (→ Supabase 저장 + 사진 업로드 + 조회코드 발급)
- `status_view.py` — 조회코드로 진행상황 + 결과 보고서(PDF) 조회
- `supa.py` — Supabase 연결 (publishable 키, 보안은 DB RLS)

배포: Main file path = `streamlit_app.py`

> 회사 내부 데이터(BML 발주표)·포털 자동화·관리 대시보드 등은 이 저장소에 **포함하지 않는다**
> (비공개 워크스페이스에서 별도 운영). 보안은 Supabase Row Level Security로 보장.
