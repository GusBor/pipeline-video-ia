"""Organiza os vídeos gerados pelo ComfyUI por clipe.

Move arquivos como `c04_seed123456_00001_.mp4` da pasta de saída do ComfyUI
para `saidas/c04/take1.mp4`, `take2.mp4`... e grava um índice em CSV com a
seed de cada take, para refazer uma cena depois.

Uso:
    python scripts/organizar_saidas.py ~/ComfyUI/output --destino saidas
"""

import argparse
import csv
import re
import shutil
import sys
from pathlib import Path

PADRAO = re.compile(r"^c(?P<clipe>\d{2})_seed(?P<seed>\d+)_\d+_?\.(?P<ext>mp4|webm|gif)$")


def organizar(origem, destino, copiar=False):
    origem, destino = Path(origem), Path(destino)
    arquivos = sorted(p for p in origem.iterdir() if PADRAO.match(p.name))
    indice = []
    contagem = {}

    for arq in arquivos:
        m = PADRAO.match(arq.name)
        clipe = m["clipe"]
        pasta = destino / f"c{clipe}"
        pasta.mkdir(parents=True, exist_ok=True)
        contagem[clipe] = contagem.get(clipe, len(list(pasta.glob("take*")))) + 1
        novo = pasta / f"take{contagem[clipe]}.{m['ext']}"
        (shutil.copy2 if copiar else shutil.move)(arq, novo)
        indice.append({"clipe": clipe, "take": contagem[clipe], "seed": m["seed"],
                       "arquivo": str(novo.relative_to(destino)), "original": arq.name})

    if indice:
        caminho = destino / "indice.csv"
        novo_arquivo = not caminho.exists()
        with caminho.open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=indice[0].keys())
            if novo_arquivo:
                w.writeheader()
            w.writerows(indice)
    return indice


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("origem", help="pasta output do ComfyUI")
    p.add_argument("--destino", default="saidas")
    p.add_argument("--copiar", action="store_true", help="copia em vez de mover")
    args = p.parse_args(argv)
    feitos = organizar(args.origem, args.destino, args.copiar)
    print(f"{len(feitos)} vídeos organizados em {args.destino}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
