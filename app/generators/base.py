from abc import ABC, abstractmethod


class BaseGenerator(ABC):
    def __init__(self, field_config: dict):
        self.config = field_config

    @abstractmethod
    def generate(self, context: dict) -> any:
        pass