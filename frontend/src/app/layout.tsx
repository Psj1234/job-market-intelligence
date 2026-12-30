import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { Suspense } from "react";
import "./globals.css";
import { Navbar } from "@/components/Navbar";
import { Analytics } from "@vercel/analytics/next"

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Job Market Intelligence",
  description:
    "Match your resume skills against live India job postings across data, engineering, marketing, finance, and more.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col bg-background text-foreground">
        <Suspense
          fallback={
            <header className="border-b border-border bg-surface min-h-[60px]" />
          }
        >
          <Navbar />
        </Suspense>
        <main className="flex-1 w-full max-w-5xl mx-auto px-4 sm:px-6 py-8">
          {children}
        </main>
        <footer className="border-t border-border bg-surface py-5 px-4 text-center text-xs text-muted">
          Job Market Intelligence Platform · India job postings from JSearch and freehire
        </footer>
      </body>
    </html>
  );
}
