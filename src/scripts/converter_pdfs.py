import argparse
import os
import platform
import subprocess
import sys

# --- CONFIGURAÇÕES PADRÃO ---
DEFAULT_INPUT_FOLDER = '5/Mapas'          # Pasta onde estão os PDFs ('.' é a pasta atual)
DEFAULT_OUTPUT_FOLDER = '5/pngs_1200dpi' # Pasta onde os arquivos serão salvos
DEFAULT_DPI = 1200                        # Resolução desejada
FORMATO = 'png16m'                        # Formato de saída (png16m = 24-bit color)

def get_ghostscript_command():
    """Identifica o comando correto do Ghostscript baseado no OS."""
    sistema = platform.system()
    
    if sistema == 'Windows':
        # Tenta os executáveis comuns do Windows
        # Se você instalou em um local diferente, pode precisar colocar o caminho completo aqui
        # Ex: r"C:\Program Files\gs\gs10.00.0\bin\gswin64c.exe"
        return 'gswin64c' 
    else:
        # Linux e Mac geralmente usam apenas 'gs'
        return 'gs'

def converter_pdfs(input_folder: str = DEFAULT_INPUT_FOLDER, output_folder: str = DEFAULT_OUTPUT_FOLDER, dpi: int = DEFAULT_DPI):
    gs_cmd = get_ghostscript_command()
    
    # Verifica se o Ghostscript está acessível
    try:
        subprocess.run([gs_cmd, '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        print(f"ERRO: O comando '{gs_cmd}' não foi encontrado.")
        print("Certifique-se de que o Ghostscript está instalado e adicionado ao PATH do sistema.")
        return

    # Cria a pasta de saída se não existir
    if not os.path.exists(output_folder):
        os.makedirs(output_folder, exist_ok=True)
        print(f"Pasta '{output_folder}' criada.")

    if not os.path.isdir(input_folder):
        print(f"ERRO: A pasta de entrada '{input_folder}' não existe.")
        return

    files = sorted([f for f in os.listdir(input_folder) if f.lower().endswith('.pdf')])
    
    if not files:
        print(f"Nenhum arquivo PDF encontrado na pasta '{input_folder}'.")
        return

    print(f"Encontrados {len(files)} arquivos PDF em '{input_folder}'. Iniciando conversão para {dpi} DPI...")
    print("-" * 50)

    for filename in files:
        nome_base = os.path.splitext(filename)[0]
        input_path = os.path.join(input_folder, filename)
        
        # Define o nome de saída. %03d numera as páginas automaticamente (001, 002...)
        output_pattern = os.path.join(output_folder, f"{nome_base}_pag_%03d.png")
        
        # Monta os argumentos do comando
        args = [
            gs_cmd,
            '-dNOPAUSE',
            '-dBATCH',
            '-dSAFER',
            f'-sDEVICE={FORMATO}',
            f'-r{dpi}',
            '-dTextAlphaBits=4',     # Suavização de texto
            '-dGraphicsAlphaBits=4', # Suavização de gráficos
            f'-sOutputFile={output_pattern}',
            input_path
        ]

        print(f"Convertendo: {filename} ...")
        
        try:
            # Executa o comando e aguarda finalizar
            result = subprocess.run(args, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"  -> Sucesso!")
            else:
                print(f"  -> Erro ao converter {filename}.")
                print(f"  -> Detalhes: {result.stderr}")
                
        except Exception as e:
            print(f"  -> Falha na execução: {e}")

    print("-" * 50)
    print("Processo finalizado.")

def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Converte arquivos PDF em páginas PNG de alta resolução (Ghostscript)."
    )
    parser.add_argument(
        "-i", "--input_dir",
        default=DEFAULT_INPUT_FOLDER,
        help=f"Pasta contendo os arquivos PDF (padrão: {DEFAULT_INPUT_FOLDER})"
    )
    parser.add_argument(
        "-o", "--output_dir",
        default=DEFAULT_OUTPUT_FOLDER,
        help=f"Pasta onde serão salvos os PNGs gerados (padrão: {DEFAULT_OUTPUT_FOLDER})"
    )
    parser.add_argument(
        "-d", "--dpi",
        type=int,
        default=DEFAULT_DPI,
        help=f"Resolução DPI das imagens (padrão: {DEFAULT_DPI})"
    )
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_arguments()
    converter_pdfs(input_folder=args.input_dir, output_folder=args.output_dir, dpi=args.dpi)