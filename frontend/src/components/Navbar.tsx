"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { AUTH_CHANGE_EVENT, clearToken, getToken } from "@/lib/auth";

export function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const [loggedIn, setLoggedIn] = useState(false);

  useEffect(() => {
    const sync = () => setLoggedIn(Boolean(getToken()));
    sync();
    window.addEventListener(AUTH_CHANGE_EVENT, sync);
    window.addEventListener("storage", sync);
    return () => {
      window.removeEventListener(AUTH_CHANGE_EVENT, sync);
      window.removeEventListener("storage", sync);
    };
  }, [pathname]);

  function handleLogout() {
    clearToken();
    router.push("/");
  }

  const navLinkClass = (href: string) =>
    `inline-flex items-center px-3 py-2 min-h-[40px] rounded-md text-sm font-medium transition-colors ${
      pathname === href
        ? "bg-teal-50 text-accent"
        : "text-muted hover:text-foreground hover:bg-slate-100"
    }`;

  return (
    <header className="border-b border-border bg-surface sticky top-0 z-20">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 min-h-[60px] flex flex-wrap items-center justify-between gap-2 py-2">
        <Link
          href="/"
          className="text-base font-semibold tracking-tight text-foreground flex items-center gap-2"
        >
          <span
            aria-hidden="true"
            className="inline-block w-2.5 h-2.5 rounded-full bg-accent"
          />
          Job Market Intelligence
        </Link>

        <nav aria-label="Main navigation" className="flex flex-wrap items-center gap-1">
          <Link href="/for-you" className={navLinkClass("/for-you")}>
            For you
          </Link>
          <Link href="/search" className={navLinkClass("/search")}>
            Search
          </Link>
          {loggedIn ? (
            <>
              <Link href="/upload" className={navLinkClass("/upload")}>
                Upload resume
              </Link>
              <Link href="/profile" className={navLinkClass("/profile")}>
                Profile
              </Link>
              <button
                type="button"
                onClick={handleLogout}
                className="ml-1 inline-flex items-center px-3 py-2 min-h-[40px] rounded-md text-sm font-medium text-muted border border-border hover:bg-slate-100 hover:text-foreground transition-colors cursor-pointer"
              >
                Log out
              </button>
            </>
          ) : (
            <>
              <Link href="/login" className={navLinkClass("/login")}>
                Log in
              </Link>
              <Link
                href="/signup"
                className="ml-1 inline-flex items-center px-3.5 py-2 min-h-[40px] rounded-md text-sm font-medium bg-accent text-white hover:bg-accent-hover transition-colors"
              >
                Sign up
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
