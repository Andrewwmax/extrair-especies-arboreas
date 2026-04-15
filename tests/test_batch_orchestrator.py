import pytest
from src.domain.models import ImageJob, PageImage, JobStatus
from src.domain.orchestrator import BatchOrchestrator

class MockService:
    def __init__(self, target_status):
        self.target_status = target_status
        
    def process(self, job):
        if job.status == JobStatus.FAILED:
            return job
        job.status = self.target_status
        return job

class BadMockService(MockService):
    def process(self, job):
        raise RuntimeError("Fatal OpenCv Error segfault simulated")

def test_orchestrator_loops_successfully():
    j1 = ImageJob(page=PageImage(filepath="1", filename="1", image_matrix=None))
    j2 = ImageJob(page=PageImage(filepath="2", filename="2", image_matrix=None))
    
    orch = BatchOrchestrator(
        ingestion=None,
        map_extractor=MockService(JobStatus.MAP_EXTRACTED),
        georef=MockService(JobStatus.GEOREFERENCED),
        occurrence=MockService(JobStatus.OCCURRENCES_DETECTED),
        exporter=MockService(JobStatus.EXPORTED)
    )
    
    orch.ingestion = type('obj', (object,), {'process_directory': lambda self, d: [j1, j2]})()
    
    res = orch.run("/dummy/dir")
    
    assert len(res) == 2
    assert res[0].status == JobStatus.EXPORTED
    assert res[1].status == JobStatus.EXPORTED

def test_orchestrator_isolates_failures():
    j1 = ImageJob(page=PageImage(filepath="1", filename="1", image_matrix=None))
    j2 = ImageJob(page=PageImage(filepath="2", filename="2", image_matrix=None))
    
    def picky_extract(self, job):
        if job.page.filepath == "1":
            raise ValueError("Corrupt file 1 specifically")
        job.status = JobStatus.MAP_EXTRACTED
        return job
        
    m_extract = type('obj', (object,), {'process': picky_extract})()
    
    orch = BatchOrchestrator(
        ingestion=type('obj', (object,), {'process_directory': lambda self, d: [j1, j2]})(),
        map_extractor=m_extract,
        georef=MockService(JobStatus.GEOREFERENCED),
        occurrence=MockService(JobStatus.OCCURRENCES_DETECTED),
        exporter=MockService(JobStatus.EXPORTED)
    )
    
    res = orch.run("/dummy/dir")
    
    assert res[0].status == JobStatus.FAILED
    assert "Corrupt file 1" in res[0].errors[0]
    
    # Image 2 should have completed fully despite image 1 failing
    assert res[1].status == JobStatus.EXPORTED
