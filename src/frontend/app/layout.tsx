import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "FlowState — Deep Work Tracker",
  description: "AI-powered focus session tracker that helps you build deep work habits and understand your productivity patterns.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen">{children}</body>
    </html>
  );
}
