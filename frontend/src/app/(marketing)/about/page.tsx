import type { Metadata } from "next";
import { AboutContent } from "./_content";

export const metadata: Metadata = {
  title: "About",
  description:
    "Learn about aiumind - an AI-powered knowledge management platform connecting human knowledge with AI for deeper insights.",
  openGraph: {
    title: "About | aiumind",
    description:
      "Learn about aiumind - an AI-powered knowledge management platform connecting human knowledge with AI for deeper insights.",
    siteName: "aiumind",
  },
};

export default function AboutPage() {
  return <AboutContent />;
}
