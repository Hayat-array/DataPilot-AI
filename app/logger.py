"""Console-first logging that works in Vercel's read-only serverless runtime."""
import logging
import os
from logging.handlers import RotatingFileHandler


class RequestIdFilter(logging.Filter):
    def filter(self, record):
        try:
            from flask import g
            record.request_id = getattr(g, "request_id", "system")
        except RuntimeError:
            record.request_id = "system"
        return True


def setup_logging(app):
    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s (Request ID: %(request_id)s): %(message)s"
    )
    level = logging.DEBUG if app.config.get("DEBUG") else logging.INFO
    serverless = bool(os.environ.get("VERCEL"))
    log_dir = app.config.get("LOG_FOLDER", "logs")

    def configure_logger(logger, filename=None):
        logger.setLevel(level)
        for handler in list(logger.handlers):
            logger.removeHandler(handler)
            handler.close()

        stream = logging.StreamHandler()
        stream.setFormatter(formatter)
        stream.addFilter(RequestIdFilter())
        logger.addHandler(stream)

        # Vercel only permits writes under /tmp; use runtime logs instead.
        if filename and not serverless:
            try:
                os.makedirs(log_dir, exist_ok=True)
                handler = RotatingFileHandler(
                    os.path.join(log_dir, filename),
                    maxBytes=10 * 1024 * 1024,
                    backupCount=5,
                )
                handler.setFormatter(formatter)
                handler.addFilter(RequestIdFilter())
                logger.addHandler(handler)
            except OSError:
                logger.warning("File logging unavailable; using console logging")

        logger.propagate = False

    configure_logger(app.logger, "application.log")
    for name, filename in [
        ("api", "api.log"),
        ("agent", "agent.log"),
        ("database", "database.log"),
    ]:
        configure_logger(logging.getLogger(name), filename)

    app.logger.info("Logging initialized")
