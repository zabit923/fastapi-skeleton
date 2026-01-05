import os
from typing import Optional, Tuple
from pathlib import Path
from urllib.parse import quote_plus

import pytz
from pydantic import BaseModel, PostgresDsn, SecretStr, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from source.config.secure.jwt import load_rsa_public


class RunConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8088
    stack_name: str = "main"
    production: bool = False


class ProjectName(BaseModel):
    title: str = "skeleton"
    path: str = "/skeleton"


class DbSettings(BaseModel):
    url: str | PostgresDsn | None = None
    test_url: str | PostgresDsn | None = None
    echo: bool = False
    echo_pool: bool = False
    max_overflow: int = 50
    pool_size: int = 10
    naming_convention: dict[str, str] = {
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }

    @staticmethod
    def _read_secret_or_env(
        secret_name: str,
        env_var_name: str,
        default: str = "TEST",
    ) -> str:
        run_secret = Path("/run/secrets") / secret_name
        if run_secret.exists() and run_secret.is_file():
            return run_secret.read_text().strip()

        # fallback на переменную окружения, затем на default
        return os.getenv(env_var_name, default)

    @classmethod
    def create_url(
        cls,
        user_secret_name: str,
        password_secret_name: str,
        db_name: Optional[str] = None,
    ) -> str:
        db = db_name or os.getenv("POSTGRES_DB", "postgres")
        user = cls._read_secret_or_env(
            user_secret_name,
            "POSTGRES_USER",
            "postgres",
        )
        password = cls._read_secret_or_env(
            password_secret_name,
            "POSTGRES_PASSWORD",
            "",
        )
        host = os.getenv("POSTGRES_HOST", "localhost")
        port = os.getenv("POSTGRES_PORT", "5432")

        return (
            f"postgresql+asyncpg://{quote_plus(user)}:{quote_plus(password)}"
            f"@{host}:{port}/{db}"
        )

    @classmethod
    def create_test_url(
        cls,
        user_secret_name: str,
        password_secret_name: str,
    ) -> str:
        return cls.create_url(
            user_secret_name=user_secret_name,
            password_secret_name=password_secret_name,
            db_name="test_database",
        )

    def __init__(self, **kwargs):
        user_secret_name = os.getenv("PSQL_USER_SECRET_NAME", "")
        password_secret_name = os.getenv("PSQL_PASSWORD_SECRET_NAME", "")

        kwargs.setdefault(
            "url",
            type(self).create_url(
                user_secret_name=user_secret_name,
                password_secret_name=password_secret_name,
            ),
        )
        kwargs.setdefault(
            "test_url",
            type(self).create_test_url(
                user_secret_name=user_secret_name,
                password_secret_name=password_secret_name,
            ),
        )
        super().__init__(**kwargs)


class ApiV1Prefix(BaseModel):
    prefix: str = "/v1"
    auth: str = "/auth"
    users: str = "/users"


class ApiPrefix(BaseModel):
    prefix: str = "/api"
    admin_prefix: str = "/admin"
    v1: ApiV1Prefix = ApiV1Prefix()


class MediaTypesSettings(BaseModel):
    accessed: Tuple[str, ...] = (
        "image/jpeg",
        "image/png",
    )


class MiddlewareSettings(BaseModel):
    cors_origins: list[str] = [
        "http://localhost",
        "http://localhost:3000",
        "https://calories.mediann.dev",
    ]
    allow_methods: list[str] = ["GET", "POST", "OPTIONS"]
    allow_headers: list[str] = ["Authorization", "Content-Type"]


class JWTTokenSettings(BaseModel):
    lifetime_seconds: Optional[int] = 60480
    secret: str = "iYo1EElz-PIqG_Q9jgl7o_LiU63Hz9M2O1FoMkwzr4k="
    internal_secret: str = "iYo1EElz-PIqG_Q9jgl7o_LiU63Hz9M2O1FoMkwzr5k="
    reset_password_token_secret: str = "test_secret_token_reset_key"
    verification_token_secret: str = "test_secret_token_verify_key"
    len: int = 43

    @property
    def public_key(self) -> bytes:
        return load_rsa_public()


class S3ClientSettings(BaseModel):
    access_key: str = ""
    secret_key: str = ""
    bucket_name: str = ""
    url_prefix: str = ""
    endpoint_url: str = ""

    def __init__(self, **data: str) -> None:
        # Defaults
        default_access_key = os.getenv("AWS_ACCESS_KEY", "")
        default_secret_key = os.getenv("AWS_SECRET_KEY", "")

        # === Access Key ===
        access_key_secret_path = Path("/run/secrets/s3_access_key")
        if access_key_secret_path.exists():
            access_key = access_key_secret_path.read_text().strip()
        else:
            access_key = default_access_key

        # === Secret Key ===
        secret_key_secret_path = Path("/run/secrets/s3_secret_key")
        if secret_key_secret_path.exists():
            secret_key = secret_key_secret_path.read_text().strip()
        else:
            secret_key = default_secret_key

        data.setdefault("access_key", access_key)
        data.setdefault("secret_key", secret_key)

        super().__init__(**data)


class I18nSettings(BaseModel):
    locales_dir: Path = Path("source/translations")
    default_locale: str = "en"


class WorkerSettings(BaseModel):
    celery_broker_url: str
    celery_result_backend: str
    cache_redis_url: str
    result_ex_time: int = 1000

    def __init__(self, **data: str) -> None:
        # === Taskiq Redis ===
        default_taskiq_pass = "l0calpass!19203_"
        taskiq_secret_path = os.getenv("REDIS_SECRET_PATH", "redis_skeleton_password")
        taskiq_path = Path(f"/run/secrets/{taskiq_secret_path}")
        if taskiq_path.exists():
            taskiq_password = taskiq_path.read_text().strip()
        else:
            taskiq_password = os.getenv("REDIS_PASSWORD", default_taskiq_pass)

        redis_url = f"redis://:{taskiq_password}@redis_skeleton:6379/0"
        data.setdefault("celery_broker_url", redis_url)
        data.setdefault("celery_result_backend", redis_url)

        # === Cache Redis ===
        default_cache_pass = "l0calpass!19204_"
        cache_path = Path("/run/secrets/redis_cache_password")
        if cache_path.exists():
            cache_password = cache_path.read_text().strip()
        else:
            cache_password = os.getenv("CACHE_REDIS_PASSWORD", default_cache_pass)

        cache_url = f"redis://:{cache_password}@redis_cache:6380/0"
        data.setdefault("cache_redis_url", cache_url)

        super().__init__(**data)


class KafkaSettings(BaseModel):
    worker: str = "kafka:9092"
    client_id: str = "backend_skeleton"


class ElasticSettings(BaseModel):
    elastic_port: int = 9200
    elastic_host: str = "elasticsearch"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env.template", ".env"),
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="FASTAPI_CFG__",
        extra="ignore",
    )
    i18n: I18nSettings = I18nSettings()
    tz: pytz.tzinfo.BaseTzInfo = pytz.timezone("Europe/Moscow")
    run: RunConfig = RunConfig()
    media_types: MediaTypesSettings = MediaTypesSettings()
    aws: S3ClientSettings = S3ClientSettings()
    jwt_token: JWTTokenSettings = JWTTokenSettings()
    middleware: MiddlewareSettings = MiddlewareSettings()
    names: ProjectName = ProjectName()
    elastic: ElasticSettings = ElasticSettings()
    kafka: KafkaSettings = KafkaSettings()
    api: ApiPrefix = ApiPrefix()
    worker: WorkerSettings = Field(default_factory=WorkerSettings)
    db: DbSettings = DbSettings()


settings = Settings()
