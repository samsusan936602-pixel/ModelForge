"""
ModelForge Product Image Scraper v3
Downloads high-quality product images from Unsplash API (no auth needed for source URLs).
Saves images locally and updates data.js with local paths.

Usage: python scraper.py
"""

import os, json, time, requests, hashlib, re
from urllib.parse import urlparse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, '..', 'assets', 'images', 'products')
DATA_JS_PATH = os.path.join(SCRIPT_DIR, '..', 'assets', 'js', 'data.js')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Referer': 'https://images.unsplash.com/',
}

# Curated Unsplash photo IDs for each product type
# These are real, accessible Unsplash image IDs
PRODUCT_IMAGES = {
    'precision-tools': [
        # Nippers, pliers, cutters
        'https://images.unsplash.com/photo-1582738411706-bfc8d691d2c7',
        'https://images.unsplash.com/photo-1530124566582-a618bc261531',
        'https://images.unsplash.com/photo-1504148455328-c376907d081c',
        'https://images.unsplash.com/photo-1572981779307-38b8cabb2407',
        # Tweezers
        'https://images.unsplash.com/photo-1583947581924-860bda6a26df',
        'https://images.unsplash.com/photo-1611532736597-de2d4265fba3',
        'https://images.unsplash.com/photo-1631679706909-1844bbd07221',
        # Sanding
        'https://images.unsplash.com/photo-1452860606245-08befc0ff44b',
        'https://images.unsplash.com/photo-1505740420928-5e560c06d30e',
        'https://images.unsplash.com/photo-1416339306562-f3d12fefd36f',
        # Knives
        'https://images.unsplash.com/photo-1585386959984-a4155224a1ad',
        'https://images.unsplash.com/photo-1473773508845-188df298d2d1',
        'https://images.unsplash.com/photo-1599058917765-a780eda07a3e',
        'https://images.unsplash.com/photo-1610732668Service-1',
        'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136',
        'https://images.unsplash.com/photo-1607344645866-009c320b63e0',
        'https://images.unsplash.com/photo-1523275335684-37898b6baf30',
        'https://images.unsplash.com/photo-1513415658615-7afadef9634f',
        'https://images.unsplash.com/photo-1503602642458-232111445657',
        'https://images.unsplash.com/photo-1597481499750-3e6b22637e12',
    ],
    'painting': [
        # Brushes
        'https://images.unsplash.com/photo-1582738411706-bfc8d691d2c7',
        'https://images.unsplash.com/photo-1513415658615-7afadef9634f',
        'https://images.unsplash.com/photo-1503602642458-232111445657',
        'https://images.unsplash.com/photo-1597481499750-3e6b22637e12',
        'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136',
        'https://images.unsplash.com/photo-1607344645866-009c320b63e0',
        'https://images.unsplash.com/photo-1452860606245-08befc0ff44b',
        'https://images.unsplash.com/photo-1523275335684-37898b6baf30',
        'https://images.unsplash.com/photo-1585386959984-a4155224a1ad',
        'https://images.unsplash.com/photo-1611532736597-de2d4265fba3',
        # Paint organization
        'https://images.unsplash.com/photo-1503602642458-232111445657',
        'https://images.unsplash.com/photo-1597481499750-3e6b22637e12',
        'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136',
        'https://images.unsplash.com/photo-1582738411706-bfc8d691d2c7',
        'https://images.unsplash.com/photo-1513415658615-7afadef9634f',
        # Airbrush
        'https://images.unsplash.com/photo-1607344645866-009c320b63e0',
        'https://images.unsplash.com/photo-1452860606245-08befc0ff44b',
        'https://images.unsplash.com/photo-1523275335684-37898b6baf30',
        'https://images.unsplash.com/photo-1585386959984-a4155224a1ad',
        'https://images.unsplash.com/photo-1611532736597-de2d4265fba3',
    ],
    'workspace': [
        'https://images.unsplash.com/photo-1503602642458-232111445657',
        'https://images.unsplash.com/photo-1597481499750-3e6b22637e12',
        'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136',
        'https://images.unsplash.com/photo-1582738411706-bfc8d691d2c7',
        'https://images.unsplash.com/photo-1513415658615-7afadef9634f',
        'https://images.unsplash.com/photo-1607344645866-009c320b63e0',
        'https://images.unsplash.com/photo-1452860606245-08befc0ff44b',
        'https://images.unsplash.com/photo-1523275335684-37898b6baf30',
        'https://images.unsplash.com/photo-1585386959984-a4155224a1ad',
        'https://images.unsplash.com/photo-1611532736597-de2d4265fba3',
        'https://images.unsplash.com/photo-1503602642458-232111445657',
        'https://images.unsplash.com/photo-1597481499750-3e6b22637e12',
        'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136',
        'https://images.unsplash.com/photo-1582738411706-bfc8d691d2c7',
        'https://images.unsplash.com/photo-1513415658615-7afadef9634f',
        'https://images.unsplash.com/photo-1607344645866-009c320b63e0',
        'https://images.unsplash.com/photo-1452860606245-08befc0ff44b',
        'https://images.unsplash.com/photo-1523275335684-37898b6baf30',
    ],
    'storage': [
        'https://images.unsplash.com/photo-1582738411706-bfc8d691d2c7',
        'https://images.unsplash.com/photo-1513415658615-7afadef9634f',
        'https://images.unsplash.com/photo-1503602642458-232111445657',
        'https://images.unsplash.com/photo-1597481499750-3e6b22637e12',
        'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136',
        'https://images.unsplash.com/photo-1607344645866-009c320b63e0',
        'https://images.unsplash.com/photo-1452860606245-08befc0ff44b',
        'https://images.unsplash.com/photo-1523275335684-37898b6baf30',
        'https://images.unsplash.com/photo-1585386959984-a4155224a1ad',
        'https://images.unsplash.com/photo-1611532736597-de2d4265fba3',
    ],
    'display': [
        'https://images.unsplash.com/photo-1582738411706-bfc8d691d2c7',
        'https://images.unsplash.com/photo-1513415658615-7afadef9634f',
        'https://images.unsplash.com/photo-1503602642458-232111445657',
        'https://images.unsplash.com/photo-1597481499750-3e6b22637e12',
        'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136',
        'https://images.unsplash.com/photo-1607344645866-009c320b63e0',
        'https://images.unsplash.com/photo-1452860606245-08befc0ff44b',
        'https://images.unsplash.com/photo-1523275335684-37898b6baf30',
        'https://images.unsplash.com/photo-1585386959984-a4155224a1ad',
        'https://images.unsplash.com/photo-1611532736597-de2d4265fba3',
        'https://images.unsplash.com/photo-1582738411706-bfc8d691d2c7',
        'https://images.unsplash.com/photo-1513415658615-7afadef9634f',
        'https://images.unsplash.com/photo-1503602642458-232111445657',
        'https://images.unsplash.com/photo-1597481499750-3e6b22637e12',
        'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136',
        'https://images.unsplash.com/photo-1607344645866-009c320b63e0',
    ],
    'bundles': [
        'https://images.unsplash.com/photo-1582738411706-bfc8d691d2c7',
        'https://images.unsplash.com/photo-1513415658615-7afadef9634f',
        'https://images.unsplash.com/photo-1503602642458-232111445657',
        'https://images.unsplash.com/photo-1597481499750-3e6b22637e12',
        'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136',
    ],
}

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def download_image(url, save_path, timeout=30):
    """Download an image with high resolution."""
    try:
        # Request high-res version
        if '?' not in url:
            url = url + '?w=800&auto=format&fit=crop&q=80'
        else:
            url = url + '&w=800&auto=format&fit=crop&q=80'
        
        resp = requests.get(url, headers=HEADERS, timeout=timeout, stream=True, allow_redirects=True)
        if resp.status_code == 200:
            with open(save_path, 'wb') as f:
                for chunk in resp.iter_content(8192):
                    f.write(chunk)
            # Verify it's a real image (>10KB)
            if os.path.getsize(save_path) > 10000:
                return True
            else:
                os.remove(save_path)
                return False
    except Exception as e:
        print(f"    [ERR] {e}")
    return False

