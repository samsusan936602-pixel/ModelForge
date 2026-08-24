"""
Download 90 unique real product images using Unsplash Source API.
Source API gives different images per keyword, no API key needed.
"""
import os, requests, time, hashlib, re, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD_DIR = os.path.join(ROOT, 'assets', 'images', 'products')
DATA_JS = os.path.join(ROOT, 'assets', 'js', 'data.js')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
}

# 90 product-specific search keywords for unique images
# Each keyword generates a different real photo
PRODUCT_KEYWORDS = [
    # Precision Tools - Cutters (1-12)
    "model nipper tool", "wire cutter pliers", "flush cutter tool", "hobby nipper",
    "plastic cutter tool", "precision tweezers", "curved tweezers", "fine point tweezers",
    "reverse tweezers", "hobby knife scalpel", "craft knife set", "replacement blades craft",
    # Sanding (13-20)
    "sanding stick tool", "sandpaper sheets", "sanding sponge block", "polishing compound",
    "detail sanding needle", "glass nail file", "sanding board flat", "micro sanding pad",
    # Brushes (21-28)
    "detail paint brush set", "fine liner brush", "dry brush painting", "weathering brush",
    "sable hair brush", "large base coat brush", "brush cleaning kit", "brush roll case",
    # Paint organization (29-34)
    "paint rack wooden", "paint holder desk", "mixing palette steel", "wet palette painting",
    "wall paint shelf", "silicone mixing cup",
    # Airbrush accessories (35-40)
    "airbrush cleaning pot", "airbrush stand holder", "air hose braided", "needle cleaning brush",
    "quick disconnect fitting", "airbrush holder clamp",
    # Workspace mats (41-46)
    "cutting mat green", "cutting mat black", "magnetic work mat", "parts tray magnetic",
    "silicone work mat", "grid ruler metal",
    # Workspace organizers (47-52)
    "rotating tool organizer", "desk drawer organizer", "pegboard tool rack", "modular tool stand",
    "magnetic strip tool", "parts sorter drawer",
    # Workspace lighting (53-58)
    "LED desk lamp dimmable", "magnifying lamp clamp", "ring light desk", "USB LED light bar",
    "portable work light", "photo light box",
    # Storage tool (59-64)
    "tool case hard shell", "tool roll canvas", "stackable tool box", "drawer tool chest",
    "tool belt pouch", "mini tool box",
    # Storage parts (65-70)
    "compartment box organizer", "small parts organizer", "drawer parts cabinet", "storage tube clear",
    "sorting tray set", "label maker",
    # Storage paint (71-74)
    "paint bottle rack", "spray can storage", "drawer paint insert", "rotating paint carousel",
    # Display cases (75-82)
    "acrylic display case", "large display case", "display cabinet glass", "stackable display shelf",
    "floating wall shelf", "glass display dome", "LED display case", "tier display stand",
    # Diorama (83-86)
    "diorama base concrete", "wooden display platform", "scene board blank", "action base stand",
    # LED display (87-90)
    "LED strip light kit", "mini spotlight set", "RGB light bar", "LED base stand",
    # Bundles (91-95) — these map to BD-001 to BD-005
    "tool kit complete", "beginner tool kit", "painting set pro", "workspace upgrade kit", "display bundle",
]

def download_source(keyword, save_path, w=800, h=800):
    """Download from Unsplash Source API — gives a random real photo for the keyword."""
    try:
        url = f"https://source.unsplash.com/{w}x{h}/?{keyword.replace(' ', ',')}"
        r = requests.get(url, headers=HEADERS, timeout=30, allow_redirects=True, stream=True)
        if r.status_code == 200:
            with open(save_path, 'wb') as f:
                for c in r.iter_content(8192):
                    f.write(c)
            if os.path.getsize(save_path) > 5000:
                return True
            os.remove(save_path)
    except:
        pass
    return False

def download_unsplash_direct(photo_id, save_path, w=800):
    """Download directly from Unsplash CDN."""
    try:
        url = f"https://images.unsplash.com/photo-{photo_id}?w={w}&auto=format&fit=crop&q=80"
        r = requests.get(url, headers={**HEADERS, 'Referer': 'https://unsplash.com/'}, timeout=30, stream=True)
        if r.status_code == 200:
            with open(save_path, 'wb') as f:
                for c in r.iter_content(8192):
                    f.write(c)
            if os.path.getsize(save_path) > 5000:
                return True
            os.remove(save_path)
    except:
        pass
    return False

