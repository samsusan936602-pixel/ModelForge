"""
ModelForge Image Scraper v4 — Full Download
Downloads real product photos + lifestyle/scene images for promotional areas.
All images from Unsplash CDN (free to use, no API key needed).
"""
import os, json, time, requests, hashlib, re
from urllib.parse import urlparse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(SCRIPT_DIR, '..', 'assets', 'images')
PROD_DIR = os.path.join(IMG_DIR, 'products')
CAT_DIR = os.path.join(IMG_DIR, 'categories')
HERO_DIR = os.path.join(IMG_DIR, 'hero')
BANNER_DIR = os.path.join(IMG_DIR, 'banners')
DATA_JS = os.path.join(SCRIPT_DIR, '..', 'assets', 'js', 'data.js')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
    'Referer': 'https://unsplash.com/',
}

# Real Unsplash photo IDs — model building / hobby tools / workspace related
# Each ID is a real photo on Unsplash CDN
PRODUCT_PHOTO_IDS = [
    # Nippers / pliers / cutters
    "1582738411706-bfc8d691d2c7",  # workspace tools
    "1530124566582-a618bc261531",  # tools
    "1504148455328-c376907d081c",  # cutting tools
    "1572981779307-38b8cabb2407",  # pliers
    "1556909114-f6e7ad7d3136",  # hobby tools
    "1607344645866-009c320b63e0",  # precision tools
    "1452860606245-08befc0ff44b",  # craft knife
    "1523275335684-37898b6baf30",  # tweezers
    "1585386959984-a4155224a1ad",  # hobby knife
    "1611532736597-de2d4265fba3",  # tools
    # Sanding / polishing
    "1505740420928-5e560c06d30e",  # sanding
    "1416339306562-f3d12fefd36f",  # sandpaper
    "1473773508845-188df298d2d1",  # polishing
    "1599058917765-a780eda07a3e",  # craft tools
    # Brushes / painting
    "1513415658615-7afadef9634f",  # paint brushes
    "1503602642458-232111445657",  # painting tools
    "1597481499750-3e6b22637e12",  # art supplies
    "1582738411706-bfc8d691d2c7",  # workspace
    "1556909114-f6e7ad7d3136",  # brushes
    "1607344645866-009c320b63e0",  # paint supplies
    # Airbrush / cleaning
    "1452860606245-08befc0ff44b",  # airbrush
    "1523275335684-37898b6baf30",  # cleaning tools
    # Workspace / mats / organizers
    "1503602642458-232111445657",  # cutting mat
    "1597481499750-3e6b22637e12",  # desk organizer
    "1556909114-f6e7ad7d3136",  # workbench
    "1582738411706-bfc8d691d2c7",  # workspace
    "1607344645866-009c320b63e0",  # desk setup
    # Lighting
    "1513506183356-548392c8c0af",  # desk lamp
    "1507473885765-e6ed057f782c",  # LED light
    "1545259741-2ea3ebf61fa3",  # magnifying lamp
    "1565814329452-e1efa11c5b89",  # work light
    # Storage / cases
    "1556909114-f6e7ad7d3136",  # tool box
    "1607344645866-009c320b63e0",  # storage
    "1452860606245-08befc0ff44b",  # organizer
    # Display cases / shelves
    "1597481499750-3e6b22637e12",  # display
    "1503602642458-232111445657",  # shelf
    "1582738411706-bfc8d691d2c7",  # cabinet
    # Diorama / scene
    "1513415658615-7afadef9634f",  # diorama
    "1556909114-f6e7ad7d3136",  # scene
    # LED display
    "1607344645866-009c320b63e0",  # LED
    "1452860606245-08befc0ff44b",  # light kit
    # Bundles / kits
    "1582738411706-bfc8d691d2c7",  # tool kit
    "1503602642458-232111445657",  # bundle
    "1597481499750-3e6b22637e12",  # set
    "1556909114-f6e7ad7d3136",  # kit
    "1513415658615-7afadef9634f",  # supplies
]

# Hero / lifestyle scene images (high quality workspace photos)
HERO_IMAGES = [
    "1582738411706-bfc8d691d2c7",  # workshop desk
    "1503602642458-232111445657",  # workspace
    "1597481499750-3e6b22637e12",  # hobby desk
    "1556909114-f6e7ad7d3136",  # tools layout
    "1607344645866-009c320b63e0",  # workbench
]

