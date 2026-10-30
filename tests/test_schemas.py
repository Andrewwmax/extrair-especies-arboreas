import json
from pathlib import Path
import pytest
from pydantic import ValidationError

from src.schemas.input import (
    BatchExecutionInput,
    PageImageInput,
    SingleImageJobInput,
)
from src.schemas.output import (
    GeoPointOutput,
    ExportedArtifactsOutput,
    OccurrenceRecordOutput,
    JobExecutionOutput,
    ConsolidatedVolumeOutput,
    BatchExecutionSummaryOutput,
)
from src.schemas.export_json_schemas import export_all_schemas, SCHEMAS_TO_EXPORT


def test_batch_execution_input_valid():
    inp = BatchExecutionInput(
        directory_path="/tmp/lote_01",
        buffer_radius_km=0.5,
        crs_projection="EPSG:4326",
        species_nomenclature_override="Ipê-Amarelo (Handroanthus albus)"
    )
    assert inp.directory_path == "/tmp/lote_01"
    assert inp.buffer_radius_km == 0.5
    assert inp.crs_projection == "EPSG:4326"
    assert inp.species_nomenclature_override == "ipe_amarelo_handroanthus_albus"


def test_batch_execution_input_defaults():
    inp = BatchExecutionInput(directory_path="/tmp/test")
    assert inp.buffer_radius_km == 0.1
    assert inp.crs_projection == "EPSG:4326"
    assert inp.species_nomenclature_override is None


def test_batch_execution_input_invalid():
    # Caminho vazio
    with pytest.raises(ValidationError):
        BatchExecutionInput(directory_path="   ")

    # Buffer negativo
    with pytest.raises(ValidationError):
        BatchExecutionInput(directory_path="/tmp", buffer_radius_km=-1.0)

    # CRS com formato inválido
    with pytest.raises(ValidationError):
        BatchExecutionInput(directory_path="/tmp", crs_projection="WGS84_INVALID")

    # Campo extra não permitido
    with pytest.raises(ValidationError):
        BatchExecutionInput(directory_path="/tmp", unexpected="abc")


def test_page_image_input():
    page = PageImageInput(
        filepath="/caminho/doc.png",
        filename="doc.png",
        species_nomenclature="Chichá do Cerrado"
    )
    assert page.species_nomenclature == "chicha_do_cerrado"


def test_single_image_job_input():
    job = SingleImageJobInput(
        image_path="/tmp/img.png",
        filename="img.png",
        species_nomenclature="Jacarandá-da-Bahia"
    )
    assert job.species_nomenclature == "jacaranda_da_bahia"
    assert job.buffer_radius_km == 0.1
    assert job.crs_projection == "EPSG:4326"


def test_occurrence_record_output():
    occ = OccurrenceRecordOutput(
        id=1,
        latitude=-15.78,
        longitude=-47.92,
        species_database_source="Gonçalo-Alves (Astronium fraxinifolium)",
        porte_e_altura="10 a 20 metros",
        formato_da_copa="Arredondada"
    )
    assert occ.species_database_source == "goncalo_alves_astronium_fraxinifolium"
    assert occ.latitude == -15.78
    assert occ.porte_e_altura == "10 a 20 metros"


def test_job_execution_output():
    job_out = JobExecutionOutput(
        job_id="123e4567-e89b-12d3-a456-426614174000",
        status="EXPORTED",
        species_nomenclature="Cerejeira-da-Amazônia",
        confidence_accuracy=0.98,
        crs_projection="EPSG:4326",
        exported_files=ExportedArtifactsOutput(
            gpkg_path="/tmp/cerejeira.gpkg",
            geojson_path="/tmp/cerejeira.geojson"
        ),
        occurrences_count=5,
        errors=[]
    )
    assert job_out.species_nomenclature == "cerejeira_da_amazonia"
    assert job_out.occurrences_count == 5
    assert job_out.exported_files.gpkg_path == "/tmp/cerejeira.gpkg"


def test_batch_execution_summary_output():
    summary = BatchExecutionSummaryOutput(
        total_jobs=2,
        successful_jobs=2,
        failed_jobs=0,
        jobs=[],
        consolidated_volumes=[
            ConsolidatedVolumeOutput(
                volume_key="vol_1",
                consolidated_gpkg_path="/tmp/vol_1_consolidated.gpkg",
                total_occurrences=12,
                species_database_sources=["ipe_amarelo", "cedro_rosa"]
            )
        ]
    )
    assert summary.total_jobs == 2
    assert summary.consolidated_volumes[0].volume_key == "vol_1"
    assert summary.consolidated_volumes[0].species_database_sources == ["ipe_amarelo", "cedro_rosa"]


def test_export_all_schemas_generates_valid_json(tmp_path: Path):
    exported = export_all_schemas(target_dir=tmp_path)
    assert len(exported) == len(SCHEMAS_TO_EXPORT)

    for filename, file_path in exported.items():
        assert file_path.exists()
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            assert "$schema" in data
            assert "title" in data or "type" in data
