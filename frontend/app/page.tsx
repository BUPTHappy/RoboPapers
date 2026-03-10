import Link from "next/link";

import TodayPaperCard from "../components/TodayPaperCard";
import { getTodayPaper } from "../lib/api";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const paper = await getTodayPaper();
  const todayText = new Intl.DateTimeFormat("zh-CN", {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric"
  }).format(new Date());

  return (
    <main className="container">
      <header className="header">
        <h1>RoboPapers</h1>
        <p className="muted">One impactful Embodied AI paper each day.</p>
        <p className="muted">Today: {todayText}</p>
      </header>

      <TodayPaperCard paper={paper} />

      <Link className="nav-link" href="/archive">
        View archive
      </Link>
    </main>
  );
}

