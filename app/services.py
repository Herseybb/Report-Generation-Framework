from generators.registry import build_generator
from providers.registry import build_context


def generate_report(context: dict, report_schema: dict) -> dict:
    result = {}

    for field_name, field_config in report_schema["fields"].items():
        generator = build_generator(field_config)
        value = generator.generate(context)
        result[field_name] = value

    return result


if __name__ == '__main__':
    import json
    from pathlib import Path
    
    current_file = Path(__file__).resolve()
    project_root = current_file.parent.parent
    target_file = project_root / 'app' / 'schemas' / 'aqi.json'
    
    
    with open(target_file, 'r') as file:
        AQI_SCHEMA = json.load(file)
        

    request_params = {
        "devops": {
            "work_item_id": 3370
        }
    }
    context = build_context(AQI_SCHEMA, request_params)
    report_json = generate_report(context, AQI_SCHEMA)