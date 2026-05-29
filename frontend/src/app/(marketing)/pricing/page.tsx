import type { Metadata } from "next";
import { PricingContent } from "./_content";

export const metadata: Metadata = {
  title: "Pricing",
  description:
    "Simple, transparent pricing for aiumind. Start free with unlimited nodes, 3 AI providers, and full knowledge graph features.",
  openGraph: {
    title: "Pricing | aiumind",
    description:
      "Simple, transparent pricing for aiumind. Start free with unlimited nodes, 3 AI providers, and full knowledge graph features.",
    siteName: "aiumind",
  },
};

export default function PricingPage() {
  return <PricingContent />;
}
