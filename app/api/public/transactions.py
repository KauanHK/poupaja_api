"""Router para endpoints de transações."""

from fastapi import APIRouter, Depends, status

from app.modules.users.model import User
from app.modules.transactions.schemas import (
    TransactionRead,
    TransactionUpdate,
    PaginatedTransactions,
)
from app.modules.transactions.deps import (
    TransactionsServiceDep,
    TransactionCreateDep,
    QueryTransactionsDep,
)
from app.modules.auth.deps import BotOrUserDep

router = APIRouter()


@router.get("/", response_model=PaginatedTransactions)
async def list_transactions(
    service: TransactionsServiceDep,
    query: QueryTransactionsDep,
):
    """
    Lista transações com paginação por cursor.

    Mais eficiente para grandes volumes de dados.
    """

    return await service.paginate(
        filters=query,
        page=query.page,
        page_size=query.page_size,
    )


@router.post("/", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    data: TransactionCreateDep,
    service: TransactionsServiceDep,
):
    """
    Cria uma nova transação.

    A dependência `get_transaction_create` valida que o user_id
    no schema (se fornecido) corresponde ao usuário autenticado.

    Args:
        data: Dados da transação validados.
        current_user: Usuário autenticado.
        service: Service de transações.

    Returns:
        TransactionRead: Transação criada.
    """

    return await service.create(
        transaction_create=data,
    )


@router.get("/{transaction_id}", response_model=TransactionRead)
async def get_transaction(
    transaction_id: int,
    current_user: BotOrUserDep,
    service: TransactionsServiceDep,
):
    """
    Obtém uma transação específica do usuário.

    O service valida automaticamente que a transação pertence ao usuário.

    Args:
        transaction_id: ID da transação.
        current_user: Usuário autenticado.
        service: Service de transações.

    Returns:
        TransactionRead: Transação encontrada.

    Raises:
        NotFound: Se transação não existe.
        PermissionDenied: Se transação não pertence ao usuário.
    """

    return await service.get_user_transaction(
        transaction_id=transaction_id,
        user_id=current_user.id,
    )


@router.patch("/{transaction_id}", response_model=TransactionRead)
async def update_transaction(
    transaction_id: int,
    data: TransactionUpdate,
    current_user: BotOrUserDep,
    service: TransactionsServiceDep,
):
    """
    Atualiza uma transação existente.

    Apenas campos fornecidos serão atualizados (update parcial).
    O service valida propriedade automaticamente.

    Args:
        transaction_id: ID da transação.
        data: Dados para atualização.
        current_user: Usuário autenticado.
        service: Service de transações.

    Returns:
        TransactionRead: Transação atualizada.

    Raises:
        NotFound: Se transação não existe.
        PermissionDenied: Se transação não pertence ao usuário.
        ValidationError: Se dados inválidos.
    """

    return await service.update(
        transaction_id=transaction_id,
        data=data,
        user=current_user,
    )


@router.delete("/{transaction_id}", status_code=status.HTTP_200_OK)
async def delete_transaction(
    transaction_id: int,
    current_user: BotOrUserDep,
    service: TransactionsServiceDep,
):
    """
    Remove uma transação específica.

    O service valida automaticamente que a transação pertence ao usuário.

    Args:
        transaction_id: ID da transação.
        current_user: Usuário autenticado.
        service: Service de transações.

    Raises:
        NotFound: Se transação não existe.
        PermissionDenied: Se transação não pertence ao usuário.
    """

    await service.delete_user_transaction(
        transaction_id=transaction_id,
        user_id=current_user.id,
    )

    return {"detail": "Transaction deleted successfully."}
