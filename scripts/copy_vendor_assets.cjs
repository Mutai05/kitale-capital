const fs = require("node:fs");
const path = require("node:path");

const outputDirectory = path.resolve(__dirname, "../static/dist/js");
const assets = [
  ["htmx.org/dist/htmx.min.js", "htmx.min.js"],
  ["alpinejs/dist/cdn.min.js", "alpine.min.js"],
];

fs.mkdirSync(outputDirectory, { recursive: true });

for (const [packagePath, outputName] of assets) {
  const sourcePath = require.resolve(packagePath);
  fs.copyFileSync(sourcePath, path.join(outputDirectory, outputName));
}
