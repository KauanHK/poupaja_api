import importlib

from fastapi import FastAPI

from app.api.public import MODULES as PUBLIC_MODULES
from app.api.internal import MODULES as INTERNAL_MODULES


def register_routers(
    app: FastAPI,
    module_name: str,
    modules: list[str]
) -> None:
    
    for module_name in modules:
        module = importlib.import_module(f"app.api.{module_name}.{module_name}.router")
        app.include_router(module.router)
