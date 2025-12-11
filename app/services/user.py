"""
User 도메인 Service

사용자 비즈니스 로직 레이어
"""

from typing import Optional, List
from passlib.context import CryptContext
from fastapi import HTTPException, status

from repositories.user import UserRepository
from schemas.user import (
    UserCreate,
    UserUpdate,
    UserPasswordUpdate,
    UserResponse,
)


# 비밀번호 해싱 컨텍스트
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    """사용자 Service 클래스"""
    
    def __init__(self, repository: UserRepository) -> None:
        """
        Service 초기화
        
        Args:
            repository: 사용자 Repository
        """
        self.repository = repository
    
    def _hash_password(self, password: str) -> str:
        """
        비밀번호를 해싱합니다
        
        Args:
            password: 평문 비밀번호
            
        Returns:
            str: 해싱된 비밀번호
        """
        return pwd_context.hash(password)
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        비밀번호를 검증합니다
        
        Args:
            plain_password: 평문 비밀번호
            hashed_password: 해싱된 비밀번호
            
        Returns:
            bool: 비밀번호 일치 여부
        """
        return pwd_context.verify(plain_password, hashed_password)
    
    async def create_user(self, user_create: UserCreate) -> UserResponse:
        """
        사용자를 생성합니다
        
        Args:
            user_create: 사용자 생성 데이터
            
        Returns:
            UserResponse: 생성된 사용자
            
        Raises:
            HTTPException: 이메일이 이미 존재하는 경우
        """
        # 이메일 중복 확인
        existing_user = await self.repository.get_by_email(user_create.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"이메일이 이미 존재합니다 (email: {user_create.email})"
            )
        
        # 사용자 유형 검증
        if user_create.user_type not in ["supplier", "teacher", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"잘못된 사용자 유형입니다 (user_type: {user_create.user_type})"
            )
        
        # 비밀번호 해싱
        user_data = user_create.model_dump(exclude={"password"})
        user_data["password_hash"] = self._hash_password(user_create.password)
        
        # 사용자 생성
        user = await self.repository.create(user_data)
        return UserResponse.model_validate(user)
    
    async def get_user(self, user_id: int) -> UserResponse:
        """
        사용자를 조회합니다
        
        Args:
            user_id: 사용자 ID
            
        Returns:
            UserResponse: 사용자
            
        Raises:
            HTTPException: 사용자를 찾을 수 없는 경우
        """
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자를 찾을 수 없습니다 (user_id: {user_id})"
            )
        return UserResponse.model_validate(user)
    
    async def get_user_by_email(self, email: str) -> UserResponse:
        """
        이메일로 사용자를 조회합니다
        
        Args:
            email: 이메일
            
        Returns:
            UserResponse: 사용자
            
        Raises:
            HTTPException: 사용자를 찾을 수 없는 경우
        """
        user = await self.repository.get_by_email(email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자를 찾을 수 없습니다 (email: {email})"
            )
        return UserResponse.model_validate(user)
    
    async def get_users(
        self,
        skip: int = 0,
        limit: int = 100,
        user_type: Optional[str] = None,
        is_active: Optional[bool] = None,
        search_keyword: Optional[str] = None,
    ) -> List[UserResponse]:
        """
        사용자 목록을 조회합니다
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            user_type: 필터링할 사용자 유형
            is_active: 필터링할 활성화 여부
            search_keyword: 검색 키워드
            
        Returns:
            List[UserResponse]: 사용자 목록
        """
        users = await self.repository.get_all(
            skip=skip,
            limit=limit,
            user_type=user_type,
            is_active=is_active,
            search_keyword=search_keyword,
        )
        return [UserResponse.model_validate(user) for user in users]
    
    async def update_user(
        self,
        user_id: int,
        user_update: UserUpdate,
    ) -> UserResponse:
        """
        사용자를 수정합니다
        
        Args:
            user_id: 사용자 ID
            user_update: 수정할 데이터
            
        Returns:
            UserResponse: 수정된 사용자
            
        Raises:
            HTTPException: 사용자를 찾을 수 없거나 이메일이 중복되는 경우
        """
        # 이메일 변경 시 중복 확인
        if user_update.email:
            existing_user = await self.repository.get_by_email(user_update.email)
            if existing_user and existing_user.user_id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"이메일이 이미 존재합니다 (email: {user_update.email})"
                )
        
        # 사용자 유형 검증
        if user_update.user_type and user_update.user_type not in ["supplier", "teacher", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"잘못된 사용자 유형입니다 (user_type: {user_update.user_type})"
            )
        
        update_data = user_update.model_dump(exclude_unset=True)
        user = await self.repository.update(user_id, update_data)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자를 찾을 수 없습니다 (user_id: {user_id})"
            )
        
        return UserResponse.model_validate(user)
    
    async def update_password(
        self,
        user_id: int,
        password_update: UserPasswordUpdate,
    ) -> UserResponse:
        """
        사용자 비밀번호를 변경합니다
        
        Args:
            user_id: 사용자 ID
            password_update: 비밀번호 변경 데이터
            
        Returns:
            UserResponse: 수정된 사용자
            
        Raises:
            HTTPException: 사용자를 찾을 수 없거나 현재 비밀번호가 일치하지 않는 경우
        """
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자를 찾을 수 없습니다 (user_id: {user_id})"
            )
        
        # 현재 비밀번호 검증
        if not self._verify_password(password_update.current_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="현재 비밀번호가 일치하지 않습니다"
            )
        
        # 새 비밀번호 해싱 및 업데이트
        new_password_hash = self._hash_password(password_update.new_password)
        user = await self.repository.update(user_id, {"password_hash": new_password_hash})
        
        return UserResponse.model_validate(user)
    
    async def delete_user(self, user_id: int) -> None:
        """
        사용자를 삭제합니다
        
        Args:
            user_id: 사용자 ID
            
        Raises:
            HTTPException: 사용자를 찾을 수 없는 경우
        """
        success = await self.repository.delete(user_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"사용자를 찾을 수 없습니다 (user_id: {user_id})"
            )
    
    async def get_user_statistics(self) -> dict:
        """
        사용자 통계를 조회합니다
        
        Returns:
            dict: 사용자 통계 (유형별 개수)
        """
        total = await self.repository.get_count()
        supplier_count = await self.repository.get_count(user_type="supplier")
        teacher_count = await self.repository.get_count(user_type="teacher")
        admin_count = await self.repository.get_count(user_type="admin")
        active_count = await self.repository.get_count(is_active=True)
        inactive_count = await self.repository.get_count(is_active=False)
        
        return {
            "total": total,
            "by_type": {
                "supplier": supplier_count,
                "teacher": teacher_count,
                "admin": admin_count,
            },
            "by_status": {
                "active": active_count,
                "inactive": inactive_count,
            },
        }
