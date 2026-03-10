"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

import type { Paper } from "../lib/api";
import { messages, type Lang } from "../lib/i18n";

type Props = {
  papers: Paper[];
  lang: Lang;
};

export default function ArchiveExplorer({ papers, lang }: Props) {
  const m = messages[lang];
  const [selectedTag, setSelectedTag] = useState<string>("all");
  const [openCategory, setOpenCategory] = useState<string | null>(null);
  const palette = useMemo(
    () => [
      { border: "#2D6B3F", bg: "#f4f8f5" },
      { border: "#808A80", bg: "#f6f7f6" },
      { border: "#D4A020", bg: "#fbf8ef" },
      { border: "#E85D45", bg: "#fdf5f3" },
      { border: "#C8C0AD", bg: "#faf8f4" }
    ],
    []
  );

  const allTags = useMemo(() => {
    const tags = new Set<string>();
    for (const paper of papers) {
      for (const tag of paper.tags) {
        tags.add(tag);
      }
    }
    return ["all", ...Array.from(tags).sort()];
  }, [papers]);

  const filtered = useMemo(() => {
    if (selectedTag === "all") return papers;
    return papers.filter((p) => p.tags.includes(selectedTag));
  }, [papers, selectedTag]);

  const grouped = useMemo(() => {
    const map = new Map<string, Paper[]>();
    for (const item of filtered) {
      const primary = item.tags[0] ?? "uncategorized";
      const existing = map.get(primary) ?? [];
      existing.push(item);
      map.set(primary, existing);
    }
    return Array.from(map.entries());
  }, [filtered]);
  const styleForCategory = (category: string) => {
    const seed = Array.from(category).reduce((sum, ch) => sum + ch.charCodeAt(0), 0);
    return palette[seed % palette.length];
  };

  return (
    <>
      <section className="card">
        <h2 className="section-title">{m.archive.exploreByTags}</h2>
        <div className="tags">
          {allTags.map((tag) => (
            <button
              key={tag}
              type="button"
              className={`chip ${selectedTag === tag ? "chip-active" : ""}`}
              onClick={() => setSelectedTag(tag)}
            >
              {tag === "all" ? (lang === "zh" ? "全部" : "all") : tag}
            </button>
          ))}
        </div>
      </section>

      {grouped.map(([category, groupPapers]) => {
        const isOpen = openCategory === category || openCategory === null;
        const titleStyle = styleForCategory(category);
        return (
          <section key={category} className="group-block">
            <button
              type="button"
              className="category-toggle"
              onClick={() => setOpenCategory(openCategory === category ? null : category)}
            >
              <span className="group-title" style={{ borderColor: titleStyle.border, background: titleStyle.bg, color: titleStyle.border }}>
                {category}
              </span>
              <span className="muted">
                {groupPapers.length} {m.archive.papers}
              </span>
            </button>

            {isOpen
              ? groupPapers.map((paper, idx) => (
                  <article className="card fade-in" key={paper.id} style={{ animationDelay: `${idx * 40}ms` }}>
                    <h3>{paper.title}</h3>
                    <p className="muted">
                      {paper.venue ?? m.paperCard.arxiv} · {m.archive.score} {paper.score?.toFixed(2) ?? m.paperCard.na} · {m.archive.published}{" "}
                      {paper.published_date ?? m.paperCard.na}
                    </p>
                    <p className="meta-line">
                      <strong>{m.archive.finalVenue}:</strong>{" "}
                      {paper.venue && paper.venue !== "arXiv" ? paper.venue : m.archive.preprint}
                    </p>
                    <p>{paper.explanation?.tldr ?? paper.abstract}</p>
                    <div className="actions-row">
                      <span className="dot dot-green" aria-hidden="true" />
                      <a href={paper.url_arxiv ?? "#"} target="_blank" rel="noreferrer">
                        {m.paperCard.arxiv}
                      </a>
                      <span className="dot dot-sand" aria-hidden="true" />
                      <a href={paper.url_pdf ?? "#"} target="_blank" rel="noreferrer">
                        {m.paperCard.pdf}
                      </a>
                      {paper.repo_url ? (
                        <>
                          <span className="dot dot-stone" aria-hidden="true" />
                          <a href={paper.repo_url} target="_blank" rel="noreferrer">
                            {m.paperCard.githubRepo}
                          </a>
                        </>
                      ) : null}
                      {paper.project_url ? (
                        <>
                          <span className="dot dot-gold" aria-hidden="true" />
                          <a href={paper.project_url} target="_blank" rel="noreferrer">
                            {m.paperCard.projectPage}
                          </a>
                        </>
                      ) : null}
                    </div>
                    {paper.demo_media_url ? (
                      <div className="media-preview">
                        {paper.demo_media_url.includes("youtube.com/embed/") || paper.demo_media_url.includes("player.vimeo.com/") ? (
                          <iframe
                            className="media-frame media-iframe"
                            src={paper.demo_media_url}
                            title={m.paperCard.projectDemoVideo}
                            loading="lazy"
                            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                            allowFullScreen
                          />
                        ) : paper.demo_media_url.endsWith(".mp4") || paper.demo_media_url.endsWith(".webm") ? (
                          <video className="media-frame" src={paper.demo_media_url} controls muted loop playsInline preload="metadata" />
                        ) : (
                          <img className="media-frame" src={paper.demo_media_url} alt={m.paperCard.projectDemoImage} loading="lazy" />
                        )}
                      </div>
                    ) : (
                      <div className="media-preview media-placeholder">
                        <p className="muted">{m.archive.visualizationPending}</p>
                      </div>
                    )}
                    <div className="tags">
                      {paper.tags.map((tag) => (
                        <span key={tag} className="tag">
                          {tag}
                        </span>
                      ))}
                    </div>
                  </article>
                ))
              : null}
          </section>
        );
      })}

      <Link className="inline-cta nav-link" href="/">
        <span className="dot dot-coral" aria-hidden="true" />
        {m.archive.backToday}
      </Link>
    </>
  );
}

