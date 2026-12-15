from pydantic import BaseModel, Field, field_validator

class Publisher(BaseModel): #중첩 모델
    name: str = Field(description="출판사 이름", examples=["한빛미디어"])
    city: str = Field(default="서울", description="출판사 소재 도시", examples=["서울"])

class BookCreate(BaseModel):
    title: str = Field(min_length=1, 
                       max_length=100,
                       description="도서 제목",
                       examples=["처음 시작하는 FastAPI"],)
    author: str = Field(
        min_length=1, max_length=50, description="도서 저자명", examples=["김서연"]
    )
    year: int = Field(ge=1900, le=2100,
                      description="출판 연도", examples=[2024])  # 1900~2100 범위의 정수만 허용(ge는 크거나 같다 gt는 크다, le는 작거나 같다 lt는 작다)
    tags: list[str] = Field(
        default_factory=list, description="도서 분류 태그 목록", examples=[["파이썬", "웹 개발"]]
    )  # 기본값은 빈 리스트
    publisher: Publisher | None = Field(
        default=None,
        description="출판사 정보",
        examples=[{"name": "한빛미디어", "city": "서울"}],
    )
    @field_validator("title") #공백 입력 방지
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("제목은 공백일 수 없습니다")
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "처음 시작하는 FastAPI",
                    "author": "김서연",
                    "year": 2024,
                    "tags": ["파이썬", "웹 개발"],
                    "publisher": {"name": "한빛미디어", "city": "서울"},
                }
            ]
        }
    }

    
class BookResponse(BookCreate): #상속 모델
    id: int = Field(description="도서 ID", examples=[5])


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    author: str | None = Field(default=None, min_length=1, max_length=50)
    year: int | None = Field(default=None, ge=1900, le=2100)
    tags: list[str] | None = None
    publisher: Publisher | None = None

    @field_validator("title", "author", "year", "tags")
    @classmethod
    def reject_null(cls, v):
        if v is None:
            raise ValueError("이 필드는 null로 비울 수 없습니다")
        return v

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("제목은 공백일 수 없습니다")
        return v

class ReviewCreate(BaseModel):
    book_id: int = Field(description="리뷰 대상 도서 ID", examples=[5])
    rating: int = Field(ge=1, le=5, description="도서 평점", examples=[5])
    comment: str = Field(
        min_length=1,
        max_length=200,
        description="리뷰 내용",
        examples=["단계별 예제가 있어 첫 API를 만드는 데 도움이 됐어요."],
    )

class ReviewResponse(ReviewCreate):
    id: int = Field(description="리뷰 ID", examples=[3])

class WeatherResponse(BaseModel):
    latitude: float = Field(description="조회 지점의 위도", examples=[37.5665])
    longitude: float = Field(description="조회 지점의 경도", examples=[126.978])
    temperature: float = Field(description="현재 기온", examples=[3.2])
    time: str = Field(description="기온 기준 시각", examples=["2026-12-14T15:00"])

class ExternalBook(BaseModel):
    title: str = Field(description="외부 도서 제목", examples=["파이썬 웹 개발 입문"])
    authors: list[str] = Field(
        default_factory=list, description="외부 도서 저자 목록", examples=[["김서연", "박지훈"]]
    )
    published_date: str = Field(
        default="", description="외부 도서 출판일", examples=["2024-06-12"]
    )