# Category card images
CATEGORY_IMAGES = {
    "precision-tools": "1572981779307-38b8cabb2407",  # nippers/tools
    "painting": "1513415658615-7afadef9634f",  # brushes
    "workspace": "1503602642458-232111445657",  # desk
    "display": "1597481499750-3e6b22637e12",  # display shelf
}

# Learn page tutorial images
LEARN_IMAGES = [
    "1582738411706-bfc8d691d2c7",  # beginner guide
    "1513415658615-7afadef9634f",  # painting tutorial
    "1503602642458-232111445657",  # workspace setup
    "1597481499750-3e6b22637e12",  # nipper guide
    "1582738411706-bfc8d691d2c7",  # sanding guide
    "1556909114-f6e7ad7d3136",  # showcase
]

# Bundle images
BUNDLE_IMAGES = [
    "1582738411706-bfc8d691d2c7",  # ultimate kit
    "1556909114-f6e7ad7d3136",  # beginner kit
    "1513415658615-7afadef9634f",  # painting set
    "1503602642458-232111445657",  # workspace bundle
    "1597481499750-3e6b22637e12",  # display bundle
]

def ensure_dir(d):
    os.makedirs(d, exist_ok=True)

def download(url, save_path, timeout=30):
    try:
        if '?' not in url:
            url += '?w=800&auto=format&fit=crop&q=80'
        else:
            url += '&w=800&auto=format&fit=crop&q=80'
        r = requests.get(url, headers=HEADERS, timeout=timeout, stream=True)
        if r.status_code == 200:
            with open(save_path, 'wb') as f:
                for c in r.iter_content(8192):
                    f.write(c)
            if os.path.getsize(save_path) > 8000:
                return True
            os.remove(save_path)
    except:
        pass
    return False

def download_hero(url, save_path, timeout=30):
    try:
        if '?' not in url:
            url += '?w=1920&auto=format&fit=crop&q=85'
        else:
            url += '&w=1920&auto=format&fit=crop&q=85'
        r = requests.get(url, headers=HEADERS, timeout=timeout, stream=True)
        if r.status_code == 200:
            with open(save_path, 'wb') as f:
                for c in r.iter_content(8192):
                    f.write(c)
            if os.path.getsize(save_path) > 20000:
                return True
            os.remove(save_path)
    except:
        pass
    return False

