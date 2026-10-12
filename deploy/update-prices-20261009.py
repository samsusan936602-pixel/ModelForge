"""Apply the approved eight-product update on the ModelForge server.

Run as root with Python 3. No credentials or payment data are read.
Existing orders retain their original agreed totals.
"""
from pathlib import Path
from datetime import datetime
import json
import os
import re
import shutil
import subprocess
import tempfile

PRICES = {
    'PT-005': (55, 75), 'PT-033': (55, 75), 'PT-049': (55, 75),
    'PT-053': (65, 79), 'PT-058': (55, 75), 'PT-059': (55, 75),
    'PT-061': (65, 79), 'PT-080': (65, 79),
}
SITE = Path('/var/www/perevamercantile.com')
RELEASE = Path('/opt/modelforge/current').resolve(strict=True)
NODE = '/opt/modelforge/runtime/node-v24.21.0-linux-x64/bin/node'
assert os.geteuid() == 0, 'Run as root.'
assert str(RELEASE).startswith('/opt/modelforge/releases/'), 'Unexpected release path.'
assert SITE.is_dir() and (RELEASE / 'server/payments.cjs').is_file(), 'Site/service missing.'

def catalog_update(source):
    for sku, (old, new) in PRICES.items():
        pattern = r'(?m)^.*\bid: "' + re.escape(sku) + r'".*$'
        lines = re.findall(pattern, source)
        assert len(lines) == 1, 'Missing or duplicate SKU: ' + sku
        line = lines[0]
        current = float(re.search(r'\bprice: ([\d.]+)', line).group(1))
        assert current in (old, new), 'Price changed since review: ' + sku
        updated = re.sub(r'\bprice: [\d.]+', 'price: %.1f' % new, line, count=1)
        if sku == 'PT-059':
            updated = re.sub(r', compareAt: 70(?:\.0)?(?=,)', '', updated)
        source = source.replace(line, updated)
    return source

old_cart = '      return JSON.parse(localStorage.getItem(CART_KEY)) || [];'
new_cart = '''      const items = JSON.parse(localStorage.getItem(CART_KEY)) || [];
      if (!Array.isArray(items)) return [];
      // A saved cart is not a price quote: refresh prices when the catalog changes.
      return items.map(item => {
        const product = Products.findById(item.productId);
        if (!product) return item;
        const variant = item.variant && product.variants
          ? product.variants.find(option => option.name === item.variant.name)
          : null;
        if (item.variant && !variant) return item; // Let checkout report an invalid option.
        return { ...item, price: variant ? variant.price : product.price, variant: variant || null };
      });'''
changes = {}
for root in (SITE, RELEASE):
    catalog = root / 'assets/js/data.js'
    changes[catalog] = catalog_update(catalog.read_text(encoding='utf-8'))
    cart = root / 'assets/js/cart.js'
    if cart.is_file():
        source = cart.read_text(encoding='utf-8')
        assert old_cart in source or new_cart in source, 'Cart code changed since review.'
        changes[cart] = source.replace(old_cart, new_cart)
    pages = list(root.glob('*.html')) + list((root / 'policies').glob('*.html'))
    for page in pages:
        source = page.read_text(encoding='utf-8')
        updated = re.sub(r'(assets/js/(?:data|cart)\.js)(?:\?[^"\s]*)?(?=")',
                         r'\1?v=prices-20261009', source)
        if source != updated:
            changes[page] = updated

backup_root = Path('/root/modelforge-backups')
backup_root.mkdir(mode=0o700, exist_ok=True)
backup = Path(tempfile.mkdtemp(prefix='prices-20261009-', dir=str(backup_root)))
saved = []
for index, path in enumerate(changes):
    copy = backup / ('file-%03d' % index)
    shutil.copy2(str(path), str(copy))
    saved.append((str(path), str(copy)))
(backup / 'manifest.json').write_text(json.dumps(saved, indent=2), encoding='utf-8')
try:
    for path, content in changes.items():
        temporary = path.with_name(path.name + '.prices-20261009.tmp')
        assert not temporary.exists(), 'Unexpected temporary file.'
        temporary.write_text(content, encoding='utf-8')
        shutil.copymode(str(path), str(temporary))
        os.replace(str(temporary), str(path))
    for root in (SITE, RELEASE):
        subprocess.run([NODE, '--check', str(root / 'assets/js/data.js')], check=True)
    subprocess.run([NODE, '--check', str(SITE / 'assets/js/cart.js')], check=True)
    code = 'const {quote}=require("./server/payments.cjs");const p=' + json.dumps({k:v[1] for k,v in PRICES.items()}) + ';for(const [id,price] of Object.entries(p)){const q=quote({items:[{productId:id,quantity:1}],shippingMethod:"standard"});if(q.total!==price*100||q.shipping!==0||q.tax!==0)throw Error(id);console.log(id, q.total/100);}'
    subprocess.run([NODE, '-e', code], cwd=str(RELEASE), check=True)
    subprocess.run(['systemctl', 'restart', 'modelforge-payments'], check=True)
    subprocess.run(['systemctl', 'is-active', '--quiet', 'modelforge-payments'], check=True)
except Exception:
    for path, copy in saved:
        shutil.copy2(copy, path)
    subprocess.run(['systemctl', 'restart', 'modelforge-payments'], check=False)
    raise
print('PRICES_UPDATED; rollback files:', backup)
