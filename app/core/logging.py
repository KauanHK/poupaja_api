import logging

logger = logging.getLogger(__name__)


def setup_logging() -> None:
    """Configura o logging para a aplicação."""

    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.DEBUG)
    stream_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(
        filename="app.log",
        mode="a",
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    uvicorn_logger = logging.getLogger("uvicorn")
    uvicorn_logger.handlers.clear()

    httpcore_logger = logging.getLogger("httpcore")
    httpcore_logger.setLevel(logging.WARNING)

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)

    root.handlers.clear()

    root.addHandler(stream_handler)
    root.addHandler(file_handler)

    logger.info("Logging configurado com sucesso.")
