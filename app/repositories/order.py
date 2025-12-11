"""
Order 도메인 Repository

주문 및 주문 항목 데이터 액세스 레이어
"""

from datetime import date
from typing import Optional, List
from decimal import Decimal
from sqlalchemy import select, and_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from models.order import Order, OrderItem


class OrderRepository:
    """주문 Repository 클래스"""
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Repository 초기화
        
        Args:
            db: 비동기 데이터베이스 세션
        """
        self.db = db
    
    async def create(self, order_data: dict, items_data: List[dict]) -> Order:
        """
        주문 및 주문 항목을 생성합니다
        
        Args:
            order_data: 주문 데이터
            items_data: 주문 항목 데이터 목록
            
        Returns:
            Order: 생성된 주문
        """
        # 주문 생성
        order = Order(**order_data)
        self.db.add(order)
        await self.db.flush()
        
        # 주문 항목 생성
        for item_data in items_data:
            item = OrderItem(order_id=order.order_id, **item_data)
            self.db.add(item)
        
        await self.db.commit()
        await self.db.refresh(order)
        
        # relationship 로드
        result = await self.db.execute(
            select(Order)
            .options(selectinload(Order.order_items))
            .where(Order.order_id == order.order_id)
        )
        return result.scalar_one()
    
    async def get_by_id(self, order_id: int) -> Optional[Order]:
        """
        ID로 주문을 조회합니다 (주문 항목 포함)
        
        Args:
            order_id: 주문 ID
            
        Returns:
            Optional[Order]: 주문 (없으면 None)
        """
        result = await self.db.execute(
            select(Order)
            .options(selectinload(Order.order_items))
            .where(Order.order_id == order_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        order_status: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[Order]:
        """
        주문 목록을 조회합니다
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            order_status: 필터링할 주문 상태
            start_date: 시작 날짜
            end_date: 종료 날짜
            
        Returns:
            List[Order]: 주문 목록
        """
        query = select(Order).options(selectinload(Order.order_items))
        
        # 필터 적용
        conditions = []
        if order_status is not None:
            conditions.append(Order.order_status == order_status)
        if start_date is not None:
            conditions.append(Order.order_date >= start_date)
        if end_date is not None:
            conditions.append(Order.order_date <= end_date)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.order_by(desc(Order.created_at)).offset(skip).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def update(self, order_id: int, update_data: dict) -> Optional[Order]:
        """
        주문을 수정합니다
        
        Args:
            order_id: 주문 ID
            update_data: 수정할 데이터
            
        Returns:
            Optional[Order]: 수정된 주문 (없으면 None)
        """
        order = await self.get_by_id(order_id)
        if not order:
            return None
        
        for key, value in update_data.items():
            if value is not None:
                setattr(order, key, value)
        
        await self.db.commit()
        await self.db.refresh(order)
        
        # relationship 로드
        result = await self.db.execute(
            select(Order)
            .options(selectinload(Order.order_items))
            .where(Order.order_id == order.order_id)
        )
        return result.scalar_one()
    
    async def delete(self, order_id: int) -> bool:
        """
        주문을 삭제합니다 (주문 항목도 함께 삭제됨)
        
        Args:
            order_id: 주문 ID
            
        Returns:
            bool: 삭제 성공 여부
        """
        order = await self.get_by_id(order_id)
        if order:
            await self.db.delete(order)
            await self.db.commit()
            return True
        return False
    
    async def get_total_amount_by_date_range(
        self,
        start_date: date,
        end_date: date,
    ) -> Decimal:
        """
        특정 기간의 총 주문 금액을 조회합니다
        
        Args:
            start_date: 시작 날짜
            end_date: 종료 날짜
            
        Returns:
            Decimal: 총 주문 금액
        """
        result = await self.db.execute(
            select(func.sum(Order.total_amount))
            .where(and_(
                Order.order_date >= start_date,
                Order.order_date <= end_date
            ))
        )
        total = result.scalar()
        return total if total is not None else Decimal("0.00")


class OrderItemRepository:
    """주문 항목 Repository 클래스"""
    
    def __init__(self, db: AsyncSession) -> None:
        """
        Repository 초기화
        
        Args:
            db: 비동기 데이터베이스 세션
        """
        self.db = db
    
    async def get_by_id(self, item_id: int) -> Optional[OrderItem]:
        """
        ID로 주문 항목을 조회합니다
        
        Args:
            item_id: 주문 항목 ID
            
        Returns:
            Optional[OrderItem]: 주문 항목 (없으면 None)
        """
        result = await self.db.execute(
            select(OrderItem).where(OrderItem.item_id == item_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_order_id(self, order_id: int) -> List[OrderItem]:
        """
        주문 ID로 주문 항목 목록을 조회합니다
        
        Args:
            order_id: 주문 ID
            
        Returns:
            List[OrderItem]: 주문 항목 목록
        """
        result = await self.db.execute(
            select(OrderItem).where(OrderItem.order_id == order_id)
        )
        return list(result.scalars().all())
    
    async def update(self, item_id: int, update_data: dict) -> Optional[OrderItem]:
        """
        주문 항목을 수정합니다
        
        Args:
            item_id: 주문 항목 ID
            update_data: 수정할 데이터
            
        Returns:
            Optional[OrderItem]: 수정된 주문 항목 (없으면 None)
        """
        item = await self.get_by_id(item_id)
        if not item:
            return None
        
        for key, value in update_data.items():
            if value is not None:
                setattr(item, key, value)
        
        # 소계 재계산
        item.subtotal = item.quantity * item.unit_price
        
        await self.db.commit()
        await self.db.refresh(item)
        return item
    
    async def delete(self, item_id: int) -> bool:
        """
        주문 항목을 삭제합니다
        
        Args:
            item_id: 주문 항목 ID
            
        Returns:
            bool: 삭제 성공 여부
        """
        item = await self.get_by_id(item_id)
        if item:
            await self.db.delete(item)
            await self.db.commit()
            return True
        return False
