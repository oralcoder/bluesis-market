"""
User 도메인 Repository

사용자 데이터 액세스 레이어
"""

from typing import Optional, List
from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.user import User


class UserRepository:
    """사용자 Repository 클래스"""
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Repository 초기화
        
        Args:
            db: 비동기 데이터베이스 세션
        """
        self.db = db
    
    async def create(self, user_data: dict) -> User:
        """
        사용자를 생성합니다
        
        Args:
            user_data: 사용자 데이터
            
        Returns:
            User: 생성된 사용자
        """
        user = User(**user_data)
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user
    
    async def get_by_id(self, user_id: int) -> Optional[User]:
        """
        ID로 사용자를 조회합니다
        
        Args:
            user_id: 사용자 ID
            
        Returns:
            Optional[User]: 사용자 (없으면 None)
        """
        result = await self.db.execute(
            select(User).where(User.user_id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """
        이메일로 사용자를 조회합니다
        
        Args:
            email: 이메일
            
        Returns:
            Optional[User]: 사용자 (없으면 None)
        """
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        user_type: Optional[str] = None,
        is_active: Optional[bool] = None,
        search_keyword: Optional[str] = None,
    ) -> List[User]:
        """
        사용자 목록을 조회합니다
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            user_type: 필터링할 사용자 유형
            is_active: 필터링할 활성화 여부
            search_keyword: 검색 키워드 (이메일 또는 사용자명)
            
        Returns:
            List[User]: 사용자 목록
        """
        query = select(User)
        
        # 필터 적용
        conditions = []
        if user_type is not None:
            conditions.append(User.user_type == user_type)
        if is_active is not None:
            conditions.append(User.is_active == is_active)
        if search_keyword is not None:
            search_pattern = f"%{search_keyword}%"
            conditions.append(
                or_(
                    User.email.ilike(search_pattern),
                    User.username.ilike(search_pattern)
                )
            )
        
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.order_by(desc(User.created_at)).offset(skip).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def update(self, user_id: int, update_data: dict) -> Optional[User]:
        """
        사용자를 수정합니다
        
        Args:
            user_id: 사용자 ID
            update_data: 수정할 데이터
            
        Returns:
            Optional[User]: 수정된 사용자 (없으면 None)
        """
        user = await self.get_by_id(user_id)
        if not user:
            return None
        
        for key, value in update_data.items():
            if value is not None:
                setattr(user, key, value)
        
        await self.db.commit()
        await self.db.refresh(user)
        return user
    
    async def delete(self, user_id: int) -> bool:
        """
        사용자를 삭제합니다
        
        Args:
            user_id: 사용자 ID
            
        Returns:
            bool: 삭제 성공 여부
        """
        user = await self.get_by_id(user_id)
        if user:
            await self.db.delete(user)
            await self.db.commit()
            return True
        return False
    
    async def get_count(
        self,
        user_type: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> int:
        """
        사용자 개수를 조회합니다
        
        Args:
            user_type: 필터링할 사용자 유형
            is_active: 필터링할 활성화 여부
            
        Returns:
            int: 사용자 개수
        """
        query = select(func.count(User.user_id))
        
        # 필터 적용
        conditions = []
        if user_type is not None:
            conditions.append(User.user_type == user_type)
        if is_active is not None:
            conditions.append(User.is_active == is_active)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        result = await self.db.execute(query)
        return result.scalar() or 0
