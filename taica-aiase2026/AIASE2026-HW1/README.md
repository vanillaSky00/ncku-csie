---
name: render-pinterest-gallery-diary
description: Render content.md plus entry Markdown files into a modern Pinterest-style gallery website using Astro, React, and CSS. The site should display elegant rounded cards of mixed sizes in an artistic masonry layout, flip cards on hover to reveal a short intro, and navigate on click to detailed diary pages with related photos.
---

# Skill: Render a Pinterest-Style Modern Gallery Diary with Astro, React, and CSS

## Document Role

This `README.md` functions as the project’s skill/specification file for AI-assisted rendering.

It defines:
- the input files
- the rendering workflow
- the visual and interaction requirements
- the expected final output

## Purpose

Render a structured Markdown content set into a polished, modern, Pinterest-style gallery website using open-source tools only.

This skill is intended for gallery-like, image-forward, diary-based, or scrapbook-style experiences rather than documentation-style websites.

## Goal

Given:

* `content.md` as the master gallery manifest
* `entries/*.md` as one diary entry per card
* `assets/images/*` as image assets

generate a responsive static HTML website that:

* presents diary entries as elegant, rounded cards in a Pinterest-style masonry layout
* uses varied card sizes for visual rhythm
* flips cards on hover to reveal a short intro or teaser
* navigates on click to a dedicated diary detail page
* groups related photos under the same diary page
* preserves separation between content and rendering
* uses Astro for static generation and routing
* uses React only for isolated interactive card behavior
* uses CSS for layout, spacing, motion, and visual styling

## Recommended Visual Direction

Target an elegant, premium, image-led visual language inspired by modern gallery, fashion, and editorial portfolio sites.

Preferred mood:

* dark or muted background
* soft contrast
* large refined typography
* generous spacing
* rounded cards
* subtle borders or overlays
* gentle hover motion
* artistic but controlled asymmetry

The overall result should feel cinematic, modern, and curated rather than loud, cluttered, or playful.

## Inputs

### Required files

* `content.md`: master gallery file
* `entries/`: one Markdown file per diary card
* `assets/images/`: all image assets

### Entry file expectations

Each entry Markdown file should contain frontmatter like:

* `title`
* `slug`
* `cover`
* `images`
* `intro`
* `size`
* `order`

and a Markdown body containing the full diary content for the detail page.

## Output

The rendered website must include:

* a gallery landing page at `output/index.html`
* one detail page per diary entry
* static assets copied correctly so all images render

## Required Toolchain

Use the following open-source stack:

* `astro`
* `typescript`
* `@astrojs/react`
* `react`
* `react-dom`
* CSS modules or scoped CSS
* optional utility CSS only if already configured

Do not use MkDocs-style documentation theming for this skill.

## Directory Contract

The project is expected to use this structure:

* `content.md`
* `README.md`
* `entries/`
* `assets/images/`
* `output/`


The renderer may internally create and use:

* `src/pages/index.astro`
* `src/pages/[slug].astro`
* `src/layouts/BaseLayout.astro`
* `src/components/GalleryGrid.tsx`
* `src/components/GalleryCard.tsx`
* `src/components/DiaryDetail.astro`
* `src/styles/`

These implementation files control presentation only and must not become the main source of truth for the written content.

## Content Contract

### 1. Master File Role

Treat `content.md` as the required master gallery file.

It should define:

* gallery title
* gallery description
* ordering or listing of entry files

The renderer must read `content.md` first.

### 2. Entry File Role

Treat each file in `entries/` as one diary entry, one gallery card, and one detail page.

Each entry may include:

* one `cover` image for the gallery card
* one or more `images` for the detail page
* one `intro` used for hover reveal
* one Markdown body used as the full diary text

### 3. Image Grouping Rule

If multiple photos belong to the same story, performance, or diary theme, they must remain grouped under the same entry file.

Do not split one diary story into multiple detail pages only because multiple photos exist.

### 4. Preservation Rule

The renderer must:

* preserve the meaning and tone of the content
* preserve entry ordering unless the frontmatter explicitly changes it
* not invent large new prose
* not hardcode full diary text into React components

## Input Discovery Rules

The renderer must process files in this order:

1. read `content.md`
2. locate the list of referenced entry Markdown files
3. load each file from `entries/`
4. extract frontmatter and body content
5. resolve each referenced image path in `assets/images/`
6. validate that all referenced files exist before rendering

If an image is missing, report the issue clearly instead of silently skipping it.

## Page Model

The site must contain two page types:

### A. Gallery Index Page

This page presents all diary entries as cards in a Pinterest-style gallery.

Each card should show:

* cover image
* title
* optional year or category
* hover flip state with short intro text

Clicking a card must navigate to the corresponding diary detail page.

### B. Diary Detail Page

Each detail page should display:

* entry title
* intro or subtitle
* related photo gallery from the `images` list
* full diary body content
* optional back link to the gallery page

The detail page should feel immersive and elegant, not like a generic blog template.

## Layout Rules

### 1. Gallery Layout

The gallery landing page must use a masonry-like or collage-like layout.

Requirements:

* mixed card heights and widths
* artistic staggered arrangement
* rounded corners
* strong spacing rhythm
* responsive behavior across desktop, tablet, and mobile
* support approximately 10–30 cards on a page

Avoid a rigid equal-height grid unless no masonry implementation is possible.

### 2. Card Size System

Use entry frontmatter field `size` to influence visual layout.

Suggested supported values:

* `small`
* `medium`
* `tall`
* `wide`
* `featured`

