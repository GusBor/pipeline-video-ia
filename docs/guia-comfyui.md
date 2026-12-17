# Guia de produção no ComfyUI

## Modelos

| Modelo | Uso | VRAM aproximada |
|---|---|---|
| Wan 2.2 I2V 14B | Animar os keyframes (principal) | 24 GB em FP8, cerca de 16 GB em GGUF Q5 |
| Wan 2.2 TI2V 5B | Testes em placas de 8 a 12 GB | 8 GB |
| Wan 2.2 FLF2V 14B | Transições entre duas imagens (primeiro e último quadro) | Igual ao 14B |
| LTX-2.3 | Alternativa mais rápida | Cerca de 16 GB em GGUF Q4 |
| Flux / Qwen-Image | Keyframes | Depende da quantização |
| Qwen-Image-Edit 2511 | Colocar o mascote nas cenas a partir de uma imagem de referência | Depende da quantização |

Os valores variam com a resolução e a quantização. Com 12 GB ou menos, dá para testar com o 5B no computador e gerar os clipes finais na nuvem.

## Configuração dos clipes

- Resolução: 480 × 848 para testes, 720 × 1280 para a versão final.
- Duração: 81 quadros, cerca de 5 s a 16 fps.
- Prompt de movimento: descreve só o que se mexe e a câmera. A imagem já define a cena.
- Prompt negativo (igual para todos): `text, letters, watermark, logo, blurry, distorted faces, extra limbs, morphing, flickering, photorealistic, 3D render, cartoon for kids`
- Cenas de 7 a 8 s: gerar dois clipes e usar o último quadro do primeiro como imagem inicial do segundo.

## Consistência visual

- Mesmo prefixo de estilo no início de todos os prompts de imagem.
- Uma imagem de referência do mascote em fundo neutro, usada com o Qwen-Image-Edit nas cenas em que ele aparece.
- Mesmo checkpoint, sampler, passos e resolução em todas as cenas.
- O mesmo nó de cor no DaVinci para todos os clipes.
- Depois de alguns episódios, treinar uma LoRA de estilo com 20 a 30 dos melhores keyframes.

## Montagem no DaVinci Resolve

1. Timeline em 1080 × 1920, 30 fps. Clipes travados recebem *Retime Process → Optical Flow*.
2. Trilha A1 com as narrações, uma por cena, em arquivos separados.
3. Trilha V1 com os clipes, cortando o começo e o fim de cada um, onde aparecem defeitos.
4. Velocidade mínima de 80 % a 90 % quando um clipe for curto. Abaixo disso o movimento fica artificial.
5. Corte seco entre cenas. Dissolve só nas mudanças de época.
6. Textos com Text+ e legendas um pouco acima do terço inferior, longe dos botões dos apps.
7. Trilha entre -20 e -24 dB sob a voz, narração em torno de -6 dB nos picos, total em -14 LUFS.
8. Exportação em H.264, 1080 × 1920, 30 fps, 15 a 20 Mbps, áudio AAC 320 kbps.

## Rodar na nuvem

Uma RTX 4090 alugada por hora (RunPod) ou o Comfy Cloud resolvem a falta de GPU. Um episódio com cerca de 40 tentativas em 720p leva de 3 a 4 horas de GPU. O caminho mais econômico é fazer keyframes e testes em 480p no computador e mandar para a nuvem só os clipes escolhidos.
