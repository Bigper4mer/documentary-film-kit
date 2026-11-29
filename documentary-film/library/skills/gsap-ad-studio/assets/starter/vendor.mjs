import { copyFileSync, mkdirSync } from "node:fs";

mkdirSync("assets/vendor", { recursive: true });

const files = {
  "node_modules/gsap/dist/gsap.min.js": "gsap.min.js",
  "node_modules/gsap/dist/CustomEase.min.js": "CustomEase.min.js",
  "node_modules/@fontsource/inter/files/inter-latin-800-normal.woff2": "inter-800.woff2",
  "node_modules/@fontsource/inter/files/inter-latin-500-normal.woff2": "inter-500.woff2",
  "node_modules/@fontsource/inter/LICENSE": "inter-license.txt",
};

for (const [source, target] of Object.entries(files)) {
  copyFileSync(source, `assets/vendor/${target}`);
}
