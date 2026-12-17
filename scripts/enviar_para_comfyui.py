"""Envia os clipes de um episódio para a fila do ComfyUI.

Lê a tabela de prompts (CSV), preenche um workflow exportado do ComfyUI
em formato API e coloca um job na fila para cada clipe e cada seed.

Uso:
    python scripts/enviar_para_comfyui.py prompts/episodio-01-batata.csv \
        --workflow workflows/wan22_i2v_api.json \
        --mapa workflows/mapa_nos.json \
        --keyframes keyframes/ --seeds 3

    Acrescente --simular para ver o que seria enviado sem chamar o ComfyUI.
"""

import argparse
import copy
import csv
import json
import random
import sys
import urllib.request
from pathlib import Path

PREFIXO_NEGATIVO = (
    "text, letters, watermark, logo, blurry, distorted faces, extra limbs, "
    "morphing, flickering, photorealistic, 3D render, cartoon for kids"
)


def ler_clipes(caminho_csv, apenas=None):
    with open(caminho_csv, encoding="utf-8") as f:
        clipes = [linha for linha in csv.DictReader(f) if linha["modo"] == "i2v"]
    if apenas:
        clipes = [c for c in clipes if c["clipe"] in apenas]
    return clipes


def montar_job(workflow, mapa, clipe, imagem, seed, largura, altura):
    """Devolve uma cópia do workflow com os campos do clipe preenchidos.

    O mapa diz em qual nó e em qual campo vai cada valor, por exemplo:
        {"prompt": ["6", "text"], "seed": ["3", "noise_seed"], ...}
    """
    job = copy.deepcopy(workflow)
    valores = {
        "prompt": clipe["prompt_movimento"],
        "negativo": PREFIXO_NEGATIVO,
        "imagem": imagem,
        "seed": seed,
        "largura": largura,
        "altura": altura,
        "prefixo_saida": f"c{clipe['clipe']}_seed{seed}",
    }
    for chave, valor in valores.items():
        if chave not in mapa:
            continue
        no, campo = mapa[chave]
        if no not in job:
            raise KeyError(f"O nó {no} ({chave}) não existe no workflow")
        job[no]["inputs"][campo] = valor
    return job


def enviar(job, servidor):
    corpo = json.dumps({"prompt": job}).encode("utf-8")
    req = urllib.request.Request(
        f"{servidor}/prompt", data=corpo, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())["prompt_id"]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("csv")
    p.add_argument("--workflow", required=True, help="workflow exportado em formato API")
    p.add_argument("--mapa", required=True, help="JSON que liga cada campo a um nó")
    p.add_argument("--keyframes", default="keyframes", help="pasta com clipe03.png, clipe04.png...")
    p.add_argument("--seeds", type=int, default=3, help="tentativas por clipe")
    p.add_argument("--largura", type=int, default=480)
    p.add_argument("--altura", type=int, default=848)
    p.add_argument("--clipes", nargs="*", help="só estes clipes, ex.: 03 04")
    p.add_argument("--servidor", default="http://127.0.0.1:8188")
    p.add_argument("--simular", action="store_true")
    p.add_argument("--log", default="saidas/fila.csv")
    args = p.parse_args(argv)

    workflow = json.loads(Path(args.workflow).read_text(encoding="utf-8"))
    mapa = json.loads(Path(args.mapa).read_text(encoding="utf-8"))
    clipes = ler_clipes(args.csv, args.clipes)
    if not clipes:
        print("Nenhum clipe i2v encontrado.")
        return 1

    registros = []
    for clipe in clipes:
        imagem = f"clipe{clipe['clipe']}.png"
        if not args.simular and not (Path(args.keyframes) / imagem).exists():
            print(f"Pulando clipe {clipe['clipe']}: falta {imagem}")
            continue
        for _ in range(args.seeds):
            seed = random.randint(1, 2**32 - 1)
            job = montar_job(workflow, mapa, clipe, imagem, seed, args.largura, args.altura)
            job_id = "simulado" if args.simular else enviar(job, args.servidor)
            registros.append(
                {"clipe": clipe["clipe"], "seed": seed, "job": job_id,
                 "largura": args.largura, "altura": args.altura,
                 "prompt": clipe["prompt_movimento"]}
            )
            print(f"clipe {clipe['clipe']}  seed {seed}  -> {job_id}")

    if registros and not args.simular:
        log = Path(args.log)
        log.parent.mkdir(parents=True, exist_ok=True)
        novo = not log.exists()
        with log.open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=registros[0].keys())
            if novo:
                w.writeheader()
            w.writerows(registros)

    print(f"{len(registros)} jobs {'simulados' if args.simular else 'na fila'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
