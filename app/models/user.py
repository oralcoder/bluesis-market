"""
User 도메인 SQLAlchemy ORM 모델

사용자 관련 테이블 정의
"""

from sqlalchemy import Column, Integer, String, Boolean, TIMESTAMP, CheckConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from core.database import Base


class User(Base):
    """
    사용자 모델
    
    사용자 정보를 관리하는 테이블입니다.
    """
    
    __tablename__ = "users"
    
    # Columns
    user_id = Column(Integer, primary_key=True, comment="사용자ID")
    email = Column(String(255), unique=True, nullable=False, comment="이메일")
    username = Column(String(100), nullable=False, comment="사용자명")
    password_hash = Column(String(255), nullable=False, comment="비밀번호해시")
    user_type = Column(
        String(20),
        nullable=False,
        comment="사용자유형"
    )
    is_active = Column(Boolean, default=True, comment="활성화여부")
    created_at = Column(TIMESTAMP, server_default=func.now(), comment="생성일시")
    
    # Constraints
    __table_args__ = (
        CheckConstraint("user_type IN ('supplier', 'teacher', 'admin')", name="check_user_type"),
        Index("ix_users_user_type", "user_type"),
    )
    
    # Relationships
    search_logs = relationship(
        "SearchLog",
        back_populates="user",
        cascade="all, delete-orphan"
    )
