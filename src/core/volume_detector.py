import re
from pathlib import Path
from typing import Any, Optional

def resolve_volume_key(*candidates: Any, fallback: str = "vol_1") -> str:
    """
    Resolve com precisão o identificador de volume botânico ('vol_1', 'vol_2', 'vol_3', 'vol_4', 'vol_5')
    a partir de múltiplos candidatos em cascata (objetos Path, strings de caminhos, diretórios ou nomes de arquivo).

    Prioridades:
    1. Valor literal direto (ex.: 'vol_3', 'vol-3', 'volume_3', '3').
    2. Componentes de diretório da direita para a esquerda (ex.: 'especies-arboreas/3/processed' -> 'vol_3').
    3. Padrões de volume no nome do arquivo (ex.: 'jacaranda_vol_2.png' -> 'vol_2').
    4. Fallback configurável (padrão 'vol_1').
    """
    for candidate in candidates:
        if candidate is None:
            continue
            
        candidate_str = str(candidate).strip()
        if not candidate_str:
            continue

        candidate_lower = candidate_str.lower()

        # 1. Correspondência exata de números ("1".."5") ou strings de volume
        if candidate_lower in ["1", "2", "3", "4", "5"]:
            return f"vol_{candidate_lower}"
            
        m_direct = re.fullmatch(r"vol(?:ume)?[-_]?([1-5])", candidate_lower)
        if m_direct:
            return f"vol_{m_direct.group(1)}"

        # 2. Inspeção estruturada dos componentes de diretório (Path.parts) do mais específico ao mais geral
        try:
            path_obj = Path(candidate_str)
            for part in reversed(path_obj.parts):
                part_clean = part.lower().strip()
                if part_clean in ["1", "2", "3", "4", "5"]:
                    return f"vol_{part_clean}"
                m_part = re.search(r"vol(?:ume)?[-_]?([1-5])", part_clean)
                if m_part:
                    return f"vol_{m_part.group(1)}"
        except Exception:
            pass

        # 3. Padrões no texto completo (ex.: "_vol_3", "volume-4")
        m_regex = re.search(r"(?:^|[\\/_\-\.\s])vol(?:ume)?[-_]?([1-5])(?:[\\/_\-\.\s]|$)", candidate_lower)
        if m_regex:
            return f"vol_{m_regex.group(1)}"

        # 4. Pasta numérica no meio do caminho (ex: "/3/", "\\5\\")
        m_folder = re.search(r"[\\/]([1-5])[\\/]", candidate_lower)
        if m_folder:
            return f"vol_{m_folder.group(1)}"

    return fallback
