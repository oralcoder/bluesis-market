# user Database Definition

## Table: users
| Column | Type | Constraints | Default_value |Description |Index_type | 
| --- | --- | --- | --- | --- | --- |
| user_id | INTEGER | PRIMARY KEY | nan | 사용자ID | PK |
| email | VARCHAR(255) | UNIQUE NOT NULL | nan | 이메일 | UNIQUE |
| username | VARCHAR(100) | NOT NULL | nan | 사용자명 | nan |
| password_hash | VARCHAR(255) | NOT NULL | nan | 비밀번호해시 | nan |
| user_type | VARCHAR(20) | NOT NULL CHECK IN ('supplier' 'teacher' 'admin') | nan | 사용자유형 | INDEX |
| is_active | BOOLEAN | nan | True | 활성화여부 | nan |
| created_at | TIMESTAMP | nan | NOW() | 생성일시 | nan |

