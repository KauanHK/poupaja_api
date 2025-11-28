from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, users, transactions, scheduled_payments, categories
from app.db.session import engine
from app.db import base  # import models so metadata exists


def create_app() -> FastAPI:
    app = FastAPI(title="Poupaja API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router, prefix="/auth", tags=["auth"])
    app.include_router(users.router, prefix="/users", tags=["users"])
    app.include_router(transactions.router, prefix="/transactions", tags=["transactions"])
    app.include_router(scheduled_payments.router, prefix="/scheduled-payments", tags=["scheduled_payments"])
    app.include_router(categories.router, prefix="/categories", tags=["categories"])

    return app


app = create_app()
