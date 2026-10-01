from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/thescout"
    model_weights_path: str = "app/models/weights/two_tower.pt"
    embedding_dim: int = 50
    top_k: int = 50
    # Categorical embedding table sizes for the club tower. Unknown values hash
    # into existing buckets so inference never crashes on unseen clubs/leagues.
    club_embed_buckets: int = 512
    geo_embed_buckets: int = 256  # shared table for country + league


settings = Settings()
