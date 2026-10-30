import os
import io
import geopandas as gpd
from shapely.geometry import Point, Polygon
from pathlib import Path

from src.domain.models import ImageJob, JobStatus

class ExportGisService:
    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
            
    def process(self, job: ImageJob) -> ImageJob:
        if job.status != JobStatus.OCCURRENCES_DETECTED:
            return job
            
        try:
            if not self.output_dir.exists():
                self.output_dir.mkdir(parents=True, exist_ok=True)
                
            # Prepare Geopandas DataFrames
            records = []
            for idx, occ in enumerate(job.occurrences):
                geom_pt = Point(occ.center_point.longitude, occ.center_point.latitude)
                
                records.append({
                    "id": idx,
                    "geometry": geom_pt,
                    "center_lat": occ.center_point.latitude,
                    "center_lon": occ.center_point.longitude
                })
                
            gdf = gpd.GeoDataFrame(records, crs=job.georef_extent.crs_projection)
            
            # Format filename using sanitized nomenclature (lowercase letters + underscore)
            base_name = job.page.sanitized_nomenclature
            acc = str(round(job.georef_extent.confidence_accuracy, 2)).replace(".", "_")
            out_filename = f"{base_name}_acc_{acc}"
            
            # Save files
            gpkg_path = self.output_dir / f"{out_filename}.gpkg"
            json_path = self.output_dir / f"{out_filename}.geojson"
            
            # Force I/O
            gdf.to_file(gpkg_path, driver="GPKG")
            gdf.to_file(json_path, driver="GeoJSON")
            
            job.status = JobStatus.EXPORTED
            
        except Exception as e:
            job.status = JobStatus.FAILED
            job.errors.append(f"Export Failed: {str(e)}")
            
        return job
