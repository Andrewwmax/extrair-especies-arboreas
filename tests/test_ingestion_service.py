import os
import numpy as np
from pathlib import Path
import pytest
from src.services.ingestion_service import IngestionService
from src.domain.models import JobStatus

def test_ingestion_service_loads_valid_images(tmp_path: Path):
    # Setup test directory with fake images
    valid_img1 = tmp_path / "map_01.png"
    valid_img2 = tmp_path / "map_02.jpg"
    invalid_file = tmp_path / "document.pdf"
    
    # Write some dummy bytes so openCV or the parser considers them readable
    # In a real CV mock, we might patch cv2.imread
    valid_img1.write_bytes(b"dummy image data")
    valid_img2.write_bytes(b"dummy image data")
    invalid_file.write_bytes(b"dummy pdf data")
    
    service = IngestionService()
    
    # Injeta um patch de validacao fotográfica só para o teste não depender de binarios reias
    service._is_valid_image = lambda path: str(path).endswith((".png", ".jpg"))
    service._read_image_matrix = lambda path: np.zeros((100, 100, 3), dtype=np.uint8) if str(path).endswith((".png", ".jpg")) else None
    
    jobs = list(service.process_directory(str(tmp_path)))
    
    assert len(jobs) == 2
    assert all(job.status == JobStatus.PENDING for job in jobs)
    
    files_processed = [j.page.filename for j in jobs]
    assert "map_01.png" in files_processed
    assert "map_02.jpg" in files_processed
    assert "document.pdf" not in files_processed

def test_ingestion_service_handles_corrupt_files(tmp_path: Path):
    corrupt_img = tmp_path / "corrupt.png"
    corrupt_img.write_bytes(b"not an image really")
    
    service = IngestionService()
    
    # Simula falha na leitura da imagem pra gerar FAILED estacional
    def _mock_read(path):
        raise ValueError("Corrupted data")
        
    service._is_valid_image = lambda path: True
    service._read_image_matrix = _mock_read
    
    jobs = list(service.process_directory(str(tmp_path)))
    
    assert len(jobs) == 1
    assert jobs[0].status == JobStatus.FAILED
    assert "Corrupted data" in jobs[0].errors[0]

def test_ingestion_service_invalid_directory():
    service = IngestionService()
    with pytest.raises(NotADirectoryError):
        service.process_directory("/path/to/nowhere/that/doesnt/exist")
