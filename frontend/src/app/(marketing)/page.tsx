"use client";

import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import { useState } from "react";
import {
  FileText,
  Link2,
  Network,
  MessageSquare,
  Brain,
  Zap,
  ArrowRight,
  ChevronDown,
  Check,
} from "lucide-react";
import { Button } from "@/components/ui/button";

const fadeInUp = {
  initial: { opacity: 0, y: 20 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true },
  transition: { duration: 0.5 },
};

/* ─── Hero Background ─── */
function HeroBackground() {
  const nodes = [
    { x: 15, y: 20, delay: 0 },
    { x: 75, y: 15, delay: 0.5 },
    { x: 50, y: 50, delay: 1 },
    { x: 25, y: 70, delay: 1.5 },
    { x: 80, y: 65, delay: 0.8 },
    { x: 45, y: 25, delay: 1.2 },
    { x: 60, y: 80, delay: 0.3 },
    { x: 10, y: 45, delay: 1.8 },
    { x: 90, y: 40, delay: 0.6 },
  ];

  const lines = [
    [0, 2],
    [1, 2],
    [2, 3],
    [2, 4],
    [0, 5],
    [1, 5],
    [3, 6],
    [4, 6],
    [0, 7],
    [1, 8],
    [4, 8],
  ];

  return (
    <div className="pointer-events-none absolute inset-0 overflow-hidden">
      <svg className="h-full w-full opacity-20" viewBox="0 0 100 100" preserveAspectRatio="none">
        {lines.map(([from, to], i) => (
          <motion.line
            key={i}
            x1={nodes[from].x}
            y1={nodes[from].y}
            x2={nodes[to].x}
            y2={nodes[to].y}
            stroke="#06b6d4"
            strokeWidth="0.15"
            initial={{ pathLength: 0, opacity: 0 }}
            animate={{ pathLength: 1, opacity: 0.6 }}
            transition={{ duration: 2, delay: 0.5 + i * 0.1 }}
          />
        ))}
        {nodes.map((node, i) => (
          <motion.circle
            key={i}
            cx={node.x}
            cy={node.y}
            r="0.8"
            fill="#eab308"
            initial={{ scale: 0, opacity: 0 }}
            animate={{ scale: [1, 1.3, 1], opacity: [0.6, 1, 0.6] }}
            transition={{
              duration: 3,
              delay: node.delay,
              repeat: Infinity,
              repeatType: "reverse",
            }}
          />
        ))}
      </svg>
    </div>
  );
}

/* ─── Interactive Demo ─── */
function InteractiveDemo() {
  const demoNodes = [
    { x: 50, y: 30, label: "AI", color: "#eab308" },
    { x: 25, y: 55, label: "Notes", color: "#06b6d4" },
    { x: 75, y: 55, label: "Graph", color: "#06b6d4" },
    { x: 35, y: 80, label: "RAG", color: "#a78bfa" },
    { x: 65, y: 80, label: "Search", color: "#a78bfa" },
    { x: 50, y: 60, label: "Links", color: "#10b981" },
  ];

  const demoLines = [
    [0, 1],
    [0, 2],
    [1, 5],
    [2, 5],
    [1, 3],
    [2, 4],
    [3, 5],
    [4, 5],
  ];

  return (
    <div className="relative mx-auto h-64 w-full max-w-md sm:h-80">
      <svg className="h-full w-full" viewBox="0 0 100 100">
        {demoLines.map(([from, to], i) => (
          <motion.line
            key={i}
            x1={demoNodes[from].x}
            y1={demoNodes[from].y}
            x2={demoNodes[to].x}
            y2={demoNodes[to].y}
            stroke="#1e2740"
            strokeWidth="0.4"
            initial={{ pathLength: 0 }}
            whileInView={{ pathLength: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 1, delay: 0.3 + i * 0.1 }}
          />
        ))}
        {demoNodes.map((node, i) => (
          <motion.g key={i}>
            <motion.circle
              cx={node.x}
              cy={node.y}
              r="4"
              fill={node.color}
              fillOpacity={0.2}
              stroke={node.color}
              strokeWidth="0.5"
              initial={{ scale: 0 }}
              whileInView={{ scale: [1, 1.1, 1] }}
              viewport={{ once: true }}
              transition={{
                duration: 2,
                delay: i * 0.2,
                repeat: Infinity,
                repeatType: "reverse",
              }}
            />
            <motion.text
              x={node.x}
              y={node.y + 1}
              textAnchor="middle"
              fill="#f1f5f9"
              fontSize="2.5"
              initial={{ opacity: 0 }}
              whileInView={{ opacity: 1 }}
              viewport={{ once: true }}
              transition={{ delay: 0.5 + i * 0.15 }}
            >
              {node.label}
            </motion.text>
          </motion.g>
        ))}
      </svg>
    </div>
  );
}

