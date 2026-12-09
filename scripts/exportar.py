"""Exporta motions do editor (19) para a pasta de exemplos em Projetos de Design."""
import html
import json
import re
import shutil
from pathlib import Path

ED = Path('/Users/rtadewald/Projetos Locais/Tools/19-agent-video-editor')
MOT = ED / 'biblioteca/motions'
OUT = Path('/Users/rtadewald/Projetos Locais/Designs/Projetos de Design/23-motion-padroes')

GRUPOS = {
    '3d': ('3D (Three.js)', 'Cenas em Three.js: vidro com arestas acesas, metal, chão que reflete, bloom e câmera em órbita lenta. O coral do Claude como único acento.',
           ['dois-caminhos-3d', 'tokens-projetos-3d', 'entrada-saida-3d', 'cerebro-com-ferramentas-3d', 'automacao-diaria-3d',
            'medidor-risco-3d', 'situacoes-teste-3d', 'skills-vulneraveis-3d', 'subida-etapas', 'lettering']),
    'chuva': ('Vidro sobre a chuva (2D)', 'Cards de vidro (branco 5%, borda branca 10%, blur 12 px) sobre o loop de chuva escuro; Inter 400, rótulos em #ffffffb8, coral como acento. GSAP puro, sem 3D.',
              ['entrada-saida', 'rapido-barato', 'tokens-tempo', 'plano-estudos', 'preco-oferta', 'principios-modelos',
               'skill-prompt', 'tecnicas-design', 'wp-visita', 'site-estatico']),
}


def json_do_script(frag, id_):
    m = re.search(r'<script[^>]*id=["\']' + id_ + r'["\'][^>]*>([\s\S]*?)</script>', frag)
    return json.loads(m.group(1)) if m else {}


def pagina_viva(slug, frag, info, campos):
    dur = float(info.get('duracao') or 3)
    frag = frag.replace('/render/motion/', '../../../shared/').replace('/render/fundos/aura/', '../../../shared/')
    dados = json.dumps({'duracao': dur, 'largura': 1080, 'altura': 1920, 'campos': campos, 'fala': []}, ensure_ascii=False).replace('</', '<\\/')
    return f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(info.get('nome', slug))}</title>
<link rel="icon" href="data:,"><link rel="stylesheet" href="../../../shared/fonts.css">
<style>
@font-face {{ font-family: "SF Pro"; font-weight: 100 900; src: local("SF Pro"), local("SF Pro Display"), local("SF Pro Text"); }}
@font-face {{ font-family: "SF Pro Rounded"; font-weight: 100 900; src: local("SF Pro Rounded"); }}
@font-face {{ font-family: "SF Mono"; font-weight: 100 900; src: local("SF Mono"), local("Menlo"); }}
html,body{{margin:0;padding:0;width:100%;height:100%;overflow:hidden;background:#050505}}
#fundo{{position:fixed;inset:0;overflow:hidden}}
#palco{{position:absolute;top:0;left:0;width:1080px;height:1920px;overflow:hidden;font-family:Inter,sans-serif;transform-origin:0 0}}
</style>
<script>
window.MOTION = {dados}
// um motion em 3D desenha só na resolução que aparece na janela
MOTION.pr = Math.max(0.5, Math.min(2, (window.devicePixelRatio || 1) * Math.min(innerWidth / 1080, innerHeight / 1920) || 1))
</script>
<script src="../../../shared/gsap.min.js"></script>
<script src="../../../shared/runtime.js"></script>
</head><body>
<div id="fundo"><video src="../../../shared/chuva.mp4" autoplay loop muted playsinline style="width:100%;height:100%;object-fit:cover"></video></div>
<div id="palco">
{frag}
</div>
<script>
(function () {{
  var W = 1080, H = 1920, palco = document.getElementById('palco')
  var caber = function () {{
    var s = Math.min(innerWidth / W, innerHeight / H)
    palco.style.transform = 'translate(' + (innerWidth - W * s) / 2 + 'px,' + (innerHeight - H * s) / 2 + 'px) scale(' + s + ')'
  }}
  addEventListener('resize', caber); caber()
  // a cena anda sozinha em loop: a duração + 0,6 s parada no fim
  var ini = performance.now(), ocupado = false
  var passo = function (agora) {{
    if (!ocupado && window.__ir) {{
      ocupado = true
      window.__ir(((agora - ini) / 1000) % (MOTION.duracao + 0.6)).then(function () {{ ocupado = false }})
    }}
    requestAnimationFrame(passo)
  }}
  requestAnimationFrame(passo)
}})()
</script>
</body></html>
'''


def main():
    if OUT.exists():
        shutil.rmtree(OUT / 'exemplos', ignore_errors=True)
    sh = OUT / 'shared'
    sh.mkdir(parents=True, exist_ok=True)
    for f in ['runtime.js', 'gsap.min.js', 'fonts.css']:
        shutil.copy2(ED / 'render/motion' / f, sh / f)
    css = (sh / 'fonts.css').read_text(encoding='utf-8')
    (sh / 'fonts.css').write_text('\n'.join(l for l in css.splitlines() if '/api/' not in l) + '\n', encoding='utf-8')
    for d in ['three', 'fonts']:
        shutil.copytree(ED / 'render/motion' / d, sh / d, dirs_exist_ok=True)
    for f in ['chuva.mp4', 'landscape-1280.webp']:
        shutil.copy2(ED / 'render/fundos/aura' / f, sh / f)

    catalogo = []
    for g, (titulo, desc, slugs) in GRUPOS.items():
        itens = []
        for s in slugs:
            frag = (MOT / 'presets' / f'{s}.html').read_text(encoding='utf-8')
            info = json_do_script(frag, 'preset')
            decl = json_do_script(frag, 'campos')
            campos = {k: (c.get('padrao', '') if isinstance(c, dict) else '') for k, c in decl.items()}
            dst = OUT / 'exemplos' / g / s
            dst.mkdir(parents=True, exist_ok=True)
            (dst / 'preset.html').write_text(frag, encoding='utf-8')
            (dst / 'index.html').write_text(pagina_viva(s, frag, info, campos), encoding='utf-8')
            shutil.copy2(MOT / 'previas' / f'{s}.mp4', dst / 'preview.mp4')
            meta = {'id': s, 'nome': info.get('nome', s), 'descricao': info.get('descricao', ''), 'fundo': info.get('fundo'),
                    'duracao': info.get('duracao'), 'campos': decl, 'sons': info.get('sons', {})}
            (dst / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
            itens.append(meta)
        catalogo.append({'id': g, 'titulo': titulo, 'descricao': desc, 'itens': itens})
    (OUT / 'catalogo.json').write_text(json.dumps(catalogo, ensure_ascii=False, indent=1), encoding='utf-8')
    print('ok', sum(len(c['itens']) for c in catalogo))


main()
