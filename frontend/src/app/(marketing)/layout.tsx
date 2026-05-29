import type { Metadata } from "next";
import { Navbar } from "./_components/navbar";
import { Footer } from "./_components/footer";

export const metadata: Metadata = {
  title: {
    template: "%s | aiumind",
    default: "aiumind - Connect ideas. Discover insights.",
  },
  description:
    "Your AI-powered knowledge management platform. Capture notes, connect ideas in a knowledge graph, and chat with your knowledge using RAG.",
  openGraph: {
    siteName: "aiumind",
    title: "aiumind - Connect ideas. Discover insights.",
    description:
      "Your AI-powered knowledge management platform. Capture notes, connect ideas in a knowledge graph, and chat with your knowledge using RAG.",
  },
};

export default function MarketingLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />
      <main className="flex-1">{children}</main>
      <Footer />
    </div>
  );
}
