# order Database Definition

## Table: order_items
| Column | Type | Constraints | Default_value |Description |Index_type | 
| --- | --- | --- | --- | --- | --- |
| item_id | INTEGER | PRIMARY KEY | nan | 주문항목ID | PK |
| order_id | INTEGER | FOREIGN KEY(orders) NOT NULL | nan | 주문ID | FK |
| product_id | INTEGER | FOREIGN KEY(products) NOT NULL | nan | 상품ID | FK |
| quantity | INTEGER | NOT NULL CHECK > 0 | nan | 수량 | nan |
| unit_price | NUMERIC(10 2) | NOT NULL | nan | 단가 | nan |
| subtotal | NUMERIC(12 2) | NOT NULL | nan | 소계 | nan |

## Table: orders
| Column | Type | Constraints | Default_value |Description |Index_type | 
| --- | --- | --- | --- | --- | --- |
| order_id | INTEGER | PRIMARY KEY | nan | 주문ID | PK |
| order_date | DATE | NOT NULL | nan | 주문일 | INDEX |
| order_status | VARCHAR(20) | NOT NULL | nan | 주문상태 | INDEX |
| total_amount | NUMERIC(12 2) | NOT NULL | nan | 총금액 | nan |
| created_at | TIMESTAMP | nan | NOW() | 생성일시 | nan |

