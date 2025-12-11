"""
Recipe 도메인 Repository

레시피, 레시피 이미지, 레시피 재료 데이터 액세스 레이어
"""

from typing import Optional, List
from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models.recipe import Recipe, RecipeImage, RecipeIngredient


class RecipeRepository:
    """레시피 Repository 클래스"""
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Repository 초기화
        
        Args:
            db: 비동기 데이터베이스 세션
        """
        self.db = db
    
    async def create(
        self,
        recipe_data: dict,
        images_data: List[dict],
        ingredients_data: List[dict],
    ) -> Recipe:
        """
        레시피, 이미지, 재료를 생성합니다
        
        Args:
            recipe_data: 레시피 데이터
            images_data: 이미지 데이터 목록
            ingredients_data: 재료 데이터 목록
            
        Returns:
            Recipe: 생성된 레시피
        """
        # 레시피 생성
        recipe = Recipe(**recipe_data)
        self.db.add(recipe)
        await self.db.flush()
        
        # 레시피 이미지 생성
        for image_data in images_data:
            image = RecipeImage(recipe_id=recipe.recipe_id, **image_data)
            self.db.add(image)
        
        # 레시피 재료 생성
        for ingredient_data in ingredients_data:
            ingredient = RecipeIngredient(recipe_id=recipe.recipe_id, **ingredient_data)
            self.db.add(ingredient)
        
        await self.db.commit()
        await self.db.refresh(recipe)
        
        # relationship 로드
        result = await self.db.execute(
            select(Recipe)
            .options(
                selectinload(Recipe.recipe_images),
                selectinload(Recipe.recipe_ingredients)
            )
            .where(Recipe.recipe_id == recipe.recipe_id)
        )
        return result.scalar_one()
    
    async def get_by_id(self, recipe_id: int) -> Optional[Recipe]:
        """
        ID로 레시피를 조회합니다 (이미지 및 재료 포함)
        
        Args:
            recipe_id: 레시피 ID
            
        Returns:
            Optional[Recipe]: 레시피 (없으면 None)
        """
        result = await self.db.execute(
            select(Recipe)
            .options(
                selectinload(Recipe.recipe_images),
                selectinload(Recipe.recipe_ingredients)
            )
            .where(Recipe.recipe_id == recipe_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        is_public: Optional[bool] = None,
        search_keyword: Optional[str] = None,
    ) -> List[Recipe]:
        """
        레시피 목록을 조회합니다
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            is_public: 필터링할 공개 여부
            search_keyword: 검색 키워드 (레시피명 또는 설명)
            
        Returns:
            List[Recipe]: 레시피 목록
        """
        query = select(Recipe).options(
            selectinload(Recipe.recipe_images),
            selectinload(Recipe.recipe_ingredients)
        )
        
        # 필터 적용
        conditions = []
        if is_public is not None:
            conditions.append(Recipe.is_public == is_public)
        if search_keyword is not None:
            search_pattern = f"%{search_keyword}%"
            conditions.append(
                or_(
                    Recipe.recipe_name.ilike(search_pattern),
                    Recipe.recipe_description.ilike(search_pattern)
                )
            )
        
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.order_by(desc(Recipe.created_at)).offset(skip).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def update(self, recipe_id: int, update_data: dict) -> Optional[Recipe]:
        """
        레시피를 수정합니다
        
        Args:
            recipe_id: 레시피 ID
            update_data: 수정할 데이터
            
        Returns:
            Optional[Recipe]: 수정된 레시피 (없으면 None)
        """
        recipe = await self.get_by_id(recipe_id)
        if not recipe:
            return None
        
        for key, value in update_data.items():
            if value is not None:
                setattr(recipe, key, value)
        
        await self.db.commit()
        await self.db.refresh(recipe)
        
        # relationship 로드
        result = await self.db.execute(
            select(Recipe)
            .options(
                selectinload(Recipe.recipe_images),
                selectinload(Recipe.recipe_ingredients)
            )
            .where(Recipe.recipe_id == recipe.recipe_id)
        )
        return result.scalar_one()
    
    async def delete(self, recipe_id: int) -> bool:
        """
        레시피를 삭제합니다 (이미지 및 재료도 함께 삭제됨)
        
        Args:
            recipe_id: 레시피 ID
            
        Returns:
            bool: 삭제 성공 여부
        """
        recipe = await self.get_by_id(recipe_id)
        if recipe:
            await self.db.delete(recipe)
            await self.db.commit()
            return True
        return False
    
    async def get_count(
        self,
        is_public: Optional[bool] = None,
        search_keyword: Optional[str] = None,
    ) -> int:
        """
        레시피 개수를 조회합니다
        
        Args:
            is_public: 필터링할 공개 여부
            search_keyword: 검색 키워드
            
        Returns:
            int: 레시피 개수
        """
        query = select(func.count(Recipe.recipe_id))
        
        # 필터 적용
        conditions = []
        if is_public is not None:
            conditions.append(Recipe.is_public == is_public)
        if search_keyword is not None:
            search_pattern = f"%{search_keyword}%"
            conditions.append(
                or_(
                    Recipe.recipe_name.ilike(search_pattern),
                    Recipe.recipe_description.ilike(search_pattern)
                )
            )
        
        if conditions:
            query = query.where(and_(*conditions))
        
        result = await self.db.execute(query)
        return result.scalar() or 0


class RecipeImageRepository:
    """레시피 이미지 Repository 클래스"""
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Repository 초기화
        
        Args:
            db: 비동기 데이터베이스 세션
        """
        self.db = db
    
    async def create(self, image_data: dict) -> RecipeImage:
        """
        레시피 이미지를 생성합니다
        
        Args:
            image_data: 이미지 데이터
            
        Returns:
            RecipeImage: 생성된 이미지
        """
        image = RecipeImage(**image_data)
        self.db.add(image)
        await self.db.commit()
        await self.db.refresh(image)
        return image
    
    async def get_by_id(self, image_id: int) -> Optional[RecipeImage]:
        """
        ID로 레시피 이미지를 조회합니다
        
        Args:
            image_id: 이미지 ID
            
        Returns:
            Optional[RecipeImage]: 레시피 이미지 (없으면 None)
        """
        result = await self.db.execute(
            select(RecipeImage).where(RecipeImage.image_id == image_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_recipe_id(self, recipe_id: int) -> List[RecipeImage]:
        """
        레시피 ID로 이미지 목록을 조회합니다
        
        Args:
            recipe_id: 레시피 ID
            
        Returns:
            List[RecipeImage]: 이미지 목록
        """
        result = await self.db.execute(
            select(RecipeImage)
            .where(RecipeImage.recipe_id == recipe_id)
            .order_by(RecipeImage.display_order)
        )
        return list(result.scalars().all())
    
    async def update(self, image_id: int, update_data: dict) -> Optional[RecipeImage]:
        """
        레시피 이미지를 수정합니다
        
        Args:
            image_id: 이미지 ID
            update_data: 수정할 데이터
            
        Returns:
            Optional[RecipeImage]: 수정된 이미지 (없으면 None)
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
        레시피 이미지를 삭제합니다
        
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


class RecipeIngredientRepository:
    """레시피 재료 Repository 클래스"""
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Repository 초기화
        
        Args:
            db: 비동기 데이터베이스 세션
        """
        self.db = db
    
    async def create(self, ingredient_data: dict) -> RecipeIngredient:
        """
        레시피 재료를 생성합니다
        
        Args:
            ingredient_data: 재료 데이터
            
        Returns:
            RecipeIngredient: 생성된 재료
        """
        ingredient = RecipeIngredient(**ingredient_data)
        self.db.add(ingredient)
        await self.db.commit()
        await self.db.refresh(ingredient)
        return ingredient
    
    async def get_by_id(self, ingredient_id: int) -> Optional[RecipeIngredient]:
        """
        ID로 레시피 재료를 조회합니다
        
        Args:
            ingredient_id: 재료 ID
            
        Returns:
            Optional[RecipeIngredient]: 레시피 재료 (없으면 None)
        """
        result = await self.db.execute(
            select(RecipeIngredient).where(RecipeIngredient.ingredient_id == ingredient_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_recipe_id(self, recipe_id: int) -> List[RecipeIngredient]:
        """
        레시피 ID로 재료 목록을 조회합니다
        
        Args:
            recipe_id: 레시피 ID
            
        Returns:
            List[RecipeIngredient]: 재료 목록
        """
        result = await self.db.execute(
            select(RecipeIngredient).where(RecipeIngredient.recipe_id == recipe_id)
        )
        return list(result.scalars().all())
    
    async def update(self, ingredient_id: int, update_data: dict) -> Optional[RecipeIngredient]:
        """
        레시피 재료를 수정합니다
        
        Args:
            ingredient_id: 재료 ID
            update_data: 수정할 데이터
            
        Returns:
            Optional[RecipeIngredient]: 수정된 재료 (없으면 None)
        """
        ingredient = await self.get_by_id(ingredient_id)
        if not ingredient:
            return None
        
        for key, value in update_data.items():
            if value is not None:
                setattr(ingredient, key, value)
        
        await self.db.commit()
        await self.db.refresh(ingredient)
        return ingredient
    
    async def delete(self, ingredient_id: int) -> bool:
        """
        레시피 재료를 삭제합니다
        
        Args:
            ingredient_id: 재료 ID
            
        Returns:
            bool: 삭제 성공 여부
        """
        ingredient = await self.get_by_id(ingredient_id)
        if ingredient:
            await self.db.delete(ingredient)
            await self.db.commit()
            return True
        return False
