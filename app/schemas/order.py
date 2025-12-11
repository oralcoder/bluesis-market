"""
Order 도메인 Pydantic 스키마

주문 및 주문 항목 관련 DTO 정의
"""

from datetime import date, datetime
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


# ========== OrderItem Schemas ==========

class OrderItemBase(BaseModel):
    """주문 항목 기본 스키마"""
    
    product_id: int = Field(..., description="상품ID")
    quantity: int = Field(..., gt=0, description="수량")
    unit_price: Decimal = Field(..., ge=0, description="단가")
    subtotal: Decimal = Field(..., ge=0, description="소계")


class OrderItemCreate(BaseModel):
    """주문 항목 생성 요청 스키마"""
    
    product_id: int = Field(..., description="상품ID")
    quantity: int = Field(..., gt=0, description="수량")
    unit_price: Decimal = Field(..., ge=0, description="단가")


class OrderItemUpdate(BaseModel):
    """주문 항목 수정 요청 스키마"""
    
    quantity: Optional[int] = Field(None, gt=0, description="수량")
    unit_price: Optional[Decimal] = Field(None, ge=0, description="단가")


class OrderItemResponse(OrderItemBase):
    """주문 항목 응답 스키마"""
    
    item_id: int = Field(..., description="주문항목ID")
    order_id: int = Field(..., description="주문ID")
    
    model_config = ConfigDict(from_attributes=True)


# ========== Order Schemas ==========

class OrderBase(BaseModel):
    """주문 기본 스키마"""
    
    order_date: date = Field(..., description="주문일")
    order_status: str = Field(..., max_length=20, description="주문상태")


class OrderCreate(OrderBase):
    """주문 생성 요청 스키마"""
    
    items: List[OrderItemCreate] = Field(..., min_length=1, description="주문 항목 목록")


class OrderUpdate(BaseModel):
    """주문 수정 요청 스키마"""
    
    order_date: Optional[date] = Field(None, description="주문일")
    order_status: Optional[str] = Field(None, max_length=20, description="주문상태")


class OrderResponse(OrderBase):
    """주문 응답 스키마"""
    
    order_id: int = Field(..., description="주문ID")
    total_amount: Decimal = Field(..., ge=0, description="총금액")
    created_at: datetime = Field(..., description="생성일시")
    
    model_config = ConfigDict(from_attributes=True)


class OrderDetailResponse(OrderResponse):
    """주문 상세 응답 스키마 (주문 항목 포함)"""
    
    order_items: List[OrderItemResponse] = Field(default_factory=list, description="주문 항목 목록")


class OrderInDB(OrderDetailResponse):
    """주문 내부 스키마"""
    
    pass