The renderer should translate these values into different card spans, heights, or aspect ratios.

### 3. Card Styling

Each gallery card should feel premium and elegant.

Preferred characteristics:

* rounded corners
* image-first design
* subtle overlay or gradient for readability
* restrained shadow or border treatment
* hover lift or image zoom only if subtle

Do not use harsh neon effects, heavy glassmorphism, or cluttered visual decoration.

### 4. Flip Interaction

Each gallery card should support a hover reveal behavior.

Preferred behavior:

* front side: image-focused visual card
* hover state: reveal short intro text
* transition: smooth and lightweight
* click: navigate to detail page

The flip effect may be implemented as:

* a true 3D flip card, or
* a refined overlay transition that reads like a flip/reveal

Favor elegance and readability over gimmicky motion.

### 5. Detail Page Layout

The diary detail page should include:

* large title area
* related photo section
* readable diary text area
* balanced spacing
* optional metadata strip

It should feel like an intimate gallery note or diary page.

## Typography Rules

Use typography that feels modern and curated.

Requirements:

* prominent display heading for gallery title
* strong title hierarchy on detail pages
* readable line length for body content
* consistent spacing between sections
* refined sans-serif default, unless another font system is already installed

Typography should feel clean and premium rather than playful or heavily stylized.

## Color and Mood Rules

Preferred visual palette:

* dark charcoal, deep navy, warm black, or muted neutral background
* light text with sufficient contrast
* restrained accent colors
* image colors should remain the main visual highlight

Do not use bright multicolor UI palettes unless explicitly requested by content.

## Navigation Rules

Navigation should remain minimal and elegant.

Preferred elements:

* compact site title or top bar
* back navigation from detail page
* no docs sidebar
* no large documentation table of contents

## React Usage Rules

Use React only for isolated interactive components, especially:

* `GalleryCard`
* optional `GalleryGrid`
* hover/reveal logic
* card motion behavior

Do not build the whole site as a full React SPA unless absolutely necessary.

Astro should remain responsible for:

* page routing
* static generation
* layout composition
* detail page generation

## CSS Rules

Preferred styling approach:

* CSS modules or scoped styles
* clear spacing scale
* reusable color tokens
* responsive breakpoints
* smooth hover transitions
* minimal but intentional motion

Use CSS to control:

* masonry rhythm
* rounded widget appearance
* image cropping and aspect ratio
* card hover states
* typography spacing
* detail page layout

## Accessibility Rules

The final site must remain usable and readable.

Requirements:

* semantic heading structure
* clickable cards must remain keyboard reachable
* image alt text when available
* sufficient contrast for text overlays
* hover information should not be the only way to access critical text
* detail navigation must remain obvious

## Build Steps

Execute the following steps exactly in order.

### 1. Install dependencies

Run:

`npm install`

If Astro or React integration is missing, install:

`npm install astro @astrojs/react react react-dom`

### 2. Prepare source structure

Ensure these directories exist:

* `src/pages`
* `src/layouts`
* `src/components`
* `src/styles`
* `output`

Create them if missing.

### 3. Create page files

Create or update:

* `src/pages/index.astro` for the gallery landing page
* `src/pages/[slug].astro` for diary detail pages

### 4. Create layout and component files

Create or update:

* `src/layouts/BaseLayout.astro`
* `src/components/GalleryCard.tsx`
* `src/components/GalleryGrid.tsx` or equivalent
* any supporting CSS files

### 5. Load and map content

Read `content.md` first.

Then:

* resolve the listed entry files in `entries/`
* parse frontmatter and Markdown body from each entry
* use `cover`, `intro`, `size`, `title`, and `slug` for gallery cards
* use `images` and Markdown body for detail pages

### 6. Implement gallery page

Build the gallery landing page so that it:

* renders all entries in an artistic masonry or collage layout
* uses rounded mixed-size cards
* reveals intro text on hover
* links each card to its corresponding detail page

### 7. Implement detail pages

Generate one page per entry so that each page:

* displays the entry title
* renders the related image set from `images`
* renders the full Markdown body
* includes navigation back to the main gallery

### 8. Run local preview

Run:

`npm run dev`

Verify the site starts and the gallery plus detail pages render correctly.

### 9. Build the site

Run:

`npm run build`

### 10. Export final output

After the build completes, place the final rendered static site in `output/`.

If Astro outputs to `dist/`, copy the built contents into `output/`.

### 11. Validate final result

Confirm all of the following:

* `output/index.html` exists
* all cards render with images
* hover reveal works
* clicking a card opens the correct detail page
* related photos appear on the correct diary page
* layout remains responsive
* content is still sourced from Markdown files

## Success Criteria

A successful result must:

* produce a Pinterest-style gallery landing page
* show mixed-size elegant rounded widgets
* reveal short intro text on hover
* navigate to detailed diary pages on click
* group related photos under the same diary entry
* preserve content and presentation separation
* use open-source tools only
* feel modern, polished, and intentional

## Constraints

* do not use a documentation-style layout
* do not flatten all entries into one long article page
* do not manually hardcode diary content into components
* do not make all cards the same size unless forced by technical limits
* do not overuse animations
* do not let hover effects reduce readability
* do not depend on proprietary website builders

## Preferred Interpretation for AI-Graded Assignment

When choosing between multiple visually attractive options, prioritize the version that feels:

* clear
* coherent
* elegant
* technically structured
* reproducible
* content-aware

For AI evaluation, a restrained premium gallery style will likely score better than a chaotic or overly experimental design.

Favor polished modern editorial Pinterest-style composition over exaggerated decorative effects.
