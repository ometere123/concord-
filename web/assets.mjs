import { mkdirSync, copyFileSync } from "node:fs";
mkdirSync("public/py", { recursive: true });
for (const f of [
  "pyodide.mjs",
  "pyodide.asm.js",
  "pyodide.asm.wasm",
  "python_stdlib.zip",
  "pyodide-lock.json",
])
  copyFileSync("node_modules/pyodide/" + f, "public/py/" + f);
for (const f of ["core", "catalog", "check", "run", "__init__"])
  copyFileSync("../evolution/" + f + ".py", "public/py/" + f + ".py");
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
