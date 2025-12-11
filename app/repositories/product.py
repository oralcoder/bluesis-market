"""
Product 도메인 Repository

상품, 카테고리, 상품 이미지 데이터 액세스 레이어
"""

from typing import Optional, List
from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models.product import Category, Product, ProductImage


class CategoryRepository:
    """카테고리 Repository 클래스"""
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Repository 초기화
        
        Args:
            db: 비동기 데이터베이스 세션
        """
        self.db = db
    
    async def create(self, category_data: dict) -> Category:
        """
        카테고리를 생성합니다
        
        Args:
            category_data: 카테고리 데이터
            
        Returns:
            Category: 생성된 카테고리
        """
        category = Category(**category_data)
        self.db.add(category)
        await self.db.commit()
        await self.db.refresh(category)
        return category
    
    async def get_by_id(self, category_id: int) -> Optional[Category]:
        """
        ID로 카테고리를 조회합니다
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            Optional[Category]: 카테고리 (없으면 None)
        """
        result = await self.db.execute(
            select(Category).where(Category.category_id == category_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Category]:
        """
        카테고리 목록을 조회합니다
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            
        Returns:
            List[Category]: 카테고리 목록
        """
        result = await self.db.execute(
            select(Category)
            .order_by(Category.category_name)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def update(self, category_id: int, update_data: dict) -> Optional[Category]:
        """
        카테고리를 수정합니다
        
        Args:
            category_id: 카테고리 ID
            update_data: 수정할 데이터
            
        Returns:
            Optional[Category]: 수정된 카테고리 (없으면 None)
        """
        category = await self.get_by_id(category_id)
        if not category:
            return None
        
        for key, value in update_data.items():
            if value is not None:
                setattr(category, key, value)
        
        await self.db.commit()
        await self.db.refresh(category)
        return category
    
    async def delete(self, category_id: int) -> bool:
        """
        카테고리를 삭제합니다
        
        Args:
            category_id: 카테고리 ID
            
        Returns:
            bool: 삭제 성공 여부
        """
        category = await self.get_by_id(category_id)
        if category:
            await self.db.delete(category)
            await self.db.commit()
            return True
        return False


class ProductRepository:
    """상품 Repository 클래스"""
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Repository 초기화
        
        Args:
            db: 비동기 데이터베이스 세션
        """
        self.db = db
    
    async def create(self, product_data: dict, images_data: List[dict]) -> Product:
        """
        상품 및 상품 이미지를 생성합니다
        
        Args:
            product_data: 상품 데이터
            images_data: 상품 이미지 데이터 목록
            
        Returns:
            Product: 생성된 상품
        """
        # 상품 생성
        product = Product(**product_data)
        self.db.add(product)
        await self.db.flush()
        
        # 상품 이미지 생성
        for image_data in images_data:
            image = ProductImage(product_id=product.product_id, **image_data)
            self.db.add(image)
        
        await self.db.commit()
        await self.db.refresh(product)
        
        # relationship 로드
        result = await self.db.execute(
            select(Product)
            .options(
                selectinload(Product.product_images),
                selectinload(Product.category)
            )
            .where(Product.product_id == product.product_id)
        )
        return result.scalar_one()
    
    async def get_by_id(self, product_id: int) -> Optional[Product]:
        """
        ID로 상품을 조회합니다 (이미지 및 카테고리 포함)
        
        Args:
            product_id: 상품 ID
            
        Returns:
            Optional[Product]: 상품 (없으면 None)
        """
        result = await self.db.execute(
            select(Product)
            .options(
                selectinload(Product.product_images),
                selectinload(Product.category)
            )
            .where(Product.product_id == product_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        category_id: Optional[int] = None,
        is_active: Optional[bool] = None,
        search_keyword: Optional[str] = None,
    ) -> List[Product]:
        """
        상품 목록을 조회합니다
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            category_id: 필터링할 카테고리 ID
            is_active: 필터링할 판매 여부
            search_keyword: 검색 키워드 (상품명 또는 설명)
            
        Returns:
            List[Product]: 상품 목록
        """
        query = select(Product).options(
            selectinload(Product.product_images),
            selectinload(Product.category)
        )
        
        # 필터 적용
        conditions = []
        if category_id is not None:
            conditions.append(Product.category_id == category_id)
        if is_active is not None:
            conditions.append(Product.is_active == is_active)
        if search_keyword is not None:
            search_pattern = f"%{search_keyword}%"
            conditions.append(
                or_(
                    Product.product_name.ilike(search_pattern),
                    Product.description.ilike(search_pattern),
                    Product.origin.ilike(search_pattern)
                )
            )
        
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.order_by(desc(Product.created_at)).offset(skip).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def update(self, product_id: int, update_data: dict) -> Optional[Product]:
        """
        상품을 수정합니다
        
        Args:
            product_id: 상품 ID
            update_data: 수정할 데이터
            
        Returns:
            Optional[Product]: 수정된 상품 (없으면 None)
        """
        product = await self.get_by_id(product_id)
        if not product:
            return None
        
        for key, value in update_data.items():
            if value is not None:
                setattr(product, key, value)
        
        await self.db.commit()
        await self.db.refresh(product)
        
        # relationship 로드
        result = await self.db.execute(
            select(Product)
            .options(
                selectinload(Product.product_images),
                selectinload(Product.category)
            )
            .where(Product.product_id == product.product_id)
        )
        return result.scalar_one()
    
    async def delete(self, product_id: int) -> bool:
        """
        상품을 삭제합니다 (이미지도 함께 삭제됨)
        
        Args:
            product_id: 상품 ID
            
        Returns:
            bool: 삭제 성공 여부
        """
        product = await self.get_by_id(product_id)
        if product:
            await self.db.delete(product)
            await self.db.commit()
            return True
        return False
    
    async def get_count(
        self,
        category_id: Optional[int] = None,
        is_active: Optional[bool] = None,
        search_keyword: Optional[str] = None,
    ) -> int:
        """
        상품 개수를 조회합니다
        
        Args:
            category_id: 필터링할 카테고리 ID
            is_active: 필터링할 판매 여부
            search_keyword: 검색 키워드
            
        Returns:
            int: 상품 개수
        """
        query = select(func.count(Product.product_id))
        
        # 필터 적용
        conditions = []
        if category_id is not None:
            conditions.append(Product.category_id == category_id)
        if is_active is not None:
            conditions.append(Product.is_active == is_active)
        if search_keyword is not None:
            search_pattern = f"%{search_keyword}%"
            conditions.append(
                or_(
                    Product.product_name.ilike(search_pattern),
                    Product.description.ilike(search_pattern),
                    Product.origin.ilike(search_pattern)
                )
            )
        
        if conditions:
            query = query.where(and_(*conditions))
        
        result = await self.db.execute(query)
        return result.scalar() or 0


class ProductImageRepository:
    """상품 이미지 Repository 클래스"""
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Repository 초기화
        
        Args:
            db: 비동기 데이터베이스 세션
        """
        self.db = db
    
    async def create(self, image_data: dict) -> ProductImage:
        """
        상품 이미지를 생성합니다
        
        Args:
            image_data: 이미지 데이터
            
        Returns:
            ProductImage: 생성된 이미지
        """
        image = ProductImage(**image_data)
        self.db.add(image)
        await self.db.commit()
        await self.db.refresh(image)
        return image
    
    async def get_by_id(self, image_id: int) -> Optional[ProductImage]:
        """
        ID로 상품 이미지를 조회합니다
        
        Args:
            image_id: 이미지 ID
            
        Returns:
            Optional[ProductImage]: 상품 이미지 (없으면 None)
        """
        result = await self.db.execute(
            select(ProductImage).where(ProductImage.image_id == image_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_product_id(self, product_id: int) -> List[ProductImage]:
        """
        상품 ID로 이미지 목록을 조회합니다
        
        Args:
            product_id: 상품 ID
            
        Returns:
            List[ProductImage]: 이미지 목록
        """
        result = await self.db.execute(
            select(ProductImage)
            .where(ProductImage.product_id == product_id)
            .order_by(ProductImage.display_order)
        )
        return list(result.scalars().all())
    
    async def update(self, image_id: int, update_data: dict) -> Optional[ProductImage]:
        """
        상품 이미지를 수정합니다
        
        Args:
            image_id: 이미지 ID
            update_data: 수정할 데이터
            
        Returns:
            Optional[ProductImage]: 수정된 이미지 (없으면 None)
        """
        image = await self.get_by_id(image_id)
        if not image:
            return None
        
        for key, value in update_data.items():
            if value is not None:
                setattr(image, key, value)
        
        await self.db.commit()
        await self.db.refresh(image)
        return image
    
    async def delete(self, image_id: int) -> bool:
        """
        상품 이미지를 삭제합니다
        
        Args:
            image_id: 이미지 ID
            
        Returns:
            bool: 삭제 성공 여부
        """
        image = await self.get_by_id(image_id)
        if image:
            await self.db.delete(image)
            await self.db.commit()
            return True
        return False
