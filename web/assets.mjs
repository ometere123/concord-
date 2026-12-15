import { mkdirSync, copyFileSync, readdirSync, writeFileSync } from "node:fs";
mkdirSync("public/py", { recursive: true });
for (const f of [
  "pyodide.mjs",
  "pyodide.asm.js",
  "pyodide.asm.wasm",
  "python_stdlib.zip",
  "pyodide-lock.json",
])
  copyFileSync("node_modules/pyodide/" + f, "public/py/" + f);
const modules = readdirSync("../evolution").filter((name) =>
  /^(core|catalog|check|run|__init__|graph|graphcheck|graphcodec|qnx)\.py$/.test(
    name,
  ),
);
for (const f of modules) copyFileSync("../evolution/" + f, "public/py/" + f);
writeFileSync("public/py/modules.json", JSON.stringify(modules));
copyFileSync("worker.js", "public/worker.js");
mkdirSync("public/licenses", { recursive: true });
for (const pkg of [
  "@fontsource-variable/inter",
  "@fontsource-variable/manrope",
  "@fontsource/ibm-plex-mono",
  "react",
  "react-dom",
  "scheduler",
])
  copyFileSync(
    "node_modules/" + pkg + "/LICENSE",
    "public/licenses/" + pkg.split("/").pop() + ".txt",
  );
copyFileSync("../THIRD_PARTY.md", "public/licenses/NOTICE.txt");
