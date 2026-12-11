from fastapi import FastAPI, HTTPException, status #fastapi 라이브러리에서 FastAPI 클래스를 가져옴
from fastapi.staticfiles import StaticFiles # 정적 웹페이지를 만들 때
from schemas import BookCreate, BookResponse, ReviewCreate, ReviewResponse, WeatherResponse

import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_BOOKS_API_KEY = os.getenv("GOOGLE_BOOKS_API_KEY")

if not GOOGLE_BOOKS_API_KEY:
    print("경고: GOOGLE_BOOKS_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요.")

app = FastAPI()  #애플리케이션 객체를 만듬. 모든 엔드포인트는 이 app에 등록.
app.mount("/static", StaticFiles(directory="static"), name="static") #반드시 app 객체를 만든 후에 mount 해야 함.


books = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024},
]

    #post(용도:데이터 생성)       
@app.post("/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(book: BookCreate):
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
    
@app.get("/")    #사용자가 "/" 경로로 GET(용도:데이터 조회) 요청을 보냈을 때 아래 함수를 실행
def read_root(): #실제로 사용자가 요청을 보냈을 때 실행되는 함수
    return {"message": "FastAPI 첫 서버"}

@app.get("/health") #사용자가 "/health" 경로로 GET 요청을 보냈을 때 아래 함수를 실행
def health():
    #print("health")
    return {"status": "ok"}

@app.get("/info")
def info():
    return {"name": "도서 관리 API", "version": "0.1.0"}

@app.get("/books")
def list_books():
    return books

# 리터럴 경로는 /books/{book_id}보다 먼저 선언한다
@app.get("/books/search")
def search_books(keyword: str = ""):
    if not keyword:
        return books
    return [b for b in books if keyword in b["title"]]


@app.get("/books/filter")
def filter_books(author: str = "", sort: str = ""):
    result = books
    if author:
        result = [b for b in result if b["author"] == author]
    if sort == "year":
        result = sorted(result, key=lambda b: b["year"])
    return result

@app.get("/books/{book_id}")
def read_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book
    #return {"error": "not found"}  #return: 함수를 정상 종료하며 값을 돌려줌
    raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다") #raise: 예외(에러)를 발생시켜 비정상 흐름을 알리고 중단

#바이브코딩으로 추가한 리뷰 엔드포인트
reviews: list[ReviewResponse] = []


@app.post(
    "/reviews",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_review(review: ReviewCreate):
    read_book(review.book_id)

    new_review = ReviewResponse(id=len(reviews) + 1, **review.model_dump())
    reviews.append(new_review)
    return new_review

@app.get("/books/{book_id}/reviews", response_model=list[ReviewResponse])
def list_book_reviews(book_id: int):
    read_book(book_id)
    return [review for review in reviews if review.book_id == book_id]



#비동기 실험
import asyncio
import time

#정상적인 비동기 처리
@app.get("/slow-async")
async def slow_async():
    await asyncio.sleep(3)
    return {"type": "async", "message": "3초 대기 완료"}

#비동기 대상 지정을 하지 않은 코드
@app.get("/slow-block")
async def slow_block():
    time.sleep(3)
    return {"type": "block", "message": "3초 대기 완료"}

# 비동기 방식의 외부 엔드포인트(API)호출 
import httpx

from external_api import fetch_weather

@app.get("/weather/raw")
async def weather_raw():
        return fetch_weather()


#온도 조회 엔드포인트 구현
#온도정보 엔드포인트 정의
@app.get("/weather", response_model=WeatherResponse)
async def weather(latitude:float=36.8, longitude:float=127.1):
    
        return await fetch_weather(latitude, longitude)