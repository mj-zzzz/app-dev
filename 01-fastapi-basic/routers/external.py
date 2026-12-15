import httpx
from fastapi import APIRouter, HTTPException
from external_api import fetch_books,fetch_weather,load_fallback_books
from schemas import ExternalBook, WeatherResponse


router = APIRouter(tags=["외부 연동"])

#구글북스 호출 엔드포인트
#리터럴 경로이므로 /books/{book_id}보다 먼저 선언한다.



@router.get(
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
    }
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

# 비동기 방식의 외부 엔드포인트(API)호출 
@router.get("/weather/raw", summary="날씨 조회 함수 호출")
async def weather_raw():
        """
        날씨 조회 함수를 호출합니다.

        코드에 명시된 오류 상태 코드는 없습니다.
        """
        return fetch_weather()


#온도 조회 엔드포인트 구현
#온도정보 엔드포인트 정의
@router.get("/weather", summary="현재 기온 조회", response_model=WeatherResponse)
async def weather(latitude:float=36.8, longitude:float=127.1):
        """
        날씨 조회 함수를 호출해 현재 기온 정보를 조회합니다.

        - **latitude**: 날씨 조회 함수에 전달할 위도
        - **longitude**: 날씨 조회 함수에 전달할 경도

        코드에 명시된 오류 상태 코드는 없습니다.
        """
    
        return await fetch_weather(latitude, longitude)