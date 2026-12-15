from fastapi import APIRouter

router = APIRouter(tags=["시스템"])

@router.get("/", summary="루트 메시지 조회")    #사용자가 "/" 경로로 GET(용도:데이터 조회) 요청을 보냈을 때 아래 함수를 실행
def read_root(): #실제로 사용자가 요청을 보냈을 때 실행되는 함수
    """
    루트 경로에 설정된 메시지를 반환합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    return {"message": "FastAPI 첫 서버"}

@router.get("/health", summary="서버 상태 조회") #사용자가 "/health" 경로로 GET 요청을 보냈을 때 아래 함수를 실행
def health():
    """
    상태 값으로 `ok`를 반환합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    #print("health")
    return {"status": "ok"}

@router.get("/info", summary="API 정보 조회")
def info():
    """
    도서 관리 API의 이름과 버전을 반환합니다.

    코드에 명시된 오류 상태 코드는 없습니다.
    """
    return {"name": "도서 관리 API", "version": "0.1.0"}