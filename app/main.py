"""
FastAPI 애플리케이션 엔트리포인트

급식 식재료 정보 서비스의 메인 애플리케이션입니다.
"""
from routers import log, order, product, recipe, user


from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from core.config import get_settings
from core.database import get_db

# DB 테이블 생성 함수 호출
from contextlib import asynccontextmanager
import models  # 모델 임포트로 메타데이터 등록
from core.database import init_db

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 애플리케이션 시작 시 DB 초기화
    await init_db()
    yield
    # 애플리케이션 종료 시 정리 작업 (필요시 추가)  

# FastAPI 애플리케이션 인스턴스 생성
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="급식 납품 업체와 학교 영양 교사를 연결하는 식재료 정보 플랫폼",
    lifespan=lifespan,
)

# CORS 미들웨어 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 도메인으로 제한
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root() -> dict[str, str]:
    """
    루트 엔드포인트
    
    Returns:
        dict[str, str]: 환영 메시지
    """
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
    }


@app.get("/health")
async def health_check() -> dict[str, str]:
    """
    헬스 체크 엔드포인트
    
    Returns:
        dict[str, str]: 서비스 상태
    """
    return {"status": "healthy"}


@app.get("/health/db")
async def database_health_check(db: AsyncSession = Depends(get_db)) -> dict[str, str | bool]:
    """
    데이터베이스 헬스 체크 엔드포인트
    
    Args:
        db: 데이터베이스 세션
        
    Returns:
        dict[str, str | bool]: 데이터베이스 연결 상태
        
    Raises:
        HTTPException: 데이터베이스 연결 실패 시
    """
    try:
        # 간단한 쿼리로 DB 연결 확인
        result = await db.execute(text("SELECT 1"))
        result.scalar()
        
        return {
            "status": "healthy",
            "database": "connected",
            "connection": True,
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "connection": False,
            "error": str(e),
        }


# 라우터 등록
app.include_router(log.router, prefix="/api/v1/search-logs", tags=["search-logs"])
app.include_router(order.router, prefix="/api/v1/orders", tags=["orders"])
app.include_router(product.router, prefix="/api/v1/products", tags=["products"])
app.include_router(recipe.router, prefix="/api/v1/recipes", tags=["recipes"])
app.include_router(user.router, prefix="/api/v1/users", tags=["users"])
