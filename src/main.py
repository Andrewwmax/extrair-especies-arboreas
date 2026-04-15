import click
import logging
import os
from dotenv import load_dotenv

from src.logs.the_logger import LoggerManager
from src.services.ingestion_service import IngestionService
from src.services.map_extractor_service import MapExtractorService
from src.services.georeferencing_service import GeoreferencingService
from src.services.occurrence_extraction_service import OccurrenceExtractionService
from src.services.export_gis_service import ExportGisService
from src.services.volume_consolidation_service import VolumeConsolidationService
from src.domain.orchestrator import BatchOrchestrator

# Setup Logger customizado
logger = LoggerManager(
    name="FloraBatch",
    level=LoggerManager.INFO,
    log_file="src/logs/info.log",
    rotation_type="size",
    console=True,
    backup_count=10
).get_logger()

# Load fallbacks
load_dotenv()
DEFAULT_RADIUS = float(os.environ.get("DEFAULT_BUFFER_RADIUS_KM", "0.1"))
DEFAULT_CRS = os.environ.get("DEFAULT_EXPORT_PROJECTION", "EPSG:4326")

@click.command()
@click.option('--dir', required=True, type=click.Path(exists=True, file_okay=False, dir_okay=True), help="Caminho para o diretorio de imagens extraidas.")
@click.option('--radius', type=float, default=DEFAULT_RADIUS, help="Raio do Buffer de area da folha. Default via ENV.")
@click.option('--crs', type=str, default=DEFAULT_CRS, help="Sistema de projeção usado como base cartografica nativa do batch.")
def cli(dir, radius, crs):
    """
    Flora Extraction Batch Pipeline V1
    Extrator de mapas fotograficos para atributos vetorizados GIS (.gpkg, .geojson).
    """
    logger.info(f"Iniciando processamento na raiz {dir} com Raio={radius} e CRS={crs}")
    
    ingestion = IngestionService()
    map_extractor = MapExtractorService()
    georef = GeoreferencingService(default_crs=crs)
    occurrence = OccurrenceExtractionService(buffer_radius=radius)
    
    # Exporta para uma pasta chamada 'processed' dentro do diretório de origem
    processed_dir = os.path.join(dir, "processed")
    exporter = ExportGisService(output_dir=processed_dir)
    
    orch = BatchOrchestrator(
        ingestion=ingestion,
        map_extractor=map_extractor,
        georef=georef,
        occurrence=occurrence,
        exporter=exporter
    )
    
    orch.run(directory_path=dir)
    
    logger.info("Etapa primaria terminada. Convocando servico de consolidação de metadados botânicos...")
    consolidation_service = VolumeConsolidationService(output_dir=processed_dir)
    consolidation_service.process()
    
    logger.info("Batch CLI Finalizada totalmente.")

if __name__ == '__main__':
    cli()
