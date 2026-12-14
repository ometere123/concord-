import { loadPyodide } from "/py/pyodide.mjs";
const ready = (async () => {
  const p = await loadPyodide({ indexURL: "/py/" });
  p.FS.mkdir("evolution");
  await Promise.all(
    ["__init__", "core", "check", "run", "catalog"].map(async (name) => {
      const r = await fetch("/py/" + name + ".py");
      p.FS.writeFile("evolution/" + name + ".py", await r.text());
    }),
  );
  return p;
})();
onmessage = async ({ data }) => {
  try {
    const p = await ready;
    p.globals.set("payload", JSON.stringify(data));
    postMessage(
      JSON.parse(
        p.runPython(`
from evolution.run import analyze, json, unique, check
data=json.loads(payload,object_pairs_hook=unique)
model=json.loads(data['rawModel'],object_pairs_hook=unique) if 'rawModel' in data else data['model']
result=analyze(model)
if 'rawModel' in data and result['status']!='UNKNOWN':
    result['modelInput']=model
if 'proof' in data:
    result['uploaded']=check(model,json.loads(data['proof'],object_pairs_hook=unique))
json.dumps(result)
`),
      ),
    );
  } catch (e) {
    postMessage({
      status: "UNKNOWN",
      reason: String(e).split("\n").filter(Boolean).pop(),
    });
  }
};
