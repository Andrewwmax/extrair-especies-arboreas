from typing import Dict, List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

from src.schemas.sanitizer import SanitizedNomenclature

class GeoPointOutput(BaseModel):
    """
    Representação de coordenadas geográficas extraídas.
    """
    model_config = ConfigDict(extra="forbid")

    latitude: float = Field(..., description="Latitude em graus decimais (WGS84).")
    longitude: float = Field(..., description="Longitude em graus decimais (WGS84).")


class ExportedArtifactsOutput(BaseModel):
    """
    Caminhos para os arquivos espaciais vetoriais gerados no disco.
    """
    model_config = ConfigDict(extra="forbid")

    gpkg_path: Optional[str] = Field(default=None, description="Caminho do arquivo GeoPackage (.gpkg).")
    geojson_path: Optional[str] = Field(default=None, description="Caminho do arquivo GeoJSON (.geojson).")


class OccurrenceRecordOutput(BaseModel):
    """
    Schema de uma ocorrência botânica individual exportada para camadas GIS.
    Contém a localização geográfica e o esquema de metadados florestais.
    """
    model_config = ConfigDict(extra="ignore")

    id: int = Field(..., description="Identificador único ordinal da ocorrência no mapa.")
    latitude: float = Field(..., description="Latitude geográfica.")
    longitude: float = Field(..., description="Longitude geográfica.")
    species_database_source: SanitizedNomenclature = Field(
        ...,
        description="Nomenclatura botânica sanitizada da espécie rastreada (letras e underscore)."
    )
    porte_e_altura: Optional[str] = Field(default=None, description="Porte e altura média do espécime.")
    formato_da_copa: Optional[str] = Field(default=None, description="Morfologia e formato da copa.")
    sistema_radicular: Optional[str] = Field(default=None, description="Tipo e comportamento do sistema radicular.")
    permanencia_das_folhas: Optional[str] = Field(default=None, description="Fenologia foliar (ex: caducifólia, perene).")
    ritmo_de_desenvolvimento: Optional[str] = Field(default=None, description="Velocidade e ritmo de crescimento.")
    contem_bifurcacao_altura: Optional[str] = Field(default=None, description="Altura de bifurcação do fuste.")
    floracao_periodo_e_cor: Optional[str] = Field(default=None, description="Época e coloração de floração.")
    frutificacao_tamanho: Optional[str] = Field(default=None, description="Dimensões e características da frutificação.")
    toxicidade_periculosidade: Optional[str] = Field(default=None, description="Toxicidade ou princípios de risco.")


class JobExecutionOutput(BaseModel):
    """
    Schema do resultado de processamento de um mapa/página pelo pipeline.
    """
    model_config = ConfigDict(extra="forbid")

    job_id: str = Field(..., description="Identificador único (UUID) do job executado.")
    status: str = Field(..., description="Status de conclusão ('EXPORTED', 'FAILED', etc.).")
    species_nomenclature: SanitizedNomenclature = Field(
        ...,
        description="Nomenclatura sanitizada associada ao espécime (letras minúsculas e underscore)."
    )
    confidence_accuracy: Optional[float] = Field(
        default=None,
        description="Grau de confiança/acurácia posicional do georreferenciamento."
    )
    crs_projection: str = Field(
        default="EPSG:4326",
        description="Projeção cartográfica adotada."
    )
    exported_files: ExportedArtifactsOutput = Field(
        default_factory=ExportedArtifactsOutput,
        description="Arquivos vetoriais gerados para esta espécie."
    )
    occurrences_count: int = Field(
        default=0,
        ge=0,
        description="Quantidade de pontos de ocorrência extraídos da página."
    )
    errors: List[str] = Field(
        default_factory=list,
        description="Lista de mensagens de erro caso a execução tenha falhado."
    )


class ConsolidatedVolumeOutput(BaseModel):
    """
    Schema de saída da consolidação de múltiplos mapas em um único dataset de volume.
    """
    model_config = ConfigDict(extra="forbid")

    volume_key: str = Field(..., description="Identificador do volume (ex: 'vol_1', 'vol_2').")
    consolidated_gpkg_path: str = Field(..., description="Caminho do arquivo GeoPackage consolidado.")
    total_occurrences: int = Field(..., ge=0, description="Total de pontos compilados no volume.")
    species_database_sources: List[SanitizedNomenclature] = Field(
        default_factory=list,
        description="Lista de nomenclaturas de espécies incluídas no volume consolidado."
    )


class BatchExecutionSummaryOutput(BaseModel):
    """
    Schema global do resumo de execução de um lote inteiro de processamento.
    """
    model_config = ConfigDict(extra="forbid")

    total_jobs: int = Field(..., ge=0, description="Total de imagens/páginas identificadas.")
    successful_jobs: int = Field(..., ge=0, description="Total de processamentos com sucesso.")
    failed_jobs: int = Field(..., ge=0, description="Total de falhas registradas.")
    jobs: List[JobExecutionOutput] = Field(default_factory=list, description="Detalhes de cada job executado.")
    consolidated_volumes: List[ConsolidatedVolumeOutput] = Field(
        default_factory=list,
        description="Resumos dos volumes consolidados gerados."
    )
