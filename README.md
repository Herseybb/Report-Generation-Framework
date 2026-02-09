## Overview
This project is a backend framework for automated report generation.
Its primary goal is to generate structured reports (e.g. AQI, 8D, quality reports) from heterogeneous data sources using a configuration-driven pipeline.

The framework is designed to be:
 - **Extensible**: Designed for growth, allowing for the seamless integration of new data sources and additional report fields without major refactoring.

 - **Configurable**: Leverages schema files to define input sources and output fields, keeping the logic decoupled from the data structure.

 - **Modular**: Maintains a strict separation of concerns between data acquisition, context construction, and field generation for easier maintenance and testing.

 - **LLM-enabled**: Built to support Retrieval-Augmented Generation (RAG), enabling the population of complex report fields with high accuracy.

## High-Level Architecture
```
Data Providers
      ↓
Standardized Context
      ↓
Field Generators
      ↓
Structured Report (JSON)
```
The system is composed of three core layers:

1. Providers – fetch and normalize raw data from external systems

2. Context – a unified, source-aware data structure

3. Generators – generate report fields based on configuration

## Core Concepts
### 1. Providers
Providers are responsible for retrieving data from external systems and transforming it into a standardized internal format. Typical provider responsibilities:
 - Connect to external systems (e.g. Azure DevOps)

 - Extract structured fields (ticket metadata, custom fields, etc.)

 - Extract unstructured content (descriptions, RCA text, attachments)

 - Normalize all data into a unified `context`

### 2. Context (Standard Data Model)
All providers output data into a shared context object.
```
{
  "devops": {
    "meta": { ... },
    "entities": { ... },
    "documents": { ... },
    "derived": { ... }
  }
}
```
Key design principles:

 - Each data source is isolated under its own namespace (devops, lessons, etc.)

 - Structured data is stored under entities

 - Textual and attachment-based content is stored under documents

### 3. Generators
Generators are responsible for producing individual report fields. Each field in a report `schema` specifies how it should be generated.

Currently supported generator types:
**Mapping Generator**
Used for fields that can be directly mapped from the context.

**RAG Generator**
Used for fields that require reasoning, summarization, or synthesis from multiple inputs.

example:
```
"direct_cause": {
  "generator": "rag",
  "inputs": [
    { "type": "field", "source": "devops", "field": "rca" },
    { "type": "field", "source": "lessons", "field": "summary" }
  ],
  "query_template": "Identify the most likely direct cause of the issue."
}
```

### 4. Placeholder / TODO Generator
Used for fields that are defined in the report schema but not yet implemented. These fields currently return None and serve as placeholders for future logic.