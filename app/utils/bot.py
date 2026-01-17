from app.modules.users.model import User


def is_bot(user: User) -> bool:
    """Verifica se o usuário é o bot."""
    return user.id == 1
