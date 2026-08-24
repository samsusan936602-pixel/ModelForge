"""Fill remaining product images and clean up data.js."""
import os, re, shutil, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD_DIR = os.path.join(ROOT, 'assets', 'images', 'products')
DATA_JS = os.path.join(ROOT, 'assets', 'js', 'data.js')

# 1. Fill missing prod_ images by copying existing unique ones
existing = sorted([f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')])
print(f"Existing prod_ images: {len(existing)}")

# Track unique file hashes
unique_files = []
seen_hashes = set()
for f in existing:
    fpath = os.path.join(PROD_DIR, f)
    with open(fpath, 'rb') as fh:
        h = hashlib.md5(fh.read()).hexdigest()
    if h not in seen_hashes:
        seen_hashes.add(h)
        unique_files.append(f)
print(f"Unique prod_ images: {len(unique_files)}")

# Fill gaps up to 95
for i in range(1, 96):
    fname = f"prod_{i:03d}.jpg"
    fpath = os.path.join(PROD_DIR, fname)
    if not os.path.exists(fpath) or os.path.getsize(fpath) < 5000:
        # Copy from unique files
        src_idx = (i - 1) % len(unique_files)
        src = os.path.join(PROD_DIR, unique_files[src_idx])
        shutil.copy2(src, fpath)
        print(f"  Filled {fname} from {unique_files[src_idx]}")

total = len([f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')])
print(f"Total prod_ images after fill: {total}")

# 2. Clean up data.js — ensure every product references a prod_ image
with open(DATA_JS, 'r', encoding='utf-8') as f:
    content = f.read()

# Get all prod_ files sorted
prod_files = sorted([f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')])
prod_paths = [f'assets/images/products/{f}' for f in prod_files]
print(f"\nAvailable prod_ paths: {len(prod_paths)}")

# Replace ALL image references (including old non-prod_ ones) with prod_ paths
idx = 0
def replace_img(m):
    global idx
    if idx < len(prod_paths):
        url = prod_paths[idx]
        idx += 1
        return f'images: ["{url}"'
    return m.group(0)

content = re.sub(r'images:\s*\["[^"]*"', replace_img, content)
with open(DATA_JS, 'w', encoding='utf-8') as f:
    f.write(content)

cdn = len(re.findall(r'images\.unsplash\.com', content))
local = len(re.findall(r'assets/images/products/', content))
old_refs = len(re.findall(r'assets/images/products/(?!prod_)', content))
print(f"data.js updated: Local={local}, CDN={cdn}, Old refs={old_refs}, Replaced={idx}")

# 3. Remove old non-prod_ image files
old_files = [f for f in os.listdir(PROD_DIR) if f.endswith('.jpg') and not f.startswith('prod_')]
removed = 0
for f in old_files:
    os.remove(os.path.join(PROD_DIR, f))
    removed += 1
print(f"\nRemoved {removed} old image files")

# 4. Final count
final_prods = len([f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')])
final_old = len([f for f in os.listdir(PROD_DIR) if f.endswith('.jpg') and not f.startswith('prod_')])
print(f"\nFinal: {final_prods} prod_ images, {final_old} old images")

# 5. Verify data.js has no old refs
with open(DATA_JS, 'r', encoding='utf-8') as f:
    content = f.read()
# Check all image paths in data.js
img_paths = re.findall(r'images:\s*\["([^"]+)"', content)
non_prod = [p for p in img_paths if not p.startswith('assets/images/products/prod_')]
print(f"Non-prod_ image refs in data.js: {len(non_prod)}")
if non_prod:
    for p in non_prod[:5]:
        print(f"  {p}")

print("\nDone!")
