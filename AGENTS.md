# ModelForge — Project Guide

## Brand
- **Name:** ModelForge
- **Slogan:** Precision Tools For Creative Builders
- **Category:** Hobby Tools / Model Building Supplies (NOT toys)
- **Entity:** PEREVA MERCANTILE LLC, Pocatello, Idaho, USA

## Tech Stack
- Pure static site: HTML5 + CSS3 + Vanilla JS
- No framework, no build tool
- Backend-ready via `assets/js/api.js` (fetch wrapper with mock fallback)
- Cart/Auth use localStorage, ready for JWT swap

## Color System
- Primary BG: `#0A0A0A`
- Accent: `#FF6B00` (industrial orange)
- Gold: `#C8A05A`
- Text: `#F5F5F5` / `#AAAAAA` / `#777777`

## Fonts
- Headings: Oswald (Google Fonts)
- Body: Inter (Google Fonts)

## File Structure
```
index.html              — Home (hero + categories + favorites + process + featured + testimonials + newsletter)
shop.html               — Product listing with filters (category, price min/max, subcategory, stock)
product.html            — Product detail (gallery + variants + tabs + related)
cart.html               — Shopping cart (qty adjust + promo + summary)
checkout.html           — 3-step checkout (info → shipping → payment) + SSL badge + success page
login.html              — Login (split layout: brand visual + form)
register.html           — Registration (validation + terms)
404.html                — Custom 404 page
bundles.html            — Bundle deals with savings badges
learn.html              — Tutorials/Guides (6 article cards)
about.html              — About (brand story + values)
contact.html            — Contact form + info
policies/               — Shipping, Returns (7-day), Privacy (CCPA), Terms, FAQ
assets/css/             — variables, base, components, animations, pages, style
assets/js/              — api, auth, cart, products, checkout, animations, app, data
assets/images/          — hero/, products/, categories/, banners/, icons/
scraper/                — Python scrapers (ddg_scrape.py, final_scrape.py, fix_categories.py)
```

## Key Rules
- Return policy: **7 days** (not 30)
- No paint/glue/model kits sold (shipping restrictions)
- Payment icons: SVG only, no text (7 icons: Visa/MC/Amex/PayPal/ApplePay/GooglePay/ShopPay)
- Tax: Calculated by the payment processor from the shipping address when live payments are integrated
- Free shipping over $75
- Business type: Creative Hobby / Tools (NOT toys)

## Product Data
- **94 products** in `assets/js/data.js` (PT-074 deleted — no unique image)
- 5 categories + bundles: precision-tools(20), painting(20), workspace(18), storage(15), display(16), bundles(5)
- **Each product has 1 unique real image** — scraped via DuckDuckGo, MD5 hash verified unique
- 0 duplicate images, 0 CDN dependencies, 0 AI-generated images
- Category covers: each uses a unique product image from that category

## Image Inventory
- Product images: 94 (prod_001.jpg ~ prod_095.jpg, skip prod_074)
- Category images: 5 (unique product images per category)
- Hero image: 1 (workshop.jpg, 126KB)
- Banner images: 6 (learn page tutorials)
- Total: ~106 local images, 22.2 MB

## Backend Integration
Set both `mode` and `baseURL` before `assets/js/api.js` loads (or edit its `defaultConfig`):
```html
<script>
  window.MODELFORGE_API_CONFIG = {
    mode: 'live',
    baseURL: 'https://api.example.com'
  };
</script>
```
Mock fallbacks run only in `mock` mode. In `live` mode, HTTP and network errors propagate to the UI.
- Auth: `/auth/login`, `/auth/register`, `/auth/profile`
- Products: `/products`, `/products/:id`, `/categories`
- Cart: `/cart`, `/cart/items`, `/cart/items/:id`
- Orders: `/orders`
- Newsletter: `/newsletter/subscribe`
- Contact: `/contact`

## Features Implemented
- Header search bar with live dropdown (desktop)
- Mobile search in mobile nav
- Product card skeleton loading
- Scroll reveal animations (IntersectionObserver)
- Hero particle system (canvas)
- Parallax hero background
- `prefers-reduced-motion` support
- 3D card tilt on hover
- Count-up number animation
- Toast notification system
- Cart: localStorage, qty adjust, promo code, free shipping $75+, CO tax 2.9%
- Auth: localStorage mock, JWT-ready, password validation (8+ chars)
- Checkout: 3-step wizard, SSL badge, order success with order number
- Product detail: image gallery (3 images), variant selector, tabs (desc/specs/reviews/shipping)
- Shop: category filter, subcategory filter, price min/max range, sort, breadcrumbs
- Breadcrumbs: dynamic on shop and product pages
- 404 page
- Favicon (inline SVG) on all pages
- OG meta tags on index.html
- Testimonials section on homepage
- WCAG AA contrast (#AAAAAA on #1A1A1A)

## Known Limitations
- No backend — all data is mock/localStorage
- Product images are real product photos from DuckDuckGo search, not original photography
- No pagination on shop page (all 94 products load at once)
- No actual payment processing
- Promo code always shows "Invalid" (no working codes)
- Newsletter only shows toast (no persistence)
- Learn page articles are placeholders (no full article pages)

## Scraper Scripts
- `scraper/ddg_scrape.py` — Main scraper using DuckDuckGo image search (ddgs library)
- `scraper/final_scrape.py` — Resume scraper for missing images + write data.js
- `scraper/fix_categories.py` — Copy unique product images as category covers
- Install: `pip install ddgs requests beautifulsoup4`
