# recipe Database Definition

## Table: recipe_images
| Column | Type | Constraints | Default_value |Description |Index_type | 
| --- | --- | --- | --- | --- | --- |
| image_id | INTEGER | PRIMARY KEY | nan | 이미지ID | PK |
| recipe_id | INTEGER | FOREIGN KEY(recipes) NOT NULL | nan | 레시피ID | FK |
| image_url | VARCHAR(500) | NOT NULL | nan | 이미지URL | nan |
| display_order | INTEGER | nan | 0 | 표시순서 | nan |
| created_at | TIMESTAMP | nan | NOW() | 등록일시 | nan |

## Table: recipe_ingredients
| Column | Type | Constraints | Default_value |Description |Index_type | 
| --- | --- | --- | --- | --- | --- |
| ingredient_id | INTEGER | PRIMARY KEY | nan | 재료ID | PK |
| recipe_id | INTEGER | FOREIGN KEY(recipes) NOT NULL | nan | 레시피ID | FK |
| product_id | INTEGER | FOREIGN KEY(products) NOT NULL | nan | 상품ID | FK |
| quantity | NUMERIC(10 2) | NOT NULL | nan | 필요수량 | nan |
| unit | VARCHAR(50) | nan | nan | 단위 | nan |
| is_optional | BOOLEAN | nan | 0 | 선택재료여부 | nan |

## Table: recipes
| Column | Type | Constraints | Default_value |Description |Index_type | 
| --- | --- | --- | --- | --- | --- |
| recipe_id | INTEGER | PRIMARY KEY | nan | 레시피ID | PK |
| recipe_name | VARCHAR(200) | NOT NULL | nan | 레시피명 | INDEX |
| recipe_description | TEXT | nan | nan | 레시피설명 | nan |
| cooking_time | INTEGER | nan | nan | 조리시간분 | nan |
| is_public | BOOLEAN | nan | True | 공개여부 | nan |
| created_at | TIMESTAMP | nan | NOW() | 등록일시 | nan |

