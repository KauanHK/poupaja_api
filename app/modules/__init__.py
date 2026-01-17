from fastapi import FastAPI
import importlib

MODULES = [
    "auth",
    "categories",
    "payments",
    "scheduled_payments",
    "transactions",
    "users",
    "webhook_events",
]


def register_routers(app: FastAPI):
    for module_name in MODULES:
        module = importlib.import_module(f"modules.{module_name}.router")
        app.include_router(module.router)
