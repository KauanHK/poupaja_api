from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.schemas.categories import CategoryCreate, CategoryRead
from app.db.session import get_db
from app.models.categories import TransactionCategory
from app.models.user import User
from app.services.user_service import get_current_user

router = APIRouter()


@router.post("/", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CategoryCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Cria uma nova categoria de transação.

    Args:
        payload (CategoryCreate): Dados da categoria a ser criada.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Operation not permitted")

    stmt = select(TransactionCategory).where(TransactionCategory.name == payload.name, TransactionCategory.type == payload.type)
    res = await db.execute(stmt)
    existing = res.scalars().first()
    if existing:
        raise HTTPException(status_code=400, detail="Category already exists")
    cat = TransactionCategory(name=payload.name, type=payload.type, color=payload.color)
    db.add(cat)
    await db.commit()
    await db.refresh(cat)
    return cat


@router.get("/", response_model=List[CategoryRead])
async def list_categories(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Lista todas as categorias de transação.

    Args:
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    stmt = select(TransactionCategory).order_by(TransactionCategory.name)
    res = await db.execute(stmt)
    return res.scalars().all()


@router.get("/{cat_id}", response_model=CategoryRead)
async def get_category(
    cat_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Lista uma categoria de transação.

    Args:
        cat_id (int): ID da categoria a ser obtida.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    cat = await db.get(TransactionCategory, cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    return cat


@router.delete("/{cat_id}")
async def delete_category(
    cat_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Deleta uma categoria de transação.

    Args:
        cat_id (int): ID da categoria a ser deletada.
        db (AsyncSession, optional): Sessão do banco de dados. Padrão é Depends(get_db).
    """

    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Operation not permitted")

    cat = await db.get(TransactionCategory, cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    await db.delete(cat)
    await db.commit()
    return {"detail": "deleted"}
