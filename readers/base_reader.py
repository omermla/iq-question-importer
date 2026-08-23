from abc import ABC, abstractmethod
from pathlib import Path

from models.question import Question


class BaseReader(ABC):

    @abstractmethod
    def read(self, file_path: Path) -> list[Question]:
        pass