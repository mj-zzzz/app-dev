from fastapi import APIRouter, HTTPException, status
from database import books, save_books
from schemas import BookCreate, BookResponse, BookUpdate, ReviewResponse, ReviewCreate


router = APIRouter(prefix="/books", tags=["도서"])


    #post(용도:데이터 생성)       
@router.post("",summary="도서 등록",
          response_description="등록된 도서 정보", 
          response_model=BookResponse, 
          status_code=status.HTTP_201_CREATED,
          responses={409: {"description": "기존에 등록된 도서입니다"}})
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
    save_books()
    return new_book

#기본실습4: 중복코드 함수화
def get_book_or_404(book_id: int) -> dict:
    for b in books:
        if b["id"] == book_id:
            return b
    raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다.")

@router.put(
    "/{book_id}",
    response_model=BookResponse,
    summary="도서 전체 수정",
    responses={404: {"description": "해당 번호의 도서가 없습니다"}},
)
def update_book(book_id: int, book: BookCreate):
    """
    도서 정보를 전체 교체합니다. 보내지 않은 필드는 기본값으로 바뀝니다.
    일부만 고치려면 PATCH를 사용하세요.
    """
    old_book = get_book_or_404(book_id)
    new_book = {"id": book_id, **book.model_dump()}
    books[books.index(old_book)] = new_book
    save_books()
    return new_book

    #기본실습4: 중복코드 함수화
    #for i, b in enumerate(books):
    #    if b["id"] == book_id:
    #        books[i] = {"id": book_id, **book.model_dump()}
    #        return books[i]
    #raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다")

@router.patch(
    "/{book_id}",
    response_model=BookResponse,
    summary="도서 부분 수정",
    responses={404: {"description": "해당 번호의 도서가 없습니다"}},
)
def patch_book(book_id: int, patch: BookUpdate):
    """
    보낸 필드만 수정합니다. 보내지 않은 필드는 그대로 유지됩니다.
    """
    old_book = get_book_or_404(book_id)
    old_book.update(patch.model_dump(exclude_unset=True))
    save_books()
    return old_book

    #기본실습4: 중복코드 함수화
    #for b in books:
    #    if b["id"] == book_id:
    #        changes = patch.model_dump(exclude_unset=True)
    #        b.update(changes)
    #        return b
    #raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다")

@router.delete(
    "/{book_id}",
    status_code=204,
    summary="도서 삭제",
    responses={404: {"description": "해당 번호의 도서가 없습니다"}},
)
def delete_book(book_id: int):
    """
    도서를 삭제합니다. 성공 시 본문 없이 204를 반환합니다.
    """
    old_book = get_book_or_404(book_id)
    books.remove(old_book)
    save_books()
    return None

    #기본실습4: 중복코드 함수화
    #for i, b in enumerate(books):
    #    if b["id"] == book_id:
    #        books.pop(i)
    #        return None
    #raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다")

@router.get("",summary="도서 목록 조회") #사용자가 "/books" 경로로 GET 요청을 보냈을 때 아래 함수를 실행
def list_books():
    """
    등록된 도서 목록을 반환합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    return books

# 리터럴 경로는 /books/{book_id}보다 먼저 선언한다
@router.get("/search", summary="도서 제목 검색")
def search_books(keyword: str = ""):
    """
    제목에 검색어가 포함된 도서를 반환합니다.

    - **keyword**: 제목에서 찾을 검색어로, 빈 문자열이면 전체 도서 목록을 반환합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    if not keyword:
        return books
    return [b for b in books if keyword in b["title"]]


@router.get("/filter", summary="도서 목록 필터링 및 정렬")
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

@router.get("/{book_id}", 
         summary="도서 단건 조회", 
         responses={404: {"description": "도서를 찾을 수 없습니다"}})
def read_book(book_id: int):
    """
    ID가 일치하는 도서를 반환합니다.

    - **book_id**: 조회할 도서의 ID

    해당 ID의 도서를 찾을 수 없으면 HTTP 404를 반환합니다.
    """
    return get_book_or_404(book_id)

    #기본실습4: 중복코드 함수화
    #for book in books:
    #    if book["id"] == book_id:
    #        return book
    #    return {"error": "not found"}  #return: 함수를 정상 종료하며 값을 돌려줌
    #raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다") #raise: 예외(에러)를 발생시켜 비정상 흐름을 알리고 중단

#바이브코딩으로 추가한 리뷰 엔드포인트
reviews: list[ReviewResponse] = []

@router.post(
    "/reviews",
    summary="도서 리뷰 등록",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
    responses={404: {"description": "도서를 찾을 수 없습니다"}}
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

@router.get("/{book_id}/reviews", summary="도서 리뷰 목록 조회", response_model=list[ReviewResponse], responses={404: {"description": "도서를 찾을 수 없습니다"}})
def list_book_reviews(book_id: int):
    """
    지정한 도서의 리뷰 목록을 반환합니다.

    - **book_id**: 리뷰 목록을 조회할 도서의 ID

    해당 ID의 도서를 찾을 수 없으면 HTTP 404를 반환합니다.
    """
    read_book(book_id)
    return [review for review in reviews if review.book_id == book_id]