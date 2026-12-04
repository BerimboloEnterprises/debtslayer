import { useEffect, useMemo, useRef, useState } from "react";
import { summon } from "./api";
import { BRAND, EXAMPLES, STAGES } from "./brand";
import { downloadCard, renderCard, statsFor } from "./card";
import type { Finding, ProgressEvent, Quest, SummonResult } from "./types";

type Phase = "landing" | "summoning" | "result";

const ORACLE_LINES: Record<string, string> = {
  enter: "Knock first. Nobody has force-pushed to these gates today.",
  scrolls: "Ancient scrolls, otherwise known as git history and a file tree.",
  ruins: "I only read the files. I never run them. I have seen what happens.",
  energy: "Counting things. Counting is the oldest magic and the most underrated.",
  oracle: "Now I consult my own foresight. It costs tokens, naturally.",
  awaken: "It stirs.",
};

function Particles() {
  const dots = useMemo(() => Array.from({ length: 28 }, (_, i) => ({
    left: (i * 37) % 100, delay: (i * 0.7) % 9, dur: 8 + ((i * 5) % 9), size: 2 + (i % 3) * 2,
  })), []);
  return (
    <div className="particles" aria-hidden="true">
      {dots.map((d, i) => (
        <span key={i} style={{ left: `${d.left}%`, animationDelay: `${d.delay}s`, animationDuration: `${d.dur}s`, width: d.size, height: d.size }} />
      ))}
    </div>
  );
}

function Ritual({ progress }: { progress: number }) {
  // Decorative SVG; progress only drives the silhouette reveal (real stage completion).
  return (
    <div className="ritual" aria-hidden="true">
      <svg viewBox="0 0 400 400" className="ritual-svg">
        <defs>
          <radialGradient id="rg"><stop offset="0" stopColor="#f0a6cf" stopOpacity=".55" /><stop offset="1" stopColor="#9471bc" stopOpacity="0" /></radialGradient>
        </defs>
        <circle cx="200" cy="200" r="190" fill="url(#rg)" className="pulse" />
        <g className="ring cw"><circle cx="200" cy="200" r="180" fill="none" stroke="#e8c37b" strokeWidth="2" strokeDasharray="6 10" />
          {Array.from({ length: 12 }).map((_, i) => <text key={i} x="200" y="28" fill="#e8c37b" fontSize="18" textAnchor="middle" transform={`rotate(${i * 30} 200 200)`}>{"ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃ"[i]}</text>)}</g>
        <g className="ring ccw"><circle cx="200" cy="200" r="145" fill="none" stroke="#9471bc" strokeWidth="3" />
          <polygon points="200,60 321,270 79,270" fill="none" stroke="#f0a6cf" strokeWidth="2" />
          <polygon points="200,340 79,130 321,130" fill="none" stroke="#f0a6cf" strokeWidth="2" /></g>
        <g className="ring cw slow"><circle cx="200" cy="200" r="105" fill="none" stroke="#f0a6cf" strokeWidth="2" strokeDasharray="2 8" />
          <rect x="130" y="130" width="140" height="140" fill="none" stroke="#9471bc" strokeWidth="2" /></g>
      </svg>
      <div className="silhouette" style={{ opacity: 0.12 + progress * 0.88, transform: `scale(${0.85 + progress * 0.15})` }}>
        <div className="shade" />
        <i className="eye l" style={{ opacity: progress > 0.6 ? 1 : 0 }} /><i className="eye r" style={{ opacity: progress > 0.6 ? 1 : 0 }} />
      </div>
    </div>
  );
}

function Landing({ onSummon, error }: { onSummon: (r: string) => void; error: string | null }) {
  const [repo, setRepo] = useState("");
  return (
    <main className="landing">
      <header className="brandbar"><span className="logo">{BRAND.name.toUpperCase()}</span><span className="tag">{BRAND.attribution}</span></header>
      <section className="hero">
        <div className="oracle-stage">
          <div className="speech" role="note"><b>Ergo the Oracle</b><p>{BRAND.welcome}</p></div>
          <img className="oracle-img" src="/art/oracle.png" alt="Ergo the Oracle, a hooded wizard in purple robes with glowing pink eyes" />
        </div>
        <div className="hero-copy">
          <h1>{BRAND.headline}</h1>
          <h2>{BRAND.supporting}</h2>
          <form onSubmit={(e) => { e.preventDefault(); if (repo.trim()) onSummon(repo.trim()); }}>
            <label htmlFor="repo" className="sr">Public GitHub repository</label>
            <div className="inputrow">
              <input id="repo" value={repo} onChange={(e) => setRepo(e.target.value)} placeholder="owner/repository or github.com URL" autoComplete="off" spellCheck={false} />
              <button className="cta" type="submit">{BRAND.cta}</button>
            </div>
          </form>
          {error && <p className="error" role="alert">⚠ {error}</p>}
          <div className="examples"><span>Try:</span>{EXAMPLES.map((ex) => <button key={ex} type="button" className="chip" onClick={() => setRepo(ex)}>{ex}</button>)}</div>
          <p className="value">{BRAND.value}</p>
          <p className="fine">Public repositories only. Bounded, read-only analysis: repository code is never executed.</p>
        </div>
      </section>
    </main>
  );
}

