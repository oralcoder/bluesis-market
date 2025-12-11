"""
Order 도메인 Router

주문 관련 API 엔드포인트
"""

from datetime import date
from typing import Optional, List
from decimal import Decimal
from fastapi import APIRouter, Depends, Query, status, Path
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from repositories.order import OrderRepository, OrderItemRepository
from services.order import OrderService
from schemas.order import (
    OrderCreate,
    OrderUpdate,
    OrderResponse,
    OrderDetailResponse,
    OrderItemUpdate,
    OrderItemResponse,
)


router = APIRouter()


def get_order_service(db: AsyncSession = Depends(get_db)) -> OrderService:
    """
    OrderService 의존성 주입
    
    Args:
        db: 데이터베이스 세션
        
    Returns:
        OrderService: 주문 서비스 인스턴스
    """
    order_repository = OrderRepository(db)
    item_repository = OrderItemRepository(db)
    return OrderService(order_repository, item_repository)


@router.post(
    "",
    response_model=OrderDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="주문 생성",
    description="새로운 주문을 생성합니다",
)
async def create_order(
    order_create: OrderCreate,
    service: OrderService = Depends(get_order_service),
) -> OrderDetailResponse:
    """
    주문을 생성합니다
    
    Args:
        order_create: 주문 생성 데이터
        service: OrderService 인스턴스
        
    Returns:
        OrderDetailResponse: 생성된 주문
    """
    return await service.create_order(order_create)


@router.get(
    "",
    response_model=List[OrderResponse],
    summary="주문 목록 조회",
    description="주문 목록을 조회합니다",
)
async def get_orders(
    skip: int = Query(0, ge=0, description="건너뛸 개수"),
    limit: int = Query(100, ge=1, le=1000, description="조회할 최대 개수"),
    order_status: Optional[str] = Query(None, description="필터링할 주문 상태"),
    start_date: Optional[date] = Query(None, description="시작 날짜"),
    end_date: Optional[date] = Query(None, description="종료 날짜"),
    service: OrderService = Depends(get_order_service),
) -> List[OrderResponse]:
    """
    주문 목록을 조회합니다
    
    Args:
        skip: 건너뛸 개수
        limit: 조회할 최대 개수
        order_status: 필터링할 주문 상태
        start_date: 시작 날짜
        end_date: 종료 날짜
        service: OrderService 인스턴스
        
    Returns:
        List[OrderResponse]: 주문 목록
    """
    return await service.get_orders(
        skip=skip,
        limit=limit,
        order_status=order_status,
        start_date=start_date,
        end_date=end_date,
    )


@router.get(
    "/{order_id}",
    response_model=OrderDetailResponse,
    summary="주문 상세 조회",
    description="특정 주문의 상세 정보를 조회합니다",
)
async def get_order(
    order_id: int = Path(..., description="주문 ID"),
    service: OrderService = Depends(get_order_service),
) -> OrderDetailResponse:
    """
    주문 상세 정보를 조회합니다
    
    Args:
        order_id: 주문 ID
        service: OrderService 인스턴스
        
    Returns:
        OrderDetailResponse: 주문 상세 정보
    """
    return await service.get_order(order_id)


@router.patch(
    "/{order_id}",
    response_model=OrderDetailResponse,
    summary="주문 수정",
    description="주문 정보를 수정합니다",
)
async def update_order(
    order_id: int = Path(..., description="주문 ID"),
    order_update: OrderUpdate = ...,
    service: OrderService = Depends(get_order_service),
) -> OrderDetailResponse:
    """
    주문을 수정합니다
    
    Args:
        order_id: 주문 ID
        order_update: 수정할 데이터
        service: OrderService 인스턴스
        
    Returns:
        OrderDetailResponse: 수정된 주문
    """
    return await service.update_order(order_id, order_update)


@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="주문 삭제",
    description="주문을 삭제합니다",
)
async def delete_order(
    order_id: int = Path(..., description="주문 ID"),
    service: OrderService = Depends(get_order_service),
) -> None:
    """
    주문을 삭제합니다
    
    Args:
        order_id: 주문 ID
        service: OrderService 인스턴스
    """
    await service.delete_order(order_id)


@router.patch(
    "/items/{item_id}",
    response_model=OrderItemResponse,
    summary="주문 항목 수정",
    description="주문 항목을 수정합니다",
)
async def update_order_item(
    item_id: int = Path(..., description="주문 항목 ID"),
    item_update: OrderItemUpdate = ...,
    service: OrderService = Depends(get_order_service),
) -> OrderItemResponse:
    """
    주문 항목을 수정합니다
    
    Args:
        item_id: 주문 항목 ID
        item_update: 수정할 데이터
        service: OrderService 인스턴스
        
    Returns:
        OrderItemResponse: 수정된 주문 항목
    """
    return await service.update_order_item(item_id, item_update)


@router.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="주문 항목 삭제",
    description="주문 항목을 삭제합니다",
)
async def delete_order_item(
    item_id: int = Path(..., description="주문 항목 ID"),
    service: OrderService = Depends(get_order_service),
) -> None:
    """
    주문 항목을 삭제합니다
    
    Args:
        item_id: 주문 항목 ID
        service: OrderService 인스턴스
    """
    await service.delete_order_item(item_id)


@router.get(
    "/sales/total",
    response_model=dict,
    summary="총 매출 조회",
    description="특정 기간의 총 매출을 조회합니다",
)
async def get_total_sales(
    start_date: date = Query(..., description="시작 날짜"),
    end_date: date = Query(..., description="종료 날짜"),
    service: OrderService = Depends(get_order_service),
) -> dict:
    """
    특정 기간의 총 매출을 조회합니다
    
    Args:
        start_date: 시작 날짜
        end_date: 종료 날짜
        service: OrderService 인스턴스
        
    Returns:
        dict: 총 매출 정보
    """
    total_sales = await service.get_total_sales(start_date, end_date)
    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_sales": total_sales,
    }
