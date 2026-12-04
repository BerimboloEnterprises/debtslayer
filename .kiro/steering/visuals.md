---
inclusion: always
---

# DebtSlayer — Visual experience

## Art direction

Original retro RPG illustrations, readable silhouettes, midnight navy backgrounds, purple shadows, pink magic and selective gold accents. Avoid generic dashboards, glass effects, photorealism and excessive rounded cards. Keep the monster visually dominant.

## Experience layout

Landing: Oracle, canonical hero copy, repository input and primary CTA. Summoning: counter-rotating arcane rings, runes, particles and silhouette; progress reflects real events. Reveal: monster identity and art, evidence and attributes, Quest Journal. Desktop may use a three-column layout; mobile stacks naturally. Provide reduced-motion support and avoid flashing or artificial delays.

## Artwork workflow

Use original static illustrations generated through Bedrock Stable Image Control Sketch from simple programmatic sketches. Preserve Oracle, Hydra, Necromancer and Guardian; extend with the approved archetype catalogue. Maintain consistent framing and palette. Use CSS/SVG silhouettes and effects as fallback. Do not require runtime generation. Keep promotional artwork distinct from working application screenshots.

## Collectible card

Target 1080×1350 PNG using local assets and browser-side rendering. Include monster art, name, subtitle, repository, actual measurements, quest count, brand footer and truthful attribution. Exclude contributor names and source code. Ensure exported text is readable.

## Visual quality gate

Playwright supports navigation, DOM inspection, resizing and screenshot capture. Inspect landing, summoning, reveal, evidence, quests and export at desktop and mobile sizes. Check console errors, network failures, overflow, contrast, hierarchy and typography. Actual pixel inspection requires image content and a vision-capable model or human review; a file path is not visual inspection. Automatic screenshot delivery is unconfirmed. Iterate against acceptance criteria; no hackathon refinement timebox applies.

## Expanded visual system

Use the established palette and type hierarchy in brand.md. Display typography is for short headings, not long technical paragraphs. Prefer hard edges, pixel-inspired frames, restrained gold accents, strong contrast and clear hierarchy; no generic glassmorphism, photorealism, 3D or excessive rounded panels. Keep original assets and consistent full-body framing. Use original characters, not copied game sprites. Shared art prompt: original dark fantasy retro RPG illustration, authentic 16-bit inspiration, handcrafted shading, strong readable silhouette, midnight navy background, deep purple shadows, magical pink highlights, selective golden accents, premium collectible bestiary artwork, no text or watermark.

## Interaction and layouts

Landing is focused on one repository input. Summoning stages reflect real acquisition, scanning and inference events; never invent progress or delay a completed scan for spectacle. Use counter-rotating rings, geometric runes, pink eyes and particles with a short skippable reveal. Sound is optional and muted by default. Desktop reveal targets roughly 40% art, 25% evidence, 35% quests where space permits; mobile stacks without horizontal overflow. Evidence details are expandable and keyboard accessible.
Bestiary uses collectible art-led cards, not a generic table as the default. Evolution shows previous and current art, comparable deltas, commit references and a readable timeline. Guild raids show per-repository status and a prominent World Boss encounter with affected/assessed counts. Achievements use distinct iconography and rarity labels; do not rely on colour alone. Verdict presents Oracle portrait, threats, improvements, strengths and limitations. Engineering mode prioritises accessible tables and evidence. Radar charts only plot assessed domains; unknown is visibly missing, not zero.

## Export and accessibility

Keep original 1080×1350 card export working. New evolution and guild exports must exclude private data and identities by default; require explicit preview and permission for private exports. Test actual exported pixels, text wrapping and font loading. Support keyboard navigation, visible focus, reduced motion, contrast and screen reader status announcements. Do not use flashing effects. Inspect actual desktop/mobile screenshots after meaningful UI changes, iterate until acceptance or report remaining defects.
