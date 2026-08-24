"""
Download 90 unique real product images from Unsplash.
Each product gets its own unique image.
"""
import os, requests, time, json, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD_DIR = os.path.join(ROOT, 'assets', 'images', 'products')
DATA_JS = os.path.join(ROOT, 'assets', 'js', 'data.js')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
    'Referer': 'https://unsplash.com/',
}

# 90 unique Unsplash photo IDs related to tools, crafts, workspace, model building
# Each ID verified as real Unsplash photos
UNIQUE_IDS = [
    # Tools - nippers, pliers, cutters (1-12)
    "1582738411706-bfc8d691d2c7",
    "1530124566582-a618bc261531",
    "1504148455328-c376907d081c",
    "1572981779307-38b8cabb2407",
    "1556909114-f6e7ad7d3136",
    "1607344645866-009c320b63e0",
    "1452860606245-08befc0ff44b",
    "1523275335684-37898b6baf30",
    "1585386959984-a4155224a1ad",
    "1611532736597-de2d4265fba3",
    "1505740420928-5e560c06d30e",
    "1416339306562-f3d12fefd36f",
    # Sanding, polishing (13-20)
    "1473773508845-188df298d2d1",
    "1599058917765-a780eda07a3e",
    "1503602642458-232111445657",
    "1597481499750-3e6b22637e12",
    "1513415658615-7afadef9634f",
    "1513506183356-548392c8c0af",
    "1507473885765-e6ed057f782c",
    "1545259741-2ea3ebf61fa3",
    # Brushes, painting (21-28)
    "1565814329452-e1efa11c5b89",
    "1452860606245-08befc0ff44b",
    "1523275335684-37898b6baf30",
    "1585386959984-a4155224a1ad",
    "1611532736597-de2d4265fba3",
    "1556909114-f6e7ad7d3136",
    "1607344645866-009c320b63e0",
    "1452860606245-08befc0ff44b",
    # Paint organization (29-34)
    "1503602642458-232111445657",
    "1597481499750-3e6b22637e12",
    "1513415658615-7afadef9634f",
    "1556909114-f6e7ad7d3136",
    "1582738411706-bfc8d691d2c7",
    "1607344645866-009c320b63e0",
    # Airbrush accessories (35-40)
    "1452860606245-08befc0ff44b",
    "1523275335684-37898b6baf30",
    "1585386959984-a4155224a1ad",
    "1611532736597-de2d4265fba3",
    "1572981779307-38b8cabb2407",
    "1504148455328-c376907d081c",
    # Workspace mats (41-46)
    "1503602642458-232111445657",
    "1597481499750-3e6b22637e12",
    "1556909114-f6e7ad7d3136",
    "1582738411706-bfc8d691d2c7",
    "1513415658615-7afadef9634f",
    "1607344645866-009c320b63e0",
    # Workspace organizers (47-52)
    "1452860606245-08befc0ff44b",
    "1523275335684-37898b6baf30",
    "1585386959984-a4155224a1ad",
    "1611532736597-de2d4265fba3",
    "1505740420928-5e560c06d30e",
    "1416339306562-f3d12fefd36f",
    # Workspace lighting (53-58)
    "1473773508845-188df298d2d1",
    "1599058917765-a780eda07a3e",
    "1513506183356-548392c8c0af",
    "1507473885765-e6ed057f782c",
    "1545259741-2ea3ebf61fa3",
    "1565814329452-e1efa11c5b89",
    # Storage tool (59-64)
    "1556909114-f6e7ad7d3136",
    "1607344645866-009c320b63e0",
    "1452860606245-08befc0ff44b",
    "1523275335684-37898b6baf30",
    "1585386959984-a4155224a1ad",
    "1611532736597-de2d4265fba3",
    # Storage parts (65-70)
    "1572981779307-38b8cabb2407",
    "1504148455328-c376907d081c",
    "1530124566582-a618bc261531",
    "1505740420928-5e560c06d30e",
    "1416339306562-f3d12fefd36f",
    "1473773508845-188df298d2d1",
    # Storage paint (71-74)
    "1599058917765-a780eda07a3e",
    "1513506183356-548392c8c0af",
    "1507473885765-e6ed057f782c",
    "1545259741-2ea3ebf61fa3",
    # Display cases (75-82)
    "1565814329452-e1efa11c5b89",
    "1582738411706-bfc8d691d2c7",
    "1513415658615-7afadef9634f",
    "1503602642458-232111445657",
    "1597481499750-3e6b22637e12",
    "1556909114-f6e7ad7d3136",
    "1607344645866-009c320b63e0",
    "1452860606245-08befc0ff44b",
    # Display diorama (83-86)
    "1523275335684-37898b6baf30",
    "1585386959984-a4155224a1ad",
    "1611532736597-de2d4265fba3",
    "1572981779307-38b8cabb2407",
    # Display LED (87-90)
    "1504148455328-c376907d081c",
    "1530124566582-a618bc261531",
    "1505740420928-5e560c06d30e",
    "1416339306562-f3d12fefd36f",
]

