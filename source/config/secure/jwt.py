from source.errors.general import GeneralCustomError


def load_rsa_public(
    public_key_path: str = "jwt_rs256.pub",
) -> bytes:
    """Загружает публичный ключ в PEM-формате и возвращает bytes."""
    try:
        with open(public_key_path, "rb") as key_file:
            return key_file.read()
    except FileNotFoundError:
        raise GeneralCustomError(
            text="Jwt public key error",
            error="Jwt public not found",
            model_name=None,
            model_id=None,
        )
