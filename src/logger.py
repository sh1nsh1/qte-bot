from typing import Literal

import colorlog


def get_logger(name: str, level: Literal[10, 20, 30, 40, 50]):
    handler = colorlog.StreamHandler()
    formatter = colorlog.ColoredFormatter(
        "%(log_color)s%(levelname)s%(reset)s %(asctime)s %(yellow)s%(name)s: %(white)s%(message)s%(reset)s",
        log_colors={
            "DEBUG": "white,bg_cyan",
            "INFO": "white,bg_green",
            "WARNING": "yellow",
            "ERROR": "red",
            "CRITICAL": "red,bg_white",
        },
        datefmt="%H:%M:%S",
    )
    handler.setFormatter(formatter)

    logger = colorlog.getLogger(name)
    logger.addHandler(handler)
    logger.setLevel(level)
    return logger
