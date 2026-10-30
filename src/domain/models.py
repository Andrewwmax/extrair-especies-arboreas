from enum import Enum
from pathlib import Path
from typing import Any, List, Optional, Tuple
from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.schemas.sanitizer import sanitize_nomenclature

class JobStatus(str, Enum):
    PENDING = "PENDING"
    MAP_EXTRACTED = "MAP_EXTRACTED"
    GEOREFERENCED = "GEOREFERENCED"
    OCCURRENCES_DETECTED = "OCCURRENCES_DETECTED"
    EXPORTED = "EXPORTED"
    FAILED = "FAILED"

class PageImage(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    filepath: str
    filename: str
    image_matrix: Any
    species_nomenclature: Optional[str] = None

    @field_validator("species_nomenclature", mode="before")
    @classmethod
    def validate_nomenclature(cls, v: Any) -> Optional[str]:
        if v is None:
            return None
        sanitized = sanitize_nomenclature(str(v))
        return sanitized if sanitized else None

    @property
    def sanitized_nomenclature(self) -> str:
        if self.species_nomenclature:
            return self.species_nomenclature
        stem = Path(self.filename).stem
        sanitized = sanitize_nomenclature(stem)
        return sanitized if sanitized else "specimen"

class MapRegion(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    image_matrix_cropped: Any
    width_pixels: int
    height_pixels: int
    bounding_box: Tuple[int, int, int, int]

class GeoreferencedRasterExtent(BaseModel):
    crs_projection: str
    affine_transformation_matrix: Tuple[float, float, float, float, float, float]
    confidence_accuracy: float

class GeoPoint(BaseModel):
    latitude: float
    longitude: float

class OccurrenceFeature(BaseModel):
    center_point: GeoPoint

class ImageJob(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    page: PageImage
    status: JobStatus = JobStatus.PENDING
    map_region: Optional[MapRegion] = None
    georef_extent: Optional[GeoreferencedRasterExtent] = None
    occurrences: Optional[List[OccurrenceFeature]] = None
    errors: List[str] = Field(default_factory=list)

    @property
    def nomenclature(self) -> str:
        return self.page.sanitized_nomenclature