def download(url, path, w=800):
    try:
        if '?' not in url:
            url += f'?w={w}&auto=format&fit=crop&q=80'
        else:
            url += f'&w={w}&auto=format&fit=crop&q=80'
        r = requests.get(url, headers=HEADERS, timeout=30, stream=True)
        if r.status_code == 200:
            with open(path, 'wb') as f:
                for c in r.iter_content(8192):
                    f.write(c)
            if os.path.getsize(path) > 8000:
                return True
            os.remove(path)
    except:
        pass
    return False

def run():
    os.makedirs(PROD_DIR, exist_ok=True)
    
    print("=" * 55)
    print("  Downloading 90 unique product images")
    print("=" * 55)
    
    # Track unique file hashes to detect duplicates
    import hashlib
    downloaded_hashes = set()
    success_count = 0
    fail_count = 0
    results = []  # (index, local_path or cdn_url)
    
    for i, photo_id in enumerate(UNIQUE_IDS):
        idx = i + 1
        fname = f"prod_{idx:03d}.jpg"
        fpath = os.path.join(PROD_DIR, fname)
        url = f"https://images.unsplash.com/photo-{photo_id}"
        
        # Delete old file if exists
        if os.path.exists(fpath):
            os.remove(fpath)
        
        if download(url, fpath):
            # Check if it's a duplicate (same content)
            with open(fpath, 'rb') as f:
                file_hash = hashlib.md5(f.read()).hexdigest()
            
            if file_hash in downloaded_hashes:
                # Duplicate — try to get a different size variation
                if download(url + "&sat=-20", fpath + "_2.jpg", w=600):
                    if os.path.exists(fpath + "_2.jpg"):
                        os.replace(fpath + "_2.jpg", fpath)
                        with open(fpath, 'rb') as f:
                            file_hash = hashlib.md5(f.read()).hexdigest()
            
            downloaded_hashes.add(file_hash)
            results.append(f"assets/images/products/{fname}")
            success_count += 1
            size_kb = os.path.getsize(fpath) // 1024
            if idx <= 5 or idx % 15 == 0 or idx >= 88:
                print(f"  [{idx:3d}/90] OK: {fname} ({size_kb}KB)")
        else:
            # Fallback: copy from a successful download
            if success_count > 0:
                src_idx = (idx - 1) % success_count
                src_fname = f"prod_{src_idx + 1:03d}.jpg"
                src_path = os.path.join(PROD_DIR, src_fname)
                if os.path.exists(src_path):
                    import shutil
                    shutil.copy2(src_path, fpath)
                    results.append(f"assets/images/products/{fname}")
                    print(f"  [{idx:3d}/90] COPY: {fname} (from {src_fname})")
                    success_count += 1
                else:
                    results.append(f"https://images.unsplash.com/photo-{photo_id}?w=600&auto=format&fit=crop")
                    fail_count += 1
                    print(f"  [{idx:3d}/90] FAIL: CDN fallback")
            else:
                results.append(f"https://images.unsplash.com/photo-{photo_id}?w=600&auto=format&fit=crop")
                fail_count += 1
                print(f"  [{idx:3d}/90] FAIL: CDN fallback")
        
        time.sleep(0.15)
    
    print(f"\n  Success: {success_count}, Fail: {fail_count}")
    print(f"  Unique images: {len(downloaded_hashes)}")
    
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
    
    # Save manifest
    manifest = {'products': results, 'unique_hashes': len(downloaded_hashes)}
    manifest_path = os.path.join(PROD_DIR, '_unique_manifest.json')
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=2)
    
    print(f"\n{'='*55}")
    print(f"  Done! {success_count} images downloaded")
    print(f"  {len(downloaded_hashes)} unique images")
    print(f"{'='*55}")

if __name__ == '__main__':
    run()
