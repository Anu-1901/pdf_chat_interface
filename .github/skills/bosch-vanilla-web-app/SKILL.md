---
name: bosch-vanilla-web-app
description: generate modular, accessible, and high-performance web applications using vanilla HTML, CSS, and JavaScript with Bosch industrial design. Use when building dependency-free frontends, dashboards, or admin interfaces with Bosch brand assets, supergraphic, fonts, and sharp-cornered styling.
---
# Bosch Vanilla Web App Generator

## When to Use
- Creating lightweight, dependency-free web applications and dashboards.
- Building prototypes or production-ready frontends that require a clean, robust, enterprise-grade industrial visual standard.
- Ensuring strict adherence to zero external runtime dependencies with modern ES6+ and native Web standards.
- Standardizing local asset usage (brand supergraphics, logos, and local fonts) across Bosch-themed web interfaces.

## Expected Input
- Functional requirements, target views, user actions, and data models of the target application.
- Local project files/directory context, particularly the presence and contents of `assets/`.
- Any specific interaction flows or sample data sets needed.

## Expected Output
- Complete, production-ready, modular files (`index.html`, `styles.css`, and `app.js`).
- Referenced local asset paths from `assets/` properly wired into markup and CSS.
- Clear instructions for running and verifying the application in any modern web browser.

## Procedure

### Step 1: Assets Directory Check & Inspection
1. **Check `assets/` Folder**: Inspect the project structure to detect the `assets/` directory and use ONLY assets from this folder (no external CDN links for brand assets).
2. **Supergraphic Asset**: Look specifically for `assets/brand/Bosch_Supergraphic_RGB.svg`:
   - Apply it as a subtle, low-opacity background or watermark pattern on admin dashboards, page backgrounds, or container surfaces (e.g., via CSS background image with `opacity: 0.05` to `0.1` or low-opacity overlay layers) so readability is never compromised.
3. **Brand Logo Asset**: Check for the brand logo within `assets/` (e.g., `assets/brand/Bosch_symbol_logo_black_red_EN.svg`):
   - Position it cleanly in the top-left corner of the main header/navigation bar.
   - Ensure it scales cleanly to fit (e.g., `max-height: 32px` to `40px`, maintaining aspect ratio) with clear padding.
4. **Typography Assets (`assets/fonts/`)**:
   - Check `assets/fonts/` for local brand font files (e.g., `BoschSans-Regular-v5_003.woff2`, `BoschSans-Bold-v5_003.woff2`, `BoschSans-Medium-v5_003.woff2`).
   - Define `@font-face` rules in `styles.css` pointing to these local files.
   - Always provide system sans-serif fallback fonts if the local font files are not present or fail to load.

### Step 2: Architecture & Layout Setup
1. Analyze application specifications to define necessary views, state models, interactive forms, and feedback mechanisms.
2. Organize the application into a clean three-file structure:
   - `index.html`: Semantic, accessible document markup.
   - `styles.css`: CSS custom property tokens, `@font-face` definitions, and industrial styling rules.
   - `app.js`: Modular vanilla JavaScript (ES6+) for state and DOM handling.

### Step 3: Design System & Styling (`styles.css`)
Implement the Bosch-inspired industrial aesthetic:

1. **Typography & Font Declarations**:
   - Register `@font-face` rules for local fonts:
     ```css
     @font-face {
       font-family: 'Bosch Sans';
       src: url('assets/fonts/BoschSans-Regular-v5_003.woff2') format('woff2');
       font-weight: 400;
       font-style: normal;
       font-display: swap;
     }
     @font-face {
       font-family: 'Bosch Sans';
       src: url('assets/fonts/BoschSans-Medium-v5_003.woff2') format('woff2');
       font-weight: 500;
       font-style: normal;
       font-display: swap;
     }
     @font-face {
       font-family: 'Bosch Sans';
       src: url('assets/fonts/BoschSans-Bold-v5_003.woff2') format('woff2');
       font-weight: 700;
       font-style: normal;
       font-display: swap;
     }
     ```
   - Set body typography stack prioritizing local brand fonts with robust system fallback:
     ```css
     font-family: 'Bosch Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
     ```

