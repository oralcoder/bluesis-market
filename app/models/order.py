"""
Order 도메인 SQLAlchemy ORM 모델

주문 관련 테이블 정의
"""

from typing import TYPE_CHECKING
from sqlalchemy import Column, Integer, String, TIMESTAMP, NUMERIC, Date, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from core.database import Base

if TYPE_CHECKING:
    from models.product import Product


class Order(Base):
    """
    주문 모델
    
    주문 정보를 관리하는 테이블입니다.
    """
    
    __tablename__ = "orders"
    
    # Columns
    order_id = Column(Integer, primary_key=True, comment="주문ID")
    order_date = Column(Date, nullable=False, comment="주문일")
    order_status = Column(String(20), nullable=False, comment="주문상태")
    total_amount = Column(NUMERIC(12, 2), nullable=False, comment="총금액")
    created_at = Column(TIMESTAMP, server_default=func.now(), comment="생성일시")
    
    # Constraints
    __table_args__ = (
        Index("ix_orders_order_date", "order_date"),
        Index("ix_orders_order_status", "order_status"),
    )
    
    # Relationships
    order_items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )


class OrderItem(Base):
    """
    주문 항목 모델
    
    주문의 개별 상품 정보를 관리하는 테이블입니다.
    """
    
    __tablename__ = "order_items"
    
    # Columns
    item_id = Column(Integer, primary_key=True, comment="주문항목ID")
    order_id = Column(Integer, ForeignKey("orders.order_id"), nullable=False, comment="주문ID")
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False, comment="상품ID")
    quantity = Column(Integer, nullable=False, comment="수량")
    unit_price = Column(NUMERIC(10, 2), nullable=False, comment="단가")
    subtotal = Column(NUMERIC(12, 2), nullable=False, comment="소계")
    
    # Constraints
    __table_args__ = (
        CheckConstraint("quantity > 0", name="check_quantity_positive"),
    )
    
    # Relationships
    order = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")
