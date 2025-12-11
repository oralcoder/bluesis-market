"""
Recipe 도메인 SQLAlchemy ORM 모델

레시피 관련 테이블 정의
"""

from typing import TYPE_CHECKING
from sqlalchemy import Column, Integer, String, TIMESTAMP, NUMERIC, Boolean, Text, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from core.database import Base

if TYPE_CHECKING:
    from models.product import Product


class Recipe(Base):
    """
    레시피 모델
    
    조리법 정보를 관리하는 테이블입니다.
    """
    
    __tablename__ = "recipes"
    
    # Columns
    recipe_id = Column(Integer, primary_key=True, comment="레시피ID")
    recipe_name = Column(String(200), nullable=False, comment="레시피명")
    recipe_description = Column(Text, comment="레시피설명")
    cooking_time = Column(Integer, comment="조리시간분")
    is_public = Column(Boolean, default=True, comment="공개여부")
    created_at = Column(TIMESTAMP, server_default=func.now(), comment="등록일시")
    
    # Constraints
    __table_args__ = (
        Index("ix_recipes_recipe_name", "recipe_name"),
    )
    
    # Relationships
    recipe_images = relationship(
        "RecipeImage",
        back_populates="recipe",
        cascade="all, delete-orphan"
    )
    recipe_ingredients = relationship(
        "RecipeIngredient",
        back_populates="recipe",
        cascade="all, delete-orphan"
    )


class RecipeImage(Base):
    """
    레시피 이미지 모델
    
    레시피의 이미지 정보를 관리하는 테이블입니다.
    """
    
    __tablename__ = "recipe_images"
    
    # Columns
    image_id = Column(Integer, primary_key=True, comment="이미지ID")
    recipe_id = Column(Integer, ForeignKey("recipes.recipe_id"), nullable=False, comment="레시피ID")
    image_url = Column(String(500), nullable=False, comment="이미지URL")
    display_order = Column(Integer, default=0, comment="표시순서")
    created_at = Column(TIMESTAMP, server_default=func.now(), comment="등록일시")
    
    # Relationships
    recipe = relationship("Recipe", back_populates="recipe_images")


class RecipeIngredient(Base):
    """
    레시피 재료 모델
    
    레시피에 필요한 재료 정보를 관리하는 테이블입니다.
    """
    
    __tablename__ = "recipe_ingredients"
    
    # Columns
    ingredient_id = Column(Integer, primary_key=True, comment="재료ID")
    recipe_id = Column(Integer, ForeignKey("recipes.recipe_id"), nullable=False, comment="레시피ID")
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False, comment="상품ID")
    quantity = Column(NUMERIC(10, 2), nullable=False, comment="필요수량")
    unit = Column(String(50), comment="단위")
    is_optional = Column(Boolean, default=False, comment="선택재료여부")
    
    # Relationships
    recipe = relationship("Recipe", back_populates="recipe_ingredients")
    product = relationship("Product", back_populates="recipe_ingredients")
