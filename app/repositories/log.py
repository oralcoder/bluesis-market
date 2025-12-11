"""
Log 도메인 Repository

검색 로그 데이터 액세스 레이어
"""

from datetime import date
from typing import Optional, List
from sqlalchemy import select, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from models.log import SearchLog


class LogRepository:
    """검색 로그 Repository 클래스"""
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Repository 초기화
        
        Args:
            db: 비동기 데이터베이스 세션
        """
        self.db = db
    
    async def create(self, log_data: dict) -> SearchLog:
        """
        검색 로그를 생성합니다
        
        Args:
            log_data: 검색 로그 데이터
            
        Returns:
            SearchLog: 생성된 검색 로그
        """
        log = SearchLog(**log_data)
        self.db.add(log)
        await self.db.commit()
        await self.db.refresh(log)
        return log
    
    async def get_by_id(self, log_id: int) -> Optional[SearchLog]:
        """
        ID로 검색 로그를 조회합니다
        
        Args:
            log_id: 로그 ID
            
        Returns:
            Optional[SearchLog]: 검색 로그 (없으면 None)
        """
        result = await self.db.execute(
            select(SearchLog).where(SearchLog.log_id == log_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        user_id: Optional[int] = None,
        search_date: Optional[date] = None,
        keyword: Optional[str] = None,
    ) -> List[SearchLog]:
        """
        검색 로그 목록을 조회합니다
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            user_id: 필터링할 사용자 ID
            search_date: 필터링할 검색일
            keyword: 필터링할 검색 키워드 (부분 일치)
            
        Returns:
            List[SearchLog]: 검색 로그 목록
        """
        query = select(SearchLog)
        
        # 필터 적용
        conditions = []
        if user_id is not None:
            conditions.append(SearchLog.user_id == user_id)
        if search_date is not None:
            conditions.append(SearchLog.search_date == search_date)
        if keyword is not None:
            conditions.append(SearchLog.search_keyword.ilike(f"%{keyword}%"))
        
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.order_by(desc(SearchLog.created_at)).offset(skip).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_by_user(self, user_id: int, limit: int = 50) -> List[SearchLog]:
        """
        특정 사용자의 최근 검색 로그를 조회합니다
        
        Args:
            user_id: 사용자 ID
            limit: 조회할 최대 개수
            
        Returns:
            List[SearchLog]: 검색 로그 목록
        """
        result = await self.db.execute(
            select(SearchLog)
            .where(SearchLog.user_id == user_id)
            .order_by(desc(SearchLog.created_at))
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def delete(self, log_id: int) -> bool:
        """
        검색 로그를 삭제합니다
        
        Args:
            log_id: 로그 ID
            
        Returns:
            bool: 삭제 성공 여부
        """
        log = await self.get_by_id(log_id)
        if log:
            await self.db.delete(log)
            await self.db.commit()
            return True
        return False