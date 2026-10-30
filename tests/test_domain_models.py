import pytest
from uuid import UUID
from pydantic import ValidationError

from src.domain.models import (
    PageImage,
    MapRegion,
    GeoreferencedRasterExtent,
    GeoPoint,
    GeoPoint,
    OccurrenceFeature,
    ImageJob,
    JobStatus
)

def test_job_status_enum():
    assert JobStatus.PENDING.value == "PENDING"
    assert JobStatus.MAP_EXTRACTED.value == "MAP_EXTRACTED"
    assert JobStatus.GEOREFERENCED.value == "GEOREFERENCED"
    assert JobStatus.OCCURRENCES_DETECTED.value == "OCCURRENCES_DETECTED"
    assert JobStatus.EXPORTED.value == "EXPORTED"
    assert JobStatus.FAILED.value == "FAILED"

def test_page_image_creation():
    page = PageImage(filepath="path/to/img.png", filename="img.png", image_matrix=[[1, 2], [3, 4]])
    assert page.filepath == "path/to/img.png"
    assert page.filename == "img.png"
    assert page.image_matrix == [[1, 2], [3, 4]]

def test_page_image_validation():
    with pytest.raises(ValidationError):
        PageImage(filepath="path") # Missing required fields

def test_map_region_creation():
    region = MapRegion(
        image_matrix_cropped=[[1]],
        width_pixels=100,
        height_pixels=100,
        bounding_box=(0, 0, 100, 100)
    )
    assert region.width_pixels == 100

def test_georeferenced_extent():
    extent = GeoreferencedRasterExtent(
        crs_projection="EPSG:4326",
        affine_transformation_matrix=(1.0, 0.0, 0.0, 0.0, 1.0, 0.0),
        confidence_accuracy=0.95
    )
    assert extent.confidence_accuracy == 0.95

def test_geopoint_and_occurrence():
    point = GeoPoint(latitude=-23.5, longitude=-46.6)
    assert point.latitude == -23.5
    
    occurrence = OccurrenceFeature(center_point=point)
    assert occurrence.center_point.latitude == -23.5

def test_image_job_initial_state():
    page = PageImage(filepath="a.png", filename="a.png", image_matrix=[])
    job = ImageJob(page=page)
    
    assert isinstance(job.id, UUID)
    assert job.status == JobStatus.PENDING
    assert job.map_region is None
    assert job.georef_extent is None
    assert job.occurrences is None
    assert job.errors == []

def test_image_job_transitions():
    page = PageImage(filepath="a.png", filename="a.png", image_matrix=[])
    job = ImageJob(page=page)
    
    job.status = JobStatus.FAILED
    job.errors.append("Test error")
    
    assert job.status == JobStatus.FAILED
    assert len(job.errors) == 1
    assert job.errors[0] == "Test error"

def test_page_image_sanitized_nomenclature():
    # Passando explicitamente nomenclatura com caracteres especiais e acentos
    page = PageImage(
        filepath="/path/img.png",
        filename="img.png",
        image_matrix=[],
        species_nomenclature="Carvalho-do-Cerrado (Roupala montana)"
    )
    assert page.species_nomenclature == "carvalho_do_cerrado_roupala_montana"
    assert page.sanitized_nomenclature == "carvalho_do_cerrado_roupala_montana"

    # Fallback para o filename quando ausente
    page_fallback = PageImage(
        filepath="/path/095_Gonçalo-Alves (Astronium fraxinifolium).png",
        filename="095_Gonçalo-Alves (Astronium fraxinifolium).png",
        image_matrix=[]
    )
    assert page_fallback.sanitized_nomenclature == "goncalo_alves_astronium_fraxinifolium"

    job = ImageJob(page=page_fallback)
    assert job.nomenclature == "goncalo_alves_astronium_fraxinifolium"
