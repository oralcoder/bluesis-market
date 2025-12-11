"""
Recipe 도메인 Pydantic 스키마

레시피, 레시피 이미지, 레시피 재료 관련 DTO 정의
"""

from datetime import datetime
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


# ========== RecipeImage Schemas ==========

class RecipeImageBase(BaseModel):
    """레시피 이미지 기본 스키마"""
    
    image_url: str = Field(..., max_length=500, description="이미지URL")
    display_order: int = Field(0, ge=0, description="표시순서")


class RecipeImageCreate(RecipeImageBase):
    """레시피 이미지 생성 요청 스키마"""
    
    pass


class RecipeImageUpdate(BaseModel):
    """레시피 이미지 수정 요청 스키마"""
    
    image_url: Optional[str] = Field(None, max_length=500, description="이미지URL")
    display_order: Optional[int] = Field(None, ge=0, description="표시순서")


class RecipeImageResponse(RecipeImageBase):
    """레시피 이미지 응답 스키마"""
    
    image_id: int = Field(..., description="이미지ID")
    recipe_id: int = Field(..., description="레시피ID")
    created_at: datetime = Field(..., description="등록일시")
    
    model_config = ConfigDict(from_attributes=True)


# ========== RecipeIngredient Schemas ==========

class RecipeIngredientBase(BaseModel):
    """레시피 재료 기본 스키마"""
    
    product_id: int = Field(..., description="상품ID")
    quantity: Decimal = Field(..., gt=0, description="필요수량")
    unit: Optional[str] = Field(None, max_length=50, description="단위")
    is_optional: bool = Field(False, description="선택재료여부")


class RecipeIngredientCreate(RecipeIngredientBase):
    """레시피 재료 생성 요청 스키마"""
    
    pass


class RecipeIngredientUpdate(BaseModel):
    """레시피 재료 수정 요청 스키마"""
    
    product_id: Optional[int] = Field(None, description="상품ID")
    quantity: Optional[Decimal] = Field(None, gt=0, description="필요수량")
    unit: Optional[str] = Field(None, max_length=50, description="단위")
    is_optional: Optional[bool] = Field(None, description="선택재료여부")


class RecipeIngredientResponse(RecipeIngredientBase):
    """레시피 재료 응답 스키마"""
    
    ingredient_id: int = Field(..., description="재료ID")
    recipe_id: int = Field(..., description="레시피ID")
    
    model_config = ConfigDict(from_attributes=True)


# ========== Recipe Schemas ==========

class RecipeBase(BaseModel):
    """레시피 기본 스키마"""
    
    recipe_name: str = Field(..., max_length=200, description="레시피명")
    recipe_description: Optional[str] = Field(None, description="레시피설명")
    cooking_time: Optional[int] = Field(None, ge=0, description="조리시간분")
    is_public: bool = Field(True, description="공개여부")


class RecipeCreate(RecipeBase):
    """레시피 생성 요청 스키마"""
    
    images: List[RecipeImageCreate] = Field(default_factory=list, description="레시피 이미지 목록")
    ingredients: List[RecipeIngredientCreate] = Field(default_factory=list, description="레시피 재료 목록")


class RecipeUpdate(BaseModel):
    """레시피 수정 요청 스키마"""
    
    recipe_name: Optional[str] = Field(None, max_length=200, description="레시피명")
    recipe_description: Optional[str] = Field(None, description="레시피설명")
    cooking_time: Optional[int] = Field(None, ge=0, description="조리시간분")
    is_public: Optional[bool] = Field(None, description="공개여부")


class RecipeResponse(RecipeBase):
    """레시피 응답 스키마"""
    
    recipe_id: int = Field(..., description="레시피ID")
    created_at: datetime = Field(..., description="등록일시")
    
    model_config = ConfigDict(from_attributes=True)


class RecipeDetailResponse(RecipeResponse):
    """레시피 상세 응답 스키마 (이미지 및 재료 포함)"""
    
    recipe_images: List[RecipeImageResponse] = Field(default_factory=list, description="레시피 이미지 목록")
    recipe_ingredients: List[RecipeIngredientResponse] = Field(default_factory=list, description="레시피 재료 목록")


class RecipeInDB(RecipeDetailResponse):
    """레시피 내부 스키마"""
    
    pass
