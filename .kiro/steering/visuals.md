---
inclusion: always
---

# DebtSlayer — Visual Experience

Brand identity decisions are defined in brand.md.

## Artwork

All artwork is generated with Amazon Bedrock and shipped as static assets in `frontend/public/art`. No images are generated at runtime.

| Asset | File | Used for |
|---|---|---|
| Ergo the Oracle | `oracle.png` | Landing, summoning and commentary panels |
| Hydra | `hydra.png` | Oversized-file archetype |
| Necromancer | `necromancer.png` | Unfinished-work and missing-test archetype |
| Guardian | `guardian.png` | Healthy repositories |

### Production method

`scripts/generate_art.py` draws primitive reference sketches with Pillow and sends them to Stable Image Control Sketch (`us.stability.stable-image-control-sketch-v1:0`, `us-east-1`, `InvokeModel`) with the `pixel-art` preset, control strength 0.35 and PNG output at 512×512. All four images were generated in one concurrent run and used without regeneration. Each prompt shares one style direction: dark fantasy 16-bit illustration, midnight navy background, purple shadows, pink highlights, gold accents, full figure, no text.

The same files are used in the monster showcase and the exported bestiary card.

## Landing

Branding, Ergo with a speech bubble, the canonical headline, a repository input, the summon action, example repositories and an animated fog and particle backdrop. The primary interaction is visible without scrolling on desktop.

## Summoning ritual

Layered CSS and SVG: counter-rotating rune rings, geometric ritual symbols, pulsing energy, rising particles and a shadow figure with glowing eyes. The shadow figure is deliberately archetype-neutral. Its reveal advances only when a backend stage completes. Stages: entering the dungeon, reading ancient scrolls, investigating the ruins, measuring dark energy, consulting the Oracle, the beast awakens. A discovery log lists measured values as they arrive. There is no artificial waiting beyond a 0.6 s reveal transition.

## Monster showcase

Desktop uses three columns (monster 40%, engineering attributes 25%, Quest Journal 35%). Below 1100 px the showcase spans the top and the other columns sit side by side; below 800 px the layout is a single column.

- Monster: large framed artwork with idle motion, reveal animation, archetype badge, name, subtitle, lore, heuristic threat level and Ergo's commentary.
- Attributes: four headline measurements plus expandable findings that show method, evidence and limitations.
- Quests: priority, effort, flavour, objective, evidence, steps and victory condition, with copy and issue actions.

## Bestiary card

Rendered on a canvas at 1080×1350 from local artwork and bundled fonts. It contains branding, the monster artwork, name, subtitle, repository, four measurements (TODO/FIXME markers, files over 500 lines, test files, quest count), the footer and the Ergo attribution. It excludes source code and contributor names. The user previews the card and downloads a PNG. Native sharing is not implemented.

## Motion and accessibility

Animations are CSS and SVG. `prefers-reduced-motion` disables animations and transitions. There is no flashing and no audio. Controls have visible focus styles and the input has an accessible label.

## Verification

Playwright was used to verify the landing page, summoning, monster reveal, quest journal, card export, mobile layout (390 px), console errors and horizontal overflow for four real repositories. Screenshots are stored in `shots/`. The landing, summoning, result and mobile screens, the `pallets/click` card, and the full result pages for the other three repositories were reviewed as inline images. The exported cards for the other three repositories were captured but not individually reviewed.

## Exclusions

Runtime image generation, procedural sprite engines, custom game engines, WebGL and execution of generated rendering code.
