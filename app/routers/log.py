"""
Log 도메인 Router

검색 로그 관련 API 엔드포인트 (관리자 전용)
"""

from datetime import date
from typing import Optional, List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from repositories.log import LogRepository
from services.log import LogService
from schemas.log import SearchLogResponse


router = APIRouter()


def get_log_service(db: AsyncSession = Depends(get_db)) -> LogService:
    """
    LogService 의존성 주입
    
    Args:
        db: 데이터베이스 세션
        
    Returns:
        LogService: 검색 로그 서비스 인스턴스
    """
    repository = LogRepository(db)
    return LogService(repository)


@router.get(
    "",
    response_model=List[SearchLogResponse],
    summary="검색 로그 목록 조회",
    description="관리자 전용: 검색 로그 목록을 조회합니다",
)
async def get_search_logs(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(100, ge=1, le=1000, description="조회할 최대 개수"),
    user_id: Optional[int] = Query(None, description="필터링할 사용자 ID"),
    search_date: Optional[date] = Query(None, description="필터링할 검색일"),
    keyword: Optional[str] = Query(None, description="필터링할 검색 키워드"),
    service: LogService = Depends(get_log_service),
) -> List[SearchLogResponse]:
    """
    검색 로그 목록을 조회합니다
    
    Args:
        skip: 건너뛸 개수
        limit: 조회할 최대 개수
        user_id: 필터링할 사용자 ID
        search_date: 필터링할 검색일
        keyword: 필터링할 검색 키워드
        service: LogService 인스턴스
        
    Returns:
        List[SearchLogResponse]: 검색 로그 목록
    """
    return await service.get_search_logs(
        skip=skip,
        limit=limit,
        user_id=user_id,
        search_date=search_date,
        keyword=keyword,
    )


@router.get(
    "/{log_id}",
    response_model=SearchLogResponse,
    summary="검색 로그 상세 조회",
    description="관리자 전용: 특정 검색 로그를 조회합니다",
)
async def get_search_log(
    log_id: int,
    service: LogService = Depends(get_log_service),
) -> SearchLogResponse:
    """
    특정 검색 로그를 조회합니다
    
    Args:
        log_id: 로그 ID
        service: LogService 인스턴스
        
    Returns:
        SearchLogResponse: 검색 로그
    """
    return await service.get_search_log(log_id)


@router.get(
    "/users/{user_id}/history",
    response_model=List[SearchLogResponse],
    summary="사용자 검색 히스토리 조회",
    description="관리자 전용: 특정 사용자의 검색 히스토리를 조회합니다",
)
async def get_user_search_history(
    user_id: int,
    limit: int = Query(50, ge=1, le=500, description="조회할 최대 개수"),
    service: LogService = Depends(get_log_service),
) -> List[SearchLogResponse]:
    """
    특정 사용자의 검색 히스토리를 조회합니다
    
    Args:
        user_id: 사용자 ID
        limit: 조회할 최대 개수
        service: LogService 인스턴스
        
    Returns:
        List[SearchLogResponse]: 검색 로그 목록
    """
    return await service.get_user_search_history(user_id, limit)


@router.delete(
    "/{log_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="검색 로그 삭제",
    description="관리자 전용: 검색 로그를 삭제합니다",
)
async def delete_search_log(
    log_id: int,
    service: LogService = Depends(get_log_service),
) -> None:
    """
    검색 로그를 삭제합니다
    
    Args:
        log_id: 로그 ID
        service: LogService 인스턴스
    """
    await service.delete_search_log(log_id)