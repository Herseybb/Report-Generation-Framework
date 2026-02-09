from abc import ABC, abstractmethod

class BaseProvider(ABC):

    @abstractmethod
    def fetch(self, params: dict) -> dict:
        """
        Return source-specific context
        """
        pass
