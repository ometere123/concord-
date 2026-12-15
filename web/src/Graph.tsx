import { useState, type FormEvent } from "react";

export function EditableValue({
  value,
  change,
  name,
}: {
  value: unknown;
  change: (value: unknown) => void;
  name: string;
}) {
  const [draft, setDraft] = useState("");
  if (Array.isArray(value))
    return (
      <fieldset>
        <legend>{name}</legend>
        {value.map((entry, index) => (
          <div className="edit-row" key={index}>
            <EditableValue
              name={name + " " + (index + 1)}
              value={entry}
              change={(replacement) =>
                change(
                  value.map((item, i) => (i === index ? replacement : item)),
                )
              }
            />
            <button
              type="button"
              aria-label={"Remove " + name + " " + (index + 1)}
              onClick={() => change(value.filter((_, i) => i !== index))}
            >
              Remove
            </button>
          </div>
        ))}
        {!!value.length && (
          <button
            type="button"
            onClick={() => change([...value, structuredClone(value.at(-1))])}
          >
            Duplicate last {name}
          </button>
        )}
      </fieldset>
    );
  if (value !== null && typeof value === "object")
    return (
      <fieldset>
        <legend>{name}</legend>
        {Object.entries(value).map(([key, entry]) => (
          <EditableValue
            key={key}
            name={key}
            value={entry}
            change={(replacement) => change({ ...value, [key]: replacement })}
          />
        ))}
        <form
          className="edit-row"
          onSubmit={(event) => {
            event.preventDefault();
            if (!draft || Object.hasOwn(value, draft)) return;
            change({ ...value, [draft]: "" });
            setDraft("");
          }}
        >
          <input
            value={draft}
            placeholder="New field"
            aria-label={"New field in " + name}
            onChange={(event) => setDraft(event.target.value)}
          />
          <button
            type="submit"
            disabled={!draft || Object.hasOwn(value, draft)}
          >
            Add field
          </button>
        </form>
      </fieldset>
    );
  if (typeof value === "boolean")
    return (
      <label className="graph-field">
        <input
          type="checkbox"
          checked={value}
          onChange={(event) => change(event.target.checked)}
        />
        {name}
      </label>
    );
  return (
    <label className="graph-field">
      {name}
      <input
        type={typeof value === "number" ? "number" : "text"}
        value={String(value ?? "")}
        onChange={(event) =>
          change(
            typeof value === "number"
              ? event.target.valueAsNumber
              : event.target.value,
          )
        }
      />
    </label>
  );
}

export { default as graphSample } from "../../evidence/graph/record-loss.json";
import type graphSample from "../../evidence/graph/record-loss.json";
function dependency(
  id: string,
  client: string,
  server: string,
  operation: string,
  clientVersions: string[],
  serverVersions: string[],
) {
  const domain = { wire: "u32le", unit: "count", min: 0, max: 20 };
  return {
    id,
    client,
    server,
    operation,
    observe: false,
    transfer: true,
    offers: Object.fromEntries(
      clientVersions.map((version) => [version, { ...domain, fresh: false }]),
    ),
    accepts: Object.fromEntries(
      serverVersions.map((version) => [
        version,
        { ...domain, key: "logical", durable: true },
      ]),
    ),
  };
}