function Summoning({ events, repo }: { events: ProgressEvent[]; repo: string }) {
  const done = new Set(events.filter((e) => e.status === "done").map((e) => e.stage));
  const active = events.length ? events[events.length - 1] : null;
  const progress = done.size / STAGES.length;
  const discoveries = events.filter((e) => e.discovery);
  return (
    <main className="summoning">
      <header className="brandbar"><span className="logo">{BRAND.name.toUpperCase()}</span><span className="tag">Summoning · {repo}</span></header>
      <section className="summon-grid">
        <Ritual progress={progress} />
        <div className="summon-side">
          <div className="speech inline"><img src="/art/oracle.png" alt="" /><p>{ORACLE_LINES[active?.stage ?? "enter"]}</p></div>
          <ol className="stages" aria-live="polite">
            {STAGES.map((s) => {
              const st = done.has(s.id) ? "done" : active?.stage === s.id ? "active" : "wait";
              return <li key={s.id} className={st}><span className="mark">{st === "done" ? "✔" : st === "active" ? "◆" : "◇"}</span>{s.label}</li>;
            })}
          </ol>
          <div className="log" aria-label="Discoveries">
            {discoveries.map((d, i) => <p key={i}><b>Discovery</b> {d.discovery}</p>)}
            {active && <p className="now">{active.message}</p>}
          </div>
        </div>
      </section>
    </main>
  );
}

function FindingRow({ f }: { f: Finding }) {
  return (
    <details className={`finding ${f.concern ? "concern" : f.available ? "ok" : "na"}`}>
      <summary><span className="cat">{f.category}</span><span className="meas">{f.measurement}</span></summary>
      <p>{f.explanation}</p>
      {f.evidence.length > 0 && <ul>{f.evidence.map((e, i) => <li key={i}><code>{e}</code></li>)}</ul>}
      <p className="meta"><b>Method:</b> {f.method}</p>
      <p className="meta"><b>Limits:</b> {f.limitations}</p>
    </details>
  );
}

