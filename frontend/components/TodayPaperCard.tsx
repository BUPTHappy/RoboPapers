"use client";

import { useState } from "react";

import type { Paper } from "../lib/api";
import { messages, type Lang } from "../lib/i18n";

type Props = {
  paper: Paper;
  lang: Lang;
};

export default function TodayPaperCard({ paper, lang }: Props) {
  const m = messages[lang].paperCard;
  const [activeTab, setActiveTab] = useState<"overview" | "publication" | "analysis">("overview");
  const media = paper.demo_media_url ?? "";
  const isVideo = media.endsWith(".mp4") || media.endsWith(".webm");
  const isEmbed = media.includes("youtube.com/embed/") || media.includes("player.vimeo.com/");

  return (
    <article className="card">
      <h2>{m.todayPaper}</h2>
      <p>
        <strong>{paper.title}</strong>
      </p>
      <p className="muted">
        {paper.venue ?? m.arxiv} · {paper.published_date ?? m.unknownDate}
      </p>
      <p>{paper.explanation?.tldr ?? paper.abstract}</p>

      <div className="actions-row">
        <span className="dot dot-green" aria-hidden="true" />
        <a href={paper.url_arxiv ?? "#"} target="_blank" rel="noreferrer">
          {m.arxiv}
        </a>
        <span className="dot dot-sand" aria-hidden="true" />
        <a href={paper.url_pdf ?? "#"} target="_blank" rel="noreferrer">
          {m.pdf}
        </a>
        {paper.repo_url ? (
          <>
            <span className="dot dot-stone" aria-hidden="true" />
            <a href={paper.repo_url} target="_blank" rel="noreferrer">
              {m.githubRepo}
            </a>
          </>
        ) : null}
        {paper.project_url ? (
          <>
            <span className="dot dot-gold" aria-hidden="true" />
            <a href={paper.project_url} target="_blank" rel="noreferrer">
              {m.projectPage}
            </a>
          </>
        ) : null}
      </div>

      {media ? (
        <div className="media-preview">
          {isEmbed ? (
            <iframe
              className="media-frame media-iframe"
              src={media}
              title={m.projectDemoVideo}
              loading="lazy"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowFullScreen
            />
          ) : isVideo ? (
            <video className="media-frame" src={media} controls muted loop playsInline preload="metadata" />
          ) : (
            <img className="media-frame" src={media} alt={m.projectDemoImage} loading="lazy" />
          )}
        </div>
      ) : (
        <div className="media-preview media-placeholder">
          <p className="muted">{m.mediaFallback}</p>
        </div>
      )}

      {paper.explanation?.model_used ? (
        <p className="muted">
          {m.aiModel}: {paper.explanation.model_used}
        </p>
      ) : null}

      <hr className="sep" />
      <div className="tab-row">
        <button
          type="button"
          className={`tab-btn ${activeTab === "overview" ? "tab-btn-active" : ""}`}
          onClick={() => setActiveTab("overview")}
        >
          {m.overview}
        </button>
        <button
          type="button"
          className={`tab-btn ${activeTab === "publication" ? "tab-btn-active" : ""}`}
          onClick={() => setActiveTab("publication")}
        >
          {m.publication}
        </button>
        <button
          type="button"
          className={`tab-btn ${activeTab === "analysis" ? "tab-btn-active" : ""}`}
          onClick={() => setActiveTab("analysis")}
        >
          {m.aiAnalysis}
        </button>
      </div>

      {activeTab === "overview" ? (
        <section className="fade-in">
          <p>
            <strong>{m.title}:</strong> {paper.title}
          </p>
          <p>
            <strong>{m.authors}:</strong> {paper.authors?.length ? paper.authors.join(", ") : m.na}
          </p>
          <p>
            <strong>{m.highlights}:</strong> {paper.explanation?.tldr ?? m.na}
          </p>
        </section>
      ) : null}

      {activeTab === "publication" ? (
        <section className="fade-in">
          <p>
            <strong>{m.publicationDate}:</strong> {paper.published_date ?? m.na}
          </p>
          <p>
            <strong>{m.publicationVenue}:</strong> {paper.venue ?? `${m.arxiv} preprint`}
          </p>
          <p>
            <strong>{m.finalPublishedIn}:</strong> {paper.venue && paper.venue !== "arXiv" ? paper.venue : m.na}
          </p>
          <p>
            <strong>{m.researchTeam}:</strong> {paper.authors?.length ? paper.authors.join(", ") : m.na}
          </p>
        </section>
      ) : null}

      {activeTab === "analysis" ? (
        <section className="fade-in">
          <h3>{m.aiStructuredInterpretation}</h3>
          <p>
            <strong>{m.problem}:</strong> {paper.explanation?.problem ?? m.na}
          </p>
          <p>
            <strong>{m.keyIdea}:</strong> {paper.explanation?.key_idea ?? m.na}
          </p>
          <p>
            <strong>{m.method}:</strong> {paper.explanation?.method ?? m.na}
          </p>
          <p>
            <strong>{m.experiments}:</strong> {paper.explanation?.experiments ?? m.na}
          </p>
          <p>
            <strong>{m.limitations}:</strong> {paper.explanation?.limitations ?? m.na}
          </p>
          <p>
            <strong>{m.whyItMatters}:</strong> {paper.explanation?.why_it_matters ?? m.na}
          </p>
        </section>
      ) : null}

      <div className="tags">
        {paper.tags.map((tag) => (
          <span key={tag} className="tag">
            {tag}
          </span>
        ))}
      </div>
    </article>
  );
}

