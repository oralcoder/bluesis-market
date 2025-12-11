"""
데이터베이스 연결 관리 모듈

비동기 데이터베이스 세션을 생성하고 관리합니다.
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base

from core.config import get_settings

settings = get_settings()

# 비동기 엔진 생성
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True,
    pool_pre_ping=True,
)

# 비동기 세션 팩토리 생성
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base 클래스 생성 (모든 ORM 모델의 부모 클래스)
Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    데이터베이스 세션을 생성하고 반환합니다
    
    FastAPI의 Depends에서 사용되는 의존성 함수입니다.
    
    Yields:
        AsyncSession: 비동기 데이터베이스 세션
        
    Example:
        ```python
        @router.get("/products")
        async def get_products(db: AsyncSession = Depends(get_db)):
            # db 세션 사용
            pass
        ```
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

# DB 테이블 생성 함수 (초기화용)
async def init_db() -> None:
    """데이터베이스 테이블 생성 함ㅅ.
    
    애플리케이션 초기화 시 호출하여 모든 테이블을 생성합니다.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)