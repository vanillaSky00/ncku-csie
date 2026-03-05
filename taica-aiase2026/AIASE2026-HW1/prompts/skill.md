## Content File Strategy

Treat `content.md` as the required master content file.

`content.md` must define:
- the gallery title
- the gallery description
- the ordering of entries
- the list of Markdown entry files to include

Each listed entry Markdown file represents one gallery card and one detail page.

The renderer must:
- read `content.md` first
- resolve all referenced entry Markdown files
- extract frontmatter and body content from each entry
- use frontmatter for gallery cards
- use body content for detail pages