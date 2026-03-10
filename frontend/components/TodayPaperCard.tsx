"use client";

import { useState } from "react";

import type { Paper } from "../lib/api";

type Props = {
  paper: Paper;
};

export default function TodayPaperCard({ paper }: Props) {
  const [activeTab, setActiveTab] = useState<"overview" | "publication" | "analysis">("overview");
  const [copied, setCopied] = useState(false);

  const copyLink = async () => {
    const url = paper.url_arxiv ?? "";
    if (!url) return;
    try {
      await navigator.clipboard.writeText(url);
      setCopied(true);
      setTimeout(() => setCopied(false), 1200);
    } catch {
      setCopied(false);
    }
  };

  return (
    <article className="card card-hover">
      <h2>Today&apos;s Paper</h2>
      <p>
        <strong>{paper.title}</strong>
      </p>
      <p className="muted">
        {paper.venue ?? "arXiv"} · {paper.published_date ?? "unknown date"}
      </p>
      <p>{paper.explanation?.tldr ?? paper.abstract}</p>

      <div className="actions-row">
        <a href={paper.url_arxiv ?? "#"} target="_blank" rel="noreferrer">
          arXiv
        </a>
        <a href={paper.url_pdf ?? "#"} target="_blank" rel="noreferrer">
          PDF
        </a>
        <button type="button" className="chip" onClick={copyLink}>
          {copied ? "Copied" : "Copy link"}
        </button>
      </div>

      {paper.explanation?.model_used ? (
        <p className="muted">AI interpretation model: {paper.explanation.model_used}</p>
      ) : null}

      <hr className="sep" />
      <div className="tab-row">
        <button
          type="button"
          className={`tab-btn ${activeTab === "overview" ? "tab-btn-active" : ""}`}
          onClick={() => setActiveTab("overview")}
        >
          Overview
        </button>
        <button
          type="button"
          className={`tab-btn ${activeTab === "publication" ? "tab-btn-active" : ""}`}
          onClick={() => setActiveTab("publication")}
        >
          Publication
        </button>
        <button
          type="button"
          className={`tab-btn ${activeTab === "analysis" ? "tab-btn-active" : ""}`}
          onClick={() => setActiveTab("analysis")}
        >
          AI Analysis
        </button>
      </div>

      {activeTab === "overview" ? (
        <section className="fade-in">
          <p>
            <strong>Title:</strong> {paper.title}
          </p>
          <p>
            <strong>Authors:</strong> {paper.authors?.length ? paper.authors.join(", ") : "N/A"}
          </p>
          <p>
            <strong>Highlights:</strong> {paper.explanation?.tldr ?? "N/A"}
          </p>
        </section>
      ) : null}

      {activeTab === "publication" ? (
        <section className="fade-in">
          <p>
            <strong>Public Date:</strong> {paper.published_date ?? "N/A"}
          </p>
          <p>
            <strong>Publication Venue:</strong> {paper.venue ?? "arXiv preprint"}
          </p>
          <p>
            <strong>Final Published In:</strong> {paper.venue && paper.venue !== "arXiv" ? paper.venue : "Not finalized / preprint"}
          </p>
          <p>
            <strong>Research Team:</strong> {paper.authors?.length ? paper.authors.join(", ") : "N/A"}
          </p>
        </section>
      ) : null}

      {activeTab === "analysis" ? (
        <section className="fade-in">
          <h3>AI Structured Interpretation</h3>
          <p>
            <strong>Problem:</strong> {paper.explanation?.problem ?? "N/A"}
          </p>
          <p>
            <strong>Key Idea:</strong> {paper.explanation?.key_idea ?? "N/A"}
          </p>
          <p>
            <strong>Method:</strong> {paper.explanation?.method ?? "N/A"}
          </p>
          <p>
            <strong>Experiments:</strong> {paper.explanation?.experiments ?? "N/A"}
          </p>
          <p>
            <strong>Limitations:</strong> {paper.explanation?.limitations ?? "N/A"}
          </p>
          <p>
            <strong>Why It Matters:</strong> {paper.explanation?.why_it_matters ?? "N/A"}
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

