from pathlib import Path
import os
import pytest
from src.domain.models import ImageJob, JobStatus, GeoreferencedRasterExtent, MapRegion, PageImage, OccurrenceFeature, GeoPoint
from src.services.export_gis_service import ExportGisService

def build_job_occurrences():
    page = PageImage(filepath="mock_file.png", filename="mock_file.png", image_matrix=None)
    job = ImageJob(page=page, status=JobStatus.OCCURRENCES_DETECTED)
    job.georef_extent = GeoreferencedRasterExtent(
        crs_projection="EPSG:4326",
        affine_transformation_matrix=(1.0, 0.0, 0.0, 0.0, 1.0, 0.0),
        confidence_accuracy=0.99
    )
    
    # 2 mock occurrences
    occs = []
    p1 = GeoPoint(longitude=10, latitude=20)
    occs.append(OccurrenceFeature(center_point=p1))
    job.occurrences = occs
    
    return job

def test_export_ignores_unready_jobs(tmp_path: Path):
    job = ImageJob(page=PageImage(filepath="mock.png", filename="mock.png", image_matrix=None), status=JobStatus.PENDING)
    service = ExportGisService(output_dir=str(tmp_path))
    res = service.process(job)
    
    assert res.status == JobStatus.PENDING

def test_export_generates_files(tmp_path: Path):
    job = build_job_occurrences()
    service = ExportGisService(output_dir=str(tmp_path))
    
    res = service.process(job)
    
    assert res.status == JobStatus.EXPORTED
    
    # Check if files exist. Name should include mock_file and acc 99
    expected_gpkg = tmp_path / "mock_file_acc_0_99.gpkg"
    expected_json = tmp_path / "mock_file_acc_0_99.geojson"
    
    # Our mock service writes dummy files if geopandas is not fully tested
    # Or actuall files
    assert expected_gpkg.exists()
    assert expected_json.exists()

def test_export_handles_failure(tmp_path: Path):
    job = build_job_occurrences()
    service = ExportGisService(output_dir="/invalid/system/path/that/does/not/exist/999")
    
    res = service.process(job)
    
    assert res.status == JobStatus.FAILED
    assert "No such file or directory" in res.errors[0] or "does not exist" in res.errors[0] or "invalid" in res.errors[0].lower()
