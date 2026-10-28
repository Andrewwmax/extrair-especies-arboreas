import fitz  # PyMuPDF
import argparse
import os
import sys

def extrair_texto(caminho_pdf, pg_inicio, pg_fim):
    # Verifica se o arquivo existe
    if not os.path.exists(caminho_pdf):
        print(f"Erro: O arquivo '{caminho_pdf}' não foi encontrado.")
        return

    try:
        doc = fitz.open(caminho_pdf)
        total_paginas = len(doc)

        # Ajuste de índices (usuário entra 1-based, fitz usa 0-based)
        # Se pg_fim for 0 ou maior que o total, assume a última página
        start = max(0, pg_inicio - 1)
        end = pg_fim if 0 < pg_fim <= total_paginas else total_paginas
        
        if start >= end:
            print("Erro: A página inicial não pode ser maior que a final.")
            return

        # Construção do nome do arquivo de saída
        nome_base = os.path.splitext(os.path.basename(caminho_pdf))[0]
        nome_saida = f"{nome_base}_({pg_inicio}-{end}).txt"

        texto_completo = []
        
        for i in range(start, end):
            pagina = doc.load_page(i)
            texto_completo.append(pagina.get_text())

        # Salva o resultado
        with open(nome_saida, "w", encoding="utf-8") as f:
            f.write("\n".join(texto_completo))

        print(f"Sucesso! Texto extraído para: {nome_saida}")
        doc.close()

    except Exception as e:
        print(f"Ocorreu um erro inesperado: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extrator de texto de PDF com range de páginas.")
    
    parser.add_argument("arquivo", help="Caminho para o arquivo PDF")
    parser.add_argument("-i", "--inicio", type=int, default=1, help="Página inicial (padrão: 1)")
    parser.add_argument("-f", "--fim", type=int, default=0, help="Página final (padrão: última)")

    args = parser.parse_args()

    extrair_texto(args.arquivo, args.inicio, args.fim)