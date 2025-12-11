# GitHub Copilot Instructions - 급식 식재료 정보 서비스

## 1. 프로젝트 컨텍스트
### 시스템 도메인
  - 본 시스템은 급식 식재료 정보 서비스 플랫폼임
  - 급식 납품 업체와 학교 영양 교사(영양사)를 연결하여, 식재료 정보의 불균형을 해소하고 효율적인 식단 구성을 돕는 것을 목표로 함

### 주요 사용자
- **납품 업체**: 식재료 상품 등록, 레시피 공유, 프로모션 관리
- **영양 교사**: 식재료 검색, 레시피 조회, 식단 구성

### 데이터베이스 명세서 경로
- 경로: `/docs/database/[domain].md`

---

## 2. Tech Stack
### Backend
- **Language**: Python 3.11+
- **Framework**: FastAPI 0.110+ (Pydantic v2 필수)
- **ASGI Server**: Uvicorn

### Database
- **RDMBS**: PostgreSQL 16
- **Docker Image**: `ankane/pgvector:lastest`
- **ORM**: SQLAlchemy 2.0+ (async 지원)
- **driver**: asyncpg
- **Database Name**: bluesis market

### Development Environment
- **Editor**: Visual Studio Code
- **Containerization**: Docker & Docker Compose
- **AI Assistant**: GitHub Copilot

### FastAPI Project Structure
- `bluesis-market/app`

---

## 3. Coding Principles
### Type Hinting
  **모든 함수에 타입 힌트를 엄격하게 적용**
  - e.g., ```python def get_user_by_id(user_id: int) -> User:```

### Naming Conventions
  - Files & Directories: snake_case (e.g., `user_auth.py`)
  - Variables & Functions: snake_case (e.g., `get_user_by_id`)
  - Classes: PascalCase (e.g., `UserService`)
  - Constants: UPPER_SNAKE_CASE (e.g., `MAX_COUNT`)
  - Table Names: Plural, snake_case (e.g., `master_inspection_items`)
  - Model Classes: Singular, PascaCase (e.g., MasterInspectionItem)
  - Columns: snake_case (e.g., lower_limit)
  - Foreign Keys: target_table_singular_id (e.g., `product_id`, `operation_id`)
  - APi Endpoints: kebab-case (e.g., `GET /order-items`)
  - Pydantic Schemas
	  - ModelName + Action/Type 형식으로 작성
	  - Create: `UserCreate` (Request Body for creating)
	  - Update: `UserUpdate` (Request Body for updating)
	  - Response: `UserResponse` (Response Data)
	  - Internal: `UserInDB` (Internal Logic)

## 4. Architecture: Layered Architecture
### Presentation Layer (`routers/`)
**역할**:
  - API 엔드포인트 정의 및 HTTP 요청/응답 처리, `Service` 호출

**규칙**:
  - Service 호출만 가능
  - Repository나 Model에 직접 접근 금지
  - 비즈니스 로직 포함 금지
  - 데이터 검증은 Pydantic Schema에서 처리

**데이터**:
  - Pydantic Schema (DTO)를 입출력으로 사용

### Business Layer (`services/`)
**역할**: 
  - 애플리케이션의 핵심 비즈니스 로직 수행

**규칙**:
  - Repository를 호출하여 데이터 접근
  - ORM Model을 Pydantic Schema로 변환(Mapping)하여 Router에 반환
  - 복잡한 비즈니스 로직 처리 (검증, 계산, 조합 등)

**데이터**: 
  - `ORM Model`과 `Pydantic Schema` 간 변환

### Data Access Layer (`repositories/`)
**역할**:
 - 데이터베이스와의 직접적인 통신(CRUD) 담당
**규칙**: 
  - 비즈니스 로직을 포함하지 말것
  - CRUD 쿼리만 작성
  - SQLAlchemy ORM을 통한 데이터베이스 접근
**데이터**:
  - SQLAlchemy ORM Model 사용

### Data Definitions (`schemas/`, `models/`)
  - `schemas`: Pydantic Models (Request/Response DTO)
  - `models`: SQLAlchemy Models (DB Entity)
  
### 기타 (`core`)
  - 데이터베이스 연결(database.py)
  - 설정 관리(config.py)
  - FastAPI 서버의 루트 디렉토리는 app 폴더 내부임(import 시 주의, app.core X, core O)

---

## 5. Dependency Injection
  - Service와 Repository는 클래스로 정의
  - FastAPI의 `Depends`를 통해 의존성 주입

---

## 6. 비동기 처리 원칙
  - 모든 DB 접근은 async/await 사용
  - Repository와 Service 레이어는 비동기 메서드로 구현

---

## 7. Communication
- 서론 없이 코드와 핵심 설명만 간결하게 답변할 것

---

## 8. 금지 사항
- 동기 DB 접근
  ```python
  def get_products(db: Session):
    return db.query(Product).all()  # X
  ```
- Router에서 Repository 직접 호출
  ```python
  @router.get("/products")
  def get_products(db: Session = Depends(get_db)):
    products = db.query(Product).all()  # X
    return products
  ```
- Pydantic Schema 없이 원시 데이터 반환
  ```python
  @router.get("/products")
  def get_products(service: ProductService = Depends()):
    products = service.get_all_products()
    return [product.__dict__ for product in products]  # X
  ```
- print() 디버깅 사용
  ```python
  def get_user(user_id: int):
    user = user_repository.get_by_id(user_id)
    print(user)  # X
    return user
  ```
- 하드코딩된 credentials
  ```python
  DATABASE_URL = "postgresql+asyncpg://user:password@localhost/dbname"  # X
  ``` 
- global 변수
  ```python
  product_cache = [] # X
  ```
- import * 사용
  ```python
  from models import *  # X
  ```

---

## 9. Docstring Rules
**스타일**: 
  - Google 스타일 기반
  - 한국어로 작성

**필수 포함**: 
  - 함수/클래스 목적
  - Args
  - Returns
  - Raises(예외 발생 시)