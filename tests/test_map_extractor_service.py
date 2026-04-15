import pytest
import numpy as np
from src.domain.models import ImageJob, PageImage, JobStatus, MapRegion
from src.services.map_extractor_service import MapExtractorService

def build_mock_job(status=JobStatus.PENDING):
    # Cria uma matriz "fake" que simula uma página com fundo branco e um mapa com quadrado preto
    fake_matrix = np.full((1000, 1000, 3), 255, dtype=np.uint8)
    # Desenha um retangulo "mapa" preto nas coordenadas (100, 100) a (900, 900)
    fake_matrix[100:900, 100:900] = (0, 0, 0)
    
    page = PageImage(filepath="mock.png", filename="mock.png", image_matrix=fake_matrix)
    job = ImageJob(page=page, status=status)
    return job

def test_extractor_ignores_failed_jobs():
    job = build_mock_job(JobStatus.FAILED)
    service = MapExtractorService()
    
    returned_job = service.process(job)
    
    assert returned_job.map_region is None
    assert returned_job.status == JobStatus.FAILED # Status se mantem sem processar

def test_extractor_finds_map_bounding_box():
    job = build_mock_job()
    service = MapExtractorService()
    
    returned_job = service.process(job)
    
    assert returned_job.status == JobStatus.MAP_EXTRACTED
    assert returned_job.map_region is not None
    # Verifica dimensões e box (100..900)
    assert returned_job.map_region.bounding_box == (100, 100, 900, 900)
    assert returned_job.map_region.width_pixels == 800
    assert returned_job.map_region.height_pixels == 800

def test_extractor_fails_on_noisy_image():
    job = build_mock_job()
    # Bagunca a imagem tirando o alvo do boundary area tolerada
    job.page.image_matrix = np.full((100, 100, 3), 255, dtype=np.uint8)
    
    service = MapExtractorService()
    returned_job = service.process(job)
    
    assert returned_job.status == JobStatus.FAILED
    assert "Nenhum contorno localizado" in returned_job.errors[0]
    assert returned_job.map_region is None
