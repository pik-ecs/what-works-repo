"""Set up logging."""

import os
import sys

# deet.logger removes loguru's default handler by id on import, which fails once
# it is gone, so deet's setup runs first and is then replaced here.
import deet.logger  # noqa: F401
from loguru import logger

_level = os.environ.get("LOG_LEVEL", "INFO")

logger.remove()
logger.add(sys.stderr, level=_level)
