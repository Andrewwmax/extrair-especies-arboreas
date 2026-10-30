#!/usr/bin/env python3
"""
Extrator de nomes de espécies de PDFs e renomeador de pares PDF/PNG.
Uso: python script.py --input_dir /caminho/pasta [--log_level DEBUG|INFO|WARNING|ERROR]
"""

import argparse
import logging
import re
import sys
from pathlib import Path
import pdfplumber
from src.schemas.sanitizer import sanitize_nomenclature


def setup_logging(level: str) -> None:
    """Configura o nível de logging."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logging.basicConfig(
        level=numeric_level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extrai texto de um arquivo PDF."""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            return text
    except Exception as e:
        logging.error(f"Erro ao extrair texto de {pdf_path}: {e}")
        return ""


def find_species_name(text: str) -> str | None:
    """
    Encontra o nome da espécie no padrão:
    'Mapa [número]. Locais identificados ...... de [nome da espécie]'
    """
    # Padrão regex que captura o nome após "de" no final da frase do mapa
    # pattern = r"Mapa\s+\d+[\.:]?\s*Locais\s+identificados\s+.*?\s+de\s+([^\.]+?)(?:\s*$|\s*\.|$)"
    pattern = r"Mapa\s+\d+[.:]?\s*Locais\s+identificados\s+.*?\s+de\s+([^\s(]+(?:\s+[^)]+\)+)*)"

    # Busca o padrão ignorando quebras de linha extras
    text_single_line = re.sub(r"\n+", " ", text)

    match = re.search(pattern, text_single_line, re.IGNORECASE | re.DOTALL)

    if match:
        species_name = match.group(1).strip()
        logging.info(f"Nome encontrado: '{species_name}'")
        return species_name

    # Padrão alternativo mais flexível
    alt_pattern = r"Mapa\s+\d+.*?de\s+([A-Z][a-zÀ-ÿ]+(?:\s+[a-zÀ-ÿ]+)*\s*\([A-Z][a-zÀ-ÿ]+\s+[a-zÀ-ÿ]+\))"
    match = re.search(alt_pattern, text_single_line, re.IGNORECASE)

    if match:
        species_name = match.group(1).strip()
        logging.info(f"Nome encontrado (padrão alternativo): '{species_name}'")
        return species_name

    logging.warning("Padrão de mapa não encontrado no texto")
    return None


def sanitize_filename(name: str) -> str:
    """Sanitiza o nome da espécie para aceitar exclusivamente letras minúsculas e underscore."""
    sanitized = sanitize_nomenclature(name)
    if not sanitized:
        return "especie_desconhecida"
    if len(sanitized) > 200:
        sanitized = sanitized[:200].rstrip("_")
    return sanitized


def find_pair_file(pdf_path: Path) -> Path | None:
    """Encontra o arquivo PNG correspondente ao PDF."""
    png_path = pdf_path.with_suffix(".png")
    return png_path if png_path.exists() else None


def rename_file_safely(
    old_path: Path, new_name_base: str, counter: int = 0
) -> Path | None:
    """
    Renomeia um arquivo com segurança, evitando sobrescrita.
    Retorna o novo caminho se bem sucedido, None caso contrário.
    """
    if not old_path.exists():
        return None

    # Constrói novo nome
    suffix = old_path.suffix
    if counter == 0:
        new_name = f"{new_name_base}{suffix}"
    else:
        new_name = f"{new_name_base}_{counter}{suffix}"

    new_path = old_path.parent / new_name

    # Se já existe e não é o mesmo arquivo, tenta próximo número
    if new_path.exists() and new_path != old_path:
        return rename_file_safely(old_path, new_name_base, counter + 1)

    try:
        old_path.rename(new_path)
        logging.info(f"  Renomeado: {old_path.name} -> {new_path.name}")
        return new_path
    except Exception as e:
        logging.error(f"  Erro ao renomear {old_path}: {e}")
        return None


def process_pdf_pair(pdf_path: Path, png_dir: Path | None = None) -> bool:
    """Processa um par de arquivos PDF/PNG."""
    logging.info(f"Processando: {pdf_path.name}")

    # Extrai texto do PDF
    text = extract_text_from_pdf(pdf_path)
    if not text:
        return False

    # Encontra nome da espécie
    species_name = find_species_name(text)
    if not species_name:
        logging.warning(f"Nome da espécie não encontrado em: {pdf_path.name}")
        return False

    # Sanitiza nome para uso em arquivos
    safe_name = sanitize_filename(species_name)

    # Encontra arquivo PNG correspondente:
    # 1. Procura no mesmo diretório do PDF com sufixo _pag_001.png
    # 2. Ou com o mesmo stem.png
    # 3. Ou em um diretório alternativo png_dir se fornecido
    search_dirs = [pdf_path.parent]
    if png_dir and png_dir.exists():
        search_dirs.insert(0, png_dir)

    png_path = None
    for directory in search_dirs:
        candidate_paged = directory / f"{pdf_path.stem}_pag_001.png"
        candidate_direct = directory / f"{pdf_path.stem}.png"
        if candidate_paged.exists():
            png_path = candidate_paged
            break
        elif candidate_direct.exists():
            png_path = candidate_direct
            break

    # Renomeia PDF
    new_pdf_path = rename_file_safely(pdf_path, safe_name)
    pdf_success = new_pdf_path is not None

    # Renomeia PNG se existir
    png_success = True
    if png_path:
        new_png_path = rename_file_safely(png_path, safe_name)
        png_success = new_png_path is not None
    else:
        logging.info(f"  Nenhum PNG correspondente encontrado para: {pdf_path.name}")

    return pdf_success and png_success


def main():
    parser = argparse.ArgumentParser(
        description="Extrai nome de espécie de PDFs e renomeia pares PDF/PNG."
    )
    parser.add_argument(
        "--input_dir",
        required=True,
        type=str,
        help="Diretório contendo os arquivos PDF (e opcionalmente PNG)",
    )
    parser.add_argument(
        "--png_dir",
        default=None,
        type=str,
        help="Diretório opcional onde estão os arquivos PNG (caso estejam separados dos PDFs)",
    )
    parser.add_argument(
        "--log_level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Nível de logging (default: INFO)",
    )

    args = parser.parse_args()
    setup_logging(args.log_level)

    input_path = Path(args.input_dir)
    if not input_path.exists():
        logging.error(f"Diretório não encontrado: {input_path}")
        sys.exit(1)

    if not input_path.is_dir():
        logging.error(f"O caminho especificado não é um diretório: {input_path}")
        sys.exit(1)

    png_path = Path(args.png_dir) if args.png_dir else None
    if png_path and not png_path.is_dir():
        logging.error(
            f"O caminho especificado para PNGs não é um diretório: {png_path}"
        )
        sys.exit(1)

    pdf_files = list(input_path.glob("*.pdf"))
    if not pdf_files:
        logging.warning(f"Nenhum arquivo PDF encontrado em: {input_path}")
        sys.exit(0)

    logging.info(f"Encontrados {len(pdf_files)} arquivos PDF")

    success_count = 0
    for pdf_file in pdf_files:
        if process_pdf_pair(pdf_file, png_dir=png_path):
            success_count += 0.5  # Conta meio ponto por PDF e meio por PNG
            logging.info(f"Par processado com sucesso: {pdf_file.stem}")
        else:
            logging.warning(f"Falha no processamento do par: {pdf_file.stem}")

    total_pairs = len(pdf_files)
    logging.info(
        f"Processamento concluído. {int(success_count * 2)}/{(total_pairs * 2)} arquivos renomeados com sucesso."
    )


if __name__ == "__main__":
    main()
