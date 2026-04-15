import os
from pathlib import Path
from typing import Any, Iterator

from src.domain.models import ImageJob, PageImage, JobStatus

class IngestionService:
    """
    Serviço responsável por ler o diretório batch, verificar arquivos válidos
    e forjar a estrutura de trabalho inicial (ImageJob).
    """
    
    def process_directory(self, directory_path: str) -> Iterator[ImageJob]:
        path = Path(directory_path)
        if not path.is_dir():
            raise NotADirectoryError(f"O diretório informado não existe: {directory_path}")
        
        return self._generate_jobs(path)

    def _generate_jobs(self, path: Path) -> Iterator[ImageJob]:
        for file_path in path.iterdir():
            if not file_path.is_file():
                continue
                
            if not self._is_valid_image(file_path):
                continue
                
            job = ImageJob(
                page=PageImage(
                    filepath=str(file_path),
                    filename=file_path.name,
                    image_matrix=None # Sera alimentado logo abaixo
                )
            )
            
            try:
                # Simula a leitura ou parse do binário
                matrix = self._read_image_matrix(file_path)
                job.page.image_matrix = matrix
            except Exception as e:
                job.status = JobStatus.FAILED
                job.errors.append(f"Erro na Ingestão: {str(e)}")
                
            yield job

    def _is_valid_image(self, file_path: Path) -> bool:
        # Regex basico para validacao. Em runtime real, usar cv2 real.
        return file_path.suffix.lower() in [".png", ".jpg", ".jpeg"]
        
    def _read_image_matrix(self, file_path: Path) -> Any:
        import cv2
        # Retorna o shape via OpenCV, caso nulo (corrompido), dispara erro
        img = cv2.imread(str(file_path))
        if img is None:
             raise ValueError("OpenCV retornou None ao analisar o header/dimensões do arquivo.")
        return img
