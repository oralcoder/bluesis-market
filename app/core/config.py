"""
애플리케이션 설정 관리 모듈

환경 변수를 로드하고 애플리케이션 전역 설정을 관리합니다.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """
    애플리케이션 설정 클래스
    
    환경 변수에서 설정 값을 로드합니다.
    """
    
    # Database
    DATABASE_URL: str
    
    # Application
    APP_NAME: str = "급식 식재료 정보 서비스"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    설정 인스턴스를 반환합니다 (싱글톤 패턴)
    
    Returns:
        Settings: 애플리케이션 설정 인스턴스
    """
    return Settings()
