# -*- coding: utf-8 -*-
import os, time, hashlib, re, requests
from duckduckgo_search import DDGS

ROOT = r"E:\web\web21"
PROD_DIR = os.path.join(ROOT, "assets", "images", "products")
DATA_JS = os.path.join(ROOT, "assets", "js", "data.js")
os.makedirs(PROD_DIR, exist_ok=True)

# Clean old prod_ images
for f in os.listdir(PROD_DIR):
    if f.startswith("prod_") and f.endswith(".jpg"):
        os.remove(os.path.join(PROD_DIR, f))

# All 95 products
PRODUCTS = [
    ("PT-001","MF-NIP-001","Professional Single Blade Nipper","precision-tools","Cutters",49.00,69.00,"Single-blade nipper with precision-ground carbon steel jaw. Clean cuts with minimal stress marks.",4.8,127,"Carbon steel blade","Ergonomic grip","Minimal cleanup required","Ideal for Gunpla runners","Blade Type:Single Edge","Material:Carbon Steel","Length:120mm"),
    ("PT-002","MF-NIP-002","Double Blade God Hand Style Nipper","precision-tools","Cutters",79.00,None,"Ultra-sharp double blade nipper for flush cuts. Leaves almost no stress mark.",4.9,89,"Double blade design","Spring-loaded","Premium steel","","Blade Type:Double Edge","Material:High-Carbon Steel",""),
    ("PT-003","MF-NIP-003","Entry Level Plastic Nipper","precision-tools","Cutters",19.00,25.00,"Affordable starter nipper for beginners. Good quality for the price.",4.3,215,"","","","Blade Type:Double Edge","Material:Stainless Steel",""),
    ("PT-004","MF-NIP-004","Thin Blade Precision Nipper","precision-tools","Cutters",39.00,None,"Thin blade design for accessing tight areas on model kits.",4.6,67,"","","","","",""),
    ("PT-005","MF-NIP-005","Plastic Gate Nipper SP","precision-tools","Cutters",55.00,None,"Specialized gate cutter for clean plastic gate removal.",4.7,42,"","","","","",""),
    ("PT-006","MF-TWL-001","Professional Straight Tweezers","precision-tools","Tweezers",14.00,None,"Anti-static stainless steel straight tweezers with fine tip.",4.5,156,"Anti-static coating","Stainless steel","Fine tip precision","","Tip:Straight","Material:Stainless Steel","Length:120mm"),
    ("PT-007","MF-TWL-002","Curved Tip Tweezers","precision-tools","Tweezers",16.00,None,"Curved tip for accessing angles and applying decals.",4.6,98,"","","","","",""),
    ("PT-008","MF-TWL-003","Fine Point Tweezers Set 3pc","precision-tools","Tweezers",24.00,32.00,"Set of 3 tweezers: straight, curved, and ultra-fine point.",4.4,73,"","","","","","",""),
    ("PT-009","MF-TWL-004","Reverse Action Tweezers","precision-tools","Tweezers",18.00,None,"Squeeze to open design for holding small parts.",4.2,34,"","","","","",""),
    ("PT-010","MF-KNF-001","Precision Hobby Knife","precision-tools","Knives",12.00,None,"#11 precision knife with anti-slip grip and safety cap.",4.5,187,"#11 blade included","Anti-slip grip","Safety cap","","Blade:#11 Standard","Material:Aluminum",""),
    ("PT-011","MF-KNF-002","Hobby Knife Set 5pc","precision-tools","Knives",22.00,30.00,"5 different knife styles for various modeling tasks.",4.3,112,"","","","","","",""),
    ("PT-012","MF-KNF-003","Replacement Blades Pack 50pc","precision-tools","Knives",15.00,None,"50-pack #11 replacement blades. Sharp and durable.",4.7,245,"","","","","","",""),
    ("PT-013","MF-SND-001","Sanding Stick Set 5pc","precision-tools","Sanding",12.00,None,"5 grits from 400 to 2000. Dual-sided sanding sticks.",4.4,134,"5 grits: 400-2000","Dual-sided","Comfortable grip","","","",""),
    ("PT-014","MF-SND-002","Premium Sandpaper Pack 40pc","precision-tools","Sanding",18.00,24.00,"40 sheets, wet/dry, grits 400-3000.",4.5,89,"","","","","","",""),
    ("PT-015","MF-SND-003","Sanding Sponge Set","precision-tools","Sanding",14.00,None,"Flexible sanding sponges for curved surfaces.",4.3,56,"","","","","","",""),
    ("PT-016","MF-SND-004","Polishing Compound Set","precision-tools","Sanding",28.00,None,"3-step polishing compound for mirror finish.",4.6,41,"","","","","","",""),
    ("PT-017","MF-SND-005","Detail Sanding Needle Set","precision-tools","Sanding",16.00,None,"Needle-shaped sanding tools for tight corners.",4.2,28,"","","","","","",""),
    ("PT-018","MF-SND-006","Glass Nail File Set","precision-tools","Sanding",10.00,None,"Fine glass files for edge finishing.",4.1,37,"","","","","","",""),
    ("PT-019","MF-SND-007","Sanding Board Large","precision-tools","Sanding",20.00,None,"Large flat sanding board for even surfaces.",4.4,22,"","","","","","",""),
    ("PT-020","MF-SND-008","Micro Sanding Pad Kit","precision-tools","Sanding",22.00,28.00,"Micro pads for fine detail work, grits 1500-12000.",4.5,33,"","","","","","",""),
    ("PT-021","MF-BRS-001","Detail Brush Set 10pc","painting","Brushes",29.00,39.00,"10-piece synthetic brush set for miniature painting.",4.7,178,"10 brushes","Kolinsky synthetic hair","Sizes 5/0 to 4","Pointed tips","Hair:Synthetic Kolinsky","Sizes:5/0 to 4",""),
    ("PT-022","MF-BRS-002","Fine Liner Brush Pro","painting","Brushes",15.00,None,"Ultra-fine liner brush for edge highlighting and freehand.",4.6,92,"","","","","","",""),
    ("PT-023","MF-BRS-003","Dry Brush Set 3pc","painting","Brushes",19.00,None,"Stiff bristle set for dry brushing and weathering.",4.4,64,"","","","","","",""),
    ("PT-024","MF-BRS-004","Weathering Brush Kit","painting","Brushes",25.00,None,"Specialized brushes for washes, pigments, and weathering.",4.5,47,"","","","","","",""),
    ("PT-025","MF-BRS-005","Sable Brush Size 0","painting","Brushes",18.00,None,"Pure sable hair brush. Holds point perfectly.",4.8,56,"","","","","","",""),
    ("PT-026","MF-BRS-006","Base Coat Brush Large","painting","Brushes",12.00,None,"Large flat brush for priming and base coating.",4.2,38,"","","","","","",""),
    ("PT-027","MF-BRS-007","Brush Cleaning and Care Kit","painting","Brushes",22.00,None,"Brush soap, conditioner, and cleaning mat.",4.3,29,"","","","","","",""),
    ("PT-028","MF-BRS-008","Miniature Brush Roll Case","painting","Brushes",35.00,45.00,"Canvas roll case holds up to 24 brushes.",4.6,41,"","","","","","",""),
    ("PT-029","MF-PNT-001","Acrylic Paint Rack 40 Bottle","painting","Paint Organization",45.00,60.00,"Wooden paint rack holds 40 dropper bottles.",4.6,84,"Holds 40 bottles","Bamboo wood","Easy assembly","","","",""),
    ("PT-030","MF-PNT-002","Desktop Paint Holder 12 Bottle","painting","Paint Organization",22.00,None,"Compact 12-bottle holder for your desk.",4.3,51,"","","","","","",""),
    ("PT-031","MF-PNT-003","Mixing Palette with Dimples","painting","Paint Organization",14.00,None,"Stainless steel palette with 25 dimples for paint mixing.",4.5,96,"","","","","","",""),
    ("PT-032","MF-PNT-004","Wet Palette Pro","painting","Paint Organization",28.00,None,"Airtight wet palette keeps acrylics workable for days.",4.7,112,"","","","","","",""),
    ("PT-033","MF-PNT-005","Wall-Mounted Paint Shelf","painting","Paint Organization",55.00,None,"Wall-mounted shelf for 60+ paint bottles.",4.4,27,"","","","","","",""),
    ("PT-034","MF-PNT-006","Silicone Mixing Cup Set","painting","Paint Organization",10.00,None,"Reusable silicone mixing cups, set of 10.",4.1,43,"","","","","","",""),
    ("PT-035","MF-AB-001","Airbrush Cleaning Pot","painting","Airbrush Accessories",18.00,None,"Glass cleaning pot for flushing airbrush.",4.4,67,"","","","","","",""),
    ("PT-036","MF-AB-002","Airbrush Stand Dual","painting","Airbrush Accessories",25.00,None,"Metal stand holds 2 airbrushes.",4.5,38,"","","","","","",""),
    ("PT-037","MF-AB-003","Braided Air Hose 10ft","painting","Airbrush Accessories",22.00,30.00,"Braided nylon hose with 1/8in fittings.",4.6,54,"","","","","","",""),
    ("PT-038","MF-AB-004","Needle Cleaning Kit","painting","Airbrush Accessories",15.00,None,"Cleaning needles and brushes for airbrush maintenance.",4.3,29,"","","","","","",""),
    ("PT-039","MF-AB-005","Quick Disconnect Coupler","painting","Airbrush Accessories",20.00,None,"Quick disconnect fitting for easy airbrush swap.",4.5,41,"","","","","","",""),
    ("PT-040","MF-AB-006","Airbrush Holder Clamp Mount","painting","Airbrush Accessories",16.00,None,"Clamp-on airbrush holder for desk edge.",4.2,18,"","","","","","",""),
    ("PT-041","MF-WS-001","Cutting Mat A3 Green Black","workspace","Mats",25.00,35.00,"Self-healing cutting mat A3 size. Double-sided grid.",4.7,203,"A3 size","Self-healing","Double-sided grid","5-layer PVC","Size:A3","Material:5-layer PVC",""),
    ("PT-042","MF-WS-002","Cutting Mat A4 Black","workspace","Mats",15.00,None,"Compact A4 cutting mat. Black with white grid.",4.5,156,"","","","","","",""),
    ("PT-043","MF-WS-003","Magnetic Work Mat","workspace","Mats",35.00,None,"Magnetic mat keeps small metal parts in place.",4.6,78,"","","","","","",""),
    ("PT-044","MF-WS-004","Parts Tray Set 4pc","workspace","Mats",18.00,None,"Magnetic parts trays, 4 sizes.",4.3,45,"","","","","","",""),
    ("PT-045","MF-WS-005","Silicone Work Mat Large","workspace","Mats",30.00,None,"Heat-resistant silicone mat, 600x400mm.",4.4,34,"","","","","","",""),
    ("PT-046","MF-WS-006","Grid Ruler Cutting Set","workspace","Mats",20.00,None,"Metal ruler with grid mat combo.",4.2,28,"","","","","","",""),
    ("PT-047","MF-WS-007","Rotating Tool Organizer","workspace","Organizers",45.00,55.00,"360 rotating organizer for tools.",4.7,89,"360 rotation","12 slots","Bamboo wood","","","",""),
    ("PT-048","MF-WS-008","Desk Drawer Organizer","workspace","Organizers",32.00,None,"Under-desk drawer with dividers.",4.4,56,"","","","","","",""),
    ("PT-049","MF-WS-009","Wall Pegboard Tool Rack","workspace","Organizers",55.00,None,"Pegboard panel with hooks for tool storage.",4.5,37,"","","","","","",""),
    ("PT-050","MF-WS-010","Tool Stand Modular Set","workspace","Organizers",28.00,None,"Modular tool stand.",4.3,24,"","","","","","",""),
    ("PT-051","MF-WS-011","Magnetic Strip Tool Bar","workspace","Organizers",18.00,None,"Wall-mounted magnetic bar for metal tools.",4.4,42,"","","","","","",""),
    ("PT-052","MF-WS-012","Desktop Parts Sorter","workspace","Organizers",22.00,None,"Stackable parts sorter with clear drawers.",4.2,31,"","","","","","",""),
    ("PT-053","MF-WS-013","LED Hobby Lamp Dimmable","workspace","Lighting",65.00,85.00,"Dimmable LED lamp with adjustable color temperature.",4.8,143,"10 brightness levels","3000K-6500K adjustable","Flexible arm","USB powered","Power:10W LED","Color Temp:3000-6500K",""),
    ("PT-054","MF-WS-014","Magnifying Lamp with Clamp","workspace","Lighting",75.00,None,"5x magnification LED lamp with clamp mount.",4.6,87,"","","","","","",""),
    ("PT-055","MF-WS-015","Desk Ring Light","workspace","Lighting",45.00,None,"Ring light for shadow-free workspace illumination.",4.3,52,"","","","","","",""),
    ("PT-056","MF-WS-016","USB LED Light Bar","workspace","Lighting",28.00,None,"Slim USB-powered LED bar for monitor mounting.",4.4,38,"","","","","","",""),
    ("PT-057","MF-WS-017","Portable Work Light","workspace","Lighting",35.00,None,"Battery-powered folding work light.",4.2,19,"","","","","","",""),
    ("PT-058","MF-WS-018","Photo Studio Light Box","workspace","Lighting",55.00,None,"Mini light box for photographing model builds.",4.5,33,"","","","","","",""),
    ("PT-059","MF-ST-001","Portable Tool Case Hard Shell","storage","Tool Storage",55.00,70.00,"Hard shell case with custom foam inserts.",4.7,96,"Customizable foam","Waterproof seal","Lockable","","","",""),
    ("PT-060","MF-ST-002","Tool Roll Canvas Bag","storage","Tool Storage",28.00,None,"Canvas roll-up bag holds 15+ tools.",4.4,61,"","","","","","",""),
    ("PT-061","MF-ST-003","Stackable Tool Box System","storage","Tool Storage",65.00,None,"Modular stackable boxes.",4.5,34,"","","","","","",""),
    ("PT-062","MF-ST-004","Drawer Tool Chest","storage","Tool Storage",95.00,None,"5-drawer chest for comprehensive tool storage.",4.6,22,"","","","","","",""),
    ("PT-063","MF-ST-005","Tool Belt Pouch","storage","Tool Storage",20.00,None,"Waist pouch for frequently used tools.",4.1,15,"","","","","","",""),
    ("PT-064","MF-ST-006","Mini Tool Box Compact","storage","Tool Storage",25.00,None,"Compact carry box for on-the-go building.",4.3,28,"","","","","","",""),
    ("PT-065","MF-ST-007","Compartment Box 24-Grid","storage","Parts Storage",18.00,None,"24 adjustable compartments.",4.5,112,"24 compartments","Adjustable dividers","Clear lid","Secure latch","","",""),
    ("PT-066","MF-ST-008","Small Parts Organizer Set 5pc","storage","Parts Storage",30.00,40.00,"5 screw-top containers in a rack.",4.6,78,"","","","","","",""),
    ("PT-067","MF-ST-009","Drawer Parts Cabinet","storage","Parts Storage",45.00,None,"32-drawer cabinet for small parts sorting.",4.4,41,"","","","","","",""),
    ("PT-068","MF-ST-010","Runner Storage Tube","storage","Parts Storage",15.00,None,"Clear tubes for storing plastic runners.",4.2,23,"","","","","","",""),
    ("PT-069","MF-ST-011","Parts Sorting Tray Set","storage","Parts Storage",22.00,None,"Stackable clear trays for work-in-progress parts.",4.3,19,"","","","","","",""),
    ("PT-070","MF-ST-012","Label Maker Kit","storage","Parts Storage",35.00,None,"Compact label maker for organizing storage boxes.",4.5,47,"","","","","","",""),
    ("PT-071","MF-ST-013","Paint Bottle Storage Rack","storage","Paint Storage",40.00,None,"Tiered rack holds 30 dropper bottles at an angle.",4.5,58,"","","","","","",""),
    ("PT-072","MF-ST-014","Spray Can Storage Rack","storage","Paint Storage",50.00,None,"Holds 12 spray cans. Wall mountable.",4.3,24,"","","","","","",""),
    ("PT-073","MF-ST-015","Drawer Paint Organizer Insert","storage","Paint Storage",25.00,None,"Fits standard drawers. Holds 24 bottles.",4.4,31,"","","","","","",""),
    ("PT-074","MF-ST-016","Rotating Paint Carousel","storage","Paint Storage",65.00,80.00,"Lazy Susan style carousel holds 48 bottles.",4.6,42,"","","","","","",""),
    ("PT-075","MF-DP-001","Acrylic Display Case Small","display","Display Cases",39.00,None,"Crystal clear acrylic case. UV-protective.",4.5,87,"UV-protective acrylic","Removable top","Black base","","Size:150x100x100mm","Material:Acrylic",""),
    ("PT-076","MF-DP-002","Acrylic Display Case Large","display","Display Cases",79.00,None,"Large case for 1/100 scale models and dioramas.",4.6,64,"","","","","","",""),
    ("PT-077","MF-DP-003","Dust-Proof Display Cabinet","display","Display Cases",199.00,250.00,"Wall-mounted cabinet with glass door.",4.8,28,"","","","","","",""),
    ("PT-078","MF-DP-004","Stackable Display Shelf","display","Display Cases",89.00,None,"Modular shelves. Stack to build your display wall.",4.4,35,"","","","","","",""),
    ("PT-079","MF-DP-005","Floating Wall Display Shelf","display","Display Cases",55.00,None,"Minimalist floating shelf. Holds 4-6 models.",4.3,41,"","","","","","",""),
    ("PT-080","MF-DP-006","Clear Model Display Dome","display","Display Cases",65.00,None,"Glass dome with wooden base.",4.5,22,"","","","","","",""),
    ("PT-081","MF-DP-007","Acrylic Case with LED Base","display","Display Cases",99.00,None,"Acrylic case with built-in LED base. 7 colors.",4.7,53,"","","","","","",""),
    ("PT-082","MF-DP-008","Multi-Tier Display Stand","display","Display Cases",75.00,None,"3-tier display for showcasing multiple builds.",4.4,19,"","","","","","",""),
    ("PT-083","MF-DP-009","Diorama Base Concrete Effect","display","Diorama Bases",45.00,None,"Resin base with realistic concrete texture.",4.5,34,"","","","","","",""),
    ("PT-084","MF-DP-010","Wooden Display Platform","display","Diorama Bases",35.00,None,"Natural wood display base. 150mm round.",4.3,27,"","","","","","",""),
    ("PT-085","MF-DP-011","Scene Board Blank A4","display","Diorama Bases",28.00,None,"Blank diorama scene board.",4.2,18,"","","","","","",""),
    ("PT-086","MF-DP-012","Display Action Base Stand","display","Diorama Bases",25.00,None,"Clear action base for dynamic model poses.",4.6,89,"","","","","","",""),
    ("PT-087","MF-DP-013","LED Strip Light Kit Display","display","LED Display",35.00,None,"LED strip with remote. 16 colors, dimmable.",4.6,67,"16 colors","Remote control","Dimmable","USB powered","","",""),
    ("PT-088","MF-DP-014","Mini Spot Light Set 4pc","display","LED Display",40.00,None,"4 adjustable mini spotlights for model display.",4.4,31,"","","","","","",""),
    ("PT-089","MF-DP-015","RGB Display Light Bar","display","LED Display",30.00,None,"Slim RGB light bar. App-controlled.",4.3,24,"","","","","","",""),
    ("PT-090","MF-DP-016","LED Base Stand with Remote","display","LED Display",45.00,60.00,"Rotating LED base with 7 colors.",4.7,52,"","","","","","",""),
    ("BD-001","MF-BND-001","Ultimate Model Tool Kit Complete","bundles","Pro Kits",99.00,159.00,"Everything a builder needs: nipper, tweezers, knife, sanding set, brush set, cutting mat, storage box.",4.9,234,"7-piece complete kit","Professional quality","Carry case included","Save 38% vs individual","Pieces:7","Level:Beginner to Intermediate",""),
    ("BD-002","MF-BND-002","Beginner Builder Starter Kit","bundles","Starter Kits",49.00,70.00,"Essential starter kit: entry nipper, tweezers, knife, sanding stick, mini mat.",4.7,156,"","","","","","",""),
    ("BD-003","MF-BND-003","Painting Pro Set","bundles","Pro Kits",89.00,120.00,"10-brush set, wet palette, mixing palette, paint rack, cleaning kit.",4.8,78,"","","","","","",""),
    ("BD-004","MF-BND-004","Workspace Upgrade Bundle","bundles","Pro Kits",129.00,180.00,"LED lamp, cutting mat A3, tool organizer, parts tray set, magnetic mat.",4.6,45,"","","","","","",""),
    ("BD-005","MF-BND-005","Display Premium Bundle","bundles","Pro Kits",159.00,220.00,"Acrylic case with LED base, diorama base, spot light set, RGB light bar.",4.7,32,"","","","","","",""),
]

