import { readFileSync } from "node:fs";
import { defineConfig, type Plugin } from "vite";

interface Claim { id: string; text: string }

const escapeHtml = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

// Claim sentences are written into the built HTML from claims.json, so the page and the claims file
// cannot drift and the toolkit's claims scan sees every number. An unknown id fails the build.
function claimText(): Plugin {
  const claims: Claim[] = JSON.parse(readFileSync(new URL("../claims.json", import.meta.url), "utf8")).claims;
  const byId = new Map(claims.map((c) => [c.id, c.text]));
  return {
    name: "claim-text",
    transformIndexHtml(html) {
      return html.replace(/<(p|span|li|dd)([^>]*?)\sdata-claim="([A-Z]\d+)"([^>]*)><\/\1>/g, (_m, tag, pre, id, post) => {
        const text = byId.get(id);
        if (!text) throw new Error(`claim ${id} is not in claims.json`);
        return `<${tag}${pre} data-claim="${id}"${post}>${escapeHtml(text)}</${tag}>`;
      });
    },
  };
}

// SITE_BASE is the path the host serves the site under, set at deploy time.
export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [claimText()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
