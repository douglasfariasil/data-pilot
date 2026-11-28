"""Configuração central de logging da aplicação."""

import logging
from contextvars import ContextVar

request_id_context: ContextVar[str] = ContextVar("request_id", default="-")


def get_request_id() -> str:
    """Retorna o identificador da consulta atual."""
    return request_id_context.get()


class RequestIdFilter(logging.Filter):
    """Adiciona automaticamente o request_id aos registros de log."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = get_request_id()
        return True


def configure_logging() -> None:
    """Configura o logging sem adicionar handlers ou filtros duplicados."""

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    if not root_logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter(
                fmt=(
                    "%(asctime)s | %(levelname)s | %(name)s | "
                    "request_id=%(request_id)s | %(message)s"
                ),
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
        root_logger.addHandler(handler)

    for handler in root_logger.handlers:
        has_request_id_filter = any(
            isinstance(log_filter, RequestIdFilter)
            for log_filter in handler.filters
        )

        if not has_request_id_filter:
            handler.addFilter(RequestIdFilter())
