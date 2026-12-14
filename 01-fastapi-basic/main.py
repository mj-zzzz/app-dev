from fastapi import FastAPI, HTTPException, status #fastapi 라이브러리에서 FastAPI 클래스를 가져옴
from fastapi.staticfiles import StaticFiles # 정적 웹페이지를 만들 때
from schemas import BookCreate, BookResponse, ReviewCreate, ReviewResponse, WeatherResponse, ExternalBook

import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_BOOKS_API_KEY = os.getenv("GOOGLE_BOOKS_API_KEY")

if not GOOGLE_BOOKS_API_KEY:
    print("경고: GOOGLE_BOOKS_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")

tags_metadata = [
    {"name": "도서", "description": "도서 등록, 조회, 검색"},
    {"name": "외부 연동", "description": "Google Books와 날씨 API 연동"},
    {"name": "시스템", "description": "서버 상태 확인"},
]


app = FastAPI(
    openapi_tags=tags_metadata,                                 #애플리케이션 객체를 만듬. 모든 엔드포인트는 이 app에 등록.
    title="도서 관리 API",
    description="도서를 등록·조회하고 외부 검색으로 정보를 가져오는 API",
    version="1.0.0",
    contact={"name": "홍길동", "email": "hong@example.com"},
) 
app.mount("/static", StaticFiles(directory="static"), name="static") #반드시 app 객체를 만든 후에 mount 해야 함.


books = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024},
]

    #post(용도:데이터 생성)       
@app.post("/books", summary="도서 등록",
          response_description="등록된 도서 정보", 
          response_model=BookResponse, 
          status_code=status.HTTP_201_CREATED,
          responses={409: {"description": "기존에 등록된 도서입니다"}},
          tags=["도서"])
def create_book(book: BookCreate):
    """
    새 도서를 등록합니다.

    - **book**: 등록할 도서 정보

    같은 제목의 도서가 이미 등록되어 있으면 HTTP 409를 반환합니다.
    """
    
    #등록된 도서인지 검증
    for b in books:
        if b["title"] == book.title:
            raise HTTPException(status_code=409, detail="기존에 등록된 도서입니다")
    #새로운 도서 등록
    new_id = max([b["id"] for b in books], default=0) + 1
    #new_book = {"id": new_id, "title": book.title, "author": book.author, "year": book.year}
    new_book = {"id": new_id, **book.model_dump()}  #모델을 딕셔너리로 변환"
    books.append(new_book)
    return new_book
    
@app.get("/", summary="루트 메시지 조회", tags=["시스템"])    #사용자가 "/" 경로로 GET(용도:데이터 조회) 요청을 보냈을 때 아래 함수를 실행
def read_root(): #실제로 사용자가 요청을 보냈을 때 실행되는 함수
    """
    루트 경로에 설정된 메시지를 반환합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    return {"message": "FastAPI 첫 서버"}

@app.get("/health", summary="서버 상태 조회", tags=["시스템"]) #사용자가 "/health" 경로로 GET 요청을 보냈을 때 아래 함수를 실행
def health():
    """
    상태 값으로 `ok`를 반환합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    #print("health")
    return {"status": "ok"}

@app.get("/info", summary="API 정보 조회", tags=["시스템"])
def info():
    """
    도서 관리 API의 이름과 버전을 반환합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    return {"name": "도서 관리 API", "version": "0.1.0"}

@app.get("/books", summary="도서 목록 조회", tags=["도서"]) #사용자가 "/books" 경로로 GET 요청을 보냈을 때 아래 함수를 실행
def list_books():
    """
    등록된 도서 목록을 반환합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    return books

# 리터럴 경로는 /books/{book_id}보다 먼저 선언한다
@app.get("/books/search", summary="도서 제목 검색",tags=["도서"])
def search_books(keyword: str = ""):
    """
    제목에 검색어가 포함된 도서를 반환합니다.

    - **keyword**: 제목에서 찾을 검색어로, 빈 문자열이면 전체 도서 목록을 반환합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    if not keyword:
        return books
    return [b for b in books if keyword in b["title"]]


@app.get("/books/filter", summary="도서 목록 필터링 및 정렬",tags=["도서"])
def filter_books(author: str = "", sort: str = ""):
    """
    저자명으로 도서를 필터링하고 지정한 경우 출판 연도로 정렬합니다.

    - **author**: 일치시킬 저자명으로, 빈 문자열이면 저자 필터를 적용하지 않습니다.
    - **sort**: 정렬 기준으로, `year`이면 출판 연도 오름차순으로 정렬합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    result = books
    if author:
        result = [b for b in result if b["author"] == author]
    if sort == "year":
        result = sorted(result, key=lambda b: b["year"])
    return result

#구글북스 호출 엔드포인트
#리터럴 경로이므로 /books/{book_id}보다 먼저 선언한다.
from external_api import fetch_books, fetch_weather, load_fallback_books


