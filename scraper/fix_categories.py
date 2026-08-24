# -*- coding: utf-8 -*-
"""Use unique product images as category covers. No reuse."""
import os, shutil, hashlib

ROOT = r"E:\web\web21"
PROD_DIR = os.path.join(ROOT, "assets", "images", "products")
CAT_DIR = os.path.join(ROOT, "assets", "images", "categories")

os.makedirs(CAT_DIR, exist_ok=True)

# Clean old category images
for f in os.listdir(CAT_DIR):
    if f.endswith(".jpg"):
        os.remove(os.path.join(CAT_DIR, f))

# Map: category -> product image to use as cover (first product of that category)
# These are unique product images, not reused from other categories
CATEGORY_COVERS = {
    "precision-tools": "prod_001.jpg",   # Professional Single Blade Nipper
    "painting": "prod_021.jpg",           # Detail Brush Set 10pc
    "workspace": "prod_041.jpg",          # Cutting Mat A3
    "storage": "prod_059.jpg",            # Portable Tool Case Hard Shell
    "display": "prod_075.jpg",            # Acrylic Display Case Small
}

seen_hashes = set()
for cat, prod_img in CATEGORY_COVERS.items():
    src = os.path.join(PROD_DIR, prod_img)
    dst = os.path.join(CAT_DIR, cat + ".jpg")
    if os.path.exists(src):
        # Verify uniqueness
        with open(src, "rb") as f:
            h = hashlib.md5(f.read()).hexdigest()[:10]
        if h not in seen_hashes:
            seen_hashes.add(h)
            shutil.copy2(src, dst)
            print("OK: %s.jpg <- %s (%dKB, hash=%s)" % (cat, prod_img, os.path.getsize(dst) // 1024, h))
        else:
            print("DUP: %s <- %s, trying next product..." % (cat, prod_img))
            # Find another product from same category
            # Read data.js to find products by category
            import re
            with open(os.path.join(ROOT, "assets", "js", "data.js"), "r", encoding="utf-8") as f:
                content = f.read()
            # Find all products with this category
            pattern = r'id: "([^"]+)"[^}]+category: "' + cat + r'"[^}]+images: \["([^"]+)"\]'
            matches = re.findall(pattern, content)
            for pid, img_path in matches:
                img_file = img_path.split("/")[-1]
                src2 = os.path.join(PROD_DIR, img_file)
                if os.path.exists(src2):
                    with open(src2, "rb") as f:
                        h2 = hashlib.md5(f.read()).hexdigest()[:10]
                    if h2 not in seen_hashes:
                        seen_hashes.add(h2)
                        shutil.copy2(src2, dst)
                        print("  ALT: %s.jpg <- %s (%dKB, hash=%s)" % (cat, img_file, os.path.getsize(dst) // 1024, h2))
                        break
    else:
        print("MISSING: %s" % src)

print("\nCategory covers created: %d unique" % len(seen_hashes))
print("Files in categories/:")
for f in sorted(os.listdir(CAT_DIR)):
    if f.endswith(".jpg"):
        print("  %s (%dKB)" % (f, os.path.getsize(os.path.join(CAT_DIR, f)) // 1024))
