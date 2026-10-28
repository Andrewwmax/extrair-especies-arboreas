#!/usr/bin/env python3
"""
Script para upscale e nitidez de imagens PNG em lote
Uso: python upscale_sharpen.py --input pasta_entrada --output pasta_saida --scale 2 --sharpen
"""

import os
import sys
import argparse
from PIL import Image, ImageFilter, ImageEnhance
from pathlib import Path


def parse_arguments():
    """Configura e processa os argumentos da linha de comando"""
    parser = argparse.ArgumentParser(
        description="Faz upscale e aplica nitidez em imagens PNG",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--input",
        "-i",
        type=str,
        required=True,
        help="Pasta de entrada com as imagens PNG",
    )

    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help='Pasta de saída (padrão: "output" dentro da pasta de entrada)',
    )

    parser.add_argument(
        "--scale",
        "-s",
        type=int,
        default=2,
        help="Fator de escala (inteiro, padrão: 2 para dobrar)",
    )

    parser.add_argument(
        "--sharpen", "-sh", action="store_true", help="Aplica nitidez após o upscale"
    )

    parser.add_argument(
        "--sharpen-strength",
        "-ss",
        type=float,
        default=2.0,
        help="Força da nitidez (1.0 = original, >1.0 mais nítido, padrão: 2.0)",
    )

    parser.add_argument(
        "--blur-radius",
        "-br",
        type=float,
        default=1.0,
        help="Raio do Gaussian blur para máscara de nitidez (padrão: 1.0)",
    )

    parser.add_argument(
        "--extensions",
        "-e",
        type=str,
        nargs="+",
        default=[".png", ".PNG"],
        help="Extensões de arquivo a processar (padrão: .png .PNG)",
    )

    return parser.parse_args()


def apply_unsharp_mask(image, radius=1.0, strength=2.0):
    """
    Aplica máscara de nitidez (unsharp mask)
    Método: Gaussian blur + diferença + realce

    Args:
        image: Imagem PIL
        radius: Raio do Gaussian blur (maior = mais suave)
        strength: Força da nitidez (1.0 = sem efeito, >1.0 = mais nítido)

    Returns:
        Imagem com nitidez aplicada
    """
    # Cria uma cópia da imagem
    img_sharp = image.copy()

    # Aplica Gaussian blur na cópia
    blurred = img_sharp.filter(ImageFilter.GaussianBlur(radius=radius))

    # Para cada pixel: original + (original - blurred) * strength
    # Isso realça as bordas e detalhes
    from PIL import ImageChops

    # Calcula a diferença (máscara de nitidez)
    difference = ImageChops.difference(img_sharp, blurred)

    # Converte para escala de cinza e realça o contraste
    diff_gray = difference.convert("L")

    # Aplica o realce usando ImageEnhance
    enhancer = ImageEnhance.Sharpness(img_sharp)
    img_result = enhancer.enhance(strength)

    # Método alternativo mais suave: combina original com versão nítida
    # Resultado final é uma média ponderada
    # from PIL import ImageBlend

    # Aplica filtro de nitidez padrão do PIL
    img_final = img_result.filter(
        ImageFilter.UnsharpMask(radius=radius, percent=int(strength * 50), threshold=0)
    )
    return img_final


def apply_simple_sharpen(image, strength=2.0):
    """
    Aplica nitidez simples usando o filtro embutido do PIL

    Args:
        image: Imagem PIL
        strength: Força da nitidez (1.0 = original)
    """
    enhancer = ImageEnhance.Sharpness(image)
    return enhancer.enhance(strength)


def apply_gaussian_blur_sharpen(image, radius=1.0):
    """
    Método alternativo: Gaussian blur seguido de filtro de nitidez

    Args:
        image: Imagem PIL
        radius: Raio do blur (menor = mais nitidez)
    """
    # Primeiro aplica um leve blur para reduzir ruído
    blurred = image.filter(ImageFilter.GaussianBlur(radius=radius * 0.5))

    # Depois aplica nitidez
    enhancer = ImageEnhance.Sharpness(blurred)
    return enhancer.enhance(2.0)


