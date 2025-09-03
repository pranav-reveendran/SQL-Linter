"""Configuration management for SQL Linter."""

from typing import Dict, Any, Optional
from pathlib import Path
import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AIConfig(BaseSettings):
    """AI/ML configuration."""

    provider: str = Field(default="openai", description="AI provider (openai, anthropic)")
    model: str = Field(default="gpt-4-turbo-preview", description="Model name")
    api_key: Optional[str] = Field(default=None, description="API key for AI provider")
    max_tokens: int = Field(default=500, description="Max tokens for responses")
    temperature: float = Field(default=0.3, description="Temperature for generation")
    enabled: bool = Field(default=True, description="Enable AI suggestions")
    cache_enabled: bool = Field(default=True, description="Enable response caching")
    cache_ttl: int = Field(default=3600, description="Cache TTL in seconds")

    model_config = SettingsConfigDict(env_prefix="SQL_LINTER_AI_")


class LinterConfig(BaseSettings):
    """Main linter configuration."""

    dialect: str = Field(default="generic", description="Default SQL dialect")
    max_query_length: int = Field(default=50000, description="Max query length to lint")
    fail_on_error: bool = Field(default=False, description="Exit with error code on issues")
    show_sql_snippet: bool = Field(default=True, description="Include SQL snippets in output")
    context_lines: int = Field(default=2, description="Lines of context around issues")

    model_config = SettingsConfigDict(env_prefix="SQL_LINTER_")


class APIConfig(BaseSettings):
    """API server configuration."""

    host: str = Field(default="0.0.0.0", description="API host")
    port: int = Field(default=8000, description="API port")
    reload: bool = Field(default=False, description="Auto-reload on code changes")
    workers: int = Field(default=4, description="Number of worker processes")
    log_level: str = Field(default="info", description="Logging level")
    enable_cors: bool = Field(default=True, description="Enable CORS")
    rate_limit: int = Field(default=100, description="Requests per minute per IP")

    model_config = SettingsConfigDict(env_prefix="SQL_LINTER_API_")


class CacheConfig(BaseSettings):
    """Caching configuration."""

    enabled: bool = Field(default=True, description="Enable caching")
    backend: str = Field(default="redis", description="Cache backend (redis, memory)")
    redis_url: str = Field(default="redis://localhost:6379/0", description="Redis URL")
    ttl: int = Field(default=3600, description="Default TTL in seconds")

    model_config = SettingsConfigDict(env_prefix="SQL_LINTER_CACHE_")


class Config(BaseSettings):
    """Main configuration container."""

    ai: AIConfig = Field(default_factory=AIConfig)
    linter: LinterConfig = Field(default_factory=LinterConfig)
    api: APIConfig = Field(default_factory=APIConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)

    rules: Dict[str, Any] = Field(
        default_factory=dict, description="Rule-specific configurations"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @classmethod
    def from_file(cls, path: Path) -> "Config":
        """Load configuration from a YAML file."""
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        return cls(**data)

    def to_file(self, path: Path) -> None:
        """Save configuration to a YAML file."""
        with open(path, "w") as f:
            yaml.dump(self.model_dump(), f, default_flow_style=False)


# Default configuration instance
default_config = Config()
