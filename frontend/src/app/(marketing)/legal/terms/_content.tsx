"use client";

import { motion } from "framer-motion";

const fadeInUp = {
  initial: { opacity: 0, y: 20 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true },
  transition: { duration: 0.5 },
};

export function TermsContent() {
  return (
    <div className="px-4 py-20">
      <div className="mx-auto max-w-3xl">
        <motion.div {...fadeInUp}>
          <h1 className="text-4xl font-bold">Terms of Service</h1>
          <p className="mt-4 text-sm text-muted-foreground">
            Last updated: January 2025
          </p>
        </motion.div>

        <motion.div className="mt-12 space-y-8" {...fadeInUp}>
          <section>
            <h2 className="text-xl font-semibold">1. Acceptance of Terms</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              By accessing or using aiumind, you agree to be bound by these
              Terms of Service. If you do not agree to these terms, please do
              not use the service.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">2. Description of Service</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              aiumind is an AI-powered knowledge management platform that allows
              you to capture notes, create knowledge graphs, and interact with
              your knowledge through AI-powered chat. The service includes
              vector search, graph visualization, and multi-model AI features.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">3. User Accounts</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              You must create an account to use aiumind. You are responsible for
              maintaining the security of your account credentials. You must
              provide accurate information when creating your account and keep
              it up to date.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">4. Acceptable Use</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              You agree to use aiumind only for lawful purposes. You may not use
              the service to store or distribute illegal content, spam, malware,
              or any content that violates the rights of others.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">5. Intellectual Property</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              You retain ownership of all content you create within aiumind. By
              using the service, you grant us a limited license to process your
              content solely for the purpose of providing the service (including
              generating embeddings and AI responses).
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">6. Service Availability</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              We strive to maintain high availability but do not guarantee
              uninterrupted access. We may perform maintenance, updates, or
              experience downtime. We will make reasonable efforts to notify
              users of planned maintenance.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">7. Limitation of Liability</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              aiumind is provided &quot;as is&quot; without warranties of any kind. We
              are not liable for any indirect, incidental, or consequential
              damages arising from your use of the service.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">8. Termination</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              You may terminate your account at any time through your account
              settings. We reserve the right to suspend or terminate accounts
              that violate these terms. Upon termination, you may export your
              data within 30 days.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">9. Changes to Terms</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              We may update these terms from time to time. We will notify users
              of material changes. Continued use of the service after changes
              take effect constitutes acceptance of the updated terms.
            </p>
          </section>
        </motion.div>
      </div>
    </div>
  );
}
