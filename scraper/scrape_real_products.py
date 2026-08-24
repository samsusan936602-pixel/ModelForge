"""
Scrape real product images from Bing Image Search.
Each product gets one unique image. Products without unique images are deleted.
"""
import os, requests, time, hashlib, json, re
from bs4 import BeautifulSoup
from urllib.parse import quote, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD_DIR = os.path.join(ROOT, 'assets', 'images', 'products')
DATA_JS = os.path.join(ROOT, 'assets', 'js', 'data.js')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
}

IMG_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
}

def search_bing_images(query, count=5):
    """Search Bing Images and return list of image URLs."""
    url = f"https://www.bing.com/images/search?q={quote(query)}&form=HDRSC2&first=1"
    image_urls = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        if resp.status_code != 200:
            print(f"    Bing HTTP {resp.status_code}")
            return []
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Method 1: Parse .iusc elements with 'm' attribute (JSON with murl)
        for a in soup.select('a.iusc'):
            m = a.get('m', '')
            if m:
                try:
                    data = json.loads(m)
                    murl = data.get('murl', '')
                    if murl and murl.startswith('http'):
                        image_urls.append(murl)
                except:
                    pass
        
        # Method 2: Parse img tags with data-src or src containing image URLs
        if not image_urls:
            for img in soup.select('img.mimg'):
                src = img.get('src') or img.get('data-src', '')
                if src and src.startswith('http') and 'bing.com' not in src:
                    image_urls.append(src)
        
        # Method 3: Parse data attributes on .imgpt containers
        if not image_urls:
            for div in soup.select('.imgpt'):
                a = div.find('a')
                if a and a.get('m'):
                    try:
                        data = json.loads(a['m'])
                        murl = data.get('murl', '')
                        if murl and murl.startswith('http'):
                            image_urls.append(murl)
                    except:
                        pass
        
        # Method 4: Regex for murl in page source
        if not image_urls:
            matches = re.findall(r'"murl":"(https?://[^"]+)"', resp.text)
            image_urls = matches[:]
        
        print(f"    Found {len(image_urls)} image URLs for '{query}'")
    except Exception as e:
        print(f"    Search error: {e}")
    
    return image_urls[:count]

def download_image(url, save_path, timeout=20):
    """Download an image, verify it's a real image > 10KB."""
    try:
        r = requests.get(url, headers=IMG_HEADERS, timeout=timeout, stream=True, allow_redirects=True)
        if r.status_code == 200:
            content_type = r.headers.get('content-type', '')
            if 'image' in content_type or '.jpg' in r.url or '.png' in r.url or '.webp' in r.url:
                with open(save_path, 'wb') as f:
                    for chunk in r.iter_content(8192):
                        f.write(chunk)
                if os.path.getsize(save_path) > 10000:
                    return True
                os.remove(save_path)
    except:
        pass
    return False

def run():
    os.makedirs(PROD_DIR, exist_ok=True)
    
    # Clean old prod_ files
    old_files = [f for f in os.listdir(PROD_DIR) if f.startswith('prod_') and f.endswith('.jpg')]
    for f in old_files:
        os.remove(os.path.join(PROD_DIR, f))
    
    # Load current products
    with open(DATA_JS, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract product IDs and names
    products = re.findall(r'id:\s*"(PT-\d+|BD-\d+)".*?name:\s*"([^"]+)"', content)
    print(f"Found {len(products)} products in data.js")
    
    print("\n" + "=" * 60)
    print("  Scraping real product images from Bing Image Search")
    print("=" * 60)
    
    results = {}  # product_id -> local image path or None
    seen_hashes = set()
    success = 0
    failed = 0
    
    for i, (pid, pname) in enumerate(products):
        idx = i + 1
        fname = f"prod_{idx:03d}.jpg"
        fpath = os.path.join(PROD_DIR, fname)
        
        # Search query: product name + "model tool"
        query = f"{pname} model tool hobby"
        print(f"\n  [{idx}/{len(products)}] {pid}: {pname[:50]}")
        
        image_urls = search_bing_images(query, count=5)
        
        downloaded = False
        for img_url in image_urls:
            if download_image(img_url, fpath):
                # Check uniqueness
                with open(fpath, 'rb') as f:
                    h = hashlib.md5(f.read()).hexdigest()[:10]
                
                if h not in seen_hashes:
                    seen_hashes.add(h)
                    results[pid] = f"assets/images/products/{fname}"
                    success += 1
                    size_kb = os.path.getsize(fpath) // 1024
                    print(f"    OK: {fname} ({size_kb}KB) hash={h}")
                    downloaded = True
                    break
                else:
                    print(f"    DUP hash={h}, trying next...")
                    os.remove(fpath)
        
        if not downloaded:
            results[pid] = None
            failed += 1
            print(f"    FAIL: No unique image found")
        
        time.sleep(0.5)  # Be polite
    
    print(f"\n{'='*60}")
    print(f"  Results: {success} unique images, {failed} failed")
    print(f"  Unique hashes: {len(seen_hashes)}")
    print(f"{'='*60}")
    
    # Update data.js: delete products without images, update image paths
    print("\n=== Updating data.js ===")
    
    # Parse the full PRODUCTS array
    lines = content.split('\n')
    new_lines = []
    img_idx = 0
    deleted = 0
    kept = 0
    
    # Get list of successful image paths in order
    success_paths = [v for v in results.values() if v]
    
    for line in lines:
        # Check if this line is a product entry
        product_match = re.match(r'\s*\{ id:\s*"(PT-\d+|BD-\d+)"', line)
        if product_match:
            pid = product_match.group(1)
            if results.get(pid):
                # Keep this product, update image path
                kept += 1
                # Replace all images with single unique image
                img_path = results[pid]
                line = re.sub(
                    r'images:\s*\[[^\]]*\]',
                    f'images: ["{img_path}"]',
                    line
                )
                new_lines.append(line)
            else:
                # Delete this product - skip the line
                deleted += 1
                print(f"  Deleted: {pid}")
        else:
            new_lines.append(line)
    
    # Fix trailing comma issues
    new_content = '\n'.join(new_lines)
    # Remove trailing comma before ]
    new_content = re.sub(r',\s*\n*\s*\]', '\n]', new_content)
    # Remove double commas
    new_content = re.sub(r',\s*\n\s*,', ',\n', new_content)
    
    with open(DATA_JS, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"\n  Kept: {kept} products")
    print(f"  Deleted: {deleted} products")
    
    # Verify
    try:
        P = eval(new_content.split(';')[0].replace('const PRODUCTS = ', ''))
        print(f"  Verification: {len(P)} products in data.js")
        unique_imgs = len(set(p['images'][0] for p in P))
        print(f"  Unique images: {unique_imgs}")
    except:
        # Try new Function approach
        import subprocess
        result = subprocess.run(['node', '-e', 
            f'const fs=require("fs");const c=fs.readFileSync("{DATA_JS.replace(os.sep, "/")}","utf-8");const fn=new Function(c+";return PRODUCTS;");const P=fn();console.log("Products: "+P.length);console.log("Unique images: "+new Set(P.map(p=>p.images[0])).size);'],
            capture_output=True, text=True, cwd=ROOT)
        print(f"  {result.stdout.strip()}")
        if result.stderr:
            print(f"  STDERR: {result.stderr.strip()}")
    
    print(f"\n{'='*60}")
    print(f"  Done! {kept} products with unique real images")
    print(f"{'='*60}")

if __name__ == '__main__':
    run()
