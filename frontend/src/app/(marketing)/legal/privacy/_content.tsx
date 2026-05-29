"use client";

import { motion } from "framer-motion";

const fadeInUp = {
  initial: { opacity: 0, y: 20 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true },
  transition: { duration: 0.5 },
};

export function PrivacyContent() {
  return (
    <div className="px-4 py-20">
      <div className="mx-auto max-w-3xl">
        <motion.div {...fadeInUp}>
          <h1 className="text-4xl font-bold">Privacy Policy</h1>
          <p className="mt-4 text-sm text-muted-foreground">
            Last updated: January 2025
          </p>
        </motion.div>

        <motion.div className="mt-12 space-y-8" {...fadeInUp}>
          <section>
            <h2 className="text-xl font-semibold">1. Data Collection</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              We collect information you provide directly, including your email
              address, display name, and the knowledge content (nodes, edges,
              and chat messages) you create within aiumind. We also collect
              standard usage data such as page views and feature interactions
              to improve the service.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">2. How We Use Your Data</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              Your data is used to provide and improve the aiumind service. Your
              knowledge content is processed to generate vector embeddings for
              search and to provide AI-powered answers through RAG. We do not
              sell your data or use it to train AI models.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">3. Data Storage</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              Your data is stored securely with encryption at rest and in
              transit. We use industry-standard security practices to protect
              your information, including secure PostgreSQL databases with
              regular backups.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">4. Third-Party Services</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              We use third-party AI providers (Cerebras, Groq, Google Gemini) to
              process your queries. When you use the AI chat feature, relevant
              portions of your knowledge are sent to these providers to generate
              responses. These providers process data according to their
              respective privacy policies.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">5. Cookies</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              We use essential cookies for authentication and session management.
              We do not use third-party tracking cookies or advertising cookies.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">6. Your Rights</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              You have the right to access, export, and delete your data at any
              time through your account settings. You can request a complete
              copy of your data or permanent deletion of your account.
            </p>
          </section>

          <section>
            <h2 className="text-xl font-semibold">7. Contact</h2>
            <p className="mt-3 text-sm text-muted-foreground">
              If you have questions about this privacy policy, please contact us
              at privacy@aiumind.app.
            </p>
          </section>
        </motion.div>
      </div>
    </div>
  );
}
