from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://coach:coach@localhost:5433/coach"
    demo_player_id: str = "00000000-0000-0000-0000-000000000001"

    # Chat/tool-calling backend (LLM Provider Port .generate()) — Akash's
    # OpenAI-compatible inference API.
    akash_api_key: str = ""
    akash_api_base: str = "https://api.akashml.com/v1"
    akash_model: str = "meta-llama/Llama-3.3-70B-Instruct"

    # Embedding backend (LLM Provider Port .embed()) — Akash has no
    # embeddings endpoint, so this goes to Nebius's OpenAI-compatible API.
    nebius_api_key: str = ""
    nebius_api_base: str = "https://api.tokenfactory.nebius.com/v1/"
    nebius_embedding_model: str = "Qwen/Qwen3-Embedding-8B"

    # Kept for a future/optional swap back to OpenAI proper — unused unless
    # explicitly wired in.
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"

    nexla_api_key: str = ""
    nexla_base_url: str = ""

    # Only needed if client.fetch() (paid capability calls) is ever wired in —
    # ZeroClient.search(), used today in app/integrations/zero_search.py,
    # needs no credentials at all.
    zero_private_key: str = ""

    use_rule_based_normalizer: bool = False


settings = Settings()
