# Pipeline de vídeo com IA

Fluxo de produção de vídeos curtos e verticais (Reels, TikTok, Shorts) com modelos abertos rodando no ComfyUI, montados e finalizados no DaVinci Resolve. Projeto pessoal, criado para produzir a série de divulgação científica *Zoom Nisso!*, dentro do meu projeto de audiovisual Bortech Audiovisual.

O repositório tem o método, a tabela de prompts de um episódio completo e dois scripts em Python que tiram o trabalho repetitivo do processo.

## Como funciona

```mermaid
flowchart LR
    R[Roteiro] --> K[Keyframes<br>Flux / Qwen-Image]
    K --> V[Clipes de 5 s<br>Wan 2.2 image-to-video]
    R --> N[Narração]
    V --> M[Montagem no DaVinci]
    N --> M
    M --> E[Exportação 1080 × 1920]
```

1. **Keyframes.** Uma imagem vertical por cena, sempre com o mesmo prefixo de estilo. Partir de uma imagem, e não só de texto, é o que mantém o visual igual entre as cenas.
2. **Clipes.** Cada keyframe é animado com o Wan 2.2 (image-to-video), em 2 ou 3 tentativas com seeds diferentes. Testes em 480p, versão final em 720p.
3. **Narração.** Gravada antes da montagem, porque é a voz que define o tempo de cada cena.
4. **Montagem.** A narração entra primeiro na timeline e os clipes se ajustam a ela.
5. **Acabamento.** Trilha, efeitos, textos, legendas e mixagem em -14 LUFS.

O passo a passo completo, com modelos, VRAM e configurações, está em [`docs/guia-comfyui.md`](docs/guia-comfyui.md).

## Scripts

### `enviar_para_comfyui.py`
Lê a tabela de prompts do episódio, preenche o workflow do ComfyUI e coloca na fila todos os clipes, com várias seeds cada. Grava em `saidas/fila.csv` qual seed foi usada em cada job.

Sem ele, cada tentativa é feita à mão: trocar a imagem, colar o prompt, mudar a seed, clicar em gerar. Num episódio com 14 clipes e 3 tentativas são mais de 40 vezes.

```bash
# ver o que seria enviado, sem chamar o ComfyUI
python scripts/enviar_para_comfyui.py prompts/episodio-01-batata.csv \
    --workflow workflows/wan22_i2v_api.json --mapa workflows/mapa_nos.json --simular

# enviar os clipes 03 e 04, 3 tentativas cada, em 480p
python scripts/enviar_para_comfyui.py prompts/episodio-01-batata.csv \
    --workflow workflows/wan22_i2v_api.json --mapa workflows/mapa_nos.json \
    --keyframes ~/ComfyUI/input --clipes 03 04 --seeds 3
```

### `organizar_saidas.py`
Pega os vídeos da pasta `output` do ComfyUI e organiza em uma pasta por clipe (`saidas/c04/take1.mp4`, `take2.mp4`...), com um índice que liga cada take à sua seed. Assim, para refazer um take bom em resolução maior, basta consultar o índice.

```bash
python scripts/organizar_saidas.py ~/ComfyUI/output --destino saidas
```

### Antes de usar
1. No ComfyUI, abra o template *Wan 2.2 14B Image to Video*, ative o modo desenvolvedor nas configurações e exporte com **Workflow → Export (API)**. Salve como `workflows/wan22_i2v_api.json`.
2. Abra o arquivo exportado e anote o número dos nós de prompt, imagem, seed, tamanho e saída. Coloque esses números em `workflows/mapa_nos.json`.
3. Salve os keyframes na pasta `input` do ComfyUI como `clipe03.png`, `clipe04.png`...

Só usa a biblioteca padrão do Python 3.9 ou mais novo, sem instalar nada.

## Testes

```bash
python -m unittest discover -s tests -v
```

## Estrutura

```
pipeline-video-ia/
├── docs/guia-comfyui.md            # método completo
├── prompts/episodio-01-batata.csv  # 14 clipes do episódio 1
├── scripts/
│   ├── enviar_para_comfyui.py
│   └── organizar_saidas.py
├── workflows/mapa_nos.json         # liga cada campo a um nó do workflow
└── tests/
```

## Ferramentas

ComfyUI · Wan 2.2 · Flux / Qwen-Image · DaVinci Resolve · Python

## Autor
Gustavo · [LinkedIn](https://www.linkedin.com/in/gustavo-antunes-borges-159977264)
