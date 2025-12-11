"""
Log 도메인 SQLAlchemy ORM 모델

로그 관련 테이블 정의
"""

from typing import TYPE_CHECKING
from sqlalchemy import Column, Integer, String, TIMESTAMP, Date, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from core.database import Base

if TYPE_CHECKING:
    from models.user import User


class SearchLog(Base):
    """
    검색 로그 모델
    
    사용자 검색 이력을 관리하는 테이블입니다.
    """
    
    __tablename__ = "search_logs"
    
    # Columns
    log_id = Column(Integer, primary_key=True, comment="로그ID")
    user_id = Column(Integer, ForeignKey("users.user_id"), comment="사용자ID")
    search_keyword = Column(String(200), nullable=False, comment="검색키워드")
    search_type = Column(String(50), comment="검색유형")
    result_count = Column(Integer, default=0, comment="결과수")
    search_date = Column(Date, nullable=False, comment="검색일")
    created_at = Column(TIMESTAMP, server_default=func.now(), comment="생성일시")
    
    # Constraints
    __table_args__ = (
        Index("ix_search_logs_search_keyword", "search_keyword"),
        Index("ix_search_logs_search_date", "search_date"),
    )
    
    # Relationships
    user = relationship("User", back_populates="search_logs")