function QuestCard({ q, repo }: { q: Quest; repo: string }) {
  const [copied, setCopied] = useState(false);
  async function copy() {
    try { await navigator.clipboard.writeText(`# ${q.issue_title}\n\n${q.issue_markdown}`); setCopied(true); setTimeout(() => setCopied(false), 2000); }
    catch { window.prompt("Copy the issue Markdown:", q.issue_markdown); }
  }
  return (
    <article className="quest">
      <div className="qhead"><span className={`prio ${q.priority}`}>{q.priority} priority</span><span className="effort">effort: {q.effort}</span></div>
      <h3>{q.title}</h3>
      <p className="flavour">“{q.flavour}”</p>
      <p className="obj">{q.objective}</p>
      <h4>Evidence</h4>
      <ul className="ev">{q.evidence.slice(0, 5).map((e, i) => <li key={i}>{e}</li>)}</ul>
      <h4>Objectives</h4>
      <ol>{q.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>
      <h4>Victory condition</h4>
      <p className="victory">🏆 {q.victory}</p>
      {q.snippet && <><h4>Suggested snippet (needs developer review)</h4><pre>{q.snippet}</pre></>}
      <div className="qactions">
        <button className="btn" onClick={copy}>{copied ? "Copied ✔" : "Copy issue Markdown"}</button>
        <a className="btn primary" href={q.issue_url} target="_blank" rel="noopener noreferrer" title={`Opens a prefilled draft in ${repo}. Nothing is submitted until you do it.`}>Create GitHub issue ↗</a>
      </div>
    </article>
  );
}

function Result({ r, onReset }: { r: SummonResult; onReset: () => void }) {
  const m = r.monster;
  const [card, setCard] = useState<{ url: string } | null>(null);
  const [cardErr, setCardErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const t = r.telemetry;
  const stats = statsFor(r);

  async function openCard() {
    setBusy(true); setCardErr(null);
    try { const blob = await renderCard(r); setCard({ url: URL.createObjectURL(blob) }); }
    catch (e) { setCardErr(e instanceof Error ? e.message : "PNG export failed."); }
    finally { setBusy(false); }
  }
  useEffect(() => () => { if (card) URL.revokeObjectURL(card.url); }, [card]);

  return (
    <main className="result">
      <header className="brandbar">
        <span className="logo">{BRAND.name.toUpperCase()}</span>
        <button className="btn small" onClick={onReset}>↺ Summon another</button>
      </header>
      <div className="cols">
        <section className="col showcase" aria-label="Monster">
          <div className="art-frame reveal">
            <img className="monster-img" src={`/art/${m.artwork}.png`} alt={`${m.name}, ${m.archetype} monster artwork`} />
            <span className="archetype-badge">{m.archetype_label}</span>
          </div>
          <h1 className="mname">{m.name}</h1>
          <p className="msub">{m.subtitle}</p>
          <p className="lore">{m.lore} <em>({m.personality})</em></p>
          <div className="threat" title={r.threat.note}>
            <span>Heuristic threat level</span><b>{r.threat.label}</b>
            <span className="pips">{Array.from({ length: 5 }).map((_, i) => <i key={i} className={i < r.threat.level ? "on" : ""} />)}</span>
          </div>
          <p className="fine">{r.threat.factors.join(" · ")}. Playful heuristic, not a quality or security score.</p>
          <div className="speech inline big"><img src="/art/oracle.png" alt="Ergo the Oracle" />
            <div><b>Ergo says{m.source === "fallback" ? " (fallback mode)" : ""}</b><p>{m.oracle_intro}</p><p>{m.oracle_commentary}</p></div></div>
          <button className="cta share" onClick={openCard} disabled={busy}>{busy ? "Rendering card…" : "Export bestiary card"}</button>
          {cardErr && <p className="error" role="alert">⚠ {cardErr}</p>}
        </section>

        <section className="col facts" aria-label="Engineering evidence">
          <h2 className="coltitle">Engineering attributes</h2>
          <div className="statgrid">{stats.map((s) => <div key={s.label}><b>{s.value}</b><span>{s.label}</span></div>)}</div>
          <p className="fine">Measured on a sample of {r.scope.files_inspected} of {r.scope.source_files_in_tree} first-party source files.</p>
          {r.findings.map((f) => <FindingRow key={f.id} f={f} />)}
          <details className="finding na"><summary><span className="cat">Scope and limits</span><span className="meas">bounded snapshot</span></summary>
            <ul>{r.scope.limitations.map((l, i) => <li key={i}>{l}</li>)}<li>Branch {r.scope.default_branch}{r.scope.ref ? ` @ ${r.scope.ref.slice(0, 7)}` : ""}; {r.scope.commits_sampled} commits sampled.</li>
              <li>Excluded: {r.scope.exclusions.join("; ")}.</li></ul></details>
          <p className="telemetry">
            {t.note ? t.note : <>Interpreted by <b>{t.model_id}</b>{t.latency_ms != null && <> · {(t.latency_ms / 1000).toFixed(1)}s measured</>}{t.output_tokens != null && <> · {t.output_tokens.toLocaleString()} output tokens</>}{t.total_tokens != null && <> · {t.total_tokens.toLocaleString()} total tokens</>}</>}
          </p>
        </section>

        <section className="col journal" aria-label="Quest Journal">
          <h2 className="coltitle">Quest Journal</h2>
          {r.quests.length === 0 && <p className="empty">No quests today. The evidence did not justify inventing any. The Guardian approves.</p>}
          {r.quests.map((q) => <QuestCard key={q.id} q={q} repo={r.repository} />)}
        </section>
      </div>

      {card && (
        <div className="modal" role="dialog" aria-modal="true" aria-label="Bestiary card preview" onClick={() => setCard(null)}>
          <div className="modal-body" onClick={(e) => e.stopPropagation()}>
            <img src={card.url} alt={`Bestiary card for ${m.name}`} />
            <div className="modal-actions">
              <button className="cta" onClick={() => downloadCard(r).catch((e) => setCardErr(String(e)))}>Download PNG</button>
              <button className="btn" onClick={() => setCard(null)}>Close</button>
            </div>
          </div>
        </div>
      )}
    </main>
  );
}

export default function App() {
  const [phase, setPhase] = useState<Phase>("landing");
  const [events, setEvents] = useState<ProgressEvent[]>([]);
  const [result, setResult] = useState<SummonResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [repo, setRepo] = useState("");
  const cancel = useRef<(() => void) | null>(null);

  function start(input: string) {
    setError(null); setEvents([]); setRepo(input); setPhase("summoning");
    cancel.current?.();
    cancel.current = summon(input, {
      onProgress: (p) => setEvents((e) => [...e, p]),
      onResult: (r) => { setResult(r); setTimeout(() => setPhase("result"), 600); },
      onError: (m) => { setError(m); setPhase("landing"); },
    });
  }
  return (
    <>
      <div className="bg" aria-hidden="true"><div className="fog a" /><div className="fog b" /><Particles /></div>
      {phase === "landing" && <Landing onSummon={start} error={error} />}
      {phase === "summoning" && <Summoning events={events} repo={repo} />}
      {phase === "result" && result && <Result r={result} onReset={() => { setPhase("landing"); setResult(null); }} />}
    </>
  );
}
