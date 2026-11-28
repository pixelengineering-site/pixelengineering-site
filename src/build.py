"""Build the site: inlines the pixel-art PNGs into src/index.src.html and writes ../index.html."""
import base64, os
here = os.path.dirname(os.path.abspath(__file__))
def uri(name): return 'data:image/png;base64,' + base64.b64encode(open(os.path.join(here, 'assets', name + '.png'), 'rb').read()).decode()
s = open(os.path.join(here, 'index.src.html'), encoding='utf-8').read()
for key, name in [('SCENE', 'scene'), ('ICON', 'icon'), ('ENGINE', 'engine'), ('PUMP', 'pump')]:
    s = s.replace('{{%s}}' % key, uri(name))
for k in ['mech', 'auto', 'aero', 'nuke', 'civil', 'code']:
    s = s.replace('{{CART_%s}}' % k, uri('cart_' + k))
assert '{{' not in s, 'unfilled placeholder'
open(os.path.join(here, '..', 'index.html'), 'w', encoding='utf-8').write(s)
print('built index.html', len(s), 'bytes')