/* ─── FAQ Accordion ─── */
const faqItems = [
  {
    question: "What is aiumind?",
    answer:
      "aiumind is an AI-powered knowledge management platform that lets you capture notes, connect ideas in a knowledge graph, and chat with your knowledge using retrieval-augmented generation (RAG).",
  },
  {
    question: "How does the AI chat work?",
    answer:
      "When you ask a question, aiumind searches your knowledge graph using vector similarity, retrieves the most relevant notes and connections, then generates an AI-powered answer grounded in your personal knowledge base.",
  },
  {
    question: "Which AI providers are supported?",
    answer:
      "aiumind supports Cerebras (ultra-fast inference), Groq (low-latency responses), and Google Gemini (multimodal capabilities). The system automatically falls back between providers for maximum reliability.",
  },
  {
    question: "Is my data secure?",
    answer:
      "Yes. Your data is stored securely with encryption at rest and in transit. We never use your personal knowledge to train AI models. You maintain full ownership and can export or delete your data at any time.",
  },
  {
    question: "How much does it cost?",
    answer:
      "aiumind is free to start with generous limits including unlimited nodes, 3 AI providers, vector search, and full knowledge graph visualization. A Pro tier with advanced features is coming soon.",
  },
  {
    question: "Can I export my data?",
    answer:
      "Absolutely. You can export all your notes, connections, and knowledge graph data in standard formats at any time. We believe in data portability and your right to own your information.",
  },
];

function FAQItem({
  item,
  isOpen,
  onToggle,
}: {
  item: { question: string; answer: string };
  isOpen: boolean;
  onToggle: () => void;
}) {
  return (
    <div className="border-b border-border/50">
      <button
        className="flex w-full items-center justify-between py-4 text-left"
        onClick={onToggle}
      >
        <span className="text-sm font-medium text-foreground sm:text-base">
          {item.question}
        </span>
        <motion.span
          animate={{ rotate: isOpen ? 180 : 0 }}
          transition={{ duration: 0.2 }}
        >
          <ChevronDown className="size-4 text-muted-foreground" />
        </motion.span>
      </button>
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.3 }}
            className="overflow-hidden"
          >
            <p className="pb-4 text-sm text-muted-foreground">{item.answer}</p>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

function FAQ() {
  const [openIndex, setOpenIndex] = useState<number | null>(null);

  return (
    <div className="mx-auto max-w-2xl">
      {faqItems.map((item, i) => (
        <FAQItem
          key={i}
          item={item}
          isOpen={openIndex === i}
          onToggle={() => setOpenIndex(openIndex === i ? null : i)}
        />
      ))}
    </div>
  );
}

/* ─── Features Data ─── */
const features = [
  {
    icon: FileText,
    title: "Capture",
    description: "Capture anything: notes, links, ideas. Your knowledge, organized.",
  },
  {
    icon: Link2,
    title: "Connect",
    description: "Link related concepts with edges. Build your personal knowledge web.",
  },
  {
    icon: Network,
    title: "Visualize",
    description: "See your knowledge graph come alive with interactive visualization.",
  },
  {
    icon: MessageSquare,
    title: "Ask",
    description: "Chat with your knowledge using RAG-powered AI conversations.",
  },
  {
    icon: Brain,
    title: "Multi-model AI",
    description: "Cerebras, Groq & Gemini at your service for intelligent responses.",
  },
  {
    icon: Zap,
    title: "Fast",
    description: "Streaming responses in milliseconds. No waiting, just answers.",
  },
];

