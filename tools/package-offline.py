"""Package the static game and its local illustrations as a single offline HTML."""
import json
import re
import sys
from base64 import b64encode
from pathlib import Path

root = Path(__file__).resolve().parents[1] / 'dist'
images = {}
for path in (root / 'assets').iterdir():
    if path.suffix in ('.png', '.webp', '.svg'):
        encoded = b64encode(path.read_bytes()).decode('ascii')
        mime = 'svg+xml' if path.suffix == '.svg' else path.suffix[1:]
        images[path.name] = f'data:image/{mime};base64,{encoded}'


def embed_static(text):
    return re.sub(r'\./assets/([\w.-]+\.(?:png|webp|svg))', lambda m: images[m[1]], text)


def module_text(name):
    text = (root / name).read_text()
    return re.sub(r'^import .*?;\n', '', text, flags=re.M).replace('export ', '')


css = embed_static((root / 'game.css').read_text())
html = embed_static((root / 'index.html').read_text())
html = html.replace('<link rel="stylesheet" href="./game.css">', f'<style>{css}</style>')

# The street and hero use static markup. Patron and umbrella variations are
# selected at runtime, so embed those sprites once and look them up by name.
sprites = {key: uri for key, uri in images.items() if 'patron' in key or 'umbrella' in key}
art = module_text('art.js')
art = art.replace('./assets/v5-umbrella-${color}.webp', '${localImage("umbrella",color)}')
art = art.replace('./assets/v5-patron-${person.design}.webp', '${localImage("patron",person.design)}')
game = module_text('game.js')
game = game.replace("'./assets/v5-umbrella-'+i+'.webp'", 'localImage("umbrella",i)')
game = game.replace("'./assets/v5-patron-'+n+'.webp'", 'localImage("patron",n)')

script = ''.join([
    'const sprites=', json.dumps(sprites, sort_keys=True), ';\n',
    'const localImage=(type,id)=>sprites["v5-"+type+"-"+id+".webp"];\n',
    module_text('shifts.js'), module_text('rules.js'), art, game,
])
html = html.replace('<script type="module" src="./game.js"></script>',
                    f'<script type="module">{script}</script>')
if './assets/' in html or 'src="./game.js"' in html:
    raise ValueError('An external asset reference remains in the offline HTML')
Path(sys.argv[1]).write_text(html)
