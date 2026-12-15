import { loadPyodide } from "/py/pyodide.mjs";
const ready = (async () => {
  const p = await loadPyodide({ indexURL: "/py/" });
  p.FS.mkdir("evolution");
  const modules = await fetch("/py/modules.json").then((response) =>
    response.json(),
  );
  await Promise.all(
    modules.map(async (name) => {
      const r = await fetch("/py/" + name);
      if (!r.ok) throw Error("Missing verifier module " + name);
      p.FS.writeFile("evolution/" + name, await r.text());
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
from evolution.run import analyze, json, parse_json, check
data=json.loads(payload)
model=parse_json(data['rawModel']) if 'rawModel' in data else data['model']
result=analyze(model)
if 'rawModel' in data and result['status']!='UNKNOWN':
    result['modelInput']=model
if 'proof' in data:
    result['uploaded']=check(model,parse_json(data['proof']))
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
