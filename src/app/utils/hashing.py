import bcrypt


def hash_password(password: str) -> str:
    """
    Hash a senha fornecida usando bcrypt.
    
    Args:
        password (str): A senha em texto plano a ser hasheada.
    """

    return bcrypt.hashpw(
        bytes(password, encoding="utf-8"),
        bcrypt.gensalt(),
    ).decode()


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """
    Verifica se a senha em texto plano corresponde ao hash fornecido.
    
    Args:
        plain_password (str): A senha em texto plano a ser verificada.
        hashed_password (str): O hash da senha para comparação.
    """
    
    return bcrypt.checkpw(
        bytes(plain_password, encoding="utf-8"),
        bytes(hashed_password, encoding="utf-8"),
    )
