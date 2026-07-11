import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "WorldWeaver",
  description: "AI-assisted world-building for canon-consistent fictional universes.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

