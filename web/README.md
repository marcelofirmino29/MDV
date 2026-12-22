# Ilha Mãe dos Ventos: versão web

Versão do MDV que roda no navegador, no computador e no celular, sem instalar o OpenSimulator nem um visualizador. O mundo é convertido dos bancos de dados deste repositório e exibido com Three.js.

## Como abrir

A página carrega arquivos ao lado dela, então precisa de um servidor (abrir o `index.html` com dois cliques não funciona):

```bash
cd web
python3 -m http.server 8000
```

Depois, acesse <http://localhost:8000>. Para publicar, basta hospedar esta pasta em qualquer serviço de site estático, como o GitHub Pages. É preciso internet para baixar a Three.js r128 e as fontes.

## Controles

| Ação | Computador | Celular |
|---|---|---|
| Andar | WASD ou setas | controle circular |
| Correr | Shift | controle até a borda |
| Olhar | arrastar | arrastar |
| Pular, voar | Espaço, F | botão Voar |
| Interagir | E ou clique | botão ou toque |
| Mapa | M | toque no mapa |
| Gestos | 1, 2, 3 | botão Avatar |

## O que funciona

- 9 quizzes, 9 moléculas para coletar, átomo do hidrogênio ao néon, isótopos e diagrama de Pauling, com as narrações originais
- 19 avatares com cores e penteado editáveis
- sentar, dirigir os carrinhos lunares e ir a qualquer ponto pelo mapa
- progresso salvo só no navegador de quem joga

## Limites

- Cada pessoa explora sozinha: não há multiusuário nem chat.
- Os vídeos abrem no YouTube.
- Uma das 181 texturas está corrompida no banco original e aparece como cor lisa.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `index.html` | página, motor, avatares, colisão e interface |
| `pecas.json`, `formas.json`, `faces.json` | objetos: posição, geometria e material |
| `grupos.json`, `rotulos.json` | comportamentos extraídos dos scripts LSL e textos |
| `terreno.json`, `plantas.json` | relevo e vegetação |
| `texturas.json`, `texturas*.webp` | texturas reunidas em folhas |
| `audio.mp3`, `extras.json` | narrações em uma faixa e seus tempos |

## Gerar de novo a partir dos bancos

```bash
pip install pillow numpy opencv-python
python3 ferramentas/converter.py        # escreve em web/; requer ffmpeg
python3 ferramentas/testar.py           # assentos, colisão, carrinhos e piso
```

O conversor não altera `index.html` nem os bancos em `bin/`.

## Diferenças de conteúdo em relação ao original

- Quiz da UFSC sobre amônia: o gabarito passou da alternativa 2 para a 1. Com pH elevado predomina a amônia (NH₃), mais tóxica, e a desnitrificação ocorre com pouco oxigênio.
- Correções de grafia nos textos, como "Heisenberg" e "TRÍTIO". As narrações não mudaram.
- Texturas de materiais repintadas; céu, mar, grama, relevo, avatares e a imagem dos cubos de quiz são novos.

## Créditos e licenças

Projeto original: Marcelo Firmino, produto técnico de dissertação de mestrado.

A cena inclui modelos de terceiros, identificados pelo nome no mundo: OpenVCE, UCI, OKC, Clever Zebra, SLB e scripts de Nebadon Izumi, entre outros. Alguns objetos trazem no próprio mundo a licença [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), que exige crédito e a mesma licença nas adaptações. As demais licenças **ainda precisam ser conferidas**. O `LICENSE.txt` da raiz é o do OpenSimulator e não cobre esses modelos.
