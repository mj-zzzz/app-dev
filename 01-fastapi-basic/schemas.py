from pydantic import BaseModel, Field, field_validator

class Publisher(BaseModel): #중첩 모델
    name: str
    city: str = "서울"

class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=50)
    year: int = Field(ge=1900, le=2100)  # 1900~2100 범위의 정수만 허용(ge는 크거나 같다 gt는 크다, le는 작거나 같다 lt는 작다)
    tags: list[str] =Field(default_factory=list)  # 기본값은 빈 리스트
    publisher: Publisher | None = None  # publisher는 선택 사항으로, 기본값은 None
                                        # 파이프는 선택적 타입을 의미. 즉, publisher는 Publisher 객체이거나 None일 수 있음. 
    @field_validator("title") #공백 입력 방지
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("제목은 공백일 수 없습니다")
        return v
    
class BookResponse(BookCreate): #상속 모델
    id: int

class ReviewCreate(BaseModel):
    book_id: int
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=1, max_length=200)

class ReviewResponse(ReviewCreate):
    id: int

class WeatherResponse(BaseModel):
    latitude: float
    longitude: float
    temperature: float
    time: str