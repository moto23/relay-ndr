from typing import Annotated

from pydantic import Field, SecretStr, StringConstraints
from pydantic_settings import BaseSettings, SettingsConfigDict

NonEmptyString = Annotated[str, StringConstraints(min_length=1)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="RELAY_",
        env_file=".env",
        extra="ignore",
        hide_input_in_errors=True,
    )

    db_host: NonEmptyString = "127.0.0.1"
    db_port: int = Field(default=5432, ge=1, le=65535)
    db_name: NonEmptyString = "relay_ndr"
    db_user: NonEmptyString = "relay_ndr"
    db_password: SecretStr = Field(min_length=1)
