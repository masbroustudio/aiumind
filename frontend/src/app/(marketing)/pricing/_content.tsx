"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { Check, ArrowRight, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";

const fadeInUp = {
  initial: { opacity: 0, y: 20 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true },
  transition: { duration: 0.5 },
};

const freeFeatures = [
  "Unlimited nodes",
  "3 AI providers (Cerebras, Groq, Gemini)",
  "Vector similarity search",
  "Knowledge graph visualization",
  "RAG-powered chat",
  "Data export",
];

const proFeatures = [
  "Everything in Free",
  "Priority AI processing",
  "Advanced analytics",
  "Team collaboration",
  "Priority support",
  "Custom integrations",
];

export function PricingContent() {
  return (
    <div className="px-4 py-20">
      <div className="mx-auto max-w-4xl">
        <motion.div className="text-center" {...fadeInUp}>
          <h1 className="text-4xl font-bold sm:text-5xl">
            Simple, <span className="text-gold">transparent</span> pricing
          </h1>
          <p className="mx-auto mt-4 max-w-md text-muted-foreground">
            Start for free with everything you need. Upgrade when you are ready
            for more.
          </p>
        </motion.div>

        <div className="mt-16 grid gap-8 md:grid-cols-2">
          {/* Free Tier */}
          <motion.div
            className="rounded-xl border border-gold/50 bg-card p-8"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4 }}
          >
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-bold">Free</h2>
              <span className="rounded-full bg-gold/10 px-2 py-0.5 text-xs font-medium text-gold">
                Current
              </span>
            </div>
            <p className="mt-2 text-sm text-muted-foreground">
              Everything you need to get started with AI-powered knowledge
              management.
            </p>
            <p className="mt-6">
              <span className="text-4xl font-bold">$0</span>
              <span className="text-muted-foreground"> / forever</span>
            </p>
            <ul className="mt-8 space-y-3">
              {freeFeatures.map((feature) => (
                <li
                  key={feature}
                  className="flex items-center gap-2 text-sm text-muted-foreground"
                >
                  <Check className="size-4 text-gold" />
                  {feature}
                </li>
              ))}
            </ul>
            <div className="mt-8">
              <Link href="/register">
                <Button size="lg" className="w-full gap-2">
                  Get started free
                  <ArrowRight className="size-4" />
                </Button>
              </Link>
            </div>
          </motion.div>

          {/* Pro Tier */}
          <motion.div
            className="relative rounded-xl border border-border/50 bg-card p-8 opacity-80"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4, delay: 0.1 }}
          >
            <div className="absolute -top-3 right-4">
              <span className="rounded-full bg-cyan/10 px-3 py-1 text-xs font-medium text-cyan">
                Coming Soon
              </span>
            </div>
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-bold">Pro</h2>
              <Sparkles className="size-4 text-cyan" />
            </div>
            <p className="mt-2 text-sm text-muted-foreground">
              Advanced features for power users and teams who need more.
            </p>
            <p className="mt-6">
              <span className="text-4xl font-bold text-muted-foreground">
                TBD
              </span>
              <span className="text-muted-foreground"> / month</span>
            </p>
            <ul className="mt-8 space-y-3">
              {proFeatures.map((feature) => (
                <li
                  key={feature}
                  className="flex items-center gap-2 text-sm text-muted-foreground"
                >
                  <Check className="size-4 text-cyan" />
                  {feature}
                </li>
              ))}
            </ul>
            <div className="mt-8">
              <Button
                size="lg"
                variant="outline"
                className="w-full"
                disabled
              >
                Coming soon
              </Button>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
}
