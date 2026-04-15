import pytest
from src.domain.models import ImageJob, JobStatus, GeoreferencedRasterExtent, MapRegion, PageImage
from src.services.occurrence_extraction_service import OccurrenceExtractionService

def build_job_georeferenced():
    page = PageImage(filepath="mock", filename="mock", image_matrix=None)
    job = ImageJob(page=page, status=JobStatus.GEOREFERENCED)
    job.map_region = MapRegion(
        image_matrix_cropped=None,
        width_pixels=200,
        height_pixels=200,
        bounding_box=(0, 0, 200, 200)
    )
    job.georef_extent = GeoreferencedRasterExtent(
        crs_projection="EPSG:4326",
        affine_transformation_matrix=(1.0, 0.0, -50.0, 0.0, 1.0, -20.0),
        confidence_accuracy=1.0
    )
    return job

def test_occurrence_skips_unready_jobs():
    job = ImageJob(page=PageImage(filepath="mock", filename="mock", image_matrix=None), status=JobStatus.PENDING)
    service = OccurrenceExtractionService(buffer_radius=100)
    res = service.process(job)
    
    assert res.status == JobStatus.PENDING
    assert res.occurrences is None

def test_occurrence_detects_and_buffers():
    job = build_job_georeferenced()
    service = OccurrenceExtractionService(buffer_radius=100)
    
    # Mocking internal detection to return 1 point exactly at pixel 0,0
    service._detect_visual_nodes_in_image = lambda img, fname: [(0, 0)]
    
    res = service.process(job)
    
    assert res.status == JobStatus.OCCURRENCES_DETECTED
    assert len(res.occurrences) == 1
    
    # Check affin transformation result via dummy mock (0*1-50, 0*1-20 -> -50, -20)
    occurrence = res.occurrences[0]
    assert occurrence.center_point.longitude == -50.0
    assert occurrence.center_point.latitude == -20.0

def test_occurrence_handles_no_points():
    job = build_job_georeferenced()
    service = OccurrenceExtractionService(buffer_radius=100)
    
    service._detect_visual_nodes_in_image = lambda img, fname: []
    res = service.process(job)
    
    assert res.status == JobStatus.OCCURRENCES_DETECTED
    assert len(res.occurrences) == 0