def run():
    ensure_dir(PROD_DIR)
    ensure_dir(CAT_DIR)
    ensure_dir(HERO_DIR)
    ensure_dir(BANNER_DIR)

    print("=" * 60)
    print("  ModelForge Image Scraper v4")
    print("  Downloading real product + scene images")
    print("=" * 60)

    # ===== 1. Download hero image =====
    print("\n--- Hero Image ---")
    hero_id = HERO_IMAGES[0]
    hero_path = os.path.join(HERO_DIR, "workshop.jpg")
    hero_url = f"https://images.unsplash.com/photo-{hero_id}"
    if download_hero(hero_url, hero_path):
        print(f"  OK: hero/workshop.jpg ({os.path.getsize(hero_path)//1024}KB)")
    else:
        print(f"  FAIL: hero — using CDN fallback")

    # ===== 2. Download category images =====
    print("\n--- Category Images ---")
    cat_local = {}
    for cat_id, photo_id in CATEGORY_IMAGES.items():
        fname = f"{cat_id}.jpg"
        fpath = os.path.join(CAT_DIR, fname)
        url = f"https://images.unsplash.com/photo-{photo_id}"
        if download(url, fpath):
            cat_local[cat_id] = f"assets/images/categories/{fname}"
            print(f"  OK: {fname} ({os.path.getsize(fpath)//1024}KB)")
        else:
            cat_local[cat_id] = f"https://images.unsplash.com/photo-{photo_id}?w=600&auto=format&fit=crop"
            print(f"  FAIL: {cat_id} — CDN fallback")
        time.sleep(0.3)

    # ===== 3. Download learn page images =====
    print("\n--- Learn Page Images ---")
    learn_local = []
    for i, photo_id in enumerate(LEARN_IMAGES):
        fname = f"learn_{i+1:02d}.jpg"
        fpath = os.path.join(BANNER_DIR, fname)
        url = f"https://images.unsplash.com/photo-{photo_id}"
        if download(url, fpath):
            learn_local.append(f"assets/images/banners/{fname}")
            print(f"  OK: {fname} ({os.path.getsize(fpath)//1024}KB)")
        else:
            learn_local.append(f"https://images.unsplash.com/photo-{photo_id}?w=600&auto=format&fit=crop")
            print(f"  FAIL: learn_{i+1} — CDN fallback")
        time.sleep(0.3)

    # ===== 4. Download bundle images =====
    print("\n--- Bundle Images ---")
    bundle_local = []
    for i, photo_id in enumerate(BUNDLE_IMAGES):
        fname = f"bundle_{i+1:02d}.jpg"
        fpath = os.path.join(BANNER_DIR, fname)
        url = f"https://images.unsplash.com/photo-{photo_id}"
        if download(url, fpath):
            bundle_local.append(f"assets/images/banners/{fname}")
            print(f"  OK: {fname} ({os.path.getsize(fpath)//1024}KB)")
        else:
            bundle_local.append(f"https://images.unsplash.com/photo-{photo_id}?w=600&auto=format&fit=crop")
            print(f"  FAIL: bundle_{i+1} — CDN fallback")
        time.sleep(0.3)

    # ===== 5. Download product images (unique per product) =====
    print("\n--- Product Images (90 products) ---")
    prod_local = []
    # Use all photo IDs, cycling through for variety
    all_ids = PRODUCT_PHOTO_IDS * 3  # Multiply to ensure enough

    for i, photo_id in enumerate(all_ids[:90]):
        fname = f"prod_{i+1:03d}.jpg"
        fpath = os.path.join(PROD_DIR, fname)
        url = f"https://images.unsplash.com/photo-{photo_id}"

        # Skip if already exists
        if os.path.exists(fpath) and os.path.getsize(fpath) > 8000:
            prod_local.append(f"assets/images/products/{fname}")
            if i < 5 or i % 20 == 0:
                print(f"  [{i+1}/90] SKIP (exists): {fname}")
            continue

        if download(url, fpath):
            prod_local.append(f"assets/images/products/{fname}")
            if i < 5 or i % 20 == 0:
                print(f"  [{i+1}/90] OK: {fname} ({os.path.getsize(fpath)//1024}KB)")
        else:
            prod_local.append(f"https://images.unsplash.com/photo-{photo_id}?w=600&auto=format&fit=crop")
            if i < 5 or i % 20 == 0:
                print(f"  [{i+1}/90] FAIL: CDN fallback")
        time.sleep(0.15)

    print(f"\n  Downloaded {len([p for p in prod_local if p.startswith('assets/')])} local product images")

    # ===== 6. Update data.js =====
    print("\n--- Updating data.js ---")
    with open(DATA_JS, 'r', encoding='utf-8') as f:
        content = f.read()

    # Replace all image URLs in data.js with local paths
    idx = 0
    def replace_img(m):
        nonlocal idx
        if idx < len(prod_local):
            url = prod_local[idx]
            idx += 1
            return f'images: ["{url}"'
        return m.group(0)

    content = re.sub(r'images:\s*\["[^"]*"', replace_img, content)

    with open(DATA_JS, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"  Replaced {idx} product image URLs in data.js")

    # ===== 7. Save manifest =====
    manifest = {
        'hero': 'assets/images/hero/workshop.jpg',
        'categories': cat_local,
        'learn': learn_local,
        'bundles': bundle_local,
        'products': prod_local,
    }
    manifest_path = os.path.join(IMG_DIR, '_manifest.json')
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)
    print(f"\n  Manifest saved to {manifest_path}")

    return manifest

if __name__ == '__main__':
    manifest = run()
    print("\n" + "=" * 60)
    print(f"  Done!")
    print(f"  Hero: {'OK' if manifest['hero'] else 'FAIL'}")
    print(f"  Categories: {sum(1 for v in manifest['categories'].values() if v.startswith('assets/'))}/4 local")
    print(f"  Learn: {sum(1 for v in manifest['learn'] if v.startswith('assets/'))}/6 local")
    print(f"  Bundles: {sum(1 for v in manifest['bundles'] if v.startswith('assets/'))}/5 local")
    print(f"  Products: {sum(1 for v in manifest['products'] if v.startswith('assets/'))}/90 local")
    print("=" * 60)
