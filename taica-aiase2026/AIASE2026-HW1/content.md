# Yuzuru Hanyu

> **File role:** This is the **editorial brief and site manifest** for the gallery.
> It defines narrative tone, gallery organization, and the relationship between gallery cards and detail pages.
> It is NOT a build specification — rendering rules live in `README.md`.

---

## What This Gallery Is

This is a personal visual diary, not a facts archive.

Each entry documents a program or performance moment — but the purpose is not to catalog.
It is to capture a feeling, a compositional impression, a reason why a specific performance stayed with you.

The gallery should feel like a curated editorial, assembled by someone who watches closely and writes carefully.

---

## On Watching Yuzuru Hanyu

What draws me to this subject is not the medal count or the technical records, though both are extraordinary. It is something harder to name: a quality of *presence* on ice that makes the rink feel inhabited differently than other skaters make it feel. When he skates, the space seems to reorganize itself around his movement. The edges carry intention. The pauses carry weight.

I have watched figure skating long enough to separate what is merely impressive from what is *moving*. Yuzuru Hanyu belongs in a small category of performers — across any art form — where the technical and the emotional are not in negotiation. They are the same thing. A precisely placed edge is also an emotional act. A held position before a jump is also a compositional choice.

> The programs in this gallery are not ranked by score. They are arranged by what each one *says* — by the particular atmosphere it creates and leaves behind.

What I am attempting in this diary is not analysis and not biography. It is closer to **notation**: writing down what the eye and the body register when watching a great skate, before that impression dissolves into mere memory of an event.

### What this diary is not

~~A performance log with scores and placements~~ — that information is available everywhere. This gallery is for what scores cannot measure: the *sensation* a program leaves behind, the image that stays in the mind long after the rink lights come up.

Some of these performances I have watched dozens of times. Others I return to rarely, because they ask something of the viewer and I am not always ready to give it. That distinction matters. A program worth keeping in a diary is one that keeps *doing* something to you — that is not exhausted by familiarity.

---

## Gallery Tone

The writing and presentation across the site share a consistent voice:

### Voice Principles

- **Intimate, not encyclopedic.** Entries are personal observations, not Wikipedia summaries.
  - Avoid: external press framing, biographical summaries, result-focused sentences
  - Prefer: *felt impressions*, compositional detail, why it stayed with you
- **Lyrical but precise.** Language should be spare and exact — not flowery, not vague.
- **Visual-first thinking.** Every word is aware of what the images are doing beside it.
- **Restraint over spectacle.** The site should *glow*, not shout.

> "The performance doesn't shout — it glows."

This applies equally to the writing and the visual design.

---

## Gallery Cards → Detail Pages: Narrative Relationship

Each gallery card on the homepage is an **emotional invitation**, not a thumbnail index.

- The card shows: cover image, title, year, tag chips
- The hover popover offers: a brief preview (video or image) + a 2–4 line intro that teases rather than summarizes
- The card should make the viewer want to read the full entry

Each detail page is the **full essay** that the card promised.

- It tells the story of why this program matters
- It uses images as part of the argument, not as decoration appended at the end
- It reads like a designed article, with visual rhythm and editorial intent

The relationship is: **card = invitation / detail page = essay**.

```mermaid
flowchart LR
    A[Gallery Card] -->|hover| B[Preview Popover]
    B -->|click| C[Detail Essay]
    A -->|click| C
    C --> D[← Back to Gallery]
```

---

## Gallery Entries (Manifest)

- entries/01-romeo-and-juliet.md
- entries/02-origin.md
- entries/03-otonal.md
- entries/04-let-me-entertain-you.md
- entries/05-notte-stellata-gala-tribute.md
- entries/06-chopin-ballade-no-1.md
- entries/07-seimei.md
- entries/08-hope-and-legacy.md
- entries/09-lets-go-crazy.md
- entries/10-heaven-and-earth.md

---

## Gallery Notes

This diary focuses on:

- choreography that feels like storytelling
- musical phrasing and breath-like timing
- emotional atmosphere captured through images

### Compositional Priorities

When composing a detail page, visual weight should be distributed in this order:

1. Prose establishes emotional context
2. Lead media introduces the performance world
3. Inset images reinforce specific moments in the text
4. Closing prose reflects — rather than summarizes

Target lead image display width: approximately $\frac{2}{3}$ of page width.
Inset images: $\frac{1}{3}$ to $\frac{1}{2}$ of page width.

---

## Program Index

| Entry | Year | Mood | Tags |
|---|---:|---|---|
| Romeo and Juliet | 2012 | Tragic, youthful intensity | Worlds · FS · Tragedy |
| Origin | 2019 | Dark, dramatic power | Dramatic · Dark · Power |
| Otonal | 2019 | Lyrical, dawn-soft | Lyrical · SP · Soft |
| Let Me Entertain You | 2021 | Wild, rock-stage charisma | EX · Rock · Charisma |
| Notte Stellata Gala Tribute | 2023 | Prayerful, light-filled tribute | Gala · Tribute · Light |
| Chopin Ballade No. 1 | 2018 | Elegant, aching control | Olympics · FS · Chopin |
| Seimei | 2015 | Mythic ritual, commanding force | Mythic · FS · Ritual |
| Hope and Legacy | 2017 | Bright transcendence | Worlds · FS · Light |
| Let's Go Crazy | 2017 | Swagger, electric playfulness | Worlds · SP · Prince |
| Heaven and Earth | 2020 | Samurai solitude, vastness | FS · Samurai · Solitude |

---

## Editorial Notes on Entry Layout Hints

Some entries carry a `layout_hint` in their frontmatter.
The rendering engine should use this to bias the article body composition:

| `layout_hint` value | Composition bias |
|---|---|
| `video-led` | Lead with video; the body should be more text-heavy after |
| `text-heavy` | Prioritize prose rhythm; images appear as insets, not focal points |
| `image-woven` | Distribute images generously throughout body using asymmetric layouts |
| (none) | Default editorial article pattern per MODULE L |

### Applying Hints in Practice

The `layout_hint` field belongs in entry frontmatter alongside `size` and `coverPosition`. Example:

```yaml
layout_hint: "image-woven"
coverPosition: "50% 20%"
tags: ["Lyrical", "SP", "Dawn"]
```

Choose a hint using this priority order:

1. Entry has `previewVideo` → prefer `video-led`
2. `images[]` contains three or more items → prefer `image-woven`
3. Prose is the dominant emotional layer → use `text-heavy`
4. None of the above → omit `layout_hint` and use the default pattern

---

## Content Checklist

- [x] Each entry has `cover` + `intro`
- [x] Each entry groups related images under `images[]`
- [x] Add `tags` to every entry (1–6)
- [x] Add `layout_hint` to key entries (optional, see above)
- [ ] Add preview videos to remaining entries (optional)
- ~~Collect all entry images into a bottom photo grid~~ *(deprecated — images must be woven throughout the article body per MODULE L)*

---

## One Example Image Reference

![Gallery cover example](assets/images/03-otonal-01.jpg)

---

## Links

- [Astro — Documentation](https://docs.astro.build/)
- [React — Documentation](https://react.dev/)
- [Material Symbols (optional icons)](https://fonts.google.com/icons)
