import logging

from data_pilot.logging_config import configure_logging


def test_configure_logging_adds_only_one_handler(monkeypatch):
    root_logger = logging.getLogger()

    monkeypatch.setattr(root_logger, "handlers", [])
    monkeypatch.setattr(root_logger, "level", root_logger.level)

    configure_logging()
    configure_logging()

    assert len(root_logger.handlers) == 1
    assert isinstance(root_logger.handlers[0], logging.StreamHandler)


def test_configure_logging_respects_existing_handlers(monkeypatch):
    root_logger = logging.getLogger()
    existing_handler = logging.StreamHandler()

    monkeypatch.setattr(root_logger, "handlers", [existing_handler])
    monkeypatch.setattr(root_logger, "level", root_logger.level)

    configure_logging()

    assert len(root_logger.handlers) == 1
    assert root_logger.handlers[0] is existing_handler


def test_request_id_filter_uses_default_value():
    from data_pilot.logging_config import RequestIdFilter

    log_filter = RequestIdFilter()
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Teste",
        args=(),
        exc_info=None,
    )

    assert log_filter.filter(record) is True
    assert record.request_id == "-"


def test_request_id_filter_uses_context_value():
    from data_pilot.logging_config import RequestIdFilter, request_id_context

    token = request_id_context.set("test1234")

    try:
        log_filter = RequestIdFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg="Teste",
            args=(),
            exc_info=None,
        )

        assert log_filter.filter(record) is True
        assert record.request_id == "test1234"
    finally:
        request_id_context.reset(token)


def test_configure_logging_adds_filter_to_existing_handler(monkeypatch):
    from data_pilot.logging_config import RequestIdFilter

    root_logger = logging.getLogger()
    existing_handler = logging.StreamHandler()

    monkeypatch.setattr(root_logger, "handlers", [existing_handler])
    monkeypatch.setattr(root_logger, "level", root_logger.level)

    configure_logging()
    configure_logging()

    filters = [
        log_filter
        for log_filter in existing_handler.filters
        if isinstance(log_filter, RequestIdFilter)
    ]

    assert len(filters) == 1


def test_request_id_filter_adds_context_to_log_record():
    import logging

    from data_pilot.logging_config import RequestIdFilter, request_id_context

    token = request_id_context.set("test1234")

    try:
        record = logging.LogRecord(
            name="data_pilot",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg="Teste de logging",
            args=(),
            exc_info=None,
        )

        log_filter = RequestIdFilter()

        assert log_filter.filter(record) is True
        assert record.request_id == "test1234"
    finally:
        request_id_context.reset(token)