@app.get(
    "/books/external",
    summary="Google Books 도서 검색",
    response_model=list[ExternalBook],
    responses={
        502: {
            "description": "외부 API가 오류를 반환했습니다",
            "content": {
                "application/json": {
                    "examples": {
                        "http_status_error": {
                            "value": {"detail": "외부 API가 오류를 반환했습니다"},
                        },
                        "request_error": {
                            "description": "외부 API에 연결할 수 없습니다",
                            "value": {"detail": "외부 API에 연결할 수 없습니다"},
                        },
                    },
                },
            },
        },
        504: {"description": "외부 API 응답이 지연됩니다"},
    },
    tags=["외부 연동"],
)
async def search_external_books(keyword: str, limit: int = 5, fallback: bool = False):
    """
    Google Books에서 도서를 검색합니다.

    - **keyword**: Google Books에 전달할 검색어
    - **limit**: Google Books에 요청할 최대 결과 수
    - **fallback**: 외부 API 시간 초과, 응답 오류 또는 연결 오류 시 샘플 도서 목록을 사용할지 여부

    `fallback`이 `False`이면 외부 API 시간 초과 시 HTTP 504를, 응답 오류 또는 연결 오류 시 HTTP 502를 반환합니다.
    """
    try:
        return await fetch_books(keyword, limit)
    except httpx.TimeoutException:
        if fallback:
            return load_fallback_books()
        raise HTTPException(status_code=504, detail="외부 API 응답이 지연됩니다")
    except httpx.HTTPStatusError:
        if fallback:
            return load_fallback_books()
        raise HTTPException(status_code=502, detail="외부 API가 오류를 반환했습니다")
    except httpx.RequestError:
        if fallback:
            return load_fallback_books()
        raise HTTPException(status_code=502, detail="외부 API에 연결할 수 없습니다")

@app.get("/books/{book_id}", summary="도서 단건 조회", responses={404: {"description": "도서를 찾을 수 없습니다"}}, tags=["도서"])
def read_book(book_id: int):
    """
    ID가 일치하는 도서를 반환합니다.

    - **book_id**: 조회할 도서의 ID

    해당 ID의 도서를 찾을 수 없으면 HTTP 404를 반환합니다.
    """
    for book in books:
        if book["id"] == book_id:
            return book
    #return {"error": "not found"}  #return: 함수를 정상 종료하며 값을 돌려줌
    raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다") #raise: 예외(에러)를 발생시켜 비정상 흐름을 알리고 중단

#바이브코딩으로 추가한 리뷰 엔드포인트
reviews: list[ReviewResponse] = []


@app.post(
    "/reviews",
    summary="도서 리뷰 등록",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
    responses={404: {"description": "도서를 찾을 수 없습니다"}},
    tags=["도서"]
)
async def create_review(review: ReviewCreate):
    """
    리뷰 대상 도서를 확인하고 새 리뷰를 등록합니다.

    - **review**: 대상 도서 ID를 포함한 리뷰 정보

    해당 ID의 도서를 찾을 수 없으면 HTTP 404를 반환합니다.
    """
    read_book(review.book_id)

    new_review = ReviewResponse(id=len(reviews) + 1, **review.model_dump())
    reviews.append(new_review)
    return new_review

@app.get("/books/{book_id}/reviews", summary="도서 리뷰 목록 조회", response_model=list[ReviewResponse], responses={404: {"description": "도서를 찾을 수 없습니다"}}, tags=["도서"])
def list_book_reviews(book_id: int):
    """
    지정한 도서의 리뷰 목록을 반환합니다.

    - **book_id**: 리뷰 목록을 조회할 도서의 ID

    해당 ID의 도서를 찾을 수 없으면 HTTP 404를 반환합니다.
    """
    read_book(book_id)
    return [review for review in reviews if review.book_id == book_id]


# 비동기 방식의 외부 엔드포인트(API)호출 
import httpx

from external_api import fetch_weather

@app.get("/weather/raw", summary="날씨 조회 함수 호출", tags=["외부 연동"])
async def weather_raw():
        """
        날씨 조회 함수를 호출합니다.

        코드에 명시된 오류 상태 코드는 없습니다.
        """
        return fetch_weather()


#온도 조회 엔드포인트 구현
#온도정보 엔드포인트 정의
@app.get("/weather", summary="현재 기온 조회", response_model=WeatherResponse, tags=["외부 연동"])
async def weather(latitude:float=36.8, longitude:float=127.1):
        """
        날씨 조회 함수를 호출해 현재 기온 정보를 조회합니다.

        - **latitude**: 날씨 조회 함수에 전달할 위도
        - **longitude**: 날씨 조회 함수에 전달할 경도

        코드에 명시된 오류 상태 코드는 없습니다.
        """
    
        return await fetch_weather(latitude, longitude)
