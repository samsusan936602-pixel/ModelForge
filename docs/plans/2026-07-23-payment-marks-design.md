# ModelForge Payment Marks — Approved Design

## Decision

Use direction **A: Industrial Plates** across the shared footer and checkout payment selector.

## Goals

- Replace the approximate inline payment drawings with maintained brand SVG assets.
- Preserve ModelForge's dark industrial visual system.
- Give all seven footer marks consistent optical weight.
- Produce a balanced `4 + 3` wrap on screens at or below 480 px.
- Make the checkout card option communicate support for Visa, Mastercard, and American Express instead of showing Visa alone.
- Keep all assets local with no CDN or runtime dependency.

## Asset Source

Use the seven SVG files from `activemerchant/payment_icons`, a payment-mark library extracted from Shopify:

- `visa.svg`
- `master.svg`
- `american_express.svg`
- `paypal.svg`
- `apple_pay.svg`
- `google_pay.svg`
- `shopify_pay.svg`

Store them under `assets/images/payment-icons/` and include the upstream MIT license and source note.

## Footer Component

- Render each mark as an `<img>` pointing to a local SVG file.
- Place every mark inside a `52 × 36 px` industrial plate.
- Use the existing border and background tokens to preserve the current design system.
- Use a 6 px gap and disable decorative hover states because the marks are not interactive.
- Keep all seven marks on one line when space allows.
- At mobile width, constrain the wrapping area to four plates per row and center the final three.
- Preserve descriptive `alt` text for screen readers.

## Checkout Component

- Keep the three existing payment choices and their behavior unchanged.
- For Credit Card, show a compact trio of Visa, Mastercard, and American Express marks.
- For PayPal and Apple Pay, use their maintained local SVG marks.
- Preserve visible method labels for comprehension and accessible radio names.
- Add a small orange active-state indicator while keeping the existing orange border and dim background.
- Do not expose the decorative brand images separately to assistive technology; the method label remains the accessible name.

## Responsive Behavior

- Desktop checkout: three equal-width method cards.
- Mobile checkout: one method card per row, matching the current responsive structure.
- Footer at 481 px and above: one non-wrapping seven-mark group that can move to its own footer row.
- Footer at 480 px and below: centered `4 + 3` wrap.

## Verification

- Static regression tests confirm all local assets exist and both footer and checkout reference them.
- Browser screenshots compare current and implemented states at 1440 px and 390 px.
- Accessibility snapshots confirm the seven footer marks retain names and the checkout methods remain radios named Credit Card, PayPal, and Apple Pay.
- Console and network checks confirm no missing payment assets or new runtime errors.

