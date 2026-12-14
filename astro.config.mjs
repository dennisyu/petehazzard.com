import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
export default defineConfig({
  site: 'https://www.petehazzard.com',
  integrations: [sitemap()],
  trailingSlash: 'always',
  build: { format: 'directory' },
  compressHTML: false,
  redirects: { '/home-page': '/' },
});
