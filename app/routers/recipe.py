"""
Recipe 도메인 Router

레시피, 레시피 이미지, 레시피 재료 관련 API 엔드포인트
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Query, Path, Header, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from repositories.recipe import RecipeRepository, RecipeImageRepository, RecipeIngredientRepository
from repositories.log import LogRepository
from services.recipe import RecipeService
from schemas.recipe import (
    RecipeCreate,
    RecipeUpdate,
    RecipeResponse,
    RecipeDetailResponse,
    RecipeImageCreate,
    RecipeImageUpdate,
    RecipeImageResponse,
    RecipeIngredientCreate,
    RecipeIngredientUpdate,
    RecipeIngredientResponse,
)


router = APIRouter()


def get_recipe_service(db: AsyncSession = Depends(get_db)) -> RecipeService:
    """
    RecipeService 의존성 주입
    
    Args:
        db: 데이터베이스 세션
        
    Returns:
        RecipeService: 레시피 서비스 인스턴스
    """
    recipe_repository = RecipeRepository(db)
    image_repository = RecipeImageRepository(db)
    ingredient_repository = RecipeIngredientRepository(db)
    log_repository = LogRepository(db)
    return RecipeService(
        recipe_repository,
        image_repository,
        ingredient_repository,
        log_repository,
    )


# ========== Recipe Endpoints ==========

@router.post(
    "",
    response_model=RecipeDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="레시피 생성",
    description="새로운 레시피를 생성합니다",
)
async def create_recipe(
    recipe_create: RecipeCreate,
    service: RecipeService = Depends(get_recipe_service),
) -> RecipeDetailResponse:
    """
    레시피를 생성합니다
    
    Args:
        recipe_create: 레시피 생성 데이터
        service: RecipeService 인스턴스
        
    Returns:
        RecipeDetailResponse: 생성된 레시피
    """
    return await service.create_recipe(recipe_create)


@router.get(
    "",
    response_model=List[RecipeResponse],
    summary="레시피 목록 조회",
    description="레시피 목록을 조회합니다 (검색 로그 자동 기록)",
)
async def get_recipes(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(100, ge=1, le=1000, description="조회할 최대 개수"),
    is_public: Optional[bool] = Query(None, description="필터링할 공개 여부"),
    search_keyword: Optional[str] = Query(None, description="검색 키워드"),
    x_user_id: Optional[int] = Header(None, description="사용자 ID (로그용)"),
    service: RecipeService = Depends(get_recipe_service),
) -> List[RecipeResponse]:
    """
    레시피 목록을 조회합니다
    
    검색 키워드가 있을 경우 자동으로 검색 로그를 기록합니다.
    
    Args:
        skip: 건너뛸 개수
        limit: 조회할 최대 개수
        is_public: 필터링할 공개 여부
        search_keyword: 검색 키워드
        x_user_id: 사용자 ID (Header)
        service: RecipeService 인스턴스
        
    Returns:
        List[RecipeResponse]: 레시피 목록
    """
    return await service.get_recipes(
        skip=skip,
        limit=limit,
        is_public=is_public,
        search_keyword=search_keyword,
        user_id=x_user_id,
    )


@router.get(
    "/{recipe_id}",
    response_model=RecipeDetailResponse,
    summary="레시피 상세 조회",
    description="특정 레시피의 상세 정보를 조회합니다 (검색 로그 자동 기록)",
)
async def get_recipe(
    recipe_id: int = Path(..., description="레시피 ID"),
    x_user_id: Optional[int] = Header(None, description="사용자 ID (로그용)"),
    service: RecipeService = Depends(get_recipe_service),
) -> RecipeDetailResponse:
    """
    레시피 상세 정보를 조회합니다
    
    자동으로 검색 로그를 기록합니다.
    
    Args:
        recipe_id: 레시피 ID
        x_user_id: 사용자 ID (Header)
        service: RecipeService 인스턴스
        
    Returns:
        RecipeDetailResponse: 레시피 상세 정보
    """
    return await service.get_recipe(recipe_id, user_id=x_user_id)


@router.patch(
    "/{recipe_id}",
    response_model=RecipeDetailResponse,
    summary="레시피 수정",
    description="레시피 정보를 수정합니다",
)
async def update_recipe(
    recipe_id: int = Path(..., description="레시피 ID"),
    recipe_update: RecipeUpdate = ...,
    service: RecipeService = Depends(get_recipe_service),
) -> RecipeDetailResponse:
    """
    레시피를 수정합니다
    
    Args:
        recipe_id: 레시피 ID
        recipe_update: 수정할 데이터
        service: RecipeService 인스턴스
        
    Returns:
        RecipeDetailResponse: 수정된 레시피
    """
    return await service.update_recipe(recipe_id, recipe_update)


@router.delete(
    "/{recipe_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="레시피 삭제",
    description="레시피를 삭제합니다",
)
async def delete_recipe(
    recipe_id: int = Path(..., description="레시피 ID"),
    service: RecipeService = Depends(get_recipe_service),
) -> None:
    """
    레시피를 삭제합니다
    
    Args:
        recipe_id: 레시피 ID
        service: RecipeService 인스턴스
    """
    await service.delete_recipe(recipe_id)


# ========== Recipe Image Endpoints ==========

@router.post(
    "/{recipe_id}/images",
    response_model=RecipeImageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="레시피 이미지 추가",
    description="레시피에 이미지를 추가합니다",
)
async def add_recipe_image(
    recipe_id: int = Path(..., description="레시피 ID"),
    image_create: RecipeImageCreate = ...,
    service: RecipeService = Depends(get_recipe_service),
) -> RecipeImageResponse:
    """
    레시피 이미지를 추가합니다
    
    Args:
        recipe_id: 레시피 ID
        image_create: 이미지 생성 데이터
        service: RecipeService 인스턴스
        
    Returns:
        RecipeImageResponse: 생성된 이미지
    """
    return await service.add_recipe_image(recipe_id, image_create)


@router.patch(
    "/images/{image_id}",
    response_model=RecipeImageResponse,
    summary="레시피 이미지 수정",
    description="레시피 이미지를 수정합니다",
)
async def update_recipe_image(
    image_id: int = Path(..., description="이미지 ID"),
    image_update: RecipeImageUpdate = ...,
    service: RecipeService = Depends(get_recipe_service),
) -> RecipeImageResponse:
    """
    레시피 이미지를 수정합니다
    
    Args:
        image_id: 이미지 ID
        image_update: 수정할 데이터
        service: RecipeService 인스턴스
        
    Returns:
        RecipeImageResponse: 수정된 이미지
    """
    return await service.update_recipe_image(image_id, image_update)


@router.delete(
    "/images/{image_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="레시피 이미지 삭제",
    description="레시피 이미지를 삭제합니다",
)
async def delete_recipe_image(
    image_id: int = Path(..., description="이미지 ID"),
    service: RecipeService = Depends(get_recipe_service),
) -> None:
    """
    레시피 이미지를 삭제합니다
    
    Args:
        image_id: 이미지 ID
        service: RecipeService 인스턴스
    """
    await service.delete_recipe_image(image_id)


# ========== Recipe Ingredient Endpoints ==========

@router.post(
    "/{recipe_id}/ingredients",
    response_model=RecipeIngredientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="레시피 재료 추가",
    description="레시피에 재료를 추가합니다",
)
async def add_recipe_ingredient(
    recipe_id: int = Path(..., description="레시피 ID"),
    ingredient_create: RecipeIngredientCreate = ...,
    service: RecipeService = Depends(get_recipe_service),
) -> RecipeIngredientResponse:
    """
    레시피 재료를 추가합니다
    
    Args:
        recipe_id: 레시피 ID
        ingredient_create: 재료 생성 데이터
        service: RecipeService 인스턴스
        
    Returns:
        RecipeIngredientResponse: 생성된 재료
    """
    return await service.add_recipe_ingredient(recipe_id, ingredient_create)


@router.patch(
    "/ingredients/{ingredient_id}",
    response_model=RecipeIngredientResponse,
    summary="레시피 재료 수정",
    description="레시피 재료를 수정합니다",
)
async def update_recipe_ingredient(
    ingredient_id: int = Path(..., description="재료 ID"),
    ingredient_update: RecipeIngredientUpdate = ...,
    service: RecipeService = Depends(get_recipe_service),
) -> RecipeIngredientResponse:
    """
    레시피 재료를 수정합니다
    
    Args:
        ingredient_id: 재료 ID
        ingredient_update: 수정할 데이터
        service: RecipeService 인스턴스
        
    Returns:
        RecipeIngredientResponse: 수정된 재료
    """
    return await service.update_recipe_ingredient(ingredient_id, ingredient_update)


@router.delete(
    "/ingredients/{ingredient_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="레시피 재료 삭제",
    description="레시피 재료를 삭제합니다",
)
async def delete_recipe_ingredient(
    ingredient_id: int = Path(..., description="재료 ID"),
    service: RecipeService = Depends(get_recipe_service),
) -> None:
    """
    레시피 재료를 삭제합니다
    
    Args:
        ingredient_id: 재료 ID
        service: RecipeService 인스턴스
    """
    await service.delete_recipe_ingredient(ingredient_id)
