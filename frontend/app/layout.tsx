import "./styles.css";
import Link from "next/link";
import type { ReactNode } from "react";
import { IBM_Plex_Sans, Source_Serif_4 } from "next/font/google";

const sans = IBM_Plex_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-sans"
});

const serif = Source_Serif_4({
  subsets: ["latin"],
  weight: ["400", "600"],
  variable: "--font-serif"
});

export const metadata = {
  title: "RoboPapers",
  description: "Daily Embodied AI paper discovery"
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className={`${sans.variable} ${serif.variable}`}>
        <header className="top-nav-wrap">
          <div className="top-nav">
            <Link href="/" className="brand">
              RoboPapers
            </Link>
            <nav className="menu">
              <Link href="/">Home</Link>
              <Link href="/archive">Archive</Link>
              <Link href="/trending">Trending</Link>
              <Link href="/about">About</Link>
            </nav>
          </div>
        </header>
        {children}
      </body>
    </html>
  );
}

