// @ts-check
import { defineConfig } from 'astro/config';

// Se publica en GitHub Pages: https://joacosaenz1.github.io/SONEPSYN/
// Los enlaces internos deben usar import.meta.env.BASE_URL.
export default defineConfig({
  site: 'https://joacosaenz1.github.io',
  base: '/SONEPSYN',
});
