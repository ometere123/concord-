import React, { useState, useRef } from "react";
import { createRoot } from "react-dom/client";
import pending from "../../evolution/pending.json";
import sample from "../../evolution/sample.json";
import external from "../../evidence/qpp.json";
import "@fontsource-variable/inter";
import "@fontsource-variable/manrope";
import "@fontsource/ibm-plex-mono/latin-400.css";
import "./style.css";
const repo = "https://github.com/ometere123/concord-";
const root = "/workbench";
const pages = [
  "Overview",
  "Interactions",
  "Transitions",
  "Counterexamples",
  "Evidence",
];
const urls = pages.map((p, i) => root + (i ? "/" + p.toLowerCase() : ""));
const fmt = (x: any) => JSON.stringify(x, null, 2);
function save(x: any, name: string) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([fmt(x)], { type: "application/json" }),
  );
  a.download = name + ".json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function Diagram() {
  return (
    <svg
      viewBox="0 0 540 440"
      role="img"
      aria-label="Schematic of client-first and interrupted server-first releases"
    >
      <defs>
        <pattern id="mesh" width="32" height="16" patternUnits="userSpaceOnUse">
          <path
            d="M0 8L16 0 32 8 16 16Z"
            stroke="#263fc2"
            strokeOpacity=".23"
            fill="none"
            strokeWidth=".75"
          />
        </pattern>
        <pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r=".85" fill="#8997af" />
        </pattern>
      </defs>
      <rect width="540" height="440" fill="url(#dots)" opacity=".45" />
      {[264, 176, 88].map((y, i) => (
        <g key={i} transform={"translate(266 " + y + ")"}>
          <path
            d="M-192 0v10L0 106l192-96V0"
            stroke="#263fc2"
            fill={i === 1 ? "#263fc2" : "#c3cef5"}
          />
          <path
            d="M-192 0L0 -96 192 0 0 96Z"
            stroke="#263fc2"
            fill={i === 1 ? "#d5defe" : "#fafaff"}
            transform="translate(0 12)"
          />
          <path d="M-192 12L0 -84 192 12 0 108Z" fill="url(#mesh)" />
          <path
            d="M-192 12L0 108 192 12"
            fill="none"
            stroke="#263fc2"
            strokeWidth="2"
          />
        </g>
      ))}
      <g stroke="#263fc2" fill="none">
        <path d="M266 372V195M74 276V100M458 276V100" strokeDasharray="4 5" />
        <path d="M266 350l-112 -56V176l112 -56V50" strokeWidth="4" />
        <path
          d="M266 350l112 -56V176l-112 -56"
          strokeDasharray="6 5"
          strokeWidth="2"
        />
      </g>
      {[
        [266, 350],
        [154, 176],
        [266, 50],
        [378, 210],
      ].map(([x, y], i) => (
        <g key={x + y}>
          <circle
            cx={x}
            cy={y}
            r="11"
            fill="white"
            stroke={i === 3 ? "#ab3828" : "#263fc2"}
            strokeWidth="2"
          />
          {i === 3 ? (
            <path
              d="M373 205l10 10m0 -10l-10 10"
              stroke="#ab3828"
              strokeWidth="2"
            />
          ) : (
            <circle cx={x} cy={y} r="5" fill="#263fc2" />
          )}
        </g>
      ))}
      <g fontFamily="IBM Plex Mono" fontSize="13" fill="#18212c">
        <path
          d="M265 35H145L123 57H28M390 210h122M266 365v34H130"
          stroke="#657487"
          fill="none"
        />
        <text x="28" y="49">
          C₂ · S₂
        </text>
        <text x="405" y="200">
          INTERRUPT
        </text>
        <text x="130" y="391">
          C₁ · S₁
        </text>
      </g>
    </svg>
  );
}
function App() {
  const [path, route] = useState(location.pathname);
  const [m, set] = useState<any>(sample),
    [r, result] = useState<any>(),
    [busy, wait] = useState(false),
    [q, filter] = useState(""),
    [step, seek] = useState(0),
    [historyList, log] = useState<string[]>([]);
  const worker = useRef<Worker | null>(null);
  React.useEffect(() => {
    window.onpopstate = () => route(location.pathname);
  }, []);
  function link(to: string, label: string, style = "") {
    return (
      <a
        key={to}
        className={style}
        aria-current={path === to ? "page" : undefined}
        href={to}
        onClick={(e) => {
          if (e.ctrlKey || e.metaKey) return;
          e.preventDefault();
          history.pushState({}, "", to);
          route(to);
          scrollTo(0, 0);
        }}
      >
        {label}
      </a>
    );
  }
  function reset(model: any) {
    worker.current?.terminate();
    worker.current = null;
    wait(false);
    set(model);
    result(undefined);
    seek(0);
    filter("");
  }
  function run(proof?: string, rawModel?: string) {
    reset(m);
    wait(true);
    const w = (worker.current = new Worker("/worker.js", { type: "module" }));
    function finish(data: any) {
      if (worker.current !== w) return;
      wait(false);
      if (data.modelInput) {
        set(data.modelInput);
        delete data.modelInput;
      }
      result(data);
      log((h) => [
        data.status + "  ·  " + (data.digest?.slice(0, 12) ?? data.reason),
        ...h.slice(0, 3),
      ]);
    }
    w.onmessage = (e) => finish(e.data);
    w.onerror = () =>
      finish({ status: "UNKNOWN", reason: "Worker failed to load" });
    w.postMessage({ model: m, rawModel, proof });
  }
  function upload(policy = false) {
    return (
      <label className="file">
        {policy ? "Check proof" : "Import model"}
        <input
          type="file"
          accept=".json"
          onChange={async (e) => {
            const file = e.target.files?.[0];
            e.target.value = "";
            if (!file) return;
            try {
              if (file.size > 65536) throw Error("64 KiB limit");
              const raw = new TextDecoder("utf-8", { fatal: true }).decode(
                await file.arrayBuffer(),
              );
              if (policy) run(raw);
              else run(undefined, raw);
            } catch (err) {
              reset(m);
              result({ status: "UNKNOWN", reason: String(err) });
            }
          }}
        />
      </label>
    );
  }
  const index = urls.indexOf(path),
    w = r?.witness,
    cert = r?.certificate;
  const valid = r?.pairs;
  const intro = (
    <>
      <small>QNX 8.0 &nbsp; / &nbsp; Developer host tool</small>
      <h1>
        Software changes.
        <br />
        <em>Guarantees remain.</em>
      </h1>
      <p>
        Find the release order that preserves declared contracts, even when a
        request is interrupted between versions. Check every modeled outcome
        within a finite bound.
      </p>
      <div className="actions">
        {link(root, "Open workbench  →", "primary")}
        {link("/codelab", "Try the codelab →")}
      </div>
    </>
  );
  const overview = (
    <>
      <h2>Release model</h2>
      <div className="actions">
        <button onClick={() => reset(sample)}>Retry sample</button>
        <button onClick={() => reset(pending)}>Pending handover</button>
        <button onClick={() => reset(external.model)}>QPP control</button>
        {upload()}
        <button onClick={() => save(m, "model")}>Export model ↓</button>
      </div>
      <div className="controls">
        <label>
          Direction
          <select
            value={m.reverse ? "back" : "up"}
            onChange={(e) =>
              reset({ ...m, reverse: e.target.value === "back" })
            }
          >
            <option value="up">Upgrade · v1 → v2</option>
            <option value="back">Rollback · v2 → v1</option>
          </select>
        </label>
        <label>
          Decision horizon
          <select
            value={m.horizon}
            onChange={(e) => reset({ ...m, horizon: Number(e.target.value) })}
          >
            {[0, 1, 2, 3, 4, 5].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
        </label>
        {["allowC", "allowS", "observe"].map((k, i) => (
          <label key={k}>
            <input
              type="checkbox"
              checked={m[k] === true}
              onChange={(e) => reset({ ...m, [k]: e.target.checked })}
            />
            {["Client first", "Server first", "Observe commit"][i]}
          </label>
        ))}
      </div>
      <details>
        <summary>Declared input · concord/1</summary>
        <pre>{fmt(m)}</pre>
      </details>
      {m.signal && (
        <p>
          Signal metadata constrains each pair. The QPP control uses identical
          snapshots with a synthetic retry model.
        </p>
      )}
      {valid && (
        <>
          <h2>Release decision</h2>
          <p>
            {cert
              ? "Change the " +
                cert.root.move +
                " first. Independent policy check " +
                (r.checked ? "passed." : "failed.")
              : "No winning policy within this decision horizon. Both orders independently checked."}
          </p>
          {w && (
            <p className="danger">
              Blind retry fails at C{w.pair[0]} × S{w.pair[1]}.{" "}
              {link(urls[3], "Inspect witness →")}
            </p>
          )}
          {link(urls[2], "View transition policy →")}
        </>
      )}
      <h3>Recent runs</h3>
      {historyList.length
        ? historyList.map((s, i) => <pre key={i}>{s}</pre>)
        : "No runs in this session."}
    </>
  );
  function panel() {
    if (index === 0) return overview;
    if (!valid)
      return (
        <p>
          Run a valid model to inspect this view.{" "}
          {link(root, "Model settings →")}
        </p>
      );
    if (index === 1)
      return (
        <>
          <h2>Interaction map</h2>
          <div
            className="map"
            aria-label="Possible client and server version combinations"
          >
            {r.pairs.map((p: any, i: number) => (
              <div key={i}>
                <small>
                  C{p.pair[0]} → S{p.pair[1]}
                </small>
                <br />
                {!p.wire || !p.contract
                  ? "Incompatible"
                  : p.retryEffects === 2
                    ? "Duplicate on retry"
                    : "One effect"}
              </div>
            ))}
          </div>
          <p>
            Client → {m.endpoint} → Server · {m.operation}
          </p>
          <input
            aria-label="Filter pairs"
            placeholder="Filter by C1 or S2"
            value={q}
            onChange={(e) => filter(e.target.value)}
          />
          {r.pairs.map((p: any, i: number) => {
            const [a, b] = p.pair,
              title = "C" + a + " → S" + b;
            return (
              title.toLowerCase().includes(q.toLowerCase()) && (
                <details key={i}>
                  <summary>
                    {title} ·{" "}
                    {(i === 1 && !m.allowS) || (i === 2 && !m.allowC)
                      ? "Excluded order · "
                      : ""}
                    Wire {p.wire ? "PASS" : "FAIL"} · Contract{" "}
                    {p.contract ? "PASS" : "FAIL"} · Retry{" "}
                    {!p.wire || !p.contract
                      ? "N/A"
                      : p.retryEffects === 1
                        ? "PASS"
                        : "FAIL"}
                  </summary>
                  <pre>
                    {fmt({
                      declared: [m.clients[a - 1], m.servers[b - 1]],
                      signal: m.signal,
                      source: m.source,
                    })}
                  </pre>
                </details>
              )
            );
          })}
        </>
      );
    if (index === 2)
      return (
        <>
          <h2>Robust release policy</h2>
          <p>
            Horizon {m.horizon} · Both hidden outcomes must finish with one
            effect. A single successful path is insufficient.
          </p>
          <div className="orders">
            {r.orders.map((entry: any) => (
              <div key={entry.order}>
                <small>{entry.order} first</small>
                <h3>
                  {entry.reason === "robust"
                    ? "Robust"
                    : entry.reason === "excluded"
                      ? "Excluded"
                      : "Blocked"}
                </h3>
                <div className="routeLine">
                  {entry.path.map(([c, s]: number[], i: number) => (
                    <React.Fragment key={i}>
                      {i > 0 ? " → " : ""}
                      <span
                        className={
                          entry.stage === i + 1 && entry.reason !== "robust"
                            ? "danger"
                            : ""
                        }
                      >
                        C{c}·S{s}
                      </span>
                    </React.Fragment>
                  ))}
                </div>
                <p>
                  {
                    (
                      {
                        robust: "All permitted outcomes settle exactly once.",
                        excluded: "This first move is disabled in Overview.",
                        horizon:
                          "Three recoveries and two changes require five decisions.",
                        wire: "The payload widths disagree.",
                        contract:
                          "The accepted range, unit or signal declaration differs.",
                        handover:
                          "The replacement cannot recognize a prior commit. Retry may duplicate it and skipping may lose it.",
                        "ambiguous retry":
                          "A blind retry may commit twice. Skipping may leave zero effects.",
                      } as Record<string, string>
                    )[entry.reason]
                  }
                </p>
              </div>
            ))}
          </div>
          {cert
            ? [cert.root, cert.root.next, cert.root.next.next].map((n, i) => (
                <article key={i}>
                  <small>
                    0{i + 1} / C{n.pair[0]} × S{n.pair[1]}
                  </small>
                  {n.pendingFrom && (
                    <p>
                      Includes in-flight request from server v{n.pendingFrom}
                    </p>
                  )}
                  <h3>{n.move === "finish" ? "Finish" : "Change " + n.move}</h3>
                  {Object.entries(n.observations).map(([o, v]: any) => (
                    <p key={o}>
                      {o} · effects [{v.worlds.join(", ")}] → <b>{v.action}</b>{" "}
                      → 1
                    </p>
                  ))}
                </article>
              ))
            : "All permitted orders exhausted within bound."}
          {link(urls[1], "Inspect alternative pairs →")}
        </>
      );
    if (index === 3)
      return w ? (
        <>
          <small>Blind retry · FAIL</small>
          <h2>
            Request {w.request} · C{w.pair[0]} × S{w.pair[1]}
          </h2>
          <p>
            {w.property} · Replay {r.replayed ? "verified" : "rejected"}
          </p>
          {w.events.map(([event, n]: any, i: number) => (
            <button
              className={"event " + (step === i ? "selected" : "")}
              key={i}
              onClick={() => seek(i)}
            >
              0{i + 1}　{event}
              <span>
                Effects {w.events[i - 1]?.[1] ?? 0} → {n}
              </span>
            </button>
          ))}
          <div className="actions">
            <button onClick={() => seek((step + 1) % w.events.length)}>
              Next event →
            </button>
            <button onClick={() => save(r, "witness-report")}>
              Download trace ↓
            </button>
          </div>
        </>
      ) : (
        <p>
          No blind retry witness found. Inspect wire and contract applicability.
        </p>
      );
    return (
      <>
        <h2>Evidence bundle</h2>
        <p>
          {cert ? "Policy" : "Bounded loss"} check ·{" "}
          {r.checked ? "PASS" : "FAIL"} / Uploaded proof ·{" "}
          {r.uploaded === undefined ? "None" : r.uploaded ? "PASS" : "FAIL"}
        </p>
        <pre>SHA-256　{r.digest}</pre>
        <div className="actions">
          {upload(true)}
          {r.loss && (
            <button onClick={() => save(r.loss, "loss")}>
              Export loss proof ↓
            </button>
          )}
          {cert && (
            <button onClick={() => save(cert, "policy")}>
              Export policy ↓
            </button>
          )}
          <button onClick={() => save(r, "report")}>Export JSON ↓</button>
          <button onClick={() => print()}>Print report</button>
        </div>
        <pre>{fmt(r)}</pre>
      </>
    );
  }
  return (
    <>
      <header>
        <div className="wrap">
          <strong>
            <i /> {link("/", "Concord")}
          </strong>
          <nav>
            {link("/", "Product")}
            {link("/evidence", "Evidence")}
            {link("/docs", "Docs")}
            <a href={repo}>GitHub →</a>
          </nav>
          {link(root, "Workbench →", "primary")}
        </div>
      </header>
      <main className="wrap">
        {path === "/" ? (
          <>
            <section className="hero">
              <div>{intro}</div>
              <Diagram />
            </section>
            <div className="strip">
              <small>01 / Release analysis</small>
              <span>Local execution　·　No QNX runtime required</span>
            </div>
            <section className="grid">
              {[
                "Compare versions",
                "Reproduce a failure",
                "Check the strategy",
              ].map((h, i) => (
                <div key={h}>
                  <small>0{i + 1} ──</small>
                  <h3>{h}</h3>
                  <p>
                    {
                      [
                        "Inspect binary fields and value limits across client and server pairs.",
                        "Follow a lost reply through a persistent ledger to see how one request can commit twice.",
                        "Verify a proposed release order against every allowed observation and effect.",
                      ][i]
                    }
                  </p>
                </div>
              ))}
            </section>
          </>
        ) : index >= 0 ? (
          <section className="work">
            <small>Local session　 /　 Host model</small>
            <h1>Release workbench</h1>
            <nav>{pages.map((p, i) => link(urls[i], p))}</nav>
            <div className="toolbar">
              <b aria-live="polite">
                <span>Policy · </span>
                <span>
                  {busy
                    ? "Loading Python · 14 MB"
                    : (r?.status ?? "Ready to verify")}
                </span>
              </b>
              {busy ? (
                <button
                  onClick={() => {
                    reset(m);
                    result({ status: "UNKNOWN", reason: "Cancelled" });
                  }}
                >
                  Cancel
                </button>
              ) : (
                <button className="primary" onClick={() => run()}>
                  Run verification →
                </button>
              )}
            </div>
            {r?.reason && <pre className="danger">{r.reason}</pre>}
            <section className="paper">{panel()}</section>
          </section>
        ) : (
          <section className="work">
            {path === "/codelab" ? (
              <>
                <h1>One request, two effects</h1>
                <p>
                  1. Open the retry sample and run verification. Inspect C1 → S2
                  under Interactions. Both versions agree on a little-endian
                  field and a count limit.
                </p>
                <p>
                  2. Step through Counterexamples. The server remembers attempt
                  100, but the old client retries as 101. Check the client-first
                  policy under Transitions.
                </p>
                <p>
                  3. Disable Client first and run again. With no commit
                  observation the same decision must work in both worlds. Expect
                  NO_STRATEGY.
                </p>
                <p>
                  4. Enable Observe commit. Run again and export the policy in
                  Evidence. Change the horizon to four and rerun. Import the
                  previous policy to see the checker reject it.
                </p>
              </>
            ) : path === "/evidence" ? (
              <>
                <h1>Evidence / 0.2</h1>
                <p>
                  2,048 synthetic Boolean configurations · 434 winning policies
                  · 1,614 bounded losses. The independent truth table agreed on
                  all strategy verdicts. In 32 configurations homogeneous blind
                  retry passed while an allowed mixed pair duplicated an effect.
                  These share a mechanism.
                </p>
                <p>
                  QPP identity control · Vehicle/Speed · float · km/h. Extracted
                  from signal_catalog.json at lines 9491–9496. The surrounding
                  operation is hypothetical.
                </p>
                <a href="https://github.com/qnx/qnx-posix-publish-subscribe/blob/b5ca892f37464bea4ff88db3fdbbb2cc651da6a8/signal-framework/signal-service/etc/signal_catalog.json#L9491">
                  Inspect upstream →
                </a>
                <pre>{fmt(external.model.signal[0])}</pre>
              </>
            ) : (
              <>
                <h1>Model guide / 0.2</h1>
                <p>
                  Import a concord/1 JSON file up to 64 KiB. Export the sample
                  for the exact schema. Each client declares its unsigned
                  little-endian payload, maximum positive value, unit and
                  whether retry creates a fresh attempt. Servers declare their
                  accepted range, deduplication key and key persistence.
                </p>
                <p>
                  Each stage has one interrupted request, before or after
                  commit. Retry completes reliably. Rollback reverses the target
                  versions. Three recovery decisions and two version moves cost
                  five steps. The pending handover model also considers commit
                  before a server change. Record transfer requires a durable
                  record and matching key schemes. Each request settles before
                  another begins.
                </p>
                <p>
                  PASS means a bounded policy exists. NO_STRATEGY exhausts
                  permitted orders. UNKNOWN covers unsupported inputs or
                  cancellation. The CLI alone extracts QPP metadata. No native
                  ABI, timing or deployment guarantee.
                </p>
                {link("/codelab", "Walk through the example →")}
              </>
            )}
            <p>{link(root, "Open workbench →")}</p>
          </section>
        )}
      </main>
      <footer className="wrap">
        Concord　/　0.2　 ·　 Bounded host analysis only　 ·　 No native QNX
        execution　 {link("/codelab", "Codelab")}
      </footer>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
