# Public Business Identity And Tax Presentation

## Purpose

Replace the site's public legal-entity, registered-location, support-contact, domain, and Colorado-specific references with the approved operating information for the ModelForge storefront. Keep the ModelForge consumer brand, catalog, policies' seven-day return window, and visual system unchanged.

## Approved Public Information

- Legal entity: PEREVA MERCANTILE LLC
- Public business address: 343 N 4th Ave Suite 332, Pocatello, ID 83201, USA
- County: Bannock County, Idaho
- Support email: support@perevamercantile.com
- Public domain: perevamercantile.com

The implementation must not publish or retain the EIN, personal identity numbers, home address, birth date, credit information, or other personal data supplied outside this specification.

## Content Design

Use the existing ModelForge typography, spacing, cards, and footer structure. Do not introduce a new page or visual treatment.

1. The shared footer becomes the primary short-form legal disclosure: ModelForge remains the brand, while PEREVA MERCANTILE LLC is named as the operator and its Idaho registration is stated.
2. The About and Contact pages show a complete, scannable business-information block using the existing content-card treatment: entity, business address, county/state, website, and support email.
3. Policies identify PEREVA MERCANTILE LLC, point to the new support email and public domain, and use Idaho/Bannock County wording wherever they previously identified Colorado/Denver as the company's legal location or forum.
4. Colorado-only privacy references are removed. CCPA and generally applicable U.S. privacy-law language remain, without claiming a specific unverified state-law compliance programme.

## Tax Presentation

The static mock checkout must no longer calculate or label a fixed Colorado tax. It will display a neutral zero-dollar placeholder with text that tax is determined at order confirmation according to applicable rules. The address form must no longer prefill `CO`.

The future payment processor is the source of truth for address-based tax calculation. This static-site change must not attempt to implement a state, city, or multistate tax engine.

## Implementation Boundaries

- Update all public HTML, shared footer rendering, checkout/cart display, policy copy, SEO/contact-domain references, and project handover guidance that refer to the replaced entity/location/domain.
- Preserve ModelForge as the storefront brand and do not change products, cart storage, shipping threshold, or payment method UI.
- Preserve the seven-day return policy.
- Do not publish the EIN or any personal data.

## Verification

- Add an automated content test that fails while legacy public entity, support address/domain, and Colorado-specific checkout tax labels remain.
- Verify every public page and policy contains no obsolete company, Colorado/Denver, support-email, or public-domain references in scope.
- Verify the cart and checkout show no fixed tax percentage or `CO` default, and existing JavaScript syntax and test suites pass.
