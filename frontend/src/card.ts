import { BRAND, COLORS } from "./brand";
import type { SummonResult } from "./types";

const W = 1080;
const H = 1350;

function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((res, rej) => {
    const im = new Image();
    im.onload = () => res(im);
    im.onerror = () => rej(new Error(`Could not load ${src}`));
    im.src = src;
  });
}

function fit(ctx: CanvasRenderingContext2D, text: string, font: (px: number) => string, maxW: number, start: number, min = 24) {
  let px = start;
  ctx.font = font(px);
  while (ctx.measureText(text).width > maxW && px > min) { px -= 2; ctx.font = font(px); }
  return px;
}

export function statsFor(r: SummonResult): { label: string; value: string }[] {
  const f = (id: string) => r.findings.find((x) => x.id === id);
  const markers = f("unfinished-work");
  const large = f("large-files");
  const tests = f("testing");
  return [
    { label: "TODO/FIXME", value: markers?.available ? String(markers.value ?? 0) : "n/a" },
    { label: "FILES >500 LN", value: large?.available ? String(large.value ?? 0) : "n/a" },
    { label: "TEST FILES", value: tests?.available ? String(tests.value ?? 0) : "n/a" },
    { label: "QUESTS", value: String(r.quests.length) },
  ];
}

export async function renderCard(r: SummonResult): Promise<Blob> {
  await Promise.all([
    document.fonts.load("20px 'Press Start 2P'"),
    document.fonts.load("20px 'Pixelify Sans'"),
    document.fonts.load("20px 'Space Grotesk'"),
  ]);
  const art = await loadImage(`/art/${r.monster.artwork}.png`);
  const c = document.createElement("canvas");
  c.width = W; c.height = H;
  const ctx = c.getContext("2d");
  if (!ctx) throw new Error("Canvas is not available in this browser.");

  // background
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, COLORS.abyss); bg.addColorStop(0.55, "#171532"); bg.addColorStop(1, COLORS.abyss);
  ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
  const glow = ctx.createRadialGradient(W / 2, 560, 40, W / 2, 560, 560);
  glow.addColorStop(0, "rgba(240,166,207,0.28)"); glow.addColorStop(1, "rgba(240,166,207,0)");
  ctx.fillStyle = glow; ctx.fillRect(0, 0, W, H);

  // collectible borders
  ctx.strokeStyle = COLORS.legendary; ctx.lineWidth = 8; ctx.strokeRect(24, 24, W - 48, H - 48);
  ctx.strokeStyle = COLORS.arcane; ctx.lineWidth = 3; ctx.strokeRect(44, 44, W - 88, H - 88);
  ctx.fillStyle = COLORS.legendary;
  for (const [x, y] of [[24, 24], [W - 24, 24], [24, H - 24], [W - 24, H - 24]]) ctx.fillRect(x - 14, y - 14, 28, 28);

  // brand
  ctx.textAlign = "center"; ctx.textBaseline = "alphabetic";
  ctx.fillStyle = COLORS.legendary; ctx.font = "34px 'Press Start 2P'";
  ctx.fillText("DEBTSLAYER", W / 2, 112);
  ctx.fillStyle = COLORS.arcane; ctx.font = "600 20px 'Space Grotesk'";
  ctx.fillText(r.monster.archetype_label.split(" · ")[0].toUpperCase() + " · BESTIARY ENTRY", W / 2, 150);

  // art
  const ax = 150, ay = 176, as = 780;
  ctx.fillStyle = COLORS.abyss; ctx.fillRect(ax - 10, ay - 10, as + 20, as + 20);
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(art, ax, ay, as, as);
  ctx.strokeStyle = COLORS.legendary; ctx.lineWidth = 6; ctx.strokeRect(ax - 10, ay - 10, as + 20, as + 20);

  // identity
  ctx.fillStyle = COLORS.magic;
  fit(ctx, r.monster.name, (p) => `${p}px 'Pixelify Sans'`, 900, 68);
  ctx.fillText(r.monster.name, W / 2, 1018);
  ctx.fillStyle = "#d9d3ea";
  fit(ctx, r.monster.subtitle, (p) => `italic ${p}px 'Space Grotesk'`, 900, 30, 18);
  ctx.fillText(r.monster.subtitle, W / 2, 1060);
  ctx.fillStyle = COLORS.legendary;
  fit(ctx, r.repository, (p) => `${p}px 'Press Start 2P'`, 900, 22, 12);
  ctx.fillText(r.repository, W / 2, 1106);

  // stats
  const stats = statsFor(r);
  const sw = 214, gap = 16, sx = (W - (sw * 4 + gap * 3)) / 2, sy = 1132;
  stats.forEach((s, i) => {
    const x = sx + i * (sw + gap);
    ctx.fillStyle = COLORS.dungeon; ctx.fillRect(x, sy, sw, 92);
    ctx.strokeStyle = COLORS.arcane; ctx.lineWidth = 2; ctx.strokeRect(x, sy, sw, 92);
    ctx.fillStyle = COLORS.restoration; ctx.font = "30px 'Press Start 2P'";
    ctx.fillText(s.value, x + sw / 2, sy + 46);
    ctx.fillStyle = "#d9d3ea"; ctx.font = "600 16px 'Space Grotesk'";
    ctx.fillText(s.label, x + sw / 2, sy + 76);
  });

  // footer
  ctx.fillStyle = COLORS.legendary; ctx.font = "italic 600 26px 'Space Grotesk'";
  ctx.fillText(BRAND.cardFooter, W / 2, 1252);
  ctx.fillStyle = COLORS.arcane; ctx.font = "600 17px 'Space Grotesk'";
  ctx.fillText(BRAND.attribution + " · Bounded analysis, not a full audit", W / 2, 1282);

  return new Promise((res, rej) => c.toBlob((b) => (b ? res(b) : rej(new Error("PNG export failed."))), "image/png"));
}

export async function downloadCard(r: SummonResult) {
  const blob = await renderCard(r);
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `debtslayer-${r.repository.replace("/", "-")}.png`;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
  return blob;
}