/* ─── How It Works Data ─── */
const steps = [
  {
    number: "1",
    title: "Capture your knowledge",
    description: "Add notes, ideas, and resources. aiumind stores them as nodes in your personal knowledge graph.",
  },
  {
    number: "2",
    title: "Connect ideas",
    description: "Create edges between related concepts. Watch patterns and insights emerge from your connections.",
  },
  {
    number: "3",
    title: "Ask anything",
    description: "Chat with your knowledge base. AI retrieves relevant context and provides grounded answers.",
  },
];

/* ─── AI Providers Data ─── */
const providers = [
  {
    name: "Cerebras",
    description: "Ultra-fast inference for rapid responses",
    highlight: "Fast inference",
  },
  {
    name: "Groq",
    description: "Low-latency processing for real-time interactions",
    highlight: "Low latency",
  },
  {
    name: "Gemini",
    description: "Multimodal capabilities for rich understanding",
    highlight: "Multimodal",
  },
];

/* ─── Main Page ─── */
export default function LandingPage() {
  return (
    <div className="flex flex-col">
      {/* Hero */}
      <section className="relative flex min-h-[80vh] items-center justify-center overflow-hidden px-4">
        <HeroBackground />
        <motion.div
          className="relative z-10 mx-auto max-w-3xl text-center"
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7 }}
        >
          <h1 className="text-4xl font-bold tracking-tight sm:text-5xl md:text-6xl">
            Connect ideas.{" "}
            <span className="text-gold">Discover insights.</span>
          </h1>
          <p className="mx-auto mt-6 max-w-xl text-base text-muted-foreground sm:text-lg">
            Your AI-powered knowledge management platform. Capture notes,
            visualize connections, and chat with your knowledge using
            multi-model RAG.
          </p>
          <div className="mt-8 flex flex-col items-center gap-3 sm:flex-row sm:justify-center">
            <Link href="/register">
              <Button size="lg" className="gap-2">
                Get started free
                <ArrowRight className="size-4" />
              </Button>
            </Link>
            <Link href="/#features">
              <Button variant="outline" size="lg">
                Learn more
              </Button>
            </Link>
          </div>
        </motion.div>
      </section>

      {/* Social Proof */}
      <motion.section
        className="border-y border-border/50 bg-card/50 px-4 py-12"
        {...fadeInUp}
      >
        <div className="mx-auto max-w-4xl text-center">
          <p className="text-sm font-medium text-muted-foreground">
            Trusted by knowledge workers worldwide
          </p>
          <div className="mt-6 flex flex-wrap items-center justify-center gap-8 text-muted-foreground">
            <div className="text-center">
              <p className="text-2xl font-bold text-foreground">10k+</p>
              <p className="text-xs text-muted-foreground">Nodes created</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-foreground">5k+</p>
              <p className="text-xs text-muted-foreground">Connections made</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-foreground">3</p>
              <p className="text-xs text-muted-foreground">AI providers</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-foreground">&lt;100ms</p>
              <p className="text-xs text-muted-foreground">Response time</p>
            </div>
          </div>
        </div>
      </motion.section>

      {/* Features Grid */}
      <section id="features" className="px-4 py-20">
        <div className="mx-auto max-w-6xl">
          <motion.div className="text-center" {...fadeInUp}>
            <h2 className="text-3xl font-bold sm:text-4xl">
              Everything you need to{" "}
              <span className="text-gold">manage knowledge</span>
            </h2>
            <p className="mx-auto mt-4 max-w-xl text-muted-foreground">
              From capture to insight, aiumind provides the tools to build and
              query your personal knowledge graph.
            </p>
          </motion.div>
          <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {features.map((feature, i) => (
              <motion.div
                key={feature.title}
                className="rounded-xl border border-border/50 bg-card p-6 transition-colors hover:border-border"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.4, delay: i * 0.1 }}
              >
                <feature.icon className="size-8 text-cyan" />
                <h3 className="mt-4 text-base font-semibold">{feature.title}</h3>
                <p className="mt-2 text-sm text-muted-foreground">
                  {feature.description}
                </p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="border-y border-border/50 bg-card/30 px-4 py-20">
        <div className="mx-auto max-w-4xl">
          <motion.div className="text-center" {...fadeInUp}>
            <h2 className="text-3xl font-bold sm:text-4xl">
              How it <span className="text-gold">works</span>
            </h2>
            <p className="mx-auto mt-4 max-w-xl text-muted-foreground">
              Three simple steps to transform how you manage and interact with
              your knowledge.
            </p>
          </motion.div>
          <div className="mt-12 grid gap-8 md:grid-cols-3">
            {steps.map((step, i) => (
              <motion.div
                key={step.number}
                className="text-center"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.4, delay: i * 0.15 }}
              >
                <div className="mx-auto flex size-12 items-center justify-center rounded-full bg-gold/10 text-xl font-bold text-gold">
                  {step.number}
                </div>
                <h3 className="mt-4 text-base font-semibold">{step.title}</h3>
                <p className="mt-2 text-sm text-muted-foreground">
                  {step.description}
                </p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* AI Providers */}
      <section className="px-4 py-20">
        <div className="mx-auto max-w-4xl">
          <motion.div className="text-center" {...fadeInUp}>
            <h2 className="text-3xl font-bold sm:text-4xl">
              Powered by <span className="text-cyan">leading AI</span>
            </h2>
            <p className="mx-auto mt-4 max-w-xl text-muted-foreground">
              Multiple AI providers with automatic fallback ensure you always
              get fast, reliable responses.
            </p>
          </motion.div>
          <div className="mt-12 grid gap-6 sm:grid-cols-3">
            {providers.map((provider, i) => (
              <motion.div
                key={provider.name}
                className="rounded-xl border border-border/50 bg-card p-6 text-center"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.4, delay: i * 0.1 }}
              >
                <div className="mx-auto flex h-10 w-10 items-center justify-center rounded-lg bg-cyan/10">
                  <Brain className="size-5 text-cyan" />
                </div>
                <h3 className="mt-4 text-base font-semibold">{provider.name}</h3>
                <p className="mt-1 text-xs font-medium text-cyan">
                  {provider.highlight}
                </p>
                <p className="mt-2 text-sm text-muted-foreground">
                  {provider.description}
                </p>
              </motion.div>
            ))}
          </div>
          <motion.p
            className="mt-8 text-center text-sm text-muted-foreground"
            {...fadeInUp}
          >
            Automatic fallback between providers ensures uninterrupted service.
          </motion.p>
        </div>
      </section>

      {/* Interactive Demo */}
      <section className="border-y border-border/50 bg-card/30 px-4 py-20">
        <div className="mx-auto max-w-4xl">
          <motion.div className="text-center" {...fadeInUp}>
            <h2 className="text-3xl font-bold sm:text-4xl">
              Your knowledge, <span className="text-gold">visualized</span>
            </h2>
            <p className="mx-auto mt-4 max-w-xl text-muted-foreground">
              See how ideas connect and form clusters in your personal knowledge
              graph.
            </p>
          </motion.div>
          <motion.div
            className="mt-12"
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <InteractiveDemo />
          </motion.div>
        </div>
      </section>

      {/* Pricing Teaser */}
      <section className="px-4 py-20">
        <div className="mx-auto max-w-2xl text-center">
          <motion.div {...fadeInUp}>
            <h2 className="text-3xl font-bold sm:text-4xl">
              <span className="text-gold">Free</span> to start
            </h2>
            <p className="mx-auto mt-4 max-w-md text-muted-foreground">
              Get started with everything you need. No credit card required.
            </p>
            <ul className="mx-auto mt-8 max-w-xs space-y-3 text-left">
              {[
                "Unlimited nodes",
                "3 AI providers",
                "Vector search",
                "Knowledge graph visualization",
                "RAG-powered chat",
              ].map((feature) => (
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
                <Button size="lg" className="gap-2">
                  Get started free
                  <ArrowRight className="size-4" />
                </Button>
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* FAQ */}
      <section className="border-t border-border/50 bg-card/30 px-4 py-20">
        <div className="mx-auto max-w-4xl">
          <motion.div className="text-center" {...fadeInUp}>
            <h2 className="text-3xl font-bold sm:text-4xl">
              Frequently asked <span className="text-gold">questions</span>
            </h2>
            <p className="mx-auto mt-4 max-w-md text-muted-foreground">
              Everything you need to know about aiumind.
            </p>
          </motion.div>
          <motion.div
            className="mt-12"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5 }}
          >
            <FAQ />
          </motion.div>
        </div>
      </section>
    </div>
  );
}
