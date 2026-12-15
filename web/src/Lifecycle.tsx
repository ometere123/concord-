import { useState } from "react";

type Event = string | Record<string, unknown>;

export function LifecycleTimeline({
  events,
  effects,
}: {
  events: Event[];
  effects?: number[];
}) {
  const [selected, choose] = useState(0);
  const event = events[selected];
  if (!events.length) return null;
  return (
    <section aria-label="Event timeline">
      <h3>Request events</h3>
      <ol className="trace-events">
        {events.map((row, i) => (
          <li key={i}>
            <button
              aria-current={selected === i ? "step" : undefined}
              onClick={() => choose(i)}
            >
              {typeof row === "string"
                ? row
                : String(row.event ?? row.kind ?? row.type ?? "Event")}
              {effects?.[i] !== undefined && (
                <span> · {effects[i]} effects</span>
              )}
            </button>
          </li>
        ))}
      </ol>
      {event && typeof event === "object" && (
        <pre aria-live="polite">{JSON.stringify(event, null, 2)}</pre>
      )}
    </section>
  );
}

type Fact = {
  revision?: unknown;
  path?: unknown;
  line?: unknown;
  sha256?: unknown;
  source?: unknown;
  evidence?: unknown;
};
export function SourceFacts({
  entries,
  repository,
}: {
  entries: Fact[];
  repository?: string;
}) {
  if (!entries.length) return null;
  return (
    <section aria-label="Source evidence">
      <h3>Source evidence</h3>
      <ul className="source-evidence">
        {entries.map((fact, i) => {
          const revision =
            typeof fact.revision === "string" &&
            /^[a-f0-9]{40}$/.test(fact.revision)
              ? fact.revision
              : null;
          const path = typeof fact.path === "string" ? fact.path : "";
          const line =
            typeof fact.line === "number" &&
            Number.isInteger(fact.line) &&
            fact.line > 0
              ? fact.line
              : null;
          const url =
            repository &&
            revision &&
            path &&
            path
              .split("/")
              .every((part) => part && part !== ".." && part !== ".")
              ? repository +
                "/blob/" +
                revision +
                "/" +
                path.split("/").map(encodeURIComponent).join("/") +
                (line ? "#L" + line : "")
              : null;
          return (
            <li key={i}>
              <div>
                {url ? (
                  <a href={url}>
                    {path}
                    {line && " · line " + line}
                  </a>
                ) : (
                  <code>
                    {path || "Source artifact"}
                    {line && " · line " + line}
                  </code>
                )}
              </div>
              {revision && <small>{revision}</small>}
              {typeof fact.sha256 === "string" && (
                <div>
                  SHA-256 <code>{fact.sha256}</code>
                </div>
              )}
              <details>
                <summary>Inspect fact</summary>
                <pre>{JSON.stringify(fact, null, 2)}</pre>
              </details>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

export function ArtifactInventory({
  name,
  repository,
  report,
}: {
  name: string;
  repository: string;
  report: {
    status: string;
    evidence: string;
    artifact: { file: string; revision: string; sha256: string };
    facts: Array<{ symbol: string; kind: string; line: number }>;
  };
}) {
  const { artifact } = report;
  return (
    <details>
      <summary>
        {name} · {report.status}
      </summary>
      <p>
        {report.evidence}. Source tokens can locate relevant code. Target
        representation and runtime behavior require additional evidence.
      </p>
      <SourceFacts
        repository={repository}
        entries={report.facts.map((fact) => ({
          ...fact,
          path: artifact.file,
          revision: artifact.revision,
          sha256: artifact.sha256,
        }))}
      />
    </details>
  );
}
