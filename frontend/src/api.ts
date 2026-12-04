import type { ProgressEvent, SummonResult } from "./types";

export function summon(
  repo: string,
  handlers: { onProgress: (p: ProgressEvent) => void; onResult: (r: SummonResult) => void; onError: (m: string) => void },
): () => void {
  const es = new EventSource(`/api/summon?repo=${encodeURIComponent(repo)}`);
  let finished = false;
  es.addEventListener("progress", (e) => handlers.onProgress(JSON.parse((e as MessageEvent).data)));
  es.addEventListener("result", (e) => {
    finished = true;
    es.close();
    handlers.onResult(JSON.parse((e as MessageEvent).data));
  });
  es.addEventListener("error", (e) => {
    const data = (e as MessageEvent).data;
    if (finished) return;
    es.close();
    finished = true;
    handlers.onError(data ? JSON.parse(data).message : "The connection to the summoning chamber was lost. Is the backend running?");
  });
  return () => { finished = true; es.close(); };
}
