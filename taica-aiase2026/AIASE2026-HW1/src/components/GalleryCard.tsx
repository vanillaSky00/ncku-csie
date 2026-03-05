export interface Entry {
  title: string;
  slug: string;
  cover: string;
  intro: string;
  size?: string;
  year?: number;
  category?: string;
}

function resolveImage(p: string): string {
  // "assets/images/foo.jpg" → "/images/foo.jpg"
  // publicDir is ./assets, so assets/ contents are served at /
  return '/' + p.replace(/^assets\//, '');
}

export default function GalleryCard({ entry }: { entry: Entry }) {
  const sizeClass = `card-size-${entry.size || 'medium'}`;

  return (
    <a
      href={`/${entry.slug}`}
      className={`gallery-card ${sizeClass}`}
      aria-label={`${entry.title} — ${entry.intro}`}
    >
      <div className="card-inner">
        <div className="card-front">
          <img
            src={resolveImage(entry.cover)}
            alt={entry.title}
            loading="lazy"
          />
          <div className="card-overlay">
            <h2 className="card-title">{entry.title}</h2>
            {entry.year && <span className="card-meta">{entry.year}</span>}
          </div>
        </div>
        <div className="card-back" aria-hidden="true">
          <p className="card-intro">{entry.intro}</p>
          <span className="card-cta">View entry →</span>
        </div>
      </div>
    </a>
  );
}
