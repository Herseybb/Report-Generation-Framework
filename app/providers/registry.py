from .devops import DevopsProvider

PROVIDER_REGISTRY = {
    "devops": DevopsProvider,
    # "sap": SAPProvider,
    # "manual": ManualProvider,
}

def collect_sources(report_schema: dict) -> set[str]:
    sources = set()

    for field_cfg in report_schema.get("fields", {}).values():
        src = field_cfg.get("source")
        if src:
            sources.add(src)

    return sources


def build_context(report_schema: dict, request_params: dict) -> dict:
    context = {}

    sources = collect_sources(report_schema)

    for source in sources:
        provider_cls = PROVIDER_REGISTRY.get(source)
        if not provider_cls:
            raise ValueError(f"No provider registered for source: {source}")

        provider = provider_cls()

        source_params = request_params.get(source, {})
        source_context = provider.fetch(source_params)

        context[source] = source_context

    return context
