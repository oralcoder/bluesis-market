"""
Order 도메인 Service

주문 비즈니스 로직 레이어
"""

from datetime import date
from typing import Optional, List
from decimal import Decimal
from fastapi import HTTPException, status

from repositories.order import OrderRepository, OrderItemRepository
from schemas.order import (
    OrderCreate,
    OrderUpdate,
    OrderResponse,
    OrderDetailResponse,
    OrderItemUpdate,
    OrderItemResponse,
)


class OrderService:
    """주문 Service 클래스"""
    
    def __init__(
        self,
        order_repository: OrderRepository,
        item_repository: OrderItemRepository,
    ) -> None:
        """
        Service 초기화
        
        Args:
            order_repository: 주문 Repository
            item_repository: 주문 항목 Repository
        """
        self.order_repository = order_repository
        self.item_repository = item_repository
    
    async def create_order(self, order_create: OrderCreate) -> OrderDetailResponse:
        """
        주문을 생성합니다
        
        Args:
            order_create: 주문 생성 데이터
            
        Returns:
            OrderDetailResponse: 생성된 주문 (항목 포함)
        """
        # 주문 항목별 소계 계산 및 총액 계산
        total_amount = Decimal("0.00")
        items_data = []
        
        for item in order_create.items:
            subtotal = item.quantity * item.unit_price
            total_amount += subtotal
            
            items_data.append({
                "product_id": item.product_id,
                "quantity": item.quantity,
                "unit_price": item.unit_price,
                "subtotal": subtotal,
            })
        
        # 주문 데이터
        order_data = {
            "order_date": order_create.order_date,
            "order_status": order_create.order_status,
            "total_amount": total_amount,
        }
        
        # 주문 생성
        order = await self.order_repository.create(order_data, items_data)
        return OrderDetailResponse.model_validate(order)
    
    async def get_order(self, order_id: int) -> OrderDetailResponse:
        """
        주문을 조회합니다
        
        Args:
            order_id: 주문 ID
            
        Returns:
            OrderDetailResponse: 주문 (항목 포함)
            
        Raises:
            HTTPException: 주문을 찾을 수 없는 경우
        """
        order = await self.order_repository.get_by_id(order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"주문을 찾을 수 없습니다 (order_id: {order_id})"
            )
        return OrderDetailResponse.model_validate(order)
    
    async def get_orders(
        self,
        skip: int = 0,
        limit: int = 100,
        order_status: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[OrderResponse]:
        """
        주문 목록을 조회합니다
        
        Args:
            skip: 건너뛸 개수
            limit: 조회할 최대 개수
            order_status: 필터링할 주문 상태
            start_date: 시작 날짜
            end_date: 종료 날짜
            
        Returns:
            List[OrderResponse]: 주문 목록
        """
        orders = await self.order_repository.get_all(
            skip=skip,
            limit=limit,
            order_status=order_status,
            start_date=start_date,
            end_date=end_date,
        )
        return [OrderResponse.model_validate(order) for order in orders]
    
    async def update_order(self, order_id: int, order_update: OrderUpdate) -> OrderDetailResponse:
        """
        주문을 수정합니다
        
        Args:
            order_id: 주문 ID
            order_update: 수정할 데이터
            
        Returns:
            OrderDetailResponse: 수정된 주문
            
        Raises:
            HTTPException: 주문을 찾을 수 없는 경우
        """
        update_data = order_update.model_dump(exclude_unset=True)
        order = await self.order_repository.update(order_id, update_data)
        
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"주문을 찾을 수 없습니다 (order_id: {order_id})"
            )
        
        return OrderDetailResponse.model_validate(order)
    
    async def delete_order(self, order_id: int) -> None:
        """
        주문을 삭제합니다
        
        Args:
            order_id: 주문 ID
            
        Raises:
            HTTPException: 주문을 찾을 수 없는 경우
        """
        success = await self.order_repository.delete(order_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"주문을 찾을 수 없습니다 (order_id: {order_id})"
            )
    
    async def update_order_item(
        self,
        item_id: int,
        item_update: OrderItemUpdate,
    ) -> OrderItemResponse:
        """
        주문 항목을 수정합니다
        
        Args:
            item_id: 주문 항목 ID
            item_update: 수정할 데이터
            
        Returns:
            OrderItemResponse: 수정된 주문 항목
            
        Raises:
            HTTPException: 주문 항목을 찾을 수 없는 경우
        """
        update_data = item_update.model_dump(exclude_unset=True)
        item = await self.item_repository.update(item_id, update_data)
        
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"주문 항목을 찾을 수 없습니다 (item_id: {item_id})"
            )
        
        # 주문 총액 재계산
        await self._recalculate_order_total(item.order_id)
        
        return OrderItemResponse.model_validate(item)
    
    async def delete_order_item(self, item_id: int) -> None:
        """
        주문 항목을 삭제합니다
        
        Args:
            item_id: 주문 항목 ID
            
        Raises:
            HTTPException: 주문 항목을 찾을 수 없는 경우
        """
        # 항목 조회하여 order_id 확보
        item = await self.item_repository.get_by_id(item_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"주문 항목을 찾을 수 없습니다 (item_id: {item_id})"
            )
        
        order_id = item.order_id
        
        # 항목 삭제
        success = await self.item_repository.delete(item_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"주문 항목을 찾을 수 없습니다 (item_id: {item_id})"
            )
        
        # 주문 총액 재계산
        await self._recalculate_order_total(order_id)
    
    async def get_total_sales(
        self,
        start_date: date,
        end_date: date,
    ) -> Decimal:
        """
        특정 기간의 총 매출을 조회합니다
        
        Args:
            start_date: 시작 날짜
            end_date: 종료 날짜
            
        Returns:
            Decimal: 총 매출
        """
        return await self.order_repository.get_total_amount_by_date_range(
            start_date,
            end_date,
        )
    
    async def _recalculate_order_total(self, order_id: int) -> None:
        """
        주문 총액을 재계산합니다 (내부 메서드)
        
        Args:
            order_id: 주문 ID
        """
        items = await self.item_repository.get_by_order_id(order_id)
        total_amount = sum(item.subtotal for item in items)
        
        await self.order_repository.update(
            order_id,
            {"total_amount": total_amount}
        )
