from dataclasses import dataclass

from source.config.logging import logger
from source.common.error import ApplicationError


@dataclass(eq=False)
class GenerationAlreadyStartedError(ApplicationError):
    text: str
    error: str | None = None
    log_warn: str | None = None

    @property
    def message(self):
        log_text = f":=GASE| text={self.text}, error={self.error}"
        logger.debug(log_text)
        if self.log_warn:
            logger.warning(self.log_warn)
        return log_text

    def __str__(self):
        return self.message