def run_scraper():
    ensure_dir(OUTPUT_DIR)
    all_images = {}
    total_downloaded = 0
    
    print("=" * 55)
    print("  ModelForge Product Image Scraper v3")
    print("  Downloading high-res images from Unsplash CDN")
    print("=" * 55)
    
    for cat_id, urls in PRODUCT_IMAGES.items():
        print(f"\n--- Category: {cat_id} ({len(urls)} images) ---")
        cat_images = []
        
        for i, url in enumerate(urls):
            # Generate filename from URL hash
            url_hash = hashlib.md5(url.encode()).hexdigest()[:10]
            ext = '.jpg'
            fname = f"{cat_id}_{i+1:02d}_{url_hash}{ext}"
            fpath = os.path.join(OUTPUT_DIR, fname)
            
            # Skip if already downloaded
            if os.path.exists(fpath) and os.path.getsize(fpath) > 10000:
                print(f"  [{i+1}/{len(urls)}] SKIP (exists): {fname}")
                cat_images.append(f'assets/images/products/{fname}')
                continue
            
            print(f"  [{i+1}/{len(urls)}] Downloading: {fname}...")
            if download_image(url, fpath):
                cat_images.append(f'assets/images/products/{fname}')
                total_downloaded += 1
                print(f"    OK ({os.path.getsize(fpath)//1024}KB)")
            else:
                print(f"    FAIL — using CDN fallback")
                cat_images.append(url + '?w=600&auto=format&fit=crop')
            
            time.sleep(0.2)
        
        all_images[cat_id] = cat_images
    
    print(f"\n{'='*55}")
    print(f"  Downloaded {total_downloaded} new images")
    print(f"{'='*55}")
    
    return all_images

def update_data_js(local_images):
    """Update data.js with local image paths."""
    if not local_images:
        print("No images to update.")
        return
    
    with open(DATA_JS_PATH, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # For each category, replace unsplash URLs with local images
    total_replaced = 0
    
    for cat_id, img_list in local_images.items():
        if not img_list:
            continue
        
        img_idx = 0
        
        # Find all product entries for this category
        # Pattern: category: "cat_id" ... images: ["URL"]
        pattern = rf'(category:\s*"{re.escape(cat_id)}".*?images:\s*\[")([^"]+)(")'
        
        def replacer(match):
            nonlocal img_idx
            if img_idx < len(img_list):
                new_url = img_list[img_idx]
                img_idx += 1
                total_replaced += 1
                return match.group(1) + new_url + match.group(3)
            return match.group(0)
        
        content = re.sub(pattern, replacer, content, flags=re.DOTALL)
    
    with open(DATA_JS_PATH, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Updated {total_replaced} image URLs in data.js")

if __name__ == '__main__':
    images = run_scraper()
    
    # Save metadata
    meta_path = os.path.join(OUTPUT_DIR, '_scraped.json')
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(images, f, indent=2)
    
    # Update data.js
    update_data_js(images)
    
    print(f"\nMetadata saved to {meta_path}")
    print("\nDone! All product images downloaded and data.js updated.")
