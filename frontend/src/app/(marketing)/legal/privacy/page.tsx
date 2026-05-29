import type { Metadata } from "next";
import { PrivacyContent } from "./_content";

export const metadata: Metadata = {
  title: "Privacy Policy",
  description:
    "Learn how aiumind collects, uses, and protects your personal information and knowledge data.",
  openGraph: {
    title: "Privacy Policy | aiumind",
    description:
      "Learn how aiumind collects, uses, and protects your personal information and knowledge data.",
    siteName: "aiumind",
  },
};

export default function PrivacyPage() {
  return <PrivacyContent />;
}
