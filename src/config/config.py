from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    api_url: str
    model_name: str
    timeout: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
