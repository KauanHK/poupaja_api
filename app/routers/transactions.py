"""Router para endpoints de transações."""

from typing import List
from fastapi import APIRouter, Depends, status, Query

from app.models.user import User
from app.schemas.transactions import (
    TransactionCreate,
    TransactionRead,
    TransactionUpdate,
    QueryTransactions,
    TransactionSummary,
    CursorPaginatedTransactions,
)
from app.dependencies.services import TransactionServiceDep
from app.dependencies.auth import (
    get_bot_or_logged_user,
    get_bot_or_current_admin_user,
)
from app.dependencies.transactions import (
    get_transaction_create,
    query_transactions,
)

router = APIRouter(prefix='/transactions', tags=['transactions'])


@router.get('/', response_model=CursorPaginatedTransactions)
async def list_transactions_cursor(
    cursor: int | None = Query(None, description='ID da última transação'),
    limit: int = Query(20, ge=1, le=100),
    query: QueryTransactions = Depends(query_transactions),
    current_user: User = Depends(get_bot_or_logged_user),
    service: TransactionServiceDep = None,
):
    """
    Lista transações com paginação por cursor.
    
    Mais eficiente para grandes volumes de dados.
    """
    
    if cursor:
        query.start_id = cursor
    
    transactions = await service.get_user_transactions(
        user=current_user,
        filters=query,
        limit=limit + 1,
    )
    
    has_more = len(transactions) > limit
    if has_more:
        transactions = transactions[:limit]
    
    next_cursor = transactions[-1].id if has_more and transactions else None
    
    return CursorPaginatedTransactions(
        items=transactions,
        next_cursor=next_cursor,
        has_more=has_more,
    )



@router.post('/', response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    data: TransactionCreate = Depends(get_transaction_create),
    current_user: User = Depends(get_bot_or_logged_user),
    service: TransactionServiceDep = None,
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

    return await service.create_transaction(
        data=data,
        user=current_user,
    )


@router.get('/{transaction_id}', response_model=TransactionRead)
async def get_transaction(
    transaction_id: int,
    current_user: User = Depends(get_bot_or_logged_user),
    service: TransactionServiceDep = None,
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

    return await service.get_transaction(
        transaction_id=transaction_id,
        user=current_user,
    )


@router.patch('/{transaction_id}', response_model=TransactionRead)
async def update_transaction(
    transaction_id: int,
    data: TransactionUpdate,
    current_user: User = Depends(get_bot_or_logged_user),
    service: TransactionServiceDep = None,
):
    """
    Atualiza uma transação existente.

    Apenas campos fornecidos serão atualizados (update parcial).
    O service valida propriedade automaticamente.

    Args:
        tx_id: ID da transação.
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

    return await service.update_transaction(
        transaction_id=transaction_id,
        data=data,
        user=current_user,
    )


@router.delete('/{transaction_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(
    transaction_id: int,
    current_user: User = Depends(get_bot_or_logged_user),
    service: TransactionServiceDep = None,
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

    await service.delete_transaction(
        transaction_id=transaction_id,
        user=current_user,
    )


@router.get('/recent/list', response_model=List[TransactionRead])
async def get_recent_transactions(
    limit: int = Query(
        default=10,
        ge=1,
        le=50,
        description='Número de transações'
    ),
    current_user: User = Depends(get_bot_or_logged_user),
    service: TransactionServiceDep = None,
):
    """
    Retorna as transações mais recentes do usuário.

    Útil para dashboards e visualizações rápidas.

    Args:
        limit: Quantidade de transações (1-50).
        current_user: Usuário autenticado.
        service: Service de transações.

    Returns:
        List[TransactionRead]: Transações recentes.
    """

    return await service.get_recent_transactions(
        user=current_user,
        limit=limit,
    )


@router.get('/summary/current', response_model=TransactionSummary)
async def get_summary(
    current_user: User = Depends(get_bot_or_logged_user),
    service: TransactionServiceDep = None,
):
    """
    Retorna resumo financeiro geral do usuário.

    Calcula total de receitas, despesas e saldo.

    Args:
        current_user: Usuário autenticado.
        service: Service de transações.

    Returns:
        TransactionSummary: Resumo com totais.
    """

    return await service.get_user_summary(
        user=current_user,
    )


@router.get('/summary/monthly', response_model=TransactionSummary)
async def get_monthly_summary(
    year: int | None = Query(None, description='Ano (padrão: atual)'),
    month: int | None = Query(None, ge=1, le=12, description='Mês (padrão: atual)'),
    current_user: User = Depends(get_bot_or_logged_user),
    service: TransactionServiceDep = None,
):
    """
    Retorna resumo financeiro de um mês específico.

    Se ano/mês não forem fornecidos, usa o mês atual.

    Args:
        year: Ano desejado.
        month: Mês desejado (1-12).
        current_user: Usuário autenticado.
        service: Service de transações.

    Returns:
        TransactionSummary: Resumo do mês.
    """

    return await service.get_monthly_summary(
        user=current_user,
        year=year,
        month=month,
    )


@router.post('/bulk', response_model=List[TransactionRead], status_code=status.HTTP_201_CREATED)
async def bulk_create_transactions(
    transactions: List[TransactionCreate],
    current_user: User = Depends(get_bot_or_logged_user),
    service: TransactionServiceDep = None,
):
    """
    Cria múltiplas transações de uma vez.

    Útil para importação de dados (ex: CSV).
    Todas as transações são validadas antes da criação.

    Args:
        transactions: Lista de transações a criar.
        current_user: Usuário autenticado.
        service: Service de transações.

    Returns:
        List[TransactionRead]: Transações criadas.

    Raises:
        ValidationError: Se alguma transação for inválida.
    """

    return await service.bulk_create_transactions(
        transactions_data=transactions,
        user=current_user,
    )
