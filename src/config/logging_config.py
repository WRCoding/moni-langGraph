import logging.config
import os

# 日志目录
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

# 日志配置
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,

    "formatters": {
        "standard": {
            "format": "%(asctime)s [%(levelname)s] [%(filename)s:%(lineno)d] [%(funcName)s] - %(message)s"
        },
    },

    "handlers": {
        # 控制台
        "console": {
            "class": "logging.StreamHandler",
            "level": "DEBUG",
            "formatter": "standard",
            "stream": "ext://sys.stdout",
        },

        # 文件（每天切分）
        "file": {
            "class": "logging.handlers.TimedRotatingFileHandler",
            "level": "INFO",
            "formatter": "standard",
            "filename": os.path.join(LOG_DIR, "moni.log"),
            "when": "midnight",      # 每天 0 点切分
            "backupCount": 7,        # 保留 7 天
            "encoding": "utf-8"
        },
    },

    "root": {
        "level": "DEBUG",
        "handlers": ["console", "file"]
    },
}

# 初始化日志配置
logging.config.dictConfig(LOGGING_CONFIG)

# 对外暴露一个 logger
logger = logging.getLogger("app")
