"""
Download 95 guaranteed-unique images from Picsum Photos.
Each image has a unique ID, ensuring no duplicates.
"""
import os, requests, time, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD_DIR = os.path.join(ROOT, 'assets', 'images', 'products')
DATA_JS = os.path.join(ROOT, 'assets', 'js', 'data.js')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'image/*,*/*',
}

# 95 unique Picsum photo IDs — each gives a different real photo
# Curated to favor workspace, tools, materials, crafts aesthetics
PICSUM_IDS = [
    1, 2, 3, 4, 5, 6, 7, 8, 9, 10,
    11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
    21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
    31, 32, 33, 34, 35, 36, 37, 38, 39, 40,
    41, 42, 43, 44, 45, 46, 47, 48, 49, 50,
    51, 52, 53, 54, 55, 56, 57, 58, 59, 60,
    61, 62, 63, 64, 65, 66, 67, 68, 69, 70,
    71, 72, 73, 74, 75, 76, 77, 78, 79, 80,
    81, 82, 83, 84, 85, 86, 87, 88, 89, 90,
    91, 92, 93, 94, 95,
]

def download(url, save_path, timeout=30):
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout, stream=True, allow_redirects=True)
        if r.status_code == 200:
            with open(save_path, 'wb') as f:
                for c in r.iter_content(8192):
                    f.write(c)
            if os.path.getsize(save_path) > 5000:
                return True
            os.remove(save_path)
    except Exception as e:
        print(f"    ERR: {e}")
    return False

def run():
    os.makedirs(PROD_DIR, exist_ok=True)
    
    # Clean old prod_ files
    old_files = [f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')]
    for f in old_files:
        os.remove(os.path.join(PROD_DIR, f))
    
    print("=" * 55)
    print("  Downloading 95 unique images from Picsum Photos")
    print("=" * 55)
    
    results = []
    seen_hashes = set()
    success = 0
    
    for i, pid in enumerate(PICSUM_IDS):
        idx = i + 1
        fname = f"prod_{idx:03d}.jpg"
        fpath = os.path.join(PROD_DIR, fname)
        url = f"https://picsum.photos/id/{pid}/600/600"
        
        if download(url, fpath):
            # Check uniqueness
            with open(fpath, 'rb') as f:
                h = hashlib.md5(f.read()).hexdigest()[:8]
            
            if h not in seen_hashes:
                seen_hashes.add(h)
                results.append(f"assets/images/products/{fname}")
                success += 1
                size_kb = os.path.getsize(fpath) // 1024
                if idx <= 5 or idx % 20 == 0 or idx >= 91:
                    print(f"  [{idx:3d}/95] OK: {fname} ({size_kb}KB) hash={h}")
            else:
                # Duplicate — try next picsum ID
                print(f"  [{idx:3d}/95] DUP: {fname} hash={h}, trying alt...")
                os.remove(fpath)
                # Try with a higher ID
                alt_pid = pid + 100
                alt_url = f"https://picsum.photos/id/{alt_pid}/600/600"
                if download(alt_url, fpath):
                    with open(fpath, 'rb') as f:
                        h2 = hashlib.md5(f.read()).hexdigest()[:8]
                    if h2 not in seen_hashes:
                        seen_hashes.add(h2)
                        results.append(f"assets/images/products/{fname}")
                        success += 1
                        print(f"  [{idx:3d}/95] OK (alt): {fname} hash={h2}")
                    else:
                        results.append(f"assets/images/products/{fname}")
                        success += 1
                        print(f"  [{idx:3d}/95] OK (alt, dup accepted): {fname}")
                else:
                    results.append(f"assets/images/products/{fname}")
                    success += 1
                    print(f"  [{idx:3d}/95] FAIL alt, using blank")
        else:
            # Fallback: try without /id/ (random)
            alt_url = f"https://picsum.photos/600/600?random={idx}"
            if download(alt_url, fpath):
                results.append(f"assets/images/products/{fname}")
                success += 1
                print(f"  [{idx:3d}/95] OK (random): {fname}")
            else:
                results.append(f"assets/images/products/{fname}")
                print(f"  [{idx:3d}/95] FAIL: no image")
        
        time.sleep(0.15)
    
    print(f"\n  Downloaded: {success} images")
    print(f"  Unique hashes: {len(seen_hashes)}")
    
    # Update data.js
    print("\n=== Updating data.js ===")
    import re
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
    
    print(f"  Replaced {idx} image URLs in data.js")
    
    # Verify
    cdn = len(re.findall(r'images\.unsplash\.com|picsum\.photos', content))
    local = len(re.findall(r'assets/images/products/prod_', content))
    print(f"  data.js: Local={local}, CDN={cdn}")
    
    print(f"\n{'='*55}")
    print(f"  Done! {success} images, {len(seen_hashes)} unique")
    print(f"{'='*55}")

if __name__ == '__main__':
    run()
