from .mapping_generator import MappingGenerator
from .rag_generator import RagGenerator
from .todo_generator import TodoGenerator

GENERATOR_REGISTRY = {
    "mapping": MappingGenerator,
    "rag": RagGenerator,
    "todo": TodoGenerator,
    "empty": TodoGenerator
}

def build_generator(field_config: dict):
    gtype = field_config.get("generator")
    cls = GENERATOR_REGISTRY.get(gtype)

    if cls is None:
        raise ValueError(f"Unknown generator type: {gtype}")

    return cls(field_config)
