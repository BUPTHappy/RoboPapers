import "./styles.css";
import Link from "next/link";
import type { ReactNode } from "react";
import { Inter, Newsreader } from "next/font/google";
import LanguageSwitcher from "../components/LanguageSwitcher";
import { messages } from "../lib/i18n";
import { getLang } from "../lib/lang";

const sans = Inter({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-sans"
});

const serif = Newsreader({
  subsets: ["latin"],
  weight: ["400", "500"],
  variable: "--font-serif"
});

export const metadata = {
  title: "RoboPapers",
  description: "Daily Embodied AI paper discovery"
};

export default async function RootLayout({ children }: { children: ReactNode }) {
  const lang = await getLang();
  const m = messages[lang];
  return (
    <html lang={lang}>
      <body className={`${sans.variable} ${serif.variable}`}>
        <header className="top-nav-wrap">
          <div className="top-nav">
            <Link href="/" className="brand">
              RoboPapers
            </Link>
            <nav className="menu">
              <Link href="/">{m.nav.home}</Link>
              <Link href="/archive">{m.nav.archive}</Link>
              <Link href="/trending">{m.nav.trending}</Link>
              <Link href="/about">{m.nav.about}</Link>
            </nav>
            <LanguageSwitcher lang={lang} />
          </div>
        </header>
        {children}
      </body>
    </html>
  );
}

