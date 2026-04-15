import logging
from typing import List

from src.domain.models import ImageJob, JobStatus


logger = logging.getLogger("FloraBatch")

class BatchOrchestrator:
    def __init__(self, ingestion, map_extractor, georef, occurrence, exporter):
        self.ingestion = ingestion
        self.map_extractor = map_extractor
        self.georef = georef
        self.occurrence = occurrence
        self.exporter = exporter


    def _process_single_job(self, job: ImageJob) -> ImageJob:
        # Step 1: Map Extract
        try:
            job = self.map_extractor.process(job)
        except Exception as e:
            self._fail_job(job, f"MapExtractor exception nao tratada: {e}")
            
        # Step 2: Georef
        try:
            job = self.georef.process(job)
        except Exception as e:
            self._fail_job(job, f"Georef exception nao tratada: {e}")
            
        # Step 3: Occurrence
        try:
            job = self.occurrence.process(job)
        except Exception as e:
            self._fail_job(job, f"Occurrence exception nao tratada: {e}")
            
        # Step 4: Export
        try:
            job = self.exporter.process(job)
        except Exception as e:
            self._fail_job(job, f"Exporter exception nao tratada: {e}")
            
        if job.status == JobStatus.FAILED:
            logger.warning(f"  -> FALHA: {job.page.filename} ignorada. Motivo: {job.errors[-1] if job.errors else 'Desconhecido'}")
        else:
            logger.info(f"  -> SUCESSO: {job.page.filename} exportada.")
            
        # Limpa a matriz da memória para que apenas o atual ocupe memória pesada
        job.page.image_matrix = None
        return job

    def run(self, directory_path: str) -> List[ImageJob]:
        logger.info(f"Iniciando lote de extacao na pasta: {directory_path}")
        
        try:
            jobs_iter = iter(self.ingestion.process_directory(directory_path))
        except Exception as e:
            logger.error(f"Falha fatal na leitura do diretório: {e}")
            return []
            
        import concurrent.futures
        import itertools
        import os
        
        max_workers = os.cpu_count() or 4
        logger.info(f"Iniciando processamento em pool paralelo com {max_workers} threads...")
        
        processed_jobs = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            while True:
                # O chunk restringe a leitura a apenas MAX items do iterador (Generator),
                # prevenindo assim o estrangulamento da memória (OOM). 
                chunk = list(itertools.islice(jobs_iter, max_workers * 2))
                if not chunk:
                    break
                
                for job in chunk:
                    logger.info(f"[Enfileirando] {job.page.filename}...")
                    
                for job_result in executor.map(self._process_single_job, chunk):
                    processed_jobs.append(job_result)
                
        logger.info("Lote finalizado.")
        return processed_jobs

    def _fail_job(self, job: ImageJob, msg: str):
        job.status = JobStatus.FAILED
        job.errors.append(msg)
