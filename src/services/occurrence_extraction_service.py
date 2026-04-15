from typing import Any, List, Tuple
from shapely.geometry import Point

from src.domain.models import ImageJob, JobStatus, OccurrenceFeature, GeoPoint

class OccurrenceExtractionService:
    def __init__(self, buffer_radius: float):
        self.buffer_radius = buffer_radius
        
    def process(self, job: ImageJob) -> ImageJob:
        if job.status != JobStatus.GEOREFERENCED:
            return job
            
        try:
            pixel_points = self._detect_visual_nodes_in_image(
                job.map_region.image_matrix_cropped,
                job.page.filename
            )
            
            occurrences = []
            
            for (px, py) in pixel_points:
                (lon, lat) = self._apply_affine(px, py, job.georef_extent.affine_transformation_matrix)
                
                center = GeoPoint(longitude=lon, latitude=lat)
                occurrences.append(OccurrenceFeature(center_point=center))

            job.occurrences = occurrences
            job.status = JobStatus.OCCURRENCES_DETECTED
            
        except Exception as e:
            job.status = JobStatus.FAILED
            job.errors.append(f"Erro ao extrair e bufferizar ocorrencias: {str(e)}")
            
        return job

    def _detect_visual_nodes_in_image(self, cropped_image: Any, filename: str) -> List[Tuple[float, float]]:
        import cv2
        import numpy as np
        from pathlib import Path
        
        # Converte opencv BGR para HSV para tolerar variantes de luz no verde
        hsv_image = cv2.cvtColor(cropped_image, cv2.COLOR_BGR2HSV)
        
        # Ranger focado em matizes esverdeados
        lower_green = np.array([35, 50, 50])
        upper_green = np.array([85, 255, 255])
        
        mask = cv2.inRange(hsv_image, lower_green, upper_green)
        
        # Filtros de morfologia para limpar ruidos pequenos (texturas, pixels pretos mal escaneados)
        kernel = np.ones((3,3), np.uint8)
        mask_cleaned = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask_cleaned = cv2.morphologyEx(mask_cleaned, cv2.MORPH_CLOSE, kernel)
        
        # --- NOVO ALGORITMO: DISTANCE TRANSFORM + LOCAL MAXIMA ---
        # Resolve o problema das bolhas coladas gerarem apenas 1 centro.
        
        # 1. Calcula a distância matemática de cada pixel verde até a borda (fundo escuro) mais próxima.
        # No centro geográfico de um círculo sobreposto haverá um "pico" de distância.
        dist_transform = cv2.distanceTransform(mask_cleaned, cv2.DIST_L2, 5)
        
        # 2. Encontra os "picos locais" usando uma dilatação (matemática morfológica fantástica).
        # Um pixel é um pico local se o valor dele for igual ao valor máximo num raio vizinho.
        peak_kernel = np.ones((5,5), np.uint8)
        local_max = cv2.dilate(dist_transform, peak_kernel)
        
        # Matriz booleana limitando aos picos verdadeiros e excluindo bordas falsas (dist > 2)
        peaks_mask = np.uint8((dist_transform == local_max) & (dist_transform > 2)) * 255
        
        # 3. Infla (dilata) os micropicos em pequenas circunferências de 3x3 
        # Isso revela/aumenta os pontos visualmente no debug e impede fusões matemáticas (m00 == 0)
        fat_peak_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3,3))
        peaks_mask = cv2.dilate(peaks_mask, fat_peak_kernel, iterations=1)
        
        # Acha bordas das ilhotas de picos (que agora estão bem visíveis)
        contours, _ = cv2.findContours(peaks_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        points = []
        
        # Configurar debug visual
        base_dir = Path("bases/debug_occurrences")
        base_dir.mkdir(parents=True, exist_ok=True)
        img_stem = Path(filename).stem
        
        # Canvas de anotações
        canvas_debug = cropped_image.copy()
        
        for contour in contours:
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cx = float(M["m10"] / M["m00"])
                cy = float(M["m01"] / M["m00"])
            else:
                # Contornos microscópicos onde o cálculo integral da área geométrica zera
                # Falha garantida! Usamos o centro do retângulo elástico.
                x, y, w, h = cv2.boundingRect(contour)
                cx = float(x + w / 2.0)
                cy = float(y + h / 2.0)
                
            points.append((cx, cy))
            cv2.circle(canvas_debug, (int(cx), int(cy)), 15, (0, 0, 255), 2)  # Círculo vermelho oco
            cv2.circle(canvas_debug, (int(cx), int(cy)), 2, (0, 0, 255), -1)  # Miolo central
                
        # --- EXPORTAR ROTINAS DE DEBUG PARA AVALIAÇÃO MANUAL DO USUÁRIO ---
        try:
            # Normalizar a máscara analítica de distancia para ser visível num JPG (0-255 grayscale)
            # Normalização é necessária porque dist_transform tem valores de float quebrados
            dist_visual = cv2.normalize(dist_transform, None, 255, 0, cv2.NORM_MINMAX, cv2.CV_8U)
            
            cv2.imwrite(str(base_dir / f"{img_stem}_1_mask_raw.jpg"), mask)
            cv2.imwrite(str(base_dir / f"{img_stem}_2_mask_clean.jpg"), mask_cleaned)
            cv2.imwrite(str(base_dir / f"{img_stem}_3_dist_measure.jpg"), dist_visual)
            cv2.imwrite(str(base_dir / f"{img_stem}_4_peaks_isolated.jpg"), peaks_mask)
            cv2.imwrite(str(base_dir / f"{img_stem}_5_resultado_final.jpg"), canvas_debug)
        except Exception as write_err:
            pass
            
        return points

    def _apply_affine(self, px: float, py: float, matrix: Tuple[float, float, float, float, float, float]) -> Tuple[float, float]:
        a, b, c, d, e, f = matrix
        lon = (px * a) + (py * b) + c
        lat = (px * d) + (py * e) + f
        return lon, lat
