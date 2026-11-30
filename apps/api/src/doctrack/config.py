from typing import Annotated, Self
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    debug: bool = False
    database_url: str = "postgresql+asyncpg://doctrack:doctrack@localhost:5432/doctrack"
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_ttl_minutes: int = 720
    refresh_token_ttl_days: int = 7
    # NoDecode: read as a raw string and split on commas, so .env can be
    # `CORS_ORIGINS=http://a,http://b` instead of requiring JSON.
    cors_origins: Annotated[list[str], NoDecode] = ["http://localhost:5174"]

    @field_validator("database_url")
    @classmethod
    def _asyncpg_url(cls, value: str) -> str:
        return to_asyncpg_url(value)

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_cors_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    # Behind a reverse proxy (Render): take the client IP from X-Forwarded-For.
    behind_proxy: bool = False
    # Auth rate limiting (login / sign-up / invite check / password change).
    rate_limit_enabled: bool = True

    # Admin account seeded on startup (idempotent). Override via env in production.
    admin_email: str = "jbarretolarrosa@gmail.com"
    admin_password: str = "123456789"
    admin_full_name: str = "Jorge Barreto"

    # Cloudinary storage. Required for the Library feature uploads/downloads.
    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""
    # Seconds a signed download URL stays valid.
    download_url_ttl_seconds: int = 300

    @model_validator(mode="after")
    def _no_dev_defaults_in_production(self) -> Self:
        if self.app_env != "production":
            return self
        unsafe = [
            name
            for name, dev_value in _DEV_DEFAULTS.items()
            if getattr(self, name) == dev_value
        ]
        if unsafe:
            raise ValueError(f"Set real values in production for: {', '.join(unsafe)}")
        return self


# Hosted Postgres hands out libpq URLs; asyncpg needs its own scheme and options.
_LIBPQ_ONLY_PARAMS = {"channel_binding"}


def to_asyncpg_url(url: str) -> str:
    """postgres(ql)://…?sslmode=require → postgresql+asyncpg://…?ssl=require."""
    parts = urlsplit(url)
    if parts.scheme not in ("postgres", "postgresql"):
        return url
    query = [
        ("ssl" if key == "sslmode" else key, value)
        for key, value in parse_qsl(parts.query)
        if key not in _LIBPQ_ONLY_PARAMS
    ]
    return urlunsplit(parts._replace(scheme="postgresql+asyncpg", query=urlencode(query)))


_DEV_DEFAULTS = {
    "jwt_secret": Settings.model_fields["jwt_secret"].default,
    "admin_password": Settings.model_fields["admin_password"].default,
}

settings = Settings()
