from pydantic_settings import BaseSettings
from typing import Dict, List, Type
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Settings(BaseSettings):
    DEBUG: bool = False
    PRODUCTION: bool = False
    CONFIG_NAME: str = "base"
    

class ProductionConfig(Settings):
    # MISC. VARS

    DEBUG: bool = os.getenv("DEBUG")
    SECRET_KEY: str = os.getenv("SECRET_KEY")
    PRODUCTION: bool = os.getenv("PRODUCTION")
    CONFIG_NAME: str = os.getenv("CONFIG_NAME")
    ALLOWED_ORIGINS:List[str] = os.getenv("ALLOWED_ORIGINS")

    # DATABASE VARS

    POOL_SIZE:int = os.getenv("POOL_SIZE")
    DB_MAX_OVERFLOW:int = os.getenv("DB_MAX_OVERFLOW",60)
    DATABASE_CREDS: Dict[str,Dict[str,str]] = os.getenv("DATABASE_CREDS")

    # REDIS VARS

    REDIS_HOSTS:List[str] = os.getenv("REDIS_HOSTS")
    REDIS_KEY_PREFIX:str = os.getenv("REDIS_KEY_PREFIX")
    REDIS_HEADER_KEY:str = os.getenv("REDIS_HEADER_KEY")

    REDIS_CACHE_HOST:str = os.getenv("REDIS_CACHE_HOST")
    REDIS_CACHE_PORT:str|int = os.getenv("REDIS_CACHE_PORT")
    REDIS_CACHE_PASSWORD:str = os.getenv("REDIS_CACHE_PASSWORD")
    REDIS_CACHE_AGE_SEC:int = os.getenv("REDIS_CACHE_AGE_SEC",86400)

    # SESSION AND COOKIES RELATED VARS

    SESSION_COOKIE_NAME:str = os.getenv("SESSION_COOKIE_NAME")

    # API KEYS AND OTHER SECRETS

    ANTHROPIC_API_KEY:str = os.getenv("ANTHROPIC_API_KEY")

    GARMIN_BASE_URL: str = "https://apis.garmin.com"
    GARMIN_WELLNESS_BASE_URL: str = "wellness-api/rest"
    GARMIN_CLIENT_ID:str = os.getenv("GARMIN_CLIENT_ID")
    GARMIN_CLIENT_SECRET:str = os.getenv("GARMIN_CLIENT_SECRET")
    GARMIN_OAUTH_BASE_URL: str = "https://connectapi.garmin.com/oauth-service"


EXPORT_CONFIGS: List[Type[Settings]] = [
    ProductionConfig,
]

config_by_name = {cfg().CONFIG_NAME: cfg() for cfg in EXPORT_CONFIGS}


def get_config(config):
    return config_by_name[config]


conf = get_config(os.getenv("CONFIG_NAME"))