export function GraphEditor({
  model,
  change,
}: {
  model: typeof graphSample;
  change: (model: any) => void;
}) {
  const [component, setComponent] = useState("");
  const [selected, setSelected] = useState(0);
  const [versionComponent, setVersionComponent] = useState("");
  const [version, setVersion] = useState("");
  const names = Object.keys(model.components);
  function addComponent(event: FormEvent) {
    event.preventDefault();
    const name = component.trim();
    if (!name || names.includes(name)) return;
    change({
      ...model,
      components: { ...model.components, [name]: ["1", "2"] },
      initial: { ...model.initial, [name]: "1" },
      goal: { ...model.goal, [name]: "2" },
      moves: { ...model.moves, [name]: [["1", "2"]] },
    });
    setComponent("");
  }
  function addVersion(event: FormEvent) {
    event.preventDefault();
    const id = version.trim();
    const name = versionComponent || names[0];
    const versions = model.components[name as keyof typeof model.components];
    if (!id || !versions || versions.includes(id) || versions.length >= 8)
      return;
    const previousVersion = versions[versions.length - 1];
    change({
      ...model,
      components: { ...model.components, [name]: [...versions, id] },
      links: model.links.map((edge) => {
        const updated = { ...edge };
        for (const [endpoint, contracts] of [
          ["client", "offers"],
          ["server", "accepts"],
        ] as const) {
          if (edge[endpoint] === name) {
            Object.assign(updated, {
              [contracts]: {
                ...edge[contracts],
                [id]: structuredClone(
                  (edge[contracts] as any)[previousVersion],
                ),
              },
            });
          }
        }
        const ipc = (edge as any).ipc;
        if (
          edge.server === name &&
          ipc &&
          typeof ipc.pulseRevalidate === "object"
        ) {
          Object.assign(updated, {
            ipc: {
              ...ipc,
              pulseRevalidate: {
                ...ipc.pulseRevalidate,
                [id]: ipc.pulseRevalidate[previousVersion],
              },
            },
          });
        }
        return updated;
      }),
    });
    setVersion("");
  }
  return (
    <div className="graph-editor">
      <h3>Components and version paths</h3>
      <form className="edit-row" onSubmit={addComponent}>
        <label>
          Component ID{" "}
          <input
            value={component}
            onChange={(event) => setComponent(event.target.value)}
          />
        </label>
        <button
          type="submit"
          disabled={!component.trim() || names.includes(component.trim())}
        >
          Add component
        </button>
      </form>
      <form className="edit-row" onSubmit={addVersion}>
        <label>
          Version component{" "}
          <select
            value={versionComponent || names[0]}
            onChange={(event) => setVersionComponent(event.target.value)}
          >
            {names.map((name) => (
              <option key={name}>{name}</option>
            ))}
          </select>
        </label>
        <label>
          New version ID{" "}
          <input
            value={version}
            onChange={(event) => setVersion(event.target.value)}
          />
        </label>
        <button type="submit" disabled={!version.trim()}>
          Add version with existing contracts
        </button>
      </form>
      <div className="map">
        {names.map((name) => (
          <div key={name}>
            <b>{name}</b>
            <br />
            <span>
              {(model.initial as any)[name]} → {(model.goal as any)[name]}
            </span>
          </div>
        ))}
      </div>
      {(["components", "initial", "goal", "moves", "horizon"] as const).map(
        (key) => (
          <details key={key}>
            <summary>
              {
                {
                  components: "Versions",
                  initial: "Initial release",
                  goal: "Target release",
                  moves: "Permitted moves and rollback",
                  horizon: "Search horizon",
                }[key]
              }
            </summary>
            <EditableValue
              name={key}
              value={model[key]}
              change={(value) => change({ ...model, [key]: value })}
            />
          </details>
        ),
      )}
      <h3>Communication dependencies</h3>
      <div className="edit-row" role="group" aria-label="Select dependency">
        {model.links.map((edge, i) => (
          <button
            key={i}
            aria-pressed={i === selected}
            onClick={() => setSelected(i)}
          >
            {edge.client} → {edge.server} / {edge.id}
          </button>
        ))}
        <button
          disabled={names.length < 2}
          onClick={() => {
            const edge = dependency(
              "edge-" + (model.links.length + 1),
              names[0],
              names[1],
              "write",
              model.components[names[0] as keyof typeof model.components],
              model.components[names[1] as keyof typeof model.components],
            );
            change({ ...model, links: [...model.links, edge] });
            setSelected(model.links.length);
          }}
        >
          Add dependency
        </button>
      </div>
      {model.links[selected] && (
        <>
          <fieldset>
            <legend>QNX IPC lifecycle</legend>
            <p>
              Enable the modeled unblock channel on this dependency. Pulse
              revalidation and disconnect behavior belong to the declared
              contract.
            </p>
            <label>
              <input
                type="checkbox"
                checked={!!(model.links[selected] as any).ipc}
                onChange={(event) => {
                  const edge: any = { ...model.links[selected] };
                  if (event.target.checked)
                    edge.ipc = {
                      channelUnblock: true,
                      pulseRevalidate: Object.fromEntries(
                        Object.keys(edge.accepts).map((version) => [
                          version,
                          true,
                        ]),
                      ),
                      disconnect: "retain",
                    };
                  else delete edge.ipc;
                  change({
                    ...model,
                    links: model.links.map((item, i) =>
                      i === selected ? edge : item,
                    ),
                  });
                }}
              />
              Model unblock and disconnect pulses
            </label>
          </fieldset>
          <EditableValue
            name="Dependency contract"
            value={model.links[selected]}
            change={(edge) =>
              change({
                ...model,
                links: model.links.map((item, i) =>
                  i === selected ? edge : item,
                ),
              })
            }
          />
          <button
            onClick={() => {
              change({
                ...model,
                links: model.links.filter((_, i) => i !== selected),
              });
              setSelected(0);
            }}
          >
            Remove selected dependency
          </button>
        </>
      )}
    </div>
  );
}
