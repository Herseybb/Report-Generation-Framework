from dataclasses import dataclass

from .base import BaseGenerator
from LLMs.deepseek_bd import DeepSeekLLM

@dataclass
class RagDocument:
    doc_id: str
    source: str          # devops / lessons
    type: str            # field / attachment
    text: str
    metadata: dict


class RagInputResolver:
    def resolve(self, input_cfg: dict, context: dict) -> list[RagDocument]:
        raise NotImplementedError



class FieldInputResolver(RagInputResolver):
    def resolve(self, input_cfg: dict, context: dict) -> list[RagDocument]:
        source = input_cfg["source"]
        field = input_cfg["field"]

        source_ctx = context.get(source)
        if not source_ctx:
            return []

        documents = source_ctx.get("documents", {}).get("fields", {})
        field_docs = documents.get(field, [])

        results = []
        for doc in field_docs:
            if not doc.get("text"):
                continue

            results.append(
                RagDocument(
                    doc_id=doc["doc_id"],
                    source=source,
                    type="field",
                    text=doc["text"],
                    metadata={
                        "field_name": doc.get("field_name")
                    }
                )
            )

        return results



RESOLVERS = {
    "field": FieldInputResolver(),
    # "attachment": AttachmentResolver(),
    # "kb": KnowledgeBaseResolver()
}

class RagGenerator(BaseGenerator):
    
    def __init__(self, config: dict):
        super().__init__(config)

        llm = DeepSeekLLM()
        self.llm = llm

    def generate(self, context: dict):
        docs = self._collect_docs(context)
        
        if not docs:
            return None
        
        prompt = self._build_prompt(docs)

        if not docs:
            return None

        return self._call_llm(prompt)

    def _collect_docs(self, context: dict):
        inputs = self.config.get("inputs", [])
        
        documents  = []

        for input_cfg in inputs:
            resolver = RESOLVERS.get(input_cfg["type"])
            if not resolver:
                continue

            docs = resolver.resolve(input_cfg, context)
            documents.extend(docs)

        return documents

    def _build_prompt(self, docs: list[RagDocument]) -> str:
        context_blocks = []

        for i, doc in enumerate(docs, start=1):
            context_blocks.append(
                f"[Source {i} | {doc.type}]\n{doc.text}"
            )

        context_text = "\n\n".join(context_blocks)

        return f"""
                We have following information of a quality issue.

                Context:
                {context_text}

                Task:
                {self.config["query_template"]}

                """.strip()
    
    def _call_llm(self, prompt: str) -> str:
        messages = [
            {"role": "system", "content": "You are a quality engineering assistant."},
            {"role": "user", "content": prompt}
        ]
        
        return self.llm.generate(messages)




# ===== 你后面可以替换成真正的RAG =====
def run_rag_pipeline(query: str, docs: list):
    combined_text = "\n".join(d.get("text", "") for d in docs if d.get("text"))
    if not combined_text.strip():
        return None

    # 占位逻辑（后续接 LLM）
    return f"[RAG ANSWER based on {len(docs)} docs] {query}"
