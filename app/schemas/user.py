"""
User 도메인 Pydantic 스키마

사용자 관련 DTO 정의
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr, ConfigDict


class UserBase(BaseModel):
    """사용자 기본 스키마"""
    
    email: EmailStr = Field(..., description="이메일")
    username: str = Field(..., max_length=100, description="사용자명")
    user_type: str = Field(..., description="사용자유형 (supplier, teacher, admin)")


class UserCreate(UserBase):
    """사용자 생성 요청 스키마"""
    
    password: str = Field(..., min_length=8, max_length=100, description="비밀번호")


class UserUpdate(BaseModel):
    """사용자 수정 요청 스키마"""
    
    email: Optional[EmailStr] = Field(None, description="이메일")
    username: Optional[str] = Field(None, max_length=100, description="사용자명")
    user_type: Optional[str] = Field(None, description="사용자유형")
    is_active: Optional[bool] = Field(None, description="활성화여부")


class UserPasswordUpdate(BaseModel):
    """사용자 비밀번호 변경 요청 스키마"""
    
    current_password: str = Field(..., description="현재 비밀번호")
    new_password: str = Field(..., min_length=8, max_length=100, description="새 비밀번호")


class UserResponse(UserBase):
    """사용자 응답 스키마"""
    
    user_id: int = Field(..., description="사용자ID")
    is_active: bool = Field(..., description="활성화여부")
    created_at: datetime = Field(..., description="생성일시")
    
    model_config = ConfigDict(from_attributes=True)


class UserInDB(UserResponse):
    """사용자 내부 스키마"""
    
    password_hash: str = Field(..., description="비밀번호해시")
