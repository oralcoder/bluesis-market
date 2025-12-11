"""
Product 도메인 Pydantic 스키마

상품, 카테고리, 상품 이미지 관련 DTO 정의
"""

from datetime import datetime
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


# ========== Category Schemas ==========

class CategoryBase(BaseModel):
    """카테고리 기본 스키마"""
    
    category_name: str = Field(..., max_length=100, description="카테고리명")


class CategoryCreate(CategoryBase):
    """카테고리 생성 요청 스키마"""
    
    pass


class CategoryUpdate(BaseModel):
    """카테고리 수정 요청 스키마"""
    
    category_name: Optional[str] = Field(None, max_length=100, description="카테고리명")


class CategoryResponse(CategoryBase):
    """카테고리 응답 스키마"""
    
    category_id: int = Field(..., description="카테고리ID")
    created_at: datetime = Field(..., description="생성일시")
    
    model_config = ConfigDict(from_attributes=True)


# ========== ProductImage Schemas ==========

class ProductImageBase(BaseModel):
    """상품 이미지 기본 스키마"""
    
    image_url: str = Field(..., max_length=500, description="이미지URL")
    display_order: int = Field(0, ge=0, description="표시순서")


class ProductImageCreate(ProductImageBase):
    """상품 이미지 생성 요청 스키마"""
    
    pass


class ProductImageUpdate(BaseModel):
    """상품 이미지 수정 요청 스키마"""
    
    image_url: Optional[str] = Field(None, max_length=500, description="이미지URL")
    display_order: Optional[int] = Field(None, ge=0, description="표시순서")


class ProductImageResponse(ProductImageBase):
    """상품 이미지 응답 스키마"""
    
    image_id: int = Field(..., description="이미지ID")
    product_id: int = Field(..., description="상품ID")
    created_at: datetime = Field(..., description="등록일시")
    
    model_config = ConfigDict(from_attributes=True)


# ========== Product Schemas ==========

class ProductBase(BaseModel):
    """상품 기본 스키마"""
    
    product_name: str = Field(..., max_length=200, description="상품명")
    category_id: int = Field(..., description="카테고리ID")
    sku: Optional[str] = Field(None, max_length=100, description="상품코드")
    unit_price: Decimal = Field(..., ge=0, description="단가")
    origin: Optional[str] = Field(None, max_length=100, description="원산지")
    description: Optional[str] = Field(None, description="상품설명")
    is_active: bool = Field(True, description="판매여부")


class ProductCreate(ProductBase):
    """상품 생성 요청 스키마"""
    
    images: List[ProductImageCreate] = Field(default_factory=list, description="상품 이미지 목록")


class ProductUpdate(BaseModel):
    """상품 수정 요청 스키마"""
    
    product_name: Optional[str] = Field(None, max_length=200, description="상품명")
    category_id: Optional[int] = Field(None, description="카테고리ID")
    sku: Optional[str] = Field(None, max_length=100, description="상품코드")
    unit_price: Optional[Decimal] = Field(None, ge=0, description="단가")
    origin: Optional[str] = Field(None, max_length=100, description="원산지")
    description: Optional[str] = Field(None, description="상품설명")
    is_active: Optional[bool] = Field(None, description="판매여부")


class ProductResponse(ProductBase):
    """상품 응답 스키마"""
    
    product_id: int = Field(..., description="상품ID")
    created_at: datetime = Field(..., description="등록일시")
    updated_at: Optional[datetime] = Field(None, description="수정일시")
    
    model_config = ConfigDict(from_attributes=True)


class ProductDetailResponse(ProductResponse):
    """상품 상세 응답 스키마 (이미지 포함)"""
    
    product_images: List[ProductImageResponse] = Field(default_factory=list, description="상품 이미지 목록")
    category: Optional[CategoryResponse] = Field(None, description="카테고리 정보")


class ProductInDB(ProductDetailResponse):
    """상품 내부 스키마"""
    
    pass
