"""
Product 도메인 Service

상품 비즈니스 로직 레이어
"""

from datetime import date
from typing import Optional, List
from fastapi import HTTPException, status

from repositories.product import CategoryRepository, ProductRepository, ProductImageRepository
from repositories.log import LogRepository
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
from schemas.log import SearchLogCreate


class CategoryService:
    """카테고리 Service 클래스"""
    
    def __init__(self, repository: CategoryRepository) -> None:
        """
        Service 초기화
        
        Args:
            repository: 카테고리 Repository
        """
        self.repository = repository
    
    async def create_category(self, category_create: CategoryCreate) -> CategoryResponse:
        """
        카테고리를 생성합니다
        
        Args:
            category_create: 카테고리 생성 데이터
            
        Returns:
            CategoryResponse: 생성된 카테고리
        """
        category_data = category_create.model_dump()
        category = await self.repository.create(category_data)
        return CategoryResponse.model_validate(category)
    
    async def get_category(self, category_id: int) -> CategoryResponse:
        """
        카테고리를 조회합니다
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            CategoryResponse: 카테고리
            
        Raises:
            HTTPException: 카테고리를 찾을 수 없는 경우
        """
        category = await self.repository.get_by_id(category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"카테고리를 찾을 수 없습니다 (category_id: {category_id})"
            )
        return CategoryResponse.model_validate(category)
    
    async def get_categories(self, skip: int = 0, limit: int = 100) -> List[CategoryResponse]:
        """
        카테고리 목록을 조회합니다
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            
        Returns:
            List[CategoryResponse]: 카테고리 목록
        """
        categories = await self.repository.get_all(skip=skip, limit=limit)
        return [CategoryResponse.model_validate(cat) for cat in categories]
    
    async def update_category(
        self,
        category_id: int,
        category_update: CategoryUpdate,
    ) -> CategoryResponse:
        """
        카테고리를 수정합니다
        
        Args:
            category_id: 카테고리 ID
            category_update: 수정할 데이터
            
        Returns:
            CategoryResponse: 수정된 카테고리
            
        Raises:
            HTTPException: 카테고리를 찾을 수 없는 경우
        """
        update_data = category_update.model_dump(exclude_unset=True)
        category = await self.repository.update(category_id, update_data)
        
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"카테고리를 찾을 수 없습니다 (category_id: {category_id})"
            )
        
        return CategoryResponse.model_validate(category)
    
    async def delete_category(self, category_id: int) -> None:
        """
        카테고리를 삭제합니다
        
        Args:
            category_id: 카테고리 ID
            
        Raises:
            HTTPException: 카테고리를 찾을 수 없는 경우
        """
        success = await self.repository.delete(category_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"카테고리를 찾을 수 없습니다 (category_id: {category_id})"
            )


