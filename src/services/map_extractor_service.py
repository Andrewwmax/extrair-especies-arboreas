import cv2
import numpy as np
from pathlib import Path
from src.domain.models import ImageJob, JobStatus, MapRegion

class MapExtractorService:
    """
    Serviço que usa Visão Computacional para distinguir textos de borda da 
    imagem visual principal do mapa, focando na extração do contorno.
    """
    
    def process(self, job: ImageJob) -> ImageJob:
        if job.status != JobStatus.PENDING:
            return job # Ignora processos falhos de ingestão
            
        try:
            image_array = job.page.image_matrix
            if image_array is None:
                raise ValueError("Imagem não contém matriz em memória")
                
            # Gray Scale e Threshold simples
            gray = cv2.cvtColor(image_array, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)
            
            # Busca os contornos (edges)
            contours, hierarchy = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                raise ValueError("Nenhum contorno localizado na tela.")
                
            # --- DEBUG: Salvar os 5 maiores bboxes ---
            # try:
            #     sorted_contours = sorted(contours, key=cv2.contourArea, reverse=True)
            #     top_5 = sorted_contours[:5]
            #     base_dir = Path(job.page.filepath).parent
            #     stem = Path(job.page.filepath).stem
            #     debug_dir = base_dir / f"{stem}_top_bboxes"
            #     debug_dir.mkdir(exist_ok=True)
                
            #     for i, c in enumerate(top_5, start=1):
            #         # Suaviza os contornos para ignorar 'ticks' de borda que grudam no shape principal
            #         peri_c = cv2.arcLength(c, True)
            #         approx_c = cv2.approxPolyDP(c, 0.015 * peri_c, True)
                    
            #         x_i, y_i, w_i, h_i = cv2.boundingRect(approx_c)
            #         debug_img_i = image_array.copy()
                    
            #         # Desenha o poligono suavizado em Azul, e o bbox final em Verde
            #         cv2.drawContours(debug_img_i, [approx_c], -1, (255, 0, 0), 2)
            #         cv2.rectangle(debug_img_i, (x_i, y_i), (x_i+w_i, y_i+h_i), (0, 255, 0), 3)
            #         cv2.imwrite(str(debug_dir / f"{i}.jpg"), debug_img_i)
            # except Exception as debug_error_top5:
            #     pass
            # -----------------------------------------

            # Filtra e tenta achar a maior área provável representativa de mapa
            largest_contour = max(contours, key=cv2.contourArea)
            
            # Aplica a mesma aproximação para o contorno final de produção
            peri = cv2.arcLength(largest_contour, True)
            approx_contour = cv2.approxPolyDP(largest_contour, 0.015 * peri, True)
            
            # Assumimos que o mapa será uma estrutura razoavelmente grande vs textos isolados paramétricos
            area = cv2.contourArea(approx_contour)
            total_img_area = image_array.shape[0] * image_array.shape[1]
            
            # Se for contorno minusculo (menor que 5% da pagina inteira), é fail heuristica
            if area < (total_img_area * 0.05):
                raise ValueError("Não foi possível isolar um bounding box condizente a um mapa na página.")
                
            x, y, w, h = cv2.boundingRect(approx_contour)
            
            # Efetua clip fotográfico (Crop)
            cropped_matrix = image_array[y:y+h, x:x+w]
            
            job.map_region = MapRegion(
                image_matrix_cropped=cropped_matrix,
                width_pixels=w,
                height_pixels=h,
                bounding_box=(x, y, x+w, y+h)
            )
            
            # --- SALVAMENTO INTERMEDIÁRIO DE DEBUG (Validação Manual) ---
            # try:
            #     base_dir = Path(job.page.filepath).parent
            #     stem = Path(job.page.filepath).stem
                
            #     # Salva o crop isolado
            #     crop_path = base_dir / f"{stem}_crop.jpg"
            #     cv2.imwrite(str(crop_path), cropped_matrix)
                
            #     # Salva a imagem original demarcando a região (bounding box vermelho)
            #     debug_img = image_array.copy()
            #     cv2.rectangle(debug_img, (x, y), (x+w, y+h), (0, 0, 255), 5)
            #     bbox_path = base_dir / f"{stem}_bbox.jpg"
            #     cv2.imwrite(str(bbox_path), debug_img)
            # except Exception as debug_error:
            #     # Se falhar o debug, apenas ignoramos para não interromper a pipeline base
            #     pass
                
            job.status = JobStatus.MAP_EXTRACTED
            
        except Exception as e:
            job.status = JobStatus.FAILED
            job.errors.append(f"MapExtractor process falhou: {str(e)}")
            
        return job
