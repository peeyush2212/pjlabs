import "./globals.css";
import Link from "next/link";

export const metadata = {
  title: "Derivatives & Structuring Lab",
  description: "A desk-style pricing and scenario workbench.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <div className="mx-auto max-w-6xl px-4 py-6">
          <header className="flex items-center justify-between gap-4">
            <div>
              <Link href="/" className="text-xl font-bold">
                Derivatives & Structuring Lab
              </Link>
              <div className="text-sm text-slate-600">
                Inputs → Run ID → Outputs → Export
              </div>
            </div>
            <nav className="flex items-center gap-2">
              <Link className="button-secondary" href="/deal-builder">
                Deal Builder
              </Link>
              <Link className="button-secondary" href="/scenario-explorer">
                Scenario Explorer
              </Link>
            </nav>
          </header>

          <main className="mt-6">{children}</main>

          <footer className="mt-10 text-xs text-slate-500">
            Not investment advice. Built for interview demonstration.
          </footer>
        </div>
      </body>
    </html>
  );
}
