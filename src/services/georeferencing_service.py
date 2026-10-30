import csv
import numpy as np
import os

from pathlib import Path
from typing import Any, Tuple, Optional
from rasterio.control import GroundControlPoint
from rasterio.transform import from_gcps
from rasterio.warp import calculate_default_transform, reproject, Resampling
from dotenv import load_dotenv

load_dotenv()

DEFAULT_CRS = os.environ.get("DEFAULT_EXPORT_PROJECTION", "EPSG:4326")

from src.domain.models import ImageJob, JobStatus, GeoreferencedRasterExtent
from src.core.volume_detector import resolve_volume_key

class GeoreferencingService:
    def __init__(self, default_crs: str = DEFAULT_CRS, default_volume: Optional[str] = None):
        self.default_crs = default_crs
        self.default_volume = default_volume
        
    def process(self, job: ImageJob) -> ImageJob:
        if job.status != JobStatus.MAP_EXTRACTED:
            return job
            
        try:
            vol_key = self._get_vol_key(job.page.filepath, job.page.filename)
            gcps = self._load_gcps(vol_key)
            
            if gcps:
                # 1. Carregou GCPs mapeados no arquivo original. Precisamos transladálos para o Box cortado.
                lon_min, lon_max, lat_max, lat_min = self._get_bounds_for_vol(vol_key)
                shifted_gcps = self._shift_gcps_for_crop(
                    gcps=gcps,
                    bounds=(lon_min, lon_max, lat_max, lat_min),
                    curr_w=job.map_region.width_pixels,
                    curr_h=job.map_region.height_pixels
                )
                
                # 2. Computa a transformação e reprojeta usando gdalwarp Polynomial 2
                warped_matrix, matrix = self._warp_image_poly2(
                    job.map_region.image_matrix_cropped, 
                    shifted_gcps, 
                    Path(job.page.filename).stem
                )
                job.map_region.image_matrix_cropped = warped_matrix
                conf = 0.99
            else:
                matrix, conf = self._calculate_matrix_based_on_image(
                    job.map_region.image_matrix_cropped, 
                    job.page.filepath or job.page.filename
                )
            
            job.georef_extent = GeoreferencedRasterExtent(
                crs_projection=self.default_crs,
                affine_transformation_matrix=matrix,
                confidence_accuracy=conf
            )
            job.status = JobStatus.GEOREFERENCED
        except Exception as e:
            job.status = JobStatus.FAILED
            job.errors.append(f"Georeferencing Error: {str(e)}")
            
        return job

    def _get_vol_key(self, *candidates: Any) -> str:
        return resolve_volume_key(*candidates, self.default_volume)

    def _get_bounds_for_vol(self, vol_key: str) -> Tuple[float, float, float, float]:
        # bounds_by_vol = {
        #     "vol_1": (-75.8274882255207530, -31.3684550309301997, 7.6365818506124530, -36.2001026728377227),
        #     "vol_2": (-75.1157744157132186, -30.8987497823626995, 6.5308707086118787, -34.9647914646573739),
        #     "vol_3": (-74.6293572589996614, -29.0572352606798319, 5.4755556006994750, -33.9735563903011268),
        #     "vol_4": (-78.1365061627980140, -27.4518562431632631, 5.9574174216780609, -34.3303812323905859),
        #     "vol_5": (-74.5903184875647156, -34.6009770502364375, 6.1226097255169964, -34.2821538391366971),
        # }
        bounds_by_vol = {
            "vol_1": (-75.5274882255207530, -31.7084550309301997, 7.6365818506124530, -36.0001026728377227), # cerca de 35 para mais, ajuste fino
            "vol_2": (-75.0857744157132186, -31.4587497823626995, 6.5308707086118787, -34.9647914646573739),
            "vol_3": (-74.6293572589996614, -29.0572352606798319, 5.4755556006994750, -33.9735563903011268),
            "vol_4": (-78.1365061627980140, -27.4518562431632631, 5.9574174216780609, -34.3303812323905859),
            "vol_5": (-74.5903184875647156, -34.2409770502364375, 6.0026097255169964, -34.5021538391366971),
        }
        return bounds_by_vol.get(vol_key, bounds_by_vol["vol_1"])

    def _load_gcps(self, vol_key: str) -> Optional[list[GroundControlPoint]]:
        points_file = Path(f"bases/gcps/{vol_key}.points")
        if not points_file.exists():
            return None
            
        gcps = []
        with open(points_file, 'r') as f:
            reader = csv.reader(f)
            for i, row in enumerate(reader):
                if not row or row[0].startswith("mapX") or row[0].startswith("#"):
                    continue
                try:
                    mapX, mapY, pixelX, pixelY, enable = map(float, row[:5])
                    if enable == 1.0:
                        gcps.append(GroundControlPoint(row=abs(pixelY), col=pixelX, x=mapX, y=mapY, id=str(i)))
                except Exception:
                    continue
        return gcps if gcps else None

    def _shift_gcps_for_crop(self, gcps: list[GroundControlPoint], bounds: Tuple[float, float, float, float], curr_w: int, curr_h: int) -> list[GroundControlPoint]:
        lon_min, lon_max, lat_max, lat_min = bounds
        
        # Descobre ondem a moldura do mapa estava localizada na imagem referencial original
        # usando as coordenadas geográficas fixas e os GCPs.
        m_ref = from_gcps(gcps)
        m_ref_inv = ~m_ref
        
        ref_x, ref_y = m_ref_inv * (lon_min, lat_max)
        ref_xmax, ref_ymax = m_ref_inv * (lon_max, lat_min)
        
        ref_w = ref_xmax - ref_x
        ref_h = ref_ymax - ref_y
        
        shifted_gcps = []
        for g in gcps:
            # Re-projeção relativa: O ponto (g.col, g.row) estava a uma proporção x/w da largura total da moldura.
            new_col = (g.col - ref_x) * (curr_w / ref_w)
            new_row = (g.row - ref_y) * (curr_h / ref_h)
            shifted_gcps.append(GroundControlPoint(row=new_row, col=new_col, x=g.x, y=g.y, id=g.id))
            
        return shifted_gcps



    def _calculate_matrix_based_on_image(self, cropped_image: Any, filename: str) -> Tuple[Tuple[float, float, float, float, float, float], float]:
        """
        Calcula os parâmetros Raster assumindo que o bbox fotográfico recortado representa
        majoritariamente a região do território nacional brasileiro.
        A extensão cartográfica exata varia de acordo com o Livro/Volume (inferido pelo nome do arquivo).
        """
        height, width = cropped_image.shape[:2]
        
        vol_key = self._get_vol_key(filename.lower())
        lon_min, lon_max, lat_max, lat_min = self._get_bounds_for_vol(vol_key)

        # Matriz afim convencional: (a, b, c, d, e, f) -> ax+by+c, dx+ey+f
        scale_lon = (lon_max - lon_min) / float(width)
        scale_lat = (lat_min - lat_max) / float(height) # Valerá negativo
        
        affine_matrix = (
            scale_lon,
            0.0,        
            lon_min,    
            0.0,        
            scale_lat,  
            lat_max     
        )
        
        # Ratio heuristico para medir confiança
        aspect_ratio_geo = abs(lon_max - lon_min) / abs(lat_max - lat_min)
        aspect_ratio_px = width / float(height)
        
        ratio = min(aspect_ratio_px, aspect_ratio_geo) / max(aspect_ratio_px, aspect_ratio_geo)
        confidence = float(ratio * 0.90) # Penalty base
        
        return affine_matrix, confidence

    def _warp_image_poly2(self, image_array: np.ndarray, gcps: list[GroundControlPoint], stem_name: str) -> Tuple[np.ndarray, Tuple[float, float, float, float, float, float]]:
        import cv2
        import subprocess
        import rasterio
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmpdir:
            src_path = Path(tmpdir) / f"{stem_name}_src.tif"
            vrt_path = Path(tmpdir) / f"{stem_name}.vrt"
            dst_path = Path(tmpdir) / f"{stem_name}_dst.tif"

            # 1. Exporta matriz recortada momentaneamente
            cv2.imwrite(str(src_path), image_array)

            # 2. Assinala os GCPs no metadata usando VRT (virtual dataset gdal) via Gdal Translate
            cmd_gcp = ["gdal_translate", "-of", "VRT", "-a_srs", DEFAULT_CRS]
            for g in gcps:
                cmd_gcp.extend(["-gcp", str(g.col), str(g.row), str(g.x), str(g.y)])
            cmd_gcp.extend([str(src_path), str(vrt_path)])

            subprocess.run(cmd_gcp, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            # 3. Faz a extração polinomial grau 2 para planificacao exata
            cmd_warp = ["gdalwarp", "-t_srs", DEFAULT_CRS, "-order", "2", str(vrt_path), str(dst_path), "-overwrite"]
            subprocess.run(cmd_warp, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            # 4. Ingesta a imagem fisicamente corrigida
            with rasterio.open(str(dst_path)) as ds:
                affine_transform = ds.transform
                matrix = tuple(affine_transform)[:6]
                warped_img = ds.read()
                # Compatibiliza dimensões canais com OpenCV padrao => (H, W, C)
                warped_img = np.transpose(warped_img, (1, 2, 0))
                
        return warped_img, matrix
