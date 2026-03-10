"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

import type { Paper } from "../lib/api";

type Props = {
  papers: Paper[];
};

export default function ArchiveExplorer({ papers }: Props) {
  const [selectedTag, setSelectedTag] = useState<string>("all");
  const [openCategory, setOpenCategory] = useState<string | null>(null);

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

  return (
    <>
      <section className="card">
        <h2>Explore by tags</h2>
        <div className="tags">
          {allTags.map((tag) => (
            <button
              key={tag}
              type="button"
              className={`chip ${selectedTag === tag ? "chip-active" : ""}`}
              onClick={() => setSelectedTag(tag)}
            >
              {tag}
            </button>
          ))}
        </div>
      </section>

      {grouped.map(([category, groupPapers]) => {
        const isOpen = openCategory === category || openCategory === null;
        return (
          <section key={category} className="group-block">
            <button
              type="button"
              className="category-toggle"
              onClick={() => setOpenCategory(openCategory === category ? null : category)}
            >
              <span className="group-title">{category}</span>
              <span className="muted">{groupPapers.length} papers</span>
            </button>

            {isOpen
              ? groupPapers.map((paper, idx) => (
                  <article className="card card-hover fade-in" key={paper.id} style={{ animationDelay: `${idx * 40}ms` }}>
                    <h3>{paper.title}</h3>
                    <p className="muted">
                      {paper.venue ?? "arXiv"} · score {paper.score?.toFixed(2) ?? "N/A"} · public {paper.published_date ?? "N/A"}
                    </p>
                    <p className="meta-line">
                      <strong>Final venue:</strong> {paper.venue && paper.venue !== "arXiv" ? paper.venue : "Preprint / not finalized"}
                    </p>
                    <p>{paper.explanation?.tldr ?? paper.abstract}</p>
                    <p>
                      <a href={paper.url_arxiv ?? "#"} target="_blank" rel="noreferrer">
                        arXiv
                      </a>{" "}
                      ·{" "}
                      <a href={paper.url_pdf ?? "#"} target="_blank" rel="noreferrer">
                        PDF
                      </a>
                    </p>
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

      <Link className="nav-link" href="/">
        Back to today
      </Link>
    </>
  );
}