print(f"Total products to scrape: {len(PRODUCTS)}")
print("="*60)

results = {}
seen_hashes = set()
success = 0
failed = 0
ddgs = DDGS()

for i, p in enumerate(PRODUCTS):
    pid = p[0]
    pname = p[2]
    idx = i + 1
    fname = f"prod_{idx:03d}.jpg"
    fpath = os.path.join(PROD_DIR, fname)
    
    query = pname.replace("(", "").replace(")", "").replace("/", " ").replace("-", " ")
    print(f"\n[{idx}/{len(PRODUCTS)}] {pid}: {pname[:45]}")
    
    downloaded = False
    try:
        imgs = list(ddgs.images(query, max_results=8))
        for img in imgs:
            url = img.get("image") or img.get("thumbnail", "")
            if not url or not url.startswith("http"):
                continue
            try:
                r = requests.get(url, timeout=20, stream=True, headers={"User-Agent":"Mozilla/5.0"})
                if r.status_code == 200:
                    with open(fpath, "wb") as f:
                        for c in r.iter_content(8192):
                            f.write(c)
                    if os.path.getsize(fpath) > 8000:
                        with open(fpath, "rb") as f:
                            h = hashlib.md5(f.read()).hexdigest()[:10]
                        if h not in seen_hashes:
                            seen_hashes.add(h)
                            results[pid] = f"assets/images/products/{fname}"
                            success += 1
                            print(f"  OK: {fname} ({os.path.getsize(fpath)//1024}KB)")
                            downloaded = True
                            break
                        else:
                            os.remove(fpath)
            except:
                pass
    except Exception as e:
        print(f"  ERR: {e}")
    
    if not downloaded:
        results[pid] = None
        failed += 1
        print(f"  FAIL")
    time.sleep(0.3)

