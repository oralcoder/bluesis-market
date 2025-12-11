"""
Recipe 도메인 Service

레시피 비즈니스 로직 레이어
"""

from datetime import date
from typing import Optional, List
from fastapi import HTTPException, status

from repositories.recipe import RecipeRepository, RecipeImageRepository, RecipeIngredientRepository
from repositories.log import LogRepository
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
from schemas.log import SearchLogCreate


class RecipeService:
    """레시피 Service 클래스"""
    
    def __init__(
        self,
        recipe_repository: RecipeRepository,
        image_repository: RecipeImageRepository,
        ingredient_repository: RecipeIngredientRepository,
        log_repository: LogRepository,
    ) -> None:
        """
        Service 초기화
        
        Args:
            recipe_repository: 레시피 Repository
            image_repository: 레시피 이미지 Repository
            ingredient_repository: 레시피 재료 Repository
            log_repository: 검색 로그 Repository
        """
        self.recipe_repository = recipe_repository
        self.image_repository = image_repository
        self.ingredient_repository = ingredient_repository
        self.log_repository = log_repository
    
    async def create_recipe(self, recipe_create: RecipeCreate) -> RecipeDetailResponse:
        """
        레시피를 생성합니다
        
        Args:
            recipe_create: 레시피 생성 데이터
            
        Returns:
            RecipeDetailResponse: 생성된 레시피 (이미지 및 재료 포함)
        """
        # 레시피 데이터
        recipe_data = recipe_create.model_dump(exclude={"images", "ingredients"})
        
        # 이미지 데이터
        images_data = [img.model_dump() for img in recipe_create.images]
        
        # 재료 데이터
        ingredients_data = [ing.model_dump() for ing in recipe_create.ingredients]
        
        # 레시피 생성
        recipe = await self.recipe_repository.create(
            recipe_data,
            images_data,
            ingredients_data,
        )
        return RecipeDetailResponse.model_validate(recipe)
    
    async def get_recipe(
        self,
        recipe_id: int,
        user_id: Optional[int] = None,
    ) -> RecipeDetailResponse:
        """
        레시피를 조회합니다 (Cross-Domain: 검색 로그 기록)
        
        Args:
            recipe_id: 레시피 ID
            user_id: 사용자 ID (검색 로그용)
            
        Returns:
            RecipeDetailResponse: 레시피 (이미지 및 재료 포함)
            
        Raises:
            HTTPException: 레시피를 찾을 수 없는 경우
        """
        recipe = await self.recipe_repository.get_by_id(recipe_id)
        if not recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"레시피를 찾을 수 없습니다 (recipe_id: {recipe_id})"
            )
        
        # Cross-Domain: 검색 로그 기록 (레시피 상세 조회)
        if user_id:
            try:
                log_data = SearchLogCreate(
                    user_id=user_id,
                    search_keyword=recipe.recipe_name,
                    search_type="recipe_detail",
                    result_count=1,
                    search_date=date.today(),
                )
                await self.log_repository.create(log_data.model_dump())
            except Exception:
                # 로그 기록 실패해도 레시피 조회는 정상 진행
                pass
        
        return RecipeDetailResponse.model_validate(recipe)
    
    async def get_recipes(
        self,
        skip: int = 0,
        limit: int = 100,
        is_public: Optional[bool] = None,
        search_keyword: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> List[RecipeResponse]:
        """
        레시피 목록을 조회합니다 (Cross-Domain: 검색 로그 기록)
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            is_public: 필터링할 공개 여부
            search_keyword: 검색 키워드
            user_id: 사용자 ID (검색 로그용)
            
        Returns:
            List[RecipeResponse]: 레시피 목록
        """
        recipes = await self.recipe_repository.get_all(
            skip=skip,
            limit=limit,
            is_public=is_public,
            search_keyword=search_keyword,
        )
        
        # Cross-Domain: 검색 로그 기록 (검색 키워드가 있을 때만)
        if search_keyword and user_id:
            try:
                result_count = await self.recipe_repository.get_count(
                    is_public=is_public,
                    search_keyword=search_keyword,
                )
                
                log_data = SearchLogCreate(
                    user_id=user_id,
                    search_keyword=search_keyword,
                    search_type="recipe_search",
                    result_count=result_count,
                    search_date=date.today(),
                )
                await self.log_repository.create(log_data.model_dump())
            except Exception:
                # 로그 기록 실패해도 레시피 조회는 정상 진행
                pass
        
        return [RecipeResponse.model_validate(recipe) for recipe in recipes]
    
    async def update_recipe(
        self,
        recipe_id: int,
        recipe_update: RecipeUpdate,
    ) -> RecipeDetailResponse:
        """
        레시피를 수정합니다
        
        Args:
            recipe_id: 레시피 ID
            recipe_update: 수정할 데이터
            
        Returns:
            RecipeDetailResponse: 수정된 레시피
            
        Raises:
            HTTPException: 레시피를 찾을 수 없는 경우
        """
        update_data = recipe_update.model_dump(exclude_unset=True)
        recipe = await self.recipe_repository.update(recipe_id, update_data)
        
        if not recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"레시피를 찾을 수 없습니다 (recipe_id: {recipe_id})"
            )
        
        return RecipeDetailResponse.model_validate(recipe)
    
    async def delete_recipe(self, recipe_id: int) -> None:
        """
        레시피를 삭제합니다
        
        Args:
            recipe_id: 레시피 ID
            
        Raises:
            HTTPException: 레시피를 찾을 수 없는 경우
        """
        success = await self.recipe_repository.delete(recipe_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"레시피를 찾을 수 없습니다 (recipe_id: {recipe_id})"
            )
    
    async def add_recipe_image(
        self,
        recipe_id: int,
        image_create: RecipeImageCreate,
    ) -> RecipeImageResponse:
        """
        레시피 이미지를 추가합니다
        
        Args:
            recipe_id: 레시피 ID
            image_create: 이미지 생성 데이터
            
        Returns:
            RecipeImageResponse: 생성된 이미지
            
        Raises:
            HTTPException: 레시피를 찾을 수 없는 경우
        """
        # 레시피 존재 확인
        recipe = await self.recipe_repository.get_by_id(recipe_id)
        if not recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"레시피를 찾을 수 없습니다 (recipe_id: {recipe_id})"
            )
        
        image_data = image_create.model_dump()
        image_data["recipe_id"] = recipe_id
        
        image = await self.image_repository.create(image_data)
        return RecipeImageResponse.model_validate(image)
    
    async def update_recipe_image(
        self,
        image_id: int,
        image_update: RecipeImageUpdate,
    ) -> RecipeImageResponse:
        """
        레시피 이미지를 수정합니다
        
        Args:
            image_id: 이미지 ID
            image_update: 수정할 데이터
            
        Returns:
            RecipeImageResponse: 수정된 이미지
            
        Raises:
            HTTPException: 이미지를 찾을 수 없는 경우
        """
        update_data = image_update.model_dump(exclude_unset=True)
        image = await self.image_repository.update(image_id, update_data)
        
        if not image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"레시피 이미지를 찾을 수 없습니다 (image_id: {image_id})"
            )
        
        return RecipeImageResponse.model_validate(image)
    
    async def delete_recipe_image(self, image_id: int) -> None:
        """
        레시피 이미지를 삭제합니다
        
        Args:
            image_id: 이미지 ID
            
        Raises:
            HTTPException: 이미지를 찾을 수 없는 경우
        """
        success = await self.image_repository.delete(image_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"레시피 이미지를 찾을 수 없습니다 (image_id: {image_id})"
            )
    
    async def add_recipe_ingredient(
        self,
        recipe_id: int,
        ingredient_create: RecipeIngredientCreate,
    ) -> RecipeIngredientResponse:
        """
        레시피 재료를 추가합니다
        
        Args:
            recipe_id: 레시피 ID
            ingredient_create: 재료 생성 데이터
            
        Returns:
            RecipeIngredientResponse: 생성된 재료
            
        Raises:
            HTTPException: 레시피를 찾을 수 없는 경우
        """
        # 레시피 존재 확인
        recipe = await self.recipe_repository.get_by_id(recipe_id)
        if not recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"레시피를 찾을 수 없습니다 (recipe_id: {recipe_id})"
            )
        
        ingredient_data = ingredient_create.model_dump()
        ingredient_data["recipe_id"] = recipe_id
        
        ingredient = await self.ingredient_repository.create(ingredient_data)
        return RecipeIngredientResponse.model_validate(ingredient)
    
    async def update_recipe_ingredient(
        self,
        ingredient_id: int,
        ingredient_update: RecipeIngredientUpdate,
    ) -> RecipeIngredientResponse:
        """
        레시피 재료를 수정합니다
        
        Args:
            ingredient_id: 재료 ID
            ingredient_update: 수정할 데이터
            
        Returns:
            RecipeIngredientResponse: 수정된 재료
            
        Raises:
            HTTPException: 재료를 찾을 수 없는 경우
        """
        update_data = ingredient_update.model_dump(exclude_unset=True)
        ingredient = await self.ingredient_repository.update(ingredient_id, update_data)
        
        if not ingredient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"레시피 재료를 찾을 수 없습니다 (ingredient_id: {ingredient_id})"
            )
        
        return RecipeIngredientResponse.model_validate(ingredient)
    
    async def delete_recipe_ingredient(self, ingredient_id: int) -> None:
        """
        레시피 재료를 삭제합니다
        
        Args:
            ingredient_id: 재료 ID
            
        Raises:
            HTTPException: 재료를 찾을 수 없는 경우
        """
        success = await self.ingredient_repository.delete(ingredient_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"레시피 재료를 찾을 수 없습니다 (ingredient_id: {ingredient_id})"
            )