class ProductService:
    """상품 Service 클래스"""
    
    def __init__(
        self,
        product_repository: ProductRepository,
        image_repository: ProductImageRepository,
        log_repository: LogRepository,
    ) -> None:
        """
        Service 초기화
        
        Args:
            product_repository: 상품 Repository
            image_repository: 상품 이미지 Repository
            log_repository: 검색 로그 Repository
        """
        self.product_repository = product_repository
        self.image_repository = image_repository
        self.log_repository = log_repository
    
    async def create_product(self, product_create: ProductCreate) -> ProductDetailResponse:
        """
        상품을 생성합니다
        
        Args:
            product_create: 상품 생성 데이터
            
        Returns:
            ProductDetailResponse: 생성된 상품 (이미지 포함)
        """
        # 상품 데이터
        product_data = product_create.model_dump(exclude={"images"})
        
        # 이미지 데이터
        images_data = [img.model_dump() for img in product_create.images]
        
        # 상품 생성
        product = await self.product_repository.create(product_data, images_data)
        return ProductDetailResponse.model_validate(product)
    
    async def get_product(
        self,
        product_id: int,
        user_id: Optional[int] = None,
    ) -> ProductDetailResponse:
        """
        상품을 조회합니다 (Cross-Domain: 검색 로그 기록)
        
        Args:
            product_id: 상품 ID
            user_id: 사용자 ID (검색 로그용)
            
        Returns:
            ProductDetailResponse: 상품 (이미지 포함)
            
        Raises:
            HTTPException: 상품을 찾을 수 없는 경우
        """
        product = await self.product_repository.get_by_id(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"상품을 찾을 수 없습니다 (product_id: {product_id})"
            )
        
        # Cross-Domain: 검색 로그 기록 (상품 상세 조회)
        if user_id:
            try:
                log_data = SearchLogCreate(
                    user_id=user_id,
                    search_keyword=product.product_name,
                    search_type="product_detail",
                    result_count=1,
                    search_date=date.today(),
                )
                await self.log_repository.create(log_data.model_dump())
            except Exception:
                # 로그 기록 실패해도 상품 조회는 정상 진행
                pass
        
        return ProductDetailResponse.model_validate(product)
    
    async def get_products(
        self,
        skip: int = 0,
        limit: int = 100,
        category_id: Optional[int] = None,
        is_active: Optional[bool] = None,
        search_keyword: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> List[ProductResponse]:
        """
        상품 목록을 조회합니다 (Cross-Domain: 검색 로그 기록)
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            category_id: 필터링할 카테고리 ID
            is_active: 필터링할 판매 여부
            search_keyword: 검색 키워드
            user_id: 사용자 ID (검색 로그용)
            
        Returns:
            List[ProductResponse]: 상품 목록
        """
        products = await self.product_repository.get_all(
            skip=skip,
            limit=limit,
            category_id=category_id,
            is_active=is_active,
            search_keyword=search_keyword,
        )
        
        # Cross-Domain: 검색 로그 기록 (검색 키워드가 있을 때만)
        if search_keyword and user_id:
            try:
                result_count = await self.product_repository.get_count(
                    category_id=category_id,
                    is_active=is_active,
                    search_keyword=search_keyword,
                )
                
                log_data = SearchLogCreate(
                    user_id=user_id,
                    search_keyword=search_keyword,
                    search_type="product_search",
                    result_count=result_count,
                    search_date=date.today(),
                )
                await self.log_repository.create(log_data.model_dump())
            except Exception:
                # 로그 기록 실패해도 상품 조회는 정상 진행
                pass
        
        return [ProductResponse.model_validate(product) for product in products]
    
    async def update_product(
        self,
        product_id: int,
        product_update: ProductUpdate,
    ) -> ProductDetailResponse:
        """
        상품을 수정합니다
        
        Args:
            product_id: 상품 ID
            product_update: 수정할 데이터
            
        Returns:
            ProductDetailResponse: 수정된 상품
            
        Raises:
            HTTPException: 상품을 찾을 수 없는 경우
        """
        update_data = product_update.model_dump(exclude_unset=True)
        product = await self.product_repository.update(product_id, update_data)
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"상품을 찾을 수 없습니다 (product_id: {product_id})"
            )
        
        return ProductDetailResponse.model_validate(product)
    
    async def delete_product(self, product_id: int) -> None:
        """
        상품을 삭제합니다
        
        Args:
            product_id: 상품 ID
            
        Raises:
            HTTPException: 상품을 찾을 수 없는 경우
        """
        success = await self.product_repository.delete(product_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"상품을 찾을 수 없습니다 (product_id: {product_id})"
            )
    
    async def add_product_image(
        self,
        product_id: int,
        image_create: ProductImageCreate,
    ) -> ProductImageResponse:
        """
        상품 이미지를 추가합니다
        
        Args:
            product_id: 상품 ID
            image_create: 이미지 생성 데이터
            
        Returns:
            ProductImageResponse: 생성된 이미지
            
        Raises:
            HTTPException: 상품을 찾을 수 없는 경우
        """
        # 상품 존재 확인
        product = await self.product_repository.get_by_id(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"상품을 찾을 수 없습니다 (product_id: {product_id})"
            )
        
        image_data = image_create.model_dump()
        image_data["product_id"] = product_id
        
        image = await self.image_repository.create(image_data)
        return ProductImageResponse.model_validate(image)
    
    async def update_product_image(
        self,
        image_id: int,
        image_update: ProductImageUpdate,
    ) -> ProductImageResponse:
        """
        상품 이미지를 수정합니다
        
        Args:
            image_id: 이미지 ID
            image_update: 수정할 데이터
            
        Returns:
            ProductImageResponse: 수정된 이미지
            
        Raises:
            HTTPException: 이미지를 찾을 수 없는 경우
        """
        update_data = image_update.model_dump(exclude_unset=True)
        image = await self.image_repository.update(image_id, update_data)
        
        if not image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"상품 이미지를 찾을 수 없습니다 (image_id: {image_id})"
            )
        
        return ProductImageResponse.model_validate(image)
    
    async def delete_product_image(self, image_id: int) -> None:
        """
        상품 이미지를 삭제합니다
        
        Args:
            image_id: 이미지 ID
            
        Raises:
            HTTPException: 이미지를 찾을 수 없는 경우
        """
        success = await self.image_repository.delete(image_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"상품 이미지를 찾을 수 없습니다 (image_id: {image_id})"
            )