def get_output_path(input_path, output_path, scale):
    """Define e cria a pasta de saída"""
    if output_path is None:
        output_path = os.path.join(input_path, f"output_scale_{scale}")
    else:
        output_path = os.path.join(output_path, f"scale_{scale}")

    Path(output_path).mkdir(parents=True, exist_ok=True)
    return output_path


def get_image_files(input_path, extensions):
    """Retorna lista de arquivos de imagem na pasta"""
    image_files = []

    try:
        for file in os.listdir(input_path):
            if any(file.endswith(ext) for ext in extensions):
                image_files.append(file)
    except FileNotFoundError:
        print(f"Erro: Pasta de entrada não encontrada: {input_path}")
        sys.exit(1)
    except PermissionError:
        print(f"Erro: Sem permissão para acessar: {input_path}")
        sys.exit(1)

    if not image_files:
        print(f"Aviso: Nenhuma imagem encontrada em {input_path}")
        sys.exit(0)

    return sorted(image_files)


def process_image(
    input_path,
    output_path,
    filename,
    scale,
    apply_sharpen,
    sharpen_strength,
    blur_radius,
):
    """Processa uma única imagem com upscale e nitidez opcional"""
    try:
        img_path = os.path.join(input_path, filename)
        img = Image.open(img_path)

        # Verifica se é PNG
        # if img.format != 'PNG':
        #     print(f"\nAviso: {filename} não é PNG, pulando...")
        #     return False

        # Faz o upscale
        new_width = img.width * scale
        new_height = img.height * scale
        img_upscaled = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Aplica nitidez se solicitado
        if apply_sharpen:
            # Usa o método de máscara de nitidez (unsharp mask)
            img_final = apply_unsharp_mask(img_upscaled, blur_radius, sharpen_strength)
        else:
            img_final = img_upscaled

        # Salva a imagem
        output_filename = filename
        output_filepath = os.path.join(output_path, output_filename)
        img_final.convert("RGB").save(output_filepath, "PNG", optimize=True)

        return True

    except Exception as e:
        print(f"\nErro ao processar {filename}: {str(e)}")
        return False


def main():
    """Função principal"""
    args = parse_arguments()

    # Validações
    if args.scale < 1:
        print("Erro: Fator de escala deve ser maior ou igual a 1")
        sys.exit(1)

    if args.sharpen_strength < 1.0:
        print("Aviso: Força de nitidez < 1.0 reduz a nitidez")

    # Prepara os paths
    input_path = os.path.abspath(args.input)
    output_path = get_output_path(input_path, args.output, args.scale)

    # Obtém lista de imagens
    image_files = get_image_files(input_path, args.extensions)
    total_images = len(image_files)

    print(f"\nIniciando processamento:")
    print(f"  Pasta entrada: {input_path}")
    print(f"  Pasta saída: {output_path}")
    print(f"  Fator escala: {args.scale}x")
    print(f"  Aplicar nitidez: {'Sim' if args.sharpen else 'Não'}")
    if args.sharpen:
        print(f"  Força nitidez: {args.sharpen_strength}")
        print(f"  Raio do blur: {args.blur_radius}")
    print(f"  Total imagens: {total_images}")
    print()

    # Processa cada imagem
    processed = 0
    failed = 0

    for i, filename in enumerate(image_files, 1):
        print(f"[{i}/{total_images}]", end=" ", flush=True)

        success = process_image(
            input_path,
            output_path,
            filename,
            args.scale,
            args.sharpen,
            args.sharpen_strength,
            args.blur_radius,
        )

        if success:
            processed += 1
        else:
            failed += 1

    print(f"\n\nProcessamento concluído!")
    print(f"  Sucesso: {processed}")
    if failed > 0:
        print(f"  Falhas: {failed}")
    print(f"  Saída: {output_path}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProcessamento interrompido pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\nErro inesperado: {str(e)}")
        sys.exit(1)
