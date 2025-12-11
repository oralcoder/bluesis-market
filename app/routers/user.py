"""
User 도메인 Router

사용자 관련 API 엔드포인트
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Query, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from repositories.user import UserRepository
from services.user import UserService
from schemas.user import (
    UserCreate,
    UserUpdate,
    UserPasswordUpdate,
    UserResponse,
)


router = APIRouter()


def get_user_service(db: AsyncSession = Depends(get_db)) -> UserService:
    """
    UserService 의존성 주입
    
    Args:
        db: 데이터베이스 세션
        
    Returns:
        UserService: 사용자 서비스 인스턴스
    """
    repository = UserRepository(db)
    return UserService(repository)


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="사용자 생성",
    description="새로운 사용자를 생성합니다",
)
async def create_user(
    user_create: UserCreate,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    """
    사용자를 생성합니다
    
    Args:
        user_create: 사용자 생성 데이터
        service: UserService 인스턴스
        
    Returns:
        UserResponse: 생성된 사용자
    """
    return await service.create_user(user_create)


@router.get(
    "",
    response_model=List[UserResponse],
    summary="사용자 목록 조회",
    description="사용자 목록을 조회합니다",
)
async def get_users(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(100, ge=1, le=1000, description="조회할 최대 개수"),
    user_type: Optional[str] = Query(None, description="필터링할 사용자 유형"),
    is_active: Optional[bool] = Query(None, description="필터링할 활성화 여부"),
    search_keyword: Optional[str] = Query(None, description="검색 키워드"),
    service: UserService = Depends(get_user_service),
) -> List[UserResponse]:
    """
    사용자 목록을 조회합니다
    
    Args:
        skip: 건너뛸 개수
        limit: 조회할 최대 개수
        user_type: 필터링할 사용자 유형
        is_active: 필터링할 활성화 여부
        search_keyword: 검색 키워드
        service: UserService 인스턴스
        
    Returns:
        List[UserResponse]: 사용자 목록
    """
    return await service.get_users(
        skip=skip,
        limit=limit,
        user_type=user_type,
        is_active=is_active,
        search_keyword=search_keyword,
    )


@router.get(
    "/statistics",
    response_model=dict,
    summary="사용자 통계 조회",
    description="사용자 통계를 조회합니다 (유형별, 상태별)",
)
async def get_user_statistics(
    service: UserService = Depends(get_user_service),
) -> dict:
    """
    사용자 통계를 조회합니다
    
    Args:
        service: UserService 인스턴스
        
    Returns:
        dict: 사용자 통계
    """
    return await service.get_user_statistics()


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="사용자 상세 조회",
    description="특정 사용자를 조회합니다",
)
async def get_user(
    user_id: int = Path(..., description="사용자 ID"),
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    """
    사용자를 조회합니다
    
    Args:
        user_id: 사용자 ID
        service: UserService 인스턴스
        
    Returns:
        UserResponse: 사용자
    """
    return await service.get_user(user_id)


@router.get(
    "/email/{email}",
    response_model=UserResponse,
    summary="이메일로 사용자 조회",
    description="이메일로 사용자를 조회합니다",
)
async def get_user_by_email(
    email: str = Path(..., description="이메일"),
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    """
    이메일로 사용자를 조회합니다
    
    Args:
        email: 이메일
        service: UserService 인스턴스
        
    Returns:
        UserResponse: 사용자
    """
    return await service.get_user_by_email(email)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="사용자 수정",
    description="사용자 정보를 수정합니다",
)
async def update_user(
    user_id: int = Path(..., description="사용자 ID"),
    user_update: UserUpdate = ...,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    """
    사용자를 수정합니다
    
    Args:
        user_id: 사용자 ID
        user_update: 수정할 데이터
        service: UserService 인스턴스
        
    Returns:
        UserResponse: 수정된 사용자
    """
    return await service.update_user(user_id, user_update)


@router.patch(
    "/{user_id}/password",
    response_model=UserResponse,
    summary="비밀번호 변경",
    description="사용자 비밀번호를 변경합니다",
)
async def update_password(
    user_id: int = Path(..., description="사용자 ID"),
    password_update: UserPasswordUpdate = ...,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    """
    사용자 비밀번호를 변경합니다
    
    Args:
        user_id: 사용자 ID
        password_update: 비밀번호 변경 데이터
        service: UserService 인스턴스
        
    Returns:
        UserResponse: 수정된 사용자
    """
    return await service.update_password(user_id, password_update)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="사용자 삭제",
    description="사용자를 삭제합니다",
)
async def delete_user(
    user_id: int = Path(..., description="사용자 ID"),
    service: UserService = Depends(get_user_service),
) -> None:
    """
    사용자를 삭제합니다
    
    Args:
        user_id: 사용자 ID
        service: UserService 인스턴스
    """
    await service.delete_user(user_id)
