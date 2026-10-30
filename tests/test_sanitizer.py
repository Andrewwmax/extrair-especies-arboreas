import pytest
from pydantic import BaseModel, ValidationError

from src.schemas.sanitizer import (
    sanitize_nomenclature,
    validate_letters_and_underscore,
    SanitizedNomenclature,
)


class DummyModel(BaseModel):
    species: SanitizedNomenclature


def test_sanitize_botanical_names_with_accents_and_parentheses():
    assert sanitize_nomenclature("carvalho-do-cerrado (Roupala Montana)") == "carvalho_do_cerrado_roupala_montana"
    assert sanitize_nomenclature("cerejeira-da-amazônia (Amburana acreana)") == "cerejeira_da_amazonia_amburana_acreana"
    assert sanitize_nomenclature("chichá (Sterculia curiosa)") == "chicha_sterculia_curiosa"
    assert sanitize_nomenclature("gonçalo-alves (Astronium fraxinifolium)") == "goncalo_alves_astronium_fraxinifolium"
    assert sanitize_nomenclature("jequitiba_branco_cariniana_estrellensis") == "jequitiba_branco_cariniana_estrellensis"


def test_sanitize_apostrophes_and_special_separators():
    # Apóstrofo tipográfico e aspas
    assert sanitize_nomenclature("Pau-D’alho Gallesia integrifolia") == "pau_d_alho_gallesia_integrifolia"
    assert sanitize_nomenclature("pau_d’alho_gallesia_integrifolia") == "pau_d_alho_gallesia_integrifolia"
    assert sanitize_nomenclature("Pau-d'alho (Gallesia integrifolia)") == "pau_d_alho_gallesia_integrifolia"
    assert sanitize_nomenclature("pau-d’arco-amarelo – Tabebuia serratifolia") == "pau_d_arco_amarelo_tabebuia_serratifolia"

    # Separadores especiais: barras, aspas, símbolos conectivos (&, +)
    assert sanitize_nomenclature("Louro-Pardo / Cordia trichotoma") == "louro_pardo_cordia_trichotoma"
    assert sanitize_nomenclature("Cedro-Rosa & Canafístula") == "cedro_rosa_canafistula"
    assert sanitize_nomenclature("Espécie 'A' + Espécie 'B'") == "especie_a_especie_b"


def test_sanitize_removes_numbers_and_special_symbols():
    assert sanitize_nomenclature("095_saboneteira_quillaja") == "saboneteira_quillaja"
    assert sanitize_nomenclature("vol_1_map#2@!_teste") == "vol_map_teste"
    assert sanitize_nomenclature("Árvore 123 - Teste 456!") == "arvore_teste"


def test_sanitize_collapses_and_strips_underscores():
    assert sanitize_nomenclature("___a___b___") == "a_b"
    assert sanitize_nomenclature("---a---b---") == "a_b"
    assert sanitize_nomenclature("   a   b   ") == "a_b"
    assert sanitize_nomenclature("") == ""
    assert sanitize_nomenclature("12345 !@#$%") == ""


def test_validate_letters_and_underscore():
    assert validate_letters_and_underscore("Ipê Roxo") == "ipe_roxo"
    with pytest.raises(ValueError, match="não contém nenhuma letra válida"):
        validate_letters_and_underscore("12345 !@#")


def test_pydantic_sanitized_nomenclature_integration():
    # Sucesso com sanitização automática para lowercase e underscore
    obj = DummyModel(species="Pau-Brasil (Paubrasilia echinata) - 1500")
    assert obj.species == "pau_brasil_paubrasilia_echinata"

    # Erro quando a string não contém letras
    with pytest.raises(ValidationError):
        DummyModel(species="12345 -- @@")
