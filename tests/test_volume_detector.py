import pytest
from pathlib import Path
from src.core.volume_detector import resolve_volume_key

def test_resolve_volume_key_from_parts():
    assert resolve_volume_key("especies-arboreas/3/murici_byrsonima_sericea_pag_001.png") == "vol_3"
    assert resolve_volume_key("especies-arboreas/2/processed/almecegueira.gpkg") == "vol_2"
    assert resolve_volume_key("especies-arboreas/5/processed") == "vol_5"
    assert resolve_volume_key("especies-arboreas/1") == "vol_1"
    assert resolve_volume_key("especies-arboreas/4/Pre-export") == "vol_4"

def test_resolve_volume_key_from_filename_patterns():
    assert resolve_volume_key("jacaranda_vol_2.png") == "vol_2"
    assert resolve_volume_key("pau_d_arco_vol_5_acc_0_98.gpkg") == "vol_5"
    assert resolve_volume_key("especie_volume-4.tif") == "vol_4"
    assert resolve_volume_key("arvore_vol3.jpg") == "vol_3"

def test_resolve_volume_key_direct_strings():
    assert resolve_volume_key("5") == "vol_5"
    assert resolve_volume_key("vol_2") == "vol_2"
    assert resolve_volume_key("volume_3") == "vol_3"

def test_resolve_volume_key_cascade_fallback():
    # Quando o primeiro candidato é neutro, avalia o próximo
    assert resolve_volume_key("murici_pag_001.png", "especies-arboreas/3") == "vol_3"
    assert resolve_volume_key(None, "", "vol_4") == "vol_4"
    assert resolve_volume_key("arquivo_neutro.png", fallback="vol_1") == "vol_1"
