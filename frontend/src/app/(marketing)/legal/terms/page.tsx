import type { Metadata } from "next";
import { TermsContent } from "./_content";

export const metadata: Metadata = {
  title: "Terms of Service",
  description:
    "Terms of Service for aiumind. Read about acceptable use, your rights, and service limitations.",
  openGraph: {
    title: "Terms of Service | aiumind",
    description:
      "Terms of Service for aiumind. Read about acceptable use, your rights, and service limitations.",
    siteName: "aiumind",
  },
};

export default function TermsPage() {
  return <TermsContent />;
}
