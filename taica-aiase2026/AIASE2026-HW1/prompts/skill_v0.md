---
name: render-modern-gallery-html
description: Render a Markdown content file into a modern editorial gallery-style HTML webpage using Astro and open-source tooling. Use when asked to turn content.md into a polished visual webpage with strong typography, image-led layout, responsive design, and optional lightweight React components.
---


# Skill: Render Markdown Content into a Modern Gallery HTML Website with Astro

## Purpose

Render a standalone Markdown file into a visually striking, modern gallery-style HTML website using open-source tools only.

This skill is intended for image-forward, editorial, portfolio, diary, exhibition, or fan-page layouts rather than documentation-style sites.

## Goal

Given a source content file `content.md`, generate a polished static HTML site that:

- feels like a modern gallery or portfolio webpage
- uses strong typography, asymmetrical layout, image blocks, and generous spacing
- works well on desktop and mobile
- preserves separation between content and presentation
- keeps `content.md` as the single source of truth
- uses Astro for layout composition and static generation
- optionally uses React only for isolated interactive UI elements

## Recommended Visual Direction

Target a dark, high-contrast, editorial aesthetic inspired by modern photography portfolio websites:

- oversized headline typography
- modular grid sections
- layered or offset images
- minimal navigation
- strong whitespace
- refined hover effects
- restrained accent usage
- cinematic, gallery-like presentation

The final output should feel premium, modern, and image-led rather than like a blog or docs page.

## Inputs

- `content.md`: the main content source
- `assets/`: local images and media files
- optional:
  - `styles/`: additional CSS if needed
  - frontmatter metadata in `content.md`

## Output

- a rendered static HTML site
- final entry page should be generated as:
  - `output/index.html`

## Required Toolchain

Use the following open-source stack:

- `astro`
- `typescript`
- CSS modules or global CSS
- optional:
  - `@astrojs/react` for isolated interactive components
  - `@astrojs/mdx` if richer markdown components are needed

## Directory Assumptions

The project may be organized like this:

- `content.md`
- `assets/`
- `output/`
- `package.json`
- `skill.md`

When implementing with Astro, the renderer may internally create and use:

- `src/pages/index.astro`
- `src/layouts/BaseLayout.astro`
- `src/components/`
- `src/styles/`
- `src/content/`

The AI may copy or transform `content.md` into the Astro content layer or load it directly, but it must preserve the original content meaning and structure.

## Content Contract

Treat `content.md` as the single source of truth.

The AI must:

- preserve the meaning, tone, and ordering of the content
- preserve headings, paragraphs, lists, blockquotes, and image references
- not rewrite content unless required for valid parsing
- not inject large amounts of invented marketing text
- not hardcode the full content directly into layout files

Presentation must be controlled by layout, components, and CSS rather than by modifying the prose itself.

## Rendering Strategy

The renderer should convert Markdown structure into a modern gallery page using semantic mappings like these:

- H1 → hero title
- first paragraph after H1 → intro deck / lead paragraph
- H2 sections → major editorial panels
- H3 sections → sub-blocks, captions, or side notes
- blockquotes → highlighted pull quotes
- images → gallery panels, feature images, or split-grid media blocks
- bullet lists → metadata, program notes, tags, or highlights
- horizontal rules → visual section breaks

The AI should prefer composition through reusable layout sections rather than one long plain article column.

## Layout Rules

### 1. Hero Section

The top of the page should feel visually strong.

Use:
- an oversized title
- a compact top nav or site mark
- a short introductory paragraph
- one featured image or layered media block
- optional subtitle / date / category metadata

The hero should immediately establish a gallery or exhibition mood.

### 2. Editorial Grid

Below the hero, place content into modular grid sections.

Possible patterns:
- two-column text + image
- full-width image strip
- staggered gallery cards
- alternating left/right composition
- caption-like side text next to large media

Avoid a plain single narrow blog column for the entire page.

