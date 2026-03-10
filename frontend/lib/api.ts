export type Explanation = {
  tldr?: string;
  problem?: string;
  key_idea?: string;
  method?: string;
  experiments?: string;
  limitations?: string;
  why_it_matters?: string;
  model_used?: string;
};

export type Paper = {
  id: string;
  arxiv_id: string;
  title: string;
  authors: string[];
  abstract: string;
  venue?: string;
  published_date?: string;
  url_arxiv?: string;
  url_pdf?: string;
  repo_url?: string;
  project_url?: string;
  demo_media_url?: string;
  tags: string[];
  score?: number;
  citations: number;
  featured_date?: string;
  explanation?: Explanation;
};

const API_URL = process.env.API_URL ?? "http://localhost:8000";

export async function getTodayPaper(): Promise<Paper> {
  try {
    const res = await fetch(`${API_URL}/api/papers/today`, { cache: "no-store" });
    if (!res.ok) {
      throw new Error("Failed to fetch today paper");
    }
    return res.json();
  } catch {
    return {
      id: "unavailable",
      arxiv_id: "N/A",
      title: "Backend unavailable",
      authors: [],
      abstract: "The API is not reachable yet. Start backend service and refresh.",
      tags: ["status"],
      citations: 0
    };
  }
}

export async function getPapers(): Promise<{ total: number; items: Paper[] }> {
  try {
    const res = await fetch(`${API_URL}/api/papers`, { cache: "no-store" });
    if (!res.ok) {
      throw new Error("Failed to fetch papers");
    }
    return res.json();
  } catch {
    return { total: 0, items: [] };
  }
}

