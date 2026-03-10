export const dynamic = "force-dynamic";

export default function AboutPage() {
  return (
    <main className="container">
      <header className="header">
        <h1>About RoboPapers</h1>
        <p className="muted">Daily structured discovery for Embodied AI research.</p>
      </header>
      <section className="card">
        <p>
          RoboPapers automatically discovers high-impact papers, generates AI-assisted interpretations, and
          archives them by research sub-domain for continuous tracking.
        </p>
      </section>
    </main>
  );
}

