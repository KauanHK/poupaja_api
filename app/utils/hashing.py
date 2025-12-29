from fastapi.concurrency import run_in_threadpool
import bcrypt


async def hash_password(password: str) -> str:
    """
    Hash a senha fornecida usando bcrypt.

    Args:
        password (str): A senha em texto plano a ser hasheada.
    """

    return (
        await run_in_threadpool(
            bcrypt.hashpw, bytes(password, encoding="utf-8"), bcrypt.gensalt()
        )
    ).decode()


async def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifica a senha de forma assíncrona (non-blocking) rodando
    o cálculo pesado em uma threadpool.
    """
    return await run_in_threadpool(
        bcrypt.checkpw,
        bytes(plain_password, encoding="utf-8"),
        bytes(hashed_password, encoding="utf-8"),
    )
