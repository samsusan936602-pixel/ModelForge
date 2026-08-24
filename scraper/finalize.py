"""
Finalize: update all HTML/CSS/JS files to use local images.
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def write(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

# 1. Update data.js — replace all image URLs with local prod_ images
print("=== Updating data.js ===")
data_js = os.path.join(ROOT, 'assets', 'js', 'data.js')
content = read(data_js)

prod_dir = os.path.join(ROOT, 'assets', 'images', 'products')
prod_files = sorted([f for f in os.listdir(prod_dir) if f.startswith('prod_') and f.endswith('.jpg')])
prod_paths = [f'assets/images/products/{f}' for f in prod_files]
print(f"  Local product images: {len(prod_paths)}")

idx = 0
def replace_img(m):
    global idx
    if idx < len(prod_paths):
        url = prod_paths[idx]
        idx += 1
        return f'images: ["{url}"'
    return m.group(0)

content = re.sub(r'images:\s*\["[^"]*"', replace_img, content)
write(data_js, content)
cdn = len(re.findall(r'images\.unsplash\.com', content))
local = len(re.findall(r'assets/images/products/', content))
print(f"  Replaced {idx} URLs — Local: {local}, CDN: {cdn}")

# 2. Update pages.css — hero background to local image
print("\n=== Updating pages.css hero ===")
css_path = os.path.join(ROOT, 'assets', 'css', 'pages.css')
css = read(css_path)
hero_path = 'assets/images/hero/workshop.jpg'
hero_full = os.path.join(ROOT, 'assets', 'images', 'hero', 'workshop.jpg')
if os.path.exists(hero_full) and os.path.getsize(hero_full) > 20000:
    css = css.replace(
        "url('https://images.unsplash.com/photo-1582738411706-bfc8d691d2c7?w=1920&auto=format&fit=crop')",
        f"url('../images/hero/workshop.jpg')"
    )
    css = css.replace(
        "url('https://images.unsplash.com/photo-1503602642458-232111445657?w=1920&auto=format&fit=crop')",
        f"url('../images/hero/workshop.jpg')"
    )
    # Also catch any remaining unsplash hero refs
    css = re.sub(r"url\('https://images\.unsplash\.com/[^']+'\)", f"url('../images/hero/workshop.jpg')", css)
    write(css_path, css)
    print(f"  Hero image updated to local ({os.path.getsize(hero_full)//1024}KB)")
else:
    print("  Hero image not local — keeping CDN")

# 3. Update index.html — category card images to local
print("\n=== Updating index.html ===")
index_path = os.path.join(ROOT, 'index.html')
html = read(index_path)

cat_map = {
    'precision-tools': 'assets/images/categories/precision-tools.jpg',
    'painting': 'assets/images/categories/painting.jpg',
    'workspace': 'assets/images/categories/workspace.jpg',
    'display': 'assets/images/categories/display.jpg',
}

for cat_id, local_path in cat_map.items():
    full_path = os.path.join(ROOT, local_path.replace('/', os.sep))
    if os.path.exists(full_path) and os.path.getsize(full_path) > 8000:
        # Replace any unsplash URL in the category card for this category
        pattern = rf'(category={cat_id}[^>]*>.*?<img src=")([^"]+)(")'
        html = re.sub(pattern, rf'\g<1>{local_path}\g<3>', html, flags=re.DOTALL)
        print(f"  {cat_id}: local ({os.path.getsize(full_path)//1024}KB)")
    else:
        print(f"  {cat_id}: no local image, keeping CDN")

# Also replace any remaining unsplash URLs in index.html with local equivalents
# for the hero/auth visual areas
write(index_path, html)
remaining = len(re.findall(r'images\.unsplash\.com', html))
print(f"  Remaining CDN refs in index.html: {remaining}")

# 4. Update learn.html — use local banner images
print("\n=== Updating learn.html ===")
learn_path = os.path.join(ROOT, 'learn.html')
learn_html = read(learn_path)
banner_dir = os.path.join(ROOT, 'assets', 'images', 'banners')
learn_banners = sorted([f for f in os.listdir(banner_dir) if f.startswith('learn_') and f.endswith('.jpg')]) if os.path.exists(banner_dir) else []
print(f"  Learn banners available: {len(learn_banners)}")

# Replace unsplash URLs in learn cards
learn_urls = re.findall(r'src="(https://images\.unsplash\.com/[^"]+)"', learn_html)
for i, old_url in enumerate(learn_urls):
    if i < len(learn_banners):
        new_url = f'assets/images/banners/{learn_banners[i]}'
        learn_html = learn_html.replace(old_url, new_url)
        print(f"  Replaced learn image {i+1} -> {learn_banners[i]}")

write(learn_path, learn_html)
remaining = len(re.findall(r'images\.unsplash\.com', learn_html))
print(f"  Remaining CDN refs: {remaining}")

# 5. Update login.html and register.html — auth visual background
print("\n=== Updating auth pages ===")
for auth_file in ['login.html', 'register.html']:
    fpath = os.path.join(ROOT, auth_file)
    if not os.path.exists(fpath):
        continue
    content = read(fpath)
    # The auth-visual uses ::before with background url in pages.css
    # But login.html and register.html might have inline references
    # Check if workshop.jpg exists
    if os.path.exists(hero_full) and os.path.getsize(hero_full) > 20000:
        content = content.replace(
            "url('../images/hero/workshop.jpg')",
            "url('../images/hero/workshop.jpg')"  # Already correct if CSS handles it
        )
        # Replace any unsplash refs
        content = re.sub(
            r"url\(['\"]?https://images\.unsplash\.com/[^)]+\)",
            "url('../images/hero/workshop.jpg')",
            content
        )
        write(fpath, content)
        print(f"  {auth_file}: updated")

# 6. Update bundles.html — uses data.js images, no direct unsplash refs
# Already handled through data.js update

# 7. Summary
print("\n" + "=" * 55)
print("  FINAL IMAGE STATUS")
print("=" * 55)

# Count all local images
hero_count = 1 if os.path.exists(hero_full) and os.path.getsize(hero_full) > 20000 else 0
cat_count = len([f for f in os.listdir(os.path.join(ROOT, 'assets/images/categories')) if f.endswith('.jpg')]) if os.path.exists(os.path.join(ROOT, 'assets/images/categories')) else 0
banner_count = len([f for f in os.listdir(os.path.join(ROOT, 'assets/images/banners')) if f.endswith('.jpg')]) if os.path.exists(os.path.join(ROOT, 'assets/images/banners')) else 0
prod_count = len([f for f in os.listdir(prod_dir) if f.startswith('prod_') and f.endswith('.jpg')])
old_prod = len([f for f in os.listdir(prod_dir) if f.endswith('.jpg') and not f.startswith('prod_')])

print(f"  Hero images: {hero_count}")
print(f"  Category images: {cat_count}")
print(f"  Banner/Learn images: {banner_count}")
print(f"  Product images (new): {prod_count}")
print(f"  Product images (old): {old_prod}")
print(f"  Total local images: {hero_count + cat_count + banner_count + prod_count + old_prod}")

# Check CDN references across all files
total_cdn = 0
for dirpath, dirnames, filenames in os.walk(ROOT):
    for fn in filenames:
        if fn.endswith(('.html', '.js', '.css')):
            fpath = os.path.join(dirpath, fn)
            try:
                c = read(fpath)
                refs = len(re.findall(r'images\.unsplash\.com', c))
                if refs > 0:
                    total_cdn += refs
                    print(f"  CDN refs in {os.path.relpath(fpath, ROOT)}: {refs}")
            except:
                pass

print(f"\n  Total remaining CDN references: {total_cdn}")
print("=" * 55)
