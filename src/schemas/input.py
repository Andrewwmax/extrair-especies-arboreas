from pathlib import Path
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.schemas.sanitizer import SanitizedNomenclature

class PageImageInput(BaseModel):
    """
    Schema de validação para uma imagem individual de página a ser processada.
    """
    model_config = ConfigDict(extra="forbid")

    filepath: str = Field(..., description="Caminho completo para o arquivo da imagem.")
    filename: str = Field(..., description="Nome do arquivo com extensão.")
    species_nomenclature: Optional[SanitizedNomenclature] = Field(
        default=None,
        description="Nomenclatura botânica sanitizada (opcional, inferida do nome do arquivo se ausente)."
    )


class BatchExecutionInput(BaseModel):
    """
    Schema de validação de entrada para inicialização de processamento em lote (Batch).
    Utilizado por sistemas externos para disparar pipelines orquestrados.
    """
    model_config = ConfigDict(extra="forbid")

    directory_path: str = Field(
        ...,
        description="Caminho do diretório contendo as páginas de mapas a serem processadas."
    )
    buffer_radius_km: float = Field(
        default=0.1,
        gt=0.0,
        description="Raio em quilômetros para a área de influência (buffer) das ocorrências."
    )
    crs_projection: str = Field(
        default="EPSG:4326",
        pattern=r"^EPSG:\d+$",
        description="Sistema de Referência de Coordenadas (CRS) cartográfico (ex: 'EPSG:4326')."
    )
    species_nomenclature_override: Optional[SanitizedNomenclature] = Field(
        default=None,
        description="Sobrescrita explícita de nomenclatura botânica para todos os itens do lote."
    )

    @field_validator("directory_path")
    @classmethod
    def validate_directory_format(cls, v: str) -> str:
        clean = v.strip()
        if not clean:
            raise ValueError("O caminho do diretório não pode ser vazio.")
        return clean


class SingleImageJobInput(BaseModel):
    """
    Schema de entrada para requisição de processamento sob demanda de uma única imagem (ex: chamada via API REST).
    """
    model_config = ConfigDict(extra="forbid")

    image_path: str = Field(..., description="Caminho absoluto ou relativo da imagem.")
    filename: str = Field(..., description="Nome identificador do arquivo.")
    species_nomenclature: Optional[SanitizedNomenclature] = Field(
        default=None,
        description="Nomenclatura da espécie botânica associada ao mapa (sanitizada)."
    )
    buffer_radius_km: float = Field(
        default=0.1,
        gt=0.0,
        description="Raio em km para o buffer geográfico."
    )
    crs_projection: str = Field(
        default="EPSG:4326",
        pattern=r"^EPSG:\d+$",
        description="Projeção cartográfica."
    )