print(f"\n{'='*60}")
print(f"Success: {success}, Failed: {failed}")
print(f"{'='*60}")

# Write data.js with only products that have unique images
print("\nWriting data.js...")
lines = ["/**", " * ModelForge Product Data", " */", "", "const PRODUCTS = ["]
kept = 0
for i, p in enumerate(PRODUCTS):
    pid = p[0]
    if not results.get(pid):
        continue
    idx = i + 1
    img = results[pid]
    (pid2, sku, name, cat, subcat, price, compareAt, desc, rating, reviews, f1, f2, f3, f4, s1, s2, s3) = p
    
    features = []
    for ff in [f1, f2, f3, f4]:
        if ff and not ff.startswith(("Blade Type","Material","Length","Tip","Blade","Size","Power","Color","Pieces","Level","Hair","Sizes")):
            features.append(ff)
    
    specs = {}
    for ss in [s1, s2, s3]:
        if ss and ":" in ss:
            k, v = ss.split(":", 1)
            specs[k.strip()] = v.strip()
    
    feat_str = ', '.join([f'"{f}"' for f in features])
    spec_str = ', '.join([f'"{k}": "{v}"' for k, v in specs.items()])
    
    compare_str = f', compareAt: {compareAt}' if compareAt else ''
    feat_line = f', features: [{feat_str}]' if features else ''
    spec_line = f', specs: {{{spec_str}}}' if specs else ''
    
    # Determine flags
    featured = pid in ("PT-001","PT-008","PT-016","PT-021","PT-028","PT-029","PT-032","PT-041","PT-043","PT-047","PT-053","PT-059","PT-066","PT-074","PT-075","PT-077","PT-081","PT-087","BD-001","BD-002")
    bestseller = pid in ("PT-001","PT-002","PT-006","PT-010","PT-013","PT-021","PT-031","PT-041","PT-047","PT-053","PT-065","PT-075","PT-086","BD-001")
    is_new = pid == "BD-001"
    
    line = f'  {{ id: "{pid}", sku: "{sku}", name: "{name}", category: "{cat}", subcategory: "{subcat}", price: {price}{compare_str}, images: ["{img}"], rating: {rating}, reviews: {reviews}, description: "{desc}"{feat_line}{spec_line}, stock: true, featured: {str(feated).lower() if "feated" in dir() else "false"}, bestseller: {str(bestseller).lower()}, isNew: {str(is_new).lower()} }},'
    # Fix featured
    line = line.replace("feated", "featured")
    lines.append(line)
    kept += 1

# Fix last comma
if lines[-1].endswith("},"):
    lines[-1] = lines[-1][:-1]
lines.append("];")

with open(DATA_JS, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"Kept: {kept} products")
print(f"Deleted: {len(PRODUCTS) - kept} products")
print(f"Unique images: {len(seen_hashes)}")
print("Done!")
