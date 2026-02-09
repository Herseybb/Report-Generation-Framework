from .base import BaseGenerator

class MappingGenerator(BaseGenerator):

    def generate(self, context: dict):
        source = self.config.get("source")
        path = self.config.get("path", [])

        if not source:
            raise ValueError("MappingGenerator requires 'source'")

        source_ctx = context.get(source)
        if not isinstance(source_ctx, dict):
            return None

        value = source_ctx
        for p in path:
            if not isinstance(value, dict):
                return None
            value = value.get(p)
            if value is None:
                return None

        return value

