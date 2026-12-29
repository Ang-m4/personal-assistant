import os
from zoneinfo import ZoneInfo

import boto3
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


def read_parameter(name: str) -> str:
    response = boto3.client("ssm").get_parameter(Name=name, WithDecryption=True)
    value: str = response["Parameter"]["Value"]
    return value


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", hide_input_in_errors=True)

    time_zone: ZoneInfo
    database_url: str
    api_key: SecretStr = Field(min_length=32)


def load_settings() -> Settings:
    parameter_name = os.environ.get("API_KEY_PARAMETER")
    if parameter_name is None:
        return Settings()
    return Settings(api_key=SecretStr(read_parameter(parameter_name)))


settings = load_settings()
