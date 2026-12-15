# 📚 FastAPI 도서 관리 실습 프로젝트
FastAPI로 도서 관리 REST API를 만들고, HTTPX로 외부 API를 호출하는 실습 프로젝트입니다.

## ✨ 주요 기능

- 📚 **도서 관리** `01-fastapi-basic`에서 도서를 등록·조회·수정·삭제하고, 제목 검색과 저자 필터링, 출판 연도 정렬을 실습합니다. 도서 변경 사항은 `books_data.json`에 저장됩니다.
- ⭐ **도서 리뷰** 도서에 리뷰를 등록하고 도서별 리뷰 목록을 조회합니다.
- 🌐 **외부 API 연동** Google Books에서 도서를 검색하고 Open-Meteo에서 현재 기온을 조회합니다. Google Books 요청이 실패하면 `fallback=true` 옵션으로 샘플 도서 목록을 받을 수 있습니다.
- ⏱️ **동기·비동기 HTTP 요청** `02-httpx-basic`에서 HTTPX로 날씨 API를 호출하고, 순차 요청과 `asyncio.gather()`를 사용한 동시 요청의 실행 시간을 비교합니다.

## 🛠 설치 방법

Windows PowerShell 기준입니다.

1. 📥 저장소를 클론합니다.

   ```powershell
   git clone https://github.com/mj-zzzz/app-dev.git
   cd app-dev
   ```

2. ⚙️ 가상 환경을 만들고 의존성을 설치합니다.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install fastapi uvicorn httpx python-dotenv
   ```

3. 🚀 FastAPI 서버를 실행합니다.

   ```powershell
   cd 01-fastapi-basic
   ..\.venv\Scripts\python.exe -m uvicorn main:app --reload
   ```

   Google Books 검색을 실습하려면 `01-fastapi-basic/.env`에 `GOOGLE_BOOKS_API_KEY=발급받은_키`를 추가하세요.

## 📝 문서

- [Swagger UI](http://127.0.0.1:8000/docs)에서 API 요청과 응답 형식을 확인하고 직접 호출할 수 있습니다.
- [도서 관리 실습 페이지](http://127.0.0.1:8000/static/index.html)에서 서버 상태와 도서 목록, 상세 조회, 검색, 필터링을 확인할 수 있습니다.

HTTPX 예제는 저장소 루트에서 실행합니다. 날씨 예제는 Open-Meteo에, 실행 시간 비교 예제는 httpbin에 접속합니다.

```powershell
.\.venv\Scripts\python.exe 02-httpx-basic\01_sync_first.py
.\.venv\Scripts\python.exe 02-httpx-basic\03_async_first.py
.\.venv\Scripts\python.exe 02-httpx-basic\04_compare.py
```