# Fallback Unsplash photo IDs (verified working from previous downloads)
FALLBACK_IDS = [
    "1582738411706-bfc8d691d2c7", "1530124566582-a618bc261531", "1504148455328-c376907d081c",
    "1572981779307-38b8cabb2407", "1556909114-f6e7ad7d3136", "1607344645866-009c320b63e0",
    "1452860606245-08befc0ff44b", "1523275335684-37898b6baf30", "1585386959984-a4155224a1ad",
    "1611532736597-de2d4265fba3", "1505740420928-5e560c06d30e", "1416339306562-f3d12fefd36f",
    "1473773508845-188df298d2d1", "1599058917765-a780eda07a3e", "1503602642458-232111445657",
    "1597481499750-3e6b22637e12", "1513415658615-7afadef9634f",
]

def run():
    os.makedirs(PROD_DIR, exist_ok=True)
    
    print("=" * 60)
    print("  Downloading 95 unique product images")
    print("  Using Unsplash Source API + direct CDN fallback")
    print("=" * 60)
    
    results = []
    seen_hashes = set()
    success = 0
    fallback_idx = 0
    
    for i, keyword in enumerate(PRODUCT_KEYWORDS):
        idx = i + 1
        fname = f"prod_{idx:03d}.jpg"
        fpath = os.path.join(PROD_DIR, fname)
        
        # Remove old file
        if os.path.exists(fpath):
            os.remove(fpath)
        
        downloaded = False
        
        # Method 1: Try Unsplash Source API
        if download_source(keyword, fpath):
            with open(fpath, 'rb') as f:
                h = hashlib.md5(f.read()).hexdigest()
            if h not in seen_hashes:
                seen_hashes.add(h)
                results.append(f"assets/images/products/{fname}")
                success += 1
                downloaded = True
                if idx <= 3 or idx % 15 == 0 or idx >= 93:
                    print(f"  [{idx:3d}/95] OK (source): {fname} ({os.path.getsize(fpath)//1024}KB) — '{keyword}'")
            else:
                # Duplicate from source — try direct CDN
                os.remove(fpath)
        
        # Method 2: Try direct Unsplash CDN with fallback IDs
        if not downloaded:
            fid = FALLBACK_IDS[fallback_idx % len(FALLBACK_IDS)]
            fallback_idx += 1
            if download_unsplash_direct(fid, fpath):
                with open(fpath, 'rb') as f:
                    h = hashlib.md5(f.read()).hexdigest()
                if h not in seen_hashes:
                    seen_hashes.add(h)
                    results.append(f"assets/images/products/{fname}")
                    success += 1
                    downloaded = True
                    if idx <= 3 or idx % 15 == 0 or idx >= 93:
                        print(f"  [{idx:3d}/95] OK (cdn): {fname} ({os.path.getsize(fpath)//1024}KB) — '{keyword}'")
                else:
                    os.remove(fpath)
        
        # Method 3: Copy from existing unique download
        if not downloaded:
            if success > 0:
                copy_idx = (idx - 1) % success
                src = os.path.join(PROD_DIR, f"prod_{copy_idx + 1:03d}.jpg")
                if os.path.exists(src):
                    import shutil
                    shutil.copy2(src, fpath)
                    results.append(f"assets/images/products/{fname}")
                    print(f"  [{idx:3d}/95] COPY: {fname} (from prod_{copy_idx+1:03d})")
                    downloaded = True
        
        if not downloaded:
            results.append(f"https://images.unsplash.com/photo-{FALLBACK_IDS[idx % len(FALLBACK_IDS)]}?w=600&auto=format&fit=crop")
            print(f"  [{idx:3d}/95] FAIL: CDN fallback — '{keyword}'")
        
        time.sleep(0.2)
    
    print(f"\n  Downloaded: {success} unique images")
    print(f"  Unique hashes: {len(seen_hashes)}")
    
    # Update data.js
    print("\n=== Updating data.js ===")
    with open(DATA_JS, 'r', encoding='utf-8') as f:
        content = f.read()
    
    idx = 0
    def replace_img(m):
        nonlocal idx
        if idx < len(results):
            url = results[idx]
            idx += 1
            return f'images: ["{url}"'
        return m.group(0)
    
    content = re.sub(r'images:\s*\["[^"]*"', replace_img, content)
    with open(DATA_JS, 'w', encoding='utf-8') as f:
        f.write(content)
    
    cdn = len(re.findall(r'images\.unsplash\.com', content))
    local = len(re.findall(r'assets/images/products/', content))
    print(f"  data.js: Local={local}, CDN={cdn}, Replaced={idx}")
    
    print(f"\n{'='*60}")
    print(f"  Done! {success} unique images, {len(seen_hashes)} unique hashes")
    print(f"{'='*60}")

if __name__ == '__main__':
    run()