### 3. Image Presentation

Images are central to the design.

Render images with these priorities:
- preserve aspect ratio
- crop only when visually necessary
- allow large image blocks
- allow offset and layered placement
- support captions if present
- use subtle hover motion only if it does not distract
- ensure responsive resizing on mobile

### 4. Typography

Typography should be bold and modern.

Requirements:
- oversized display heading for hero
- clear heading hierarchy
- clean sans-serif styling by default
- compact but readable body width
- enough spacing to feel premium rather than crowded
- strong contrast, especially on dark backgrounds

### 5. Color and Mood

Default visual direction:
- dark background
- light typography
- subtle grid or divider lines are allowed
- accent colors should come from images or a restrained highlight color

Do not use loud rainbow palettes or playful UI colors unless the content explicitly asks for it.

### 6. Navigation

Navigation should be minimal.

Preferred:
- small top nav
- anchor links to major sections when useful
- no documentation sidebar
- no docs-style table of contents unless the content is very long

### 7. Motion and Interactivity

Use motion sparingly.

Allowed:
- fade-in on section reveal
- image hover zoom
- subtle parallax or translate effect
- carousel only for clearly grouped image sets

Do not require JavaScript for core reading functionality.

If React is used, it must only enhance isolated interactive widgets.

### 8. Accessibility

The output must remain accessible.

Requirements:
- semantic headings
- alt text for images when available
- keyboard-accessible nav and links
- sufficient color contrast
- no text embedded only inside images when it should be readable as HTML text

## Modern Gallery Section Patterns

The AI may compose the page from these reusable section types:

### A. Hero Showcase
Large title + intro + feature image

### B. Split Editorial Section
Text on one side, image on the other

### C. Staggered Gallery Row
Several images/cards with uneven visual rhythm

### D. Pull Quote Break
Large quote used as visual breathing space

### E. Full-Bleed Image Break
Wide media section between text blocks

### F. Metadata Strip
Compact list of date, theme, tags, program, or notes

### G. Closing Reflection
Quiet text-heavy section near the end

## Content-to-Component Mapping

The AI should map content into components such as:

- `BaseLayout`
- `TopNav`
- `HeroSection`
- `EditorialSection`
- `GalleryGrid`
- `PullQuote`
- `ImagePanel`
- `ClosingSection`

These components control appearance only.
They must not become a second source of truth for the written content.

## Styling Rules

Preferred styling approach:

- CSS modules or scoped component styles
- optional global design tokens for spacing, typography, and colors
- consistent spacing scale
- subtle borders, lines, or overlays are acceptable
- avoid overusing shadows
- avoid default browser styling

The visual result should resemble a curated portfolio site, not a default markdown renderer.

## Build Steps

1. Install dependencies:
   - `npm install`
2. Ensure Astro is configured
3. Load or transform `content.md` into the Astro page pipeline
4. Build the site using:
   - `npm run build`
5. Export final static assets
6. Place final built HTML output in `output/` if required by the assignment

## Success Criteria

A successful render:

- produces a static HTML website from `content.md`
- looks like a modern editorial/gallery page
- is responsive across screen sizes
- keeps content and presentation separated
- uses open-source tooling only
- can be reproduced from a clean environment
- does not degrade into a plain documentation layout

## Constraints

- Do not use MkDocs-style documentation layout
- Do not manually hardcode all content into HTML
- Do not rewrite the content into a different article
- Do not depend on proprietary site builders
- Do not overload the page with unnecessary animations
- Do not require React for the entire page

## Preferred Interpretation for Fan Diary or Art Diary Content

If the content is emotional, reflective, artistic, or diary-like, render it as an exhibition-style editorial page.

Prioritize:
- atmosphere
- pacing
- image prominence
- elegant typography
- section rhythm
- cinematic visual balance

This mode is especially appropriate for a Yuzuru Hanyu fan diary, performance reflection page, visual scrapbook, or themed gallery essay.