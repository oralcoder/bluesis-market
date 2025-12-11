# log Database Definition

## Table: search_logs
| Column | Type | Constraints | Default_value |Description |Index_type | 
| --- | --- | --- | --- | --- | --- |
| log_id | INTEGER | PRIMARY KEY | nan | 로그ID | PK |
| user_id | INTEGER | FOREIGN KEY(users) | nan | 사용자ID | FK |
| search_keyword | VARCHAR(200) | NOT NULL | nan | 검색키워드 | INDEX |
| search_type | VARCHAR(50) | nan | nan | 검색유형 | nan |
| result_count | INTEGER | nan | 0 | 결과수 | nan |
| search_date | DATE | NOT NULL | nan | 검색일 | INDEX |
| created_at | TIMESTAMP | nan | NOW() | 생성일시 | nan |

