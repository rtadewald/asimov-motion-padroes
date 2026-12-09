# Padrões de motion · Asimov

Exemplos de referência dos motions usados nos Reels e VSLs da Asimov, para outros editores e agentes se basearem.
São 20 cenas em 9:16 (palco de 1080×1920), em dois padrões:

- **3D (Three.js)** (`exemplos/3d/`): vidro com arestas acesas, metal, chão que reflete, bloom e câmera em órbita lenta.
- **Vidro sobre a chuva** (`exemplos/chuva/`): cards de vidro 2D (GSAP) sobre o loop de chuva escuro.

## Como ver

```bash
python3 -m http.server
```

Depois abra http://localhost:8000. As prévias (`preview.mp4`) tocam em qualquer lugar, mas as páginas ao vivo usam
módulos ES e o `fetch` do catálogo, e por isso precisam do servidor.

## Estrutura

```
index.html            a galeria (lê catalogo.json)
codigo.html           mostra o código de um preset
catalogo.json         os grupos e os metadados de cada exemplo
shared/               runtime.js, gsap.min.js, three/ (r-module + addons), fonts/ (Inter e Instrument Serif, OFL), chuva.mp4
exemplos/<grupo>/<id>/
  preset.html         o preset original, como está no editor (os caminhos /render/motion/ apontam para o shared/)
  index.html          a mesma cena tocando em loop sobre a chuva, com os caminhos já relativos
  preview.mp4         a prévia gravada (720×1280)
  meta.json           nome, descrição, duração, campos editáveis e os momentos de som
```

## O contrato de um preset

Um preset é um fragmento HTML que entra num palco de `MOTION.largura × MOTION.altura` (1080×1920):

1. `<script type="application/json" id="preset">`: nome, descrição, fundo (`chuva`), duração (s) e os momentos de som.
2. `<script type="application/json" id="campos">` (opcional): os textos e valores editáveis, com o padrão de cada um.
   A página recebe os valores em `MOTION.campos`.
3. O CSS e o HTML da cena, com medidas em px do palco.
4. Um script que monta **uma timeline do GSAP pausada** com a duração `MOTION.duracao` e a entrega com
   `motion.pronto(tl)`. Quem manda no tempo é quem abre a página: `window.__ir(t)` leva a cena ao instante `t` e
   resolve quando o quadro está pintado. Assim o mesmo preset serve para a prévia ao vivo e para o render quadro a quadro.

Ajudas do runtime (`shared/runtime.js`): `motion.curva(x1, y1, x2, y2)` (cubic-bezier como ease; a curva da casa fica perto
de `0.25, 0.1, 0.1, 1` em 0,8 a 1 s), `motion.aCada(f)` (o que não é tween, como digitação), `motion.som(momento, t)`.
As cenas 3D importam o Three.js pelo importmap e desenham na resolução `MOTION.pr`.

## A linguagem

- Fundo quase preto (`#050505`) com o loop de chuva atrás; nada de cores saturadas.
- Vidro: branco 5% (`#ffffff0d`), borda de 1 px branca 10%, `backdrop-filter: blur(12px)`, cantos de 20 a 24 px.
- Texto em Inter 400/500, rótulos em `#ffffffb8`, títulos em branco; caixa alta pequena para rótulos de cena 3D.
- Um acento só: o coral do Claude (`#d97757`, degradê até `#e3935e`), no que a fala destaca.
- Entradas curtas e suaves, chegadas longas; a câmera (3D) ou a cena (2D) se aproxima devagar até o corte.

Os SF Pro/Mono são da Apple e não vêm junto: as páginas usam a instalada no Mac, se houver, e caem para a Inter.

## Atualizar

`scripts/exportar.py` copia de novo os presets, as prévias e o runtime do editor de Reels (`19-agent-video-editor`, no
Mac do Rodrigo). A lista dos 20 exemplos fica no topo do script.
