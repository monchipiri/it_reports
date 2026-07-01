from pydantic import Field
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    opmanager_api_key: str = Field(alias="OPMANAGER_API_KEY")
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_db: str = Field(alias="POSTGRES_DB")
    postgres_user: str = Field(alias="POSTGRES_USER")
    postgres_password: str = Field(alias="POSTGRES_PASSWORD")

    class Config:
        env_file = "./src/.env"
        extra = "ignore"


settings = Settings()
