import type { Metadata } from "next";
import { Space_Grotesk, Source_Serif_4 } from "next/font/google";

import { Nav } from "@/components/nav";

import "./globals.css";

const display = Space_Grotesk({ subsets: ["latin"], variable: "--font-display" });
const body = Source_Serif_4({ subsets: ["latin"], variable: "--font-body" });

export const metadata: Metadata = {
  title: "Leadgen Workspace",
  description: "Internal lead qualification dashboard"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${display.variable} ${body.variable}`}>
      <body style={{ fontFamily: "var(--font-body)" }}>
        <div className="shell">
          <header className="topbar">
            <div className="topbar-inner">
              <div className="brand" style={{ fontFamily: "var(--font-display)" }}>
                Leadgen Apollo
              </div>
              <Nav />
            </div>
          </header>
          <main className="page">{children}</main>
        </div>
      </body>
    </html>
  );
}
