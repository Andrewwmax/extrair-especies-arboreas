import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
import pandas as pd
import geopandas as gpd

from src.schemas.sanitizer import sanitize_nomenclature
from src.core.volume_detector import resolve_volume_key

logger = logging.getLogger("FloraBatch")

class VolumeConsolidationService:
    def __init__(self, output_dir: str, volume_hint: Optional[str] = None):
        self.output_dir = Path(output_dir)
        self.default_volume = resolve_volume_key(volume_hint, self.output_dir)

    def process(self):
        if not self.output_dir.exists():
            logger.error(f"Diretório de output não encontrado para consolidação: {self.output_dir}")
            return
            
        gpkg_files = list(self.output_dir.glob("*.gpkg"))
        if not gpkg_files:
            logger.info("Nenhum arquivo GIS encontrado para consolidação.")
            return
            
        logger.info(f"Iniciando pós-processamento de {len(gpkg_files)} arquivos parciais.")
        
        # Agrupamento por Volume
        volume_groups: Dict[str, List[gpd.GeoDataFrame]] = {}
        
        for file_path in gpkg_files:
            filename = file_path.name
            
            # Ignorar arquivos já consolidados!
            if "consolidated" in filename:
                continue
                
            vol_key = self._get_vol_key(file_path)
            
            # Recuperar Nome da Espécie/Base
            species_db_source = filename.split("_acc_")[0] if "_acc_" in filename else filename.replace(".gpkg", "")
            
            try:
                gdf = gpd.read_file(str(file_path))
                if gdf.empty:
                    continue
                    
                # Adiciona a coluna rastreável de onde aquela geometria veio com nomenclatura sanitizada
                gdf["species_database_source"] = sanitize_nomenclature(species_db_source)
                
                if vol_key not in volume_groups:
                    volume_groups[vol_key] = []
                    
                volume_groups[vol_key].append(gdf)
            except Exception as e:
                logger.warning(f"Erro ao ler pacote gpkg individual {filename}: {e}")
                
        # Junção em massa e gravação
        for vol_key, list_of_gdfs in volume_groups.items():
            if not list_of_gdfs:
                continue
                
            logger.info(f"Mesclando geometrias do bloco: {vol_key}...")
            
            # Concatena GDFs usando pandas nativo para manter CRS e colunas
            merged_gdf = gpd.GeoDataFrame(pd.concat(list_of_gdfs, ignore_index=True), crs=list_of_gdfs[0].crs)
            
            # Expande o Schema para a Taxonomia Botânica desejada (Trilhas do Vazio)
            merged_gdf = self._apply_forest_schema(merged_gdf)
            
            out_filename = f"{vol_key}_consolidated.gpkg"
            out_path = self.output_dir / out_filename
            
            try:
                merged_gdf.to_file(out_path, driver="GPKG")
                logger.info(f"Sucesso: {out_filename} salvo com {len(merged_gdf)} ocorrências.")
            except Exception as e:
                logger.error(f"Falha na exportação do consolidado final {vol_key}: {e}")

    def _get_vol_key(self, path_or_name: Any) -> str:
        return resolve_volume_key(path_or_name, getattr(path_or_name, "name", None), self.default_volume)

    def _apply_forest_schema(self, gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
        schema_columns = [
            'porte_e_altura', 
            'formato_da_copa', 
            'sistema_radicular', 
            'permanencia_das_folhas', 
            'ritmo_de_desenvolvimento',
            'contem_bifurcacao_altura', 
            'floracao_periodo_e_cor', 
            'frutificacao_tamanho', 
            'toxicidade_periculosidade'
        ]
        
        for col in schema_columns:
            if col not in gdf.columns:
                gdf[col] = pd.NA # Usando valor Nulo neutro global do pandas
        
        # Opcional: Garante tipagem de texto (string) explícita inclusive pro contem_bifurcacao_altura para comportar texto puro ou N/A
        for col in schema_columns:
             gdf[col] = gdf[col].astype('string')
             
        # Também atualiza species_database_source
        if "species_database_source" in gdf.columns:
             gdf["species_database_source"] = gdf["species_database_source"].astype('string')
             
        return gdf
