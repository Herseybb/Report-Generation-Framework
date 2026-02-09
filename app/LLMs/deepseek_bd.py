import os
import truststore
from openai import OpenAI
from typing import List, Dict, Optional

from .base import BaseLLM, proxy_env

class DeepSeekLLM(BaseLLM):

    def __init__(
        self,
        model: str = "deepseek-ai/DeepSeek-R1-Distill-Llama-70B",
        http_proxy: str = "http://rb-proxy-de.bosch.com:8080",
        https_proxy: str = "http://rb-proxy-de.bosch.com:8080",
    ):
        from dotenv import load_dotenv
        load_dotenv(override=True)
        
        self.model = model
        self.http_proxy = http_proxy
        self.https_proxy = https_proxy

        truststore.inject_into_ssl()

        self.client = OpenAI(
            default_headers={"KeyId": os.getenv("OPENAI_API_KEY")}
        )

    def generate(
        self,
        messages: List[Dict[str, str]],
        response_format: Optional[dict] = None,
        stream: bool = False,
        **kwargs
    ):
        with proxy_env(self.http_proxy, self.https_proxy):
            if stream:
                return self._completion_stream(messages, response_format)
            else:
                return self._completion(messages, response_format)

    def _completion(self, messages, response_format=None):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_completion_tokens=50000,
            response_format=response_format
        )
        content = response.choices[0].message.content
        return content.split("</think>", 1)[-1]

    def _completion_stream(self, messages, response_format=None):
        stream_resp = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            stream=True,
            max_completion_tokens=50000,
            response_format=response_format
        )
        for chunk in stream_resp:
            if not chunk.choices:
                continue
            delta = getattr(chunk.choices[0], "delta", None)
            if delta and getattr(delta, "content", None):
                yield delta.content
