# product Database Definition

## Table: categories
| Column | Type | Constraints | Default_value |Description |Index_type | 
| --- | --- | --- | --- | --- | --- |
| category_id | INTEGER | PRIMARY KEY | nan | 카테고리ID | PK |
| category_name | VARCHAR(100) | NOT NULL | nan | 카테고리명 | INDEX |
| created_at | TIMESTAMP | nan | NOW() | 생성일시 | nan |

## Table: product_images
| Column | Type | Constraints | Default_value |Description |Index_type | 
| --- | --- | --- | --- | --- | --- |
| image_id | INTEGER | PRIMARY KEY | nan | 이미지ID | PK |
| product_id | INTEGER | FOREIGN KEY(products) NOT NULL | nan | 상품ID | FK |
| image_url | VARCHAR(500) | NOT NULL | nan | 이미지URL | nan |
| display_order | INTEGER | nan | 0 | 표시순서 | nan |
| created_at | TIMESTAMP | nan | NOW() | 등록일시 | nan |

## Table: products
| Column | Type | Constraints | Default_value |Description |Index_type | 
| --- | --- | --- | --- | --- | --- |
| product_id | INTEGER | PRIMARY KEY | nan | 상품ID | PK |
| category_id | INTEGER | FOREIGN KEY(categories) NOT NULL | nan | 카테고리ID | FK |
| product_name | VARCHAR(200) | NOT NULL | nan | 상품명 | INDEX |
| sku | VARCHAR(100) | UNIQUE | nan | 상품코드 | UNIQUE |
| unit_price | NUMERIC(10 2) | NOT NULL CHECK >= 0 | nan | 단가 | nan |
| origin | VARCHAR(100) | nan | nan | 원산지 | nan |
| description | TEXT | nan | nan | 상품설명 | nan |
| is_active | BOOLEAN | nan | True | 판매여부 | INDEX |
| created_at | TIMESTAMP | nan | NOW() | 등록일시 | nan |
| updated_at | TIMESTAMP | nan | nan | 수정일시 | nan |

