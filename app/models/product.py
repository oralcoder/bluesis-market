"""
Product 도메인 SQLAlchemy ORM 모델

상품 및 카테고리 관련 테이블 정의
"""

from sqlalchemy import Column, Integer, String, TIMESTAMP, NUMERIC, Boolean, Text, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from core.database import Base


class Category(Base):
    """
    카테고리 모델
    
    상품 카테고리를 관리하는 테이블입니다.
    """
    
    __tablename__ = "categories"
    
    # Columns
    category_id = Column(Integer, primary_key=True, comment="카테고리ID")
    category_name = Column(String(100), nullable=False, comment="카테고리명")
    created_at = Column(TIMESTAMP, server_default=func.now(), comment="생성일시")
    
    # Constraints
    __table_args__ = (
        Index("ix_categories_category_name", "category_name"),
    )
    
    # Relationships
    products = relationship(
        "Product",
        back_populates="category",
        cascade="all, delete-orphan"
    )


class Product(Base):
    """
    상품 모델
    
    식재료 상품 정보를 관리하는 테이블입니다.
    """
    
    __tablename__ = "products"
    
    # Columns
    product_id = Column(Integer, primary_key=True, comment="상품ID")
    category_id = Column(Integer, ForeignKey("categories.category_id"), nullable=False, comment="카테고리ID")
    product_name = Column(String(200), nullable=False, comment="상품명")
    sku = Column(String(100), unique=True, comment="상품코드")
    unit_price = Column(NUMERIC(10, 2), nullable=False, comment="단가")
    origin = Column(String(100), comment="원산지")
    description = Column(Text, comment="상품설명")
    is_active = Column(Boolean, default=True, comment="판매여부")
    created_at = Column(TIMESTAMP, server_default=func.now(), comment="등록일시")
    updated_at = Column(TIMESTAMP, onupdate=func.now(), comment="수정일시")
    
    # Constraints
    __table_args__ = (
        CheckConstraint("unit_price >= 0", name="check_unit_price_positive"),
        Index("ix_products_product_name", "product_name"),
        Index("ix_products_is_active", "is_active"),
    )
    
    # Relationships
    category = relationship("Category", back_populates="products")
    product_images = relationship(
        "ProductImage",
        back_populates="product",
        cascade="all, delete-orphan"
    )
    recipe_ingredients = relationship(
        "RecipeIngredient",
        back_populates="product",
        cascade="all, delete-orphan"
    )
    order_items = relationship(
        "OrderItem",
        back_populates="product",
        cascade="all, delete-orphan"
    )


class ProductImage(Base):
    """
    상품 이미지 모델
    
    상품의 이미지 정보를 관리하는 테이블입니다.
    """
    
    __tablename__ = "product_images"
    
    # Columns
    image_id = Column(Integer, primary_key=True, comment="이미지ID")
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False, comment="상품ID")
    image_url = Column(String(500), nullable=False, comment="이미지URL")
    display_order = Column(Integer, default=0, comment="표시순서")
    created_at = Column(TIMESTAMP, server_default=func.now(), comment="등록일시")
    
    # Relationships
    product = relationship("Product", back_populates="product_images")
