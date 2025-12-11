"""
Log 도메인 Service

검색 로그 비즈니스 로직 레이어
"""

from datetime import date
from typing import Optional, List
from fastapi import HTTPException, status

from repositories.log import LogRepository
from schemas.log import SearchLogCreate, SearchLogResponse, SearchLogUpdate


class LogService:
    """검색 로그 Service 클래스"""
    
    def __init__(self, repository: LogRepository) -> None:
        """
        Service 초기화
        
        Args:
            repository: 검색 로그 Repository
        """
        self.repository = repository
    
    async def create_search_log(self, log_create: SearchLogCreate) -> SearchLogResponse:
        """
        검색 로그를 생성합니다
        
        Args:
            log_create: 검색 로그 생성 데이터
            
        Returns:
            SearchLogResponse: 생성된 검색 로그
        """
        log_data = log_create.model_dump()
        log = await self.repository.create(log_data)
        return SearchLogResponse.model_validate(log)
    
    async def get_search_log(self, log_id: int) -> SearchLogResponse:
        """
        검색 로그를 조회합니다
        
        Args:
            log_id: 로그 ID
            
        Returns:
            SearchLogResponse: 검색 로그
            
        Raises:
            HTTPException: 검색 로그를 찾을 수 없는 경우
        """
        log = await self.repository.get_by_id(log_id)
        if not log:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"검색 로그를 찾을 수 없습니다 (log_id: {log_id})"
            )
        return SearchLogResponse.model_validate(log)
    
    async def get_search_logs(
        self,
        skip: int = 0,
        limit: int = 100,
        user_id: Optional[int] = None,
        search_date: Optional[date] = None,
        keyword: Optional[str] = None,
    ) -> List[SearchLogResponse]:
        """
        검색 로그 목록을 조회합니다
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            user_id: 필터링할 사용자 ID
            search_date: 필터링할 검색일
            keyword: 필터링할 검색 키워드
            
        Returns:
            List[SearchLogResponse]: 검색 로그 목록
        """
        logs = await self.repository.get_all(
            skip=skip,
            limit=limit,
            user_id=user_id,
            search_date=search_date,
            keyword=keyword,
        )
        return [SearchLogResponse.model_validate(log) for log in logs]
    
    async def get_user_search_history(self, user_id: int, limit: int = 50) -> List[SearchLogResponse]:
        """
        특정 사용자의 검색 히스토리를 조회합니다
        
        Args:
            user_id: 사용자 ID
            limit: 조회할 최대 개수
            
        Returns:
            List[SearchLogResponse]: 검색 로그 목록
        """
        logs = await self.repository.get_by_user(user_id, limit)
        return [SearchLogResponse.model_validate(log) for log in logs]
    
    async def delete_search_log(self, log_id: int) -> None:
        """
        검색 로그를 삭제합니다
        
        Args:
            log_id: 로그 ID
            
        Raises:
            HTTPException: 검색 로그를 찾을 수 없는 경우
        """
        success = await self.repository.delete(log_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"검색 로그를 찾을 수 없습니다 (log_id: {log_id})"
            )