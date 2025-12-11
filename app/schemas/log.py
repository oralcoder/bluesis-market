"""
Log 도메인 Pydantic 스키마

검색 로그 관련 DTO 정의
"""

from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class SearchLogBase(BaseModel):
    """검색 로그 기본 스키마"""
    
    search_keyword: str = Field(..., max_length=200, description="검색키워드")
    search_type: Optional[str] = Field(None, max_length=50, description="검색유형")
    result_count: int = Field(0, ge=0, description="결과수")
    search_date: date = Field(..., description="검색일")


class SearchLogCreate(SearchLogBase):
    """검색 로그 생성 요청 스키마"""
    
    user_id: Optional[int] = Field(None, description="사용자ID")


class SearchLogUpdate(BaseModel):
    """검색 로그 수정 요청 스키마"""
    
    search_keyword: Optional[str] = Field(None, max_length=200, description="검색키워드")
    search_type: Optional[str] = Field(None, max_length=50, description="검색유형")
    result_count: Optional[int] = Field(None, ge=0, description="결과수")
    search_date: Optional[date] = Field(None, description="검색일")


class SearchLogResponse(SearchLogBase):
    """검색 로그 응답 스키마"""
    
    log_id: int = Field(..., description="로그ID")
    user_id: Optional[int] = Field(None, description="사용자ID")
    created_at: datetime = Field(..., description="생성일시")
    
    model_config = ConfigDict(from_attributes=True)


class SearchLogInDB(SearchLogResponse):
    """검색 로그 내부 스키마"""
    
    pass