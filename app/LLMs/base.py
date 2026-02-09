from abc import ABC, abstractmethod
from typing import List, Dict, Any, Iterator, Optional
import os
from contextlib import contextmanager
from copy import deepcopy


class BaseLLM(ABC):

    @abstractmethod
    def generate(self, prompt: str):
        pass


@contextmanager
def proxy_env(http_proxy=None, https_proxy=None):
    old_env = deepcopy(os.environ)

    try:
        if http_proxy:
            os.environ["HTTP_PROXY"] = http_proxy
            os.environ["http_proxy"] = http_proxy
        if https_proxy:
            os.environ["HTTPS_PROXY"] = https_proxy
            os.environ["https_proxy"] = https_proxy
        yield
    finally:
        os.environ.clear()
        os.environ.update(old_env)