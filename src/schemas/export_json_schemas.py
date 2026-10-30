import json
from pathlib import Path
from typing import Dict, Any, Type
from pydantic import BaseModel

from src.schemas.input import BatchExecutionInput, SingleImageJobInput, PageImageInput
from src.schemas.output import (
    JobExecutionOutput,
    OccurrenceRecordOutput,
    ConsolidatedVolumeOutput,
    BatchExecutionSummaryOutput,
)

SCHEMAS_TO_EXPORT: Dict[str, Type[BaseModel]] = {
    "batch_input_schema.json": BatchExecutionInput,
    "single_image_input_schema.json": SingleImageJobInput,
    "page_image_input_schema.json": PageImageInput,
    "job_output_schema.json": JobExecutionOutput,
    "occurrence_record_schema.json": OccurrenceRecordOutput,
    "consolidated_volume_schema.json": ConsolidatedVolumeOutput,
    "batch_execution_summary_schema.json": BatchExecutionSummaryOutput,
}

def export_all_schemas(target_dir: Path | str | None = None) -> Dict[str, Path]:
    """
    Exporta os schemas Pydantic V2 para especificações padrão JSON Schema em disco.
    Permite que sistemas externos em qualquer linguagem (Node, Go, Java, Web)
    validem dados de entrada e saída.
    """
    if target_dir is None:
        target_dir = Path(__file__).parent / "json_schemas"
    else:
        target_dir = Path(target_dir)

    target_dir.mkdir(parents=True, exist_ok=True)
    exported_files = {}

    for filename, model_cls in SCHEMAS_TO_EXPORT.items():
        file_path = target_dir / filename
        schema_dict = model_cls.model_json_schema()
        
        # Injeta identificador formal do schema se ausente
        if "$schema" not in schema_dict:
            schema_dict["$schema"] = "https://json-schema.org/draft/2020-12/schema"

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(schema_dict, f, indent=2, ensure_ascii=False)
            
        exported_files[filename] = file_path

    return exported_files

if __name__ == "__main__":
    generated = export_all_schemas()
    print(f"Exportados com sucesso {len(generated)} JSON Schemas:")
    for name, p in generated.items():
        print(f"  - {name} -> {p}")
