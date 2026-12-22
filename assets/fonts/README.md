# Self-Hosted Fonts (Optional)

By default, `index.html` loads expressive Google Fonts (`Bricolage Grotesque`, `Plus Jakarta Sans`, and `Space Mono`) with clean system font fallbacks.

If you prefer 100% offline/self-hosted fonts with zero external requests:

1. Place your `.woff2` files in this folder (`assets/fonts/`).
2. Add `@font-face` rules at the top of `css/style.css`.
3. Remove the Google Fonts `<link>` tags from `index.html`.
