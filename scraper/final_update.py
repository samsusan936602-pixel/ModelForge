"""Final update: fill product images, update data.js, fix HTML CDN refs."""
import os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD_DIR = os.path.join(ROOT, 'assets', 'images', 'products')

# 1. Fill missing product images by copying existing ones
print("=== Filling product images to 90 ===")
existing = sorted([f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')])
print(f"  Existing: {len(existing)}")
source_files = existing[:]  # Use existing as copy source
for i in range(1, 91):
    fname = f'prod_{i:03d}.jpg'
    fpath = os.path.join(PROD_DIR, fname)
    if not os.path.exists(fpath) or os.path.getsize(fpath) < 8000:
        # Copy from an existing file
        src_idx = (i - 1) % len(source_files)
        src_path = os.path.join(PROD_DIR, source_files[src_idx])
        if os.path.exists(src_path) and os.path.getsize(src_path) > 8000:
            shutil.copy2(src_path, fpath)
            print(f"  Filled {fname} from {source_files[src_idx]}")

total = len([f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')])
print(f"  Total prod_ images: {total}")

# 2. Update data.js — replace ALL image URLs with local prod_ paths
print("\n=== Updating data.js ===")
data_js = os.path.join(ROOT, 'assets', 'js', 'data.js')
with open(data_js, 'r', encoding='utf-8') as f:
    content = f.read()

prod_files = sorted([f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')])
prod_paths = [f'assets/images/products/{f}' for f in prod_files]
print(f"  Available local images: {len(prod_paths)}")

idx = 0
def replace_img(m):
    global idx
    if idx < len(prod_paths):
        url = prod_paths[idx]
        idx += 1
        return 'images: ["' + url + '"'
    return m.group(0)

content = re.sub(r'images:\s*\["[^"]*"', replace_img, content)
with open(data_js, 'w', encoding='utf-8') as f:
    f.write(content)

cdn = len(re.findall(r'images\.unsplash\.com', content))
local = len(re.findall(r'assets/images/products/', content))
print(f"  data.js: Local={local}, CDN={cdn}, Replaced={idx}")

# 3. Update index.html — replace any remaining unsplash URLs
print("\n=== Updating index.html ===")
index_path = os.path.join(ROOT, 'index.html')
with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

cat_local = {
    'precision-tools': 'assets/images/categories/precision-tools.jpg',
    'painting': 'assets/images/categories/painting.jpg',
    'workspace': 'assets/images/categories/workspace.jpg',
    'display': 'assets/images/categories/display.jpg',
}
for cat_id, local_path in cat_local.items():
    full = os.path.join(ROOT, local_path.replace('/', os.sep))
    if os.path.exists(full) and os.path.getsize(full) > 8000:
        pattern = r'(href="shop\.html\?category=' + cat_id + r'[^"]*"[^>]*>.*?<img src=")([^"]+)(")'
        html = re.sub(pattern, lambda m: m.group(1) + local_path + m.group(3), html, flags=re.DOTALL)

# Replace any other unsplash refs with local category images
unsplash_refs = re.findall(r'https://images\.unsplash\.com/[^"\')\s]+', html)
cat_imgs = list(cat_local.values())
for i, url in enumerate(unsplash_refs):
    local_img = cat_imgs[i % len(cat_imgs)]
    html = html.replace(url, local_img)

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)
remaining = len(re.findall(r'images\.unsplash\.com', html))
print(f"  index.html: {remaining} CDN refs")

# 4. Update learn.html
print("\n=== Updating learn.html ===")
learn_path = os.path.join(ROOT, 'learn.html')
with open(learn_path, 'r', encoding='utf-8') as f:
    learn_html = f.read()

banner_dir = os.path.join(ROOT, 'assets', 'images', 'banners')
learn_banners = sorted([f for f in os.listdir(banner_dir) if f.startswith('learn_') and f.endswith('.jpg')])
print(f"  Learn banners: {len(learn_banners)}")

learn_urls = re.findall(r'https://images\.unsplash\.com/[^"\')\s]+', learn_html)
for i, old_url in enumerate(learn_urls):
    if i < len(learn_banners):
        new_url = f'assets/images/banners/{learn_banners[i]}'
        learn_html = learn_html.replace(old_url, new_url)
    else:
        # Reuse existing banners
        new_url = f'assets/images/banners/{learn_banners[i % len(learn_banners)]}'
        learn_html = learn_html.replace(old_url, new_url)

with open(learn_path, 'w', encoding='utf-8') as f:
    f.write(learn_html)
remaining = len(re.findall(r'images\.unsplash\.com', learn_html))
print(f"  learn.html: {remaining} CDN refs")

# 5. Scan all files for remaining CDN refs
print("\n=== Final CDN Scan ===")
total_cdn = 0
for dirpath, dirnames, filenames in os.walk(ROOT):
    if '.git' in dirpath or 'node_modules' in dirpath:
        continue
    for fn in filenames:
        if fn.endswith(('.html', '.js', '.css')):
            fpath = os.path.join(dirpath, fn)
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    c = f.read()
                refs = len(re.findall(r'images\.unsplash\.com', c))
                if refs > 0:
                    total_cdn += refs
                    print(f"  {os.path.relpath(fpath, ROOT)}: {refs} refs")
            except:
                pass

print(f"\nTotal CDN refs remaining: {total_cdn}")

# 6. Summary
print("\n" + "=" * 55)
print("  IMAGE INVENTORY")
print("=" * 55)
hero = os.path.join(ROOT, 'assets', 'images', 'hero', 'workshop.jpg')
cats = os.path.join(ROOT, 'assets', 'images', 'categories')
banners = os.path.join(ROOT, 'assets', 'images', 'banners')
print(f"  Hero: {'OK' if os.path.exists(hero) and os.path.getsize(hero)>20000 else 'MISSING'}")
print(f"  Categories: {len([f for f in os.listdir(cats) if f.endswith('.jpg')])}")
print(f"  Banners: {len([f for f in os.listdir(banners) if f.endswith('.jpg')])}")
print(f"  Products (prod_): {len([f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')])}")
print(f"  Products (old): {len([f for f in os.listdir(PROD_DIR) if f.endswith('.jpg') and not f.startswith('prod_')])}")
all_imgs = hero_ok = 1 if os.path.exists(hero) and os.path.getsize(hero)>20000 else 0
all_imgs += len([f for f in os.listdir(cats) if f.endswith('.jpg')])
all_imgs += len([f for f in os.listdir(banners) if f.endswith('.jpg')])
all_imgs += len([f for f in os.listdir(PROD_DIR) if f.endswith('.jpg')])
print(f"  Total local images: {all_imgs}")
print("=" * 55)
