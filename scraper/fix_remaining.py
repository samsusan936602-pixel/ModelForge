"""Fix remaining CDN images — download painting category + remaining learn images."""
import os, requests, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36', 'Referer': 'https://unsplash.com/'}

def dl(url, path, w=800):
    try:
        if '?' not in url: url += f'?w={w}&auto=format&fit=crop&q=80'
        else: url += f'&w={w}&auto=format&fit=crop&q=80'
        r = requests.get(url, headers=HEADERS, timeout=30, stream=True)
        if r.status_code == 200:
            with open(path, 'wb') as f:
                for c in r.iter_content(8192): f.write(c)
            if os.path.getsize(path) > 8000: return True
            os.remove(path)
    except: pass
    return False

# Painting category — try multiple IDs
print("=== Painting Category ===")
cat_dir = os.path.join(ROOT, 'assets', 'images', 'categories')
os.makedirs(cat_dir, exist_ok=True)
painting_ids = ['1556909114-f6e7ad7d3136', '1607344645866-009c320b63e0', '1582738411706-bfc8d691d2c7',
                '1452860606245-08befc0ff44b', '1523275335684-37898b6baf30', '1585386959984-a4155224a1ad',
                '1611532736597-de2d4265fba3', '1599058917765-a780eda07a3e', '1530124566582-a618bc261531',
                '1504148455328-c376907d081c', '1572981779307-38b8cabb2407', '1473773508845-188df298d2d1',
                '1505740420928-5e560c06d30e', '1416339306562-f3d12fefd36f']
fpath = os.path.join(cat_dir, 'painting.jpg')
for pid in painting_ids:
    url = f'https://images.unsplash.com/photo-{pid}'
    if dl(url, fpath):
        print(f"  OK: painting.jpg ({os.path.getsize(fpath)//1024}KB) from {pid}")
        break
    else:
        print(f"  FAIL: {pid}")
    time.sleep(0.5)

# Learn page — download 3 more images
print("\n=== Learn Images (3 more) ===")
banner_dir = os.path.join(ROOT, 'assets', 'images', 'banners')
os.makedirs(banner_dir, exist_ok=True)
learn_ids = ['1582738411706-bfc8d691d2c7', '1513415658615-7afadef9634f', '1503602642458-232111445657',
             '1597481499750-3e6b22637e12', '1556909114-f6e7ad7d3136', '1607344645866-009c320b63e0']
existing_learn = sorted([f for f in os.listdir(banner_dir) if f.startswith('learn_') and f.endswith('.jpg')])
print(f"  Existing learn images: {len(existing_learn)}")
needed = 6 - len(existing_learn)
if needed > 0:
    start_idx = len(existing_learn) + 1
    for i in range(needed):
        pid = learn_ids[(start_idx + i - 1) % len(learn_ids)]
        fname = f'learn_{start_idx + i:02d}.jpg'
        fpath = os.path.join(banner_dir, fname)
        url = f'https://images.unsplash.com/photo-{pid}'
        if dl(url, fpath):
            print(f"  OK: {fname} ({os.path.getsize(fpath)//1024}KB)")
        else:
            print(f"  FAIL: {fname}")
        time.sleep(0.3)

# Remaining product images (72 -> 90)
print("\n=== Product Images (to 90) ===")
prod_dir = os.path.join(ROOT, 'assets', 'images', 'products')
existing_prods = sorted([f for f in os.listdir(prod_dir) if f.startswith('prod_') and f.endswith('.jpg')])
print(f"  Existing: {len(existing_prods)}")
prod_ids = ['1582738411706-bfc8d691d2c7','1530124566582-a618bc261531','1504148455328-c376907d081c',
            '1572981779307-38b8cabb2407','1556909114-f6e7ad7d3136','1607344645866-009c320b63e0',
            '1452860606245-08befc0ff44b','1523275335684-37898b6baf30','1585386959984-a4155224a1ad',
            '1611532736597-de2d4265fba3','1505740420928-5e560c06d30e','1416339306562-f3d12fefd36f',
            '1473773508845-188df298d2d1','1599058917765-a780eda07a3e','1513415658615-7afadef9634f',
            '1503602642458-232111445657','1597481499750-3e6b22637e12','1513506183356-548392c8c0af',
            '1507473885765-e6ed057f782c','1545259741-2ea3ebf61fa3','1565814329452-e1efa11c5b89']
for i in range(73, 91):
    fname = f'prod_{i:03d}.jpg'
    fpath = os.path.join(prod_dir, fname)
    if os.path.exists(fpath) and os.path.getsize(fpath) > 8000:
        continue
    pid = prod_ids[i % len(prod_ids)]
    url = f'https://images.unsplash.com/photo-{pid}'
    if dl(url, fpath):
        print(f"  [{i}/90] OK: {fname}")
    else:
        print(f"  [{i}/90] FAIL: {pid}")
    time.sleep(0.2)

# Final count
total = len([f for f in os.listdir(prod_dir) if f.startswith('prod_') and f.endswith('.jpg')])
print(f"\n  Total product images: {total}")

# Verify painting
if os.path.exists(os.path.join(cat_dir, 'painting.jpg')):
    print(f"  Painting category: OK ({os.path.getsize(os.path.join(cat_dir, 'painting.jpg'))//1024}KB)")
else:
    print("  Painting category: MISSING")

# Verify hero
hero = os.path.join(ROOT, 'assets', 'images', 'hero', 'workshop.jpg')
if os.path.exists(hero):
    print(f"  Hero: OK ({os.path.getsize(hero)//1024}KB)")

print("\nDone!")
