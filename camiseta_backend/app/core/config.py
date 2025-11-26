from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Classe de configuração da aplicação.

    Ela lê variáveis de ambiente (por exemplo, a partir de um arquivo .env)
    e deixa tudo disponível como atributos em um único lugar: `settings`.
    """

    # Configurações gerais da aplicação
    APP_NAME: str = "Camiseta Bot API"
    ENV: str = "development"
    DEBUG: bool = True

    # Banco de dados 
    DATABASE_URL: str = "sqlite:///./camiseta_bot.db"

    # Chave da API da Gemini 
    GEMINI_API_KEY: str | None = None

    # Configuração do pydantic-settings
    model_config = SettingsConfigDict(
        env_file=".env",            # Arquivo padrão com as variáveis de ambiente
        env_file_encoding="utf-8",  # Encoding do arquivo .env
        extra="ignore",             # Ignora variáveis extras que não estiverem aqui
    )


# Instância única de Settings que será usada no projeto inteiro
settings = Settings()
