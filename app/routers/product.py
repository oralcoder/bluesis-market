"""
Product 도메인 Router

상품, 카테고리, 상품 이미지 관련 API 엔드포인트
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Query, Path, Header, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from repositories.product import CategoryRepository, ProductRepository, ProductImageRepository
from repositories.log import LogRepository
from services.product import CategoryService, ProductService
from schemas.product import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductDetailResponse,
    ProductImageCreate,
    ProductImageUpdate,
    ProductImageResponse,
)


router = APIRouter()


def get_category_service(db: AsyncSession = Depends(get_db)) -> CategoryService:
    """
    CategoryService 의존성 주입
    
    Args:
        db: 데이터베이스 세션
        
    Returns:
        CategoryService: 카테고리 서비스 인스턴스
    """
    repository = CategoryRepository(db)
    return CategoryService(repository)


def get_product_service(db: AsyncSession = Depends(get_db)) -> ProductService:
    """
    ProductService 의존성 주입
    
    Args:
        db: 데이터베이스 세션
        
    Returns:
        ProductService: 상품 서비스 인스턴스
    """
    product_repository = ProductRepository(db)
    image_repository = ProductImageRepository(db)
    log_repository = LogRepository(db)
    return ProductService(product_repository, image_repository, log_repository)


# ========== Category Endpoints ==========

@router.post(
    "/categories",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="카테고리 생성",
    description="새로운 카테고리를 생성합니다",
)
async def create_category(
    category_create: CategoryCreate,
    service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    """
    카테고리를 생성합니다
    
    Args:
        category_create: 카테고리 생성 데이터
        service: CategoryService 인스턴스
        
    Returns:
        CategoryResponse: 생성된 카테고리
    """
    return await service.create_category(category_create)


@router.get(
    "/categories",
    response_model=List[CategoryResponse],
    summary="카테고리 목록 조회",
    description="카테고리 목록을 조회합니다",
)
async def get_categories(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(100, ge=1, le=1000, description="조회할 최대 개수"),
    service: CategoryService = Depends(get_category_service),
) -> List[CategoryResponse]:
    """
    카테고리 목록을 조회합니다
    
    Args:
        skip: 건너뛸 개수
        limit: 조회할 최대 개수
        service: CategoryService 인스턴스
        
    Returns:
        List[CategoryResponse]: 카테고리 목록
    """
    return await service.get_categories(skip=skip, limit=limit)


@router.get(
    "/categories/{category_id}",
    response_model=CategoryResponse,
    summary="카테고리 상세 조회",
    description="특정 카테고리를 조회합니다",
)
async def get_category(
    category_id: int = Path(..., description="카테고리 ID"),
    service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    """
    카테고리를 조회합니다
    
    Args:
        category_id: 카테고리 ID
        service: CategoryService 인스턴스
        
    Returns:
        CategoryResponse: 카테고리
    """
    return await service.get_category(category_id)


@router.patch(
    "/categories/{category_id}",
    response_model=CategoryResponse,
    summary="카테고리 수정",
    description="카테고리 정보를 수정합니다",
)
async def update_category(
    category_id: int = Path(..., description="카테고리 ID"),
    category_update: CategoryUpdate = ...,
    service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    """
    카테고리를 수정합니다
    
    Args:
        category_id: 카테고리 ID
        category_update: 수정할 데이터
        service: CategoryService 인스턴스
        
    Returns:
        CategoryResponse: 수정된 카테고리
    """
    return await service.update_category(category_id, category_update)


@router.delete(
    "/categories/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="카테고리 삭제",
    description="카테고리를 삭제합니다",
)
async def delete_category(
    category_id: int = Path(..., description="카테고리 ID"),
    service: CategoryService = Depends(get_category_service),
) -> None:
    """
    카테고리를 삭제합니다
    
    Args:
        category_id: 카테고리 ID
        service: CategoryService 인스턴스
    """
    await service.delete_category(category_id)


# ========== Product Endpoints ==========

@router.post(
    "",
    response_model=ProductDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="상품 생성",
    description="새로운 상품을 생성합니다",
)
async def create_product(
    product_create: ProductCreate,
    service: ProductService = Depends(get_product_service),
) -> ProductDetailResponse:
    """
    상품을 생성합니다
    
    Args:
        product_create: 상품 생성 데이터
        service: ProductService 인스턴스
        
    Returns:
        ProductDetailResponse: 생성된 상품
    """
    return await service.create_product(product_create)


@router.get(
    "",
    response_model=List[ProductResponse],
    summary="상품 목록 조회",
    description="상품 목록을 조회합니다 (검색 로그 자동 기록)",
)
async def get_products(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(100, ge=1, le=1000, description="조회할 최대 개수"),
    category_id: Optional[int] = Query(None, description="필터링할 카테고리 ID"),
    is_active: Optional[bool] = Query(None, description="필터링할 판매 여부"),
    search_keyword: Optional[str] = Query(None, description="검색 키워드"),
    x_user_id: Optional[int] = Header(None, description="사용자 ID (로그용)"),
    service: ProductService = Depends(get_product_service),
) -> List[ProductResponse]:
    """
    상품 목록을 조회합니다
    
    검색 키워드가 있을 경우 자동으로 검색 로그를 기록합니다.
    
    Args:
        skip: 건너뛸 개수
        limit: 조회할 최대 개수
        category_id: 필터링할 카테고리 ID
        is_active: 필터링할 판매 여부
        search_keyword: 검색 키워드
        x_user_id: 사용자 ID (Header)
        service: ProductService 인스턴스
        
    Returns:
        List[ProductResponse]: 상품 목록
    """
    return await service.get_products(
        skip=skip,
        limit=limit,
        category_id=category_id,
        is_active=is_active,
        search_keyword=search_keyword,
        user_id=x_user_id,
    )


@router.get(
    "/{product_id}",
    response_model=ProductDetailResponse,
    summary="상품 상세 조회",
    description="특정 상품의 상세 정보를 조회합니다 (검색 로그 자동 기록)",
)
async def get_product(
    product_id: int = Path(..., description="상품 ID"),
    x_user_id: Optional[int] = Header(None, description="사용자 ID (로그용)"),
    service: ProductService = Depends(get_product_service),
) -> ProductDetailResponse:
    """
    상품 상세 정보를 조회합니다
    
    자동으로 검색 로그를 기록합니다.
    
    Args:
        product_id: 상품 ID
        x_user_id: 사용자 ID (Header)
        service: ProductService 인스턴스
        
    Returns:
        ProductDetailResponse: 상품 상세 정보
    """
    return await service.get_product(product_id, user_id=x_user_id)


@router.patch(
    "/{product_id}",
    response_model=ProductDetailResponse,
    summary="상품 수정",
    description="상품 정보를 수정합니다",
)
async def update_product(
    product_id: int = Path(..., description="상품 ID"),
    product_update: ProductUpdate = ...,
    service: ProductService = Depends(get_product_service),
) -> ProductDetailResponse:
    """
    상품을 수정합니다
    
    Args:
        product_id: 상품 ID
        product_update: 수정할 데이터
        service: ProductService 인스턴스
        
    Returns:
        ProductDetailResponse: 수정된 상품
    """
    return await service.update_product(product_id, product_update)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="상품 삭제",
    description="상품을 삭제합니다",
)
async def delete_product(
    product_id: int = Path(..., description="상품 ID"),
    service: ProductService = Depends(get_product_service),
) -> None:
    """
    상품을 삭제합니다
    
    Args:
        product_id: 상품 ID
        service: ProductService 인스턴스
    """
    await service.delete_product(product_id)


# ========== Product Image Endpoints ==========

@router.post(
    "/{product_id}/images",
    response_model=ProductImageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="상품 이미지 추가",
    description="상품에 이미지를 추가합니다",
)
async def add_product_image(
    product_id: int = Path(..., description="상품 ID"),
    image_create: ProductImageCreate = ...,
    service: ProductService = Depends(get_product_service),
) -> ProductImageResponse:
    """
    상품 이미지를 추가합니다
    
    Args:
        product_id: 상품 ID
        image_create: 이미지 생성 데이터
        service: ProductService 인스턴스
        
    Returns:
        ProductImageResponse: 생성된 이미지
    """
    return await service.add_product_image(product_id, image_create)


@router.patch(
    "/images/{image_id}",
    response_model=ProductImageResponse,
    summary="상품 이미지 수정",
    description="상품 이미지를 수정합니다",
)
async def update_product_image(
    image_id: int = Path(..., description="이미지 ID"),
    image_update: ProductImageUpdate = ...,
    service: ProductService = Depends(get_product_service),
) -> ProductImageResponse:
    """
    상품 이미지를 수정합니다
    
    Args:
        image_id: 이미지 ID
        image_update: 수정할 데이터
        service: ProductService 인스턴스
        
    Returns:
        ProductImageResponse: 수정된 이미지
    """
    return await service.update_product_image(image_id, image_update)


@router.delete(
    "/images/{image_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="상품 이미지 삭제",
    description="상품 이미지를 삭제합니다",
)
async def delete_product_image(
    image_id: int = Path(..., description="이미지 ID"),
    service: ProductService = Depends(get_product_service),
) -> None:
    """
    상품 이미지를 삭제합니다
    
    Args:
        image_id: 이미지 ID
        service: ProductService 인스턴스
    """
    await service.delete_product_image(image_id)
