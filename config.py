import os
from dataclasses import dataclass
from dotenv import load_dotenv
from services.errors import ConfigurationError, CredentialError

SUPPORTED_PROVIDERS = {"google_genai": "GOOGLE_API_KEY"}


@dataclass(frozen=True)
class AppConfig:
    model: str
    provider: str
    credential_name: str
    temperature: float = 0.2
    max_tokens: int = 800
    timeout_seconds: float = 30.0


def load_config() -> AppConfig:
    """Carrega e valida a configuração sem exibir valores sensíveis."""
    load_dotenv()

    model = os.getenv("MODEL", "").strip()
    provider = os.getenv("PROVIDER", "").strip()
    credential_name = _credential_name(provider)

    if not model or not provider:
        raise ConfigurationError(
            "A configuração do modelo está incompleta. Confira MODEL e PROVIDER no arquivo .env."
        )

    if provider not in SUPPORTED_PROVIDERS:
        raise ConfigurationError(
            f"O provedor '{provider}' não é suportado. Use google_genai conforme o .env.example."
        )

    if not os.getenv(credential_name, "").strip():
        raise CredentialError(
            f"A credencial de acesso ({credential_name}) não foi configurada. "
            "Preencha o .env e tente novamente."
        )

    temperature = _load_float(
        "TEMPERATURE",
        0.2,
        minimum=0.0,
        maximum=2.0,
    )
    max_tokens = _load_int(
        "MAX_TOKENS",
        800,
        minimum=1,
        maximum=32768,
    )
    timeout_seconds = _load_float(
        "REQUEST_TIMEOUT",
        30.0,
        minimum=1.0,
        maximum=300.0,
    )

    return AppConfig(
        model=model,
        provider=provider,
        credential_name=credential_name,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout_seconds=timeout_seconds,
    )


def _credential_name(provider: str) -> str:
    return SUPPORTED_PROVIDERS.get(provider, "API_KEY")


def _load_float(
    name: str,
    default: float,
    *,
    minimum: float,
    maximum: float,
) -> float:
    raw_value = os.getenv(name)
    if raw_value is None or not raw_value.strip():
        return default
    try:
        value = float(raw_value)
    except ValueError as error:
        raise ConfigurationError(
            f"{name} deve ser um número válido."
        ) from error
    if not minimum <= value <= maximum:
        raise ConfigurationError(
            f"{name} deve estar entre {minimum:g} e {maximum:g}."
        )
    return value


def _load_int(name: str, default: int, *, minimum: int, maximum: int) -> int:
    raw_value = os.getenv(name)
    if raw_value is None or not raw_value.strip():
        return default
    try:
        value = int(raw_value)
    except ValueError as error:
        raise ConfigurationError(
            f"{name} deve ser um número inteiro válido."
        ) from error
    if not minimum <= value <= maximum:
        raise ConfigurationError(
            f"{name} deve estar entre {minimum} e {maximum}."
        )
    return value
