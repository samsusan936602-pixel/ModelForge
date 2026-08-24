"""Fill remaining product images (49-95) from Picsum with higher IDs."""
import os, requests, time, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD_DIR = os.path.join(ROOT, 'assets', 'images', 'products')

HEADERS = {'User-Agent': 'Mozilla/5.0', 'Accept': 'image/*,*/*'}

def download(url, save_path, timeout=20):
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout, stream=True, allow_redirects=True)
        if r.status_code == 200:
            with open(save_path, 'wb') as f:
                for c in r.iter_content(8192):
                    f.write(c)
            if os.path.getsize(save_path) > 3000:
                return True
            os.remove(save_path)
    except:
        pass
    return False

existing = sorted([f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')])
print(f"Existing: {len(existing)} images")

# Track unique hashes
seen = set()
for f in existing:
    with open(os.path.join(PROD_DIR, f), 'rb') as fh:
        h = hashlib.md5(fh.read()).hexdigest()[:8]
    seen.add(h)
print(f"Unique hashes: {len(seen)}")

# Picsum IDs to try (100-200 range for variety)
alt_ids = list(range(100, 200)) + list(range(200, 300))
alt_idx = 0

for i in range(1, 96):
    fname = f"prod_{i:03d}.jpg"
    fpath = os.path.join(PROD_DIR, fname)
    if os.path.exists(fpath) and os.path.getsize(fpath) > 3000:
        continue
    
    # Need to download
    pid = alt_ids[alt_idx % len(alt_ids)]
    alt_idx += 1
    url = f"https://picsum.photos/id/{pid}/600/600"
    
    if download(url, fpath):
        with open(fpath, 'rb') as fh:
            h = hashlib.md5(fh.read()).hexdigest()[:8]
        seen.add(h)
        print(f"  [{i:3d}] OK: {fname} ({os.path.getsize(fpath)//1024}KB)")
    else:
        # Copy from existing
        if existing:
            import shutil
            src = os.path.join(PROD_DIR, existing[i % len(existing)])
            shutil.copy2(src, fpath)
            print(f"  [{i:3d}] COPY: {fname}")
    time.sleep(0.1)

total = len([f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')])
print(f"\nTotal prod_ images: {total}")
