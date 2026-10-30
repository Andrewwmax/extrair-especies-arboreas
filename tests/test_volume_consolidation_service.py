from pathlib import Path
import os
import pytest
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
from src.services.volume_consolidation_service import VolumeConsolidationService

def test_consolidation_service_merges_and_applies_schema(tmp_path: Path):
    # Setup: Create 2 mock GPKG files for vol_1 and 1 for vol_2
    
    # Vol 1 - Sp 1
    gdf_v1_sp1 = gpd.GeoDataFrame({
        "id": [0],
        "geometry": [Point(10, 10)],
        "center_lat": [10],
        "center_lon": [10]
    }, crs="EPSG:4326")
    gdf_v1_sp1.to_file(tmp_path / "ipê_roxo_vol_1_acc_0_99.gpkg", driver="GPKG")
    
    # Vol 1 - Sp 2
    gdf_v1_sp2 = gpd.GeoDataFrame({
        "id": [0, 1],
        "geometry": [Point(20, 20), Point(21, 21)],
        "center_lat": [20, 21],
        "center_lon": [20, 21]
    }, crs="EPSG:4326")
    gdf_v1_sp2.to_file(tmp_path / "pau_brasil_vol_1_acc_0_80.gpkg", driver="GPKG")
    
    # Vol 2 - Sp 1
    gdf_v2_sp1 = gpd.GeoDataFrame({
        "id": [0],
        "geometry": [Point(30, 30)],
        "center_lat": [30],
        "center_lon": [30]
    }, crs="EPSG:4326")
    gdf_v2_sp1.to_file(tmp_path / "jacaranda_vol_2_acc_0_99.gpkg", driver="GPKG")
    
    # Execute Service
    service = VolumeConsolidationService(output_dir=str(tmp_path))
    service.process()
    
    # Verification
    expected_vol_1 = tmp_path / "vol_1_consolidated.gpkg"
    expected_vol_2 = tmp_path / "vol_2_consolidated.gpkg"
    
    assert expected_vol_1.exists()
    assert expected_vol_2.exists()
    
    # Verify contents Schema
    result_v1 = gpd.read_file(expected_vol_1)
    assert len(result_v1) == 3 # 1 pt (ipe) + 2 pts (pau brasil)
    assert "species_database_source" in result_v1.columns
    assert "porte_e_altura" in result_v1.columns
    assert "contem_bifurcacao_altura" in result_v1.columns
    
    # Check typing and tracking com nomenclatura sanitizada (somente letras minúsculas e underscore)
    sources = result_v1["species_database_source"].tolist()
    assert "ipe_roxo_vol" in sources
    assert "pau_brasil_vol" in sources

def test_consolidation_service_ignores_empty_dir(tmp_path: Path):
    service = VolumeConsolidationService(output_dir=str(tmp_path))
    # Should not crash
    service.process()

def test_consolidation_detects_volume_from_folder_structure(tmp_path: Path):
    # Simula a estrutura exata do Volume 3 com o murici
    v3_dir = tmp_path / "especies-arboreas" / "3" / "processed"
    v3_dir.mkdir(parents=True)
    
    gdf_murici = gpd.GeoDataFrame({
        "id": [0, 1],
        "geometry": [Point(-43.5, -20.2), Point(-44.1, -19.8)],
        "center_lat": [-20.2, -19.8],
        "center_lon": [-43.5, -44.1]
    }, crs="EPSG:4326")
    gdf_murici.to_file(v3_dir / "murici_byrsonima_sericea_pag_acc_0_99.gpkg", driver="GPKG")
    
    service = VolumeConsolidationService(output_dir=str(v3_dir))
    service.process()
    
    expected_v3 = v3_dir / "vol_3_consolidated.gpkg"
    assert expected_v3.exists()
    assert not (v3_dir / "vol_1_consolidated.gpkg").exists()
    
    res = gpd.read_file(expected_v3)
    assert len(res) == 2
    assert res["species_database_source"].iloc[0] == "murici_byrsonima_sericea_pag"

def test_consolidation_with_explicit_volume_hint(tmp_path: Path):
    # Diretório neutro, mas com volume_hint explícito "vol_5"
    neutral_dir = tmp_path / "custom_output"
    neutral_dir.mkdir()
    
    gdf_sp = gpd.GeoDataFrame({
        "id": [0],
        "geometry": [Point(-45.0, -22.0)],
        "center_lat": [-22.0],
        "center_lon": [-45.0]
    }, crs="EPSG:4326")
    gdf_sp.to_file(neutral_dir / "castanha_da_amazonia_acc_0_96.gpkg", driver="GPKG")
    
    service = VolumeConsolidationService(output_dir=str(neutral_dir), volume_hint="vol_5")
    service.process()
    
    assert (neutral_dir / "vol_5_consolidated.gpkg").exists()
    assert not (neutral_dir / "vol_1_consolidated.gpkg").exists()
