import GalleryCard, { type Entry } from './GalleryCard';

interface GalleryGridProps {
  entries: Entry[];
}

export default function GalleryGrid({ entries }: GalleryGridProps) {
  return (
    <section className="gallery-grid" aria-label="Gallery entries">
      {entries.map((entry) => (
        <GalleryCard key={entry.slug} entry={entry} />
      ))}
    </section>
  );
}
