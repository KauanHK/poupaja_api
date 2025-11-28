from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlalchemy.orm import Session

from app.schemas.categories import CategoryCreate, CategoryRead
from app.db.session import get_db
from app.models.categories import TransactionCategory

router = APIRouter()


@router.post("/", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
    existing = db.query(TransactionCategory).filter(TransactionCategory.descricao == payload.descricao).first()
    if existing:
        raise HTTPException(status_code=400, detail="Category already exists")
    cat = TransactionCategory(descricao=payload.descricao, cor_hexa=payload.cor_hexa)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.get("/", response_model=List[CategoryRead])
def list_categories(db: Session = Depends(get_db)):
    return db.query(TransactionCategory).order_by(TransactionCategory.descricao).all()


@router.get("/{cat_id}", response_model=CategoryRead)
def get_category(cat_id: int, db: Session = Depends(get_db)):
    cat = db.query(TransactionCategory).get(cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    return cat


@router.delete("/{cat_id}")
def delete_category(cat_id: int, db: Session = Depends(get_db)):
    cat = db.query(TransactionCategory).get(cat_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    db.delete(cat)
    db.commit()
    return {"detail": "deleted"}
