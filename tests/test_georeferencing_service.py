import pytest
import numpy as np
from src.domain.models import ImageJob, JobStatus, MapRegion, PageImage

from src.services.georeferencing_service import GeoreferencingService


def build_mock_job_ready():
    page = PageImage(filepath="mock.png", filename="mock.png", image_matrix=None)
    job = ImageJob(page=page, status=JobStatus.MAP_EXTRACTED)
    # mock_map_region for dummy
    job.map_region = MapRegion(
        image_matrix_cropped=np.zeros((200, 200, 3), dtype=np.uint8),
        width_pixels=200,
        height_pixels=200,
        bounding_box=(0, 0, 200, 200)
    )
    return job

def test_georef_ignores_unready_jobs():
    job = ImageJob(page=PageImage(filepath="mock", filename="mock", image_matrix=None), status=JobStatus.PENDING)
    service = GeoreferencingService()
    
    res_job = service.process(job)
    assert res_job.georef_extent is None
    assert res_job.status == JobStatus.PENDING

def test_georef_calculates_affine_transform():
    job = build_mock_job_ready()
    service = GeoreferencingService(default_crs="EPSG:4326")
    service._load_gcps = lambda x: None
    
    res_job = service.process(job)
    
    assert res_job.status == JobStatus.GEOREFERENCED
    assert res_job.georef_extent is not None
    assert res_job.georef_extent.crs_projection == "EPSG:4326"
    assert res_job.georef_extent.confidence_accuracy > 0
    # Must have 6 values in transformation tuple
    assert len(res_job.georef_extent.affine_transformation_matrix) == 6

def test_georef_handles_failed_computation():
    job = build_mock_job_ready()
    service = GeoreferencingService()
    
    # Impede que o teste ache os GCPs reais na pasta se o filename corresponder
    service._load_gcps = lambda x: None
    
    def simulate_crash(img, filename):
        raise ArithmeticError("Incapaz de achar GCPs")
        
    service._calculate_matrix_based_on_image = simulate_crash
    
    res_job = service.process(job)
    assert res_job.status == JobStatus.FAILED
    assert "Incapaz de achar GCPs" in res_job.errors[0]

def test_georef_detects_volume_from_filepath():
    # Caso do murici no volume 3 sem o sufixo no filename
    service = GeoreferencingService()
    vol_key = service._get_vol_key(
        "especies-arboreas/3/murici_byrsonima_sericea_pag_001.png",
        "murici_byrsonima_sericea_pag_001.png"
    )
    assert vol_key == "vol_3"

    # Caso com default_volume injetado pelo main CLI
    service_with_hint = GeoreferencingService(default_volume="vol_5")
    vol_key_hint = service_with_hint._get_vol_key("imagem_sem_pista.png")
    assert vol_key_hint == "vol_5"