2. **Design Tokens & Palette**: Define root variables for consistent theme management:
   ```css
   :root {
     --blue: #005691;
     --blue-hover: #003e69;
     --red: #d9001b;
     --red-hover: #a80015;
     --green: #1b8738;
     --yellow: #f0ad4e;
     --grey-bg: #f5f6f8;
     --grey-surface: #ffffff;
     --grey-border: #d0d5dd;
     --text-primary: #1a1a1a;
     --text-secondary: #5f6368;
   }
   ```

3. **Supergraphic Integration**:
   - When `assets/brand/Bosch_Supergraphic_RGB.svg` is present, integrate subtly:
     ```css
     .app-background-graphic {
       background-image: url('assets/brand/Bosch_Supergraphic_RGB.svg');
       background-repeat: no-repeat;
       background-position: right top;
       background-size: cover;
       opacity: 0.04;
       pointer-events: none;
     }
     ```

4. **Sharp Corners & Crisp Borders**: Set `border-radius: 0px` across ALL elements (buttons, inputs, cards, dialogs, badges). Maintain 1px solid crisp borders for containers.

5. **Layout Structure**:
   - **Header**: Top navigation bar with the brand logo placed in the top-left corner, title space, and navigation tabs.
   - **Page Header**: Grid layout featuring an `<h1>` page title, a 1-2 sentence descriptive subtitle, and top-right primary action controls.
   - **Main Content**: Clear grid or flex layout using surface cards, tables, and form sections.
   - **Footer**: Minimal, crisp footer anchored at the bottom.

6. **Responsive Design**: Mobile-friendly breakpoints collapsing multi-column grids cleanly below `768px`.

### Step 4: Semantic & Accessible HTML (`index.html`)
1. Build document layout using semantic HTML5 elements: `<header>`, `<nav>`, `<main>`, `<section>`, `<footer>`.
2. Header branding implementation:
   - Render the brand logo: `<img src="assets/brand/Bosch_symbol_logo_black_red_EN.svg" alt="Bosch" class="header-logo" />`.
3. Ensure high standards of accessibility:
   - Associate `<label>` elements with all `<input>`, `<select>`, and `<textarea>` controls via `for`/`id`.
   - Add `aria-label` attributes to icon-only or abbreviated buttons.
   - Use `role="status"` or `aria-live="polite"` for dynamic status banners, counters, or alert regions.

### Step 5: JavaScript Implementation (`app.js`)
1. Use modern vanilla JavaScript (ES6+): `const`/`let`, arrow functions, template literals, and native APIs.
2. Implement robust UI state management:
   - **Loading State**: Visual loading spinners or progress overlays during processing.
   - **Empty State**: Clear placeholder view with a helpful call-to-action (CTA) when lists or tables are empty.
   - **Feedback Banners**: Non-blocking success, error, and warning alert toasts or banners.
3. Keep JavaScript strictly separated from markup (use `addEventListener` instead of inline `onclick` handlers).

### Step 6: Verification & Quality Checklist
Before final output, verify all acceptance checks pass.

## Rules
- Use ONLY assets from the project's `assets/` directory. No external CDN links for brand assets.
- Zero external CSS or JavaScript runtime dependencies.
- All corners must have `border-radius: 0px`.
- Color contrast must meet WCAG AA standards.
- Code must be fully written out without truncation or placeholders.
- Keep JavaScript strictly separated from markup.
- Use semantic HTML5 elements throughout.
- Provide system sans-serif fallback fonts alongside local brand fonts.

## Acceptance Checks
- [ ] `assets/` directory checked and only local assets from this folder are used.
- [ ] `assets/brand/Bosch_Supergraphic_RGB.svg` applied as a subtle/faded background or watermark.
- [ ] Brand logo placed in top-left of the header and scaled cleanly (`max-height: 32px` to `40px`).
- [ ] `@font-face` rules configured for fonts in `assets/fonts/` with system sans-serif fallback.
- [ ] Zero external CSS or JavaScript runtime dependencies.
- [ ] All corners have `border-radius: 0px`.
- [ ] Color contrast meets WCAG AA standards.
- [ ] All form controls have associated labels and appropriate ARIA attributes.
- [ ] Application opens and renders correctly in a modern browser without a build step.
