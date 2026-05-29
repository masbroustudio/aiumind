"use client";

import { motion } from "framer-motion";
import { Brain, Database, GitBranch, Globe } from "lucide-react";

const fadeInUp = {
  initial: { opacity: 0, y: 20 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true },
  transition: { duration: 0.5 },
};

const techStack = [
  {
    icon: Globe,
    name: "Next.js",
    description: "Modern React framework for a fast, responsive frontend",
  },
  {
    icon: GitBranch,
    name: "FastAPI",
    description: "High-performance Python backend with async support",
  },
  {
    icon: Database,
    name: "PostgreSQL + pgvector",
    description: "Relational storage with vector similarity search",
  },
  {
    icon: Brain,
    name: "Multi-model AI",
    description: "Cerebras, Groq, and Gemini with automatic fallback",
  },
];

export function AboutContent() {
  return (
    <div className="px-4 py-20">
      <div className="mx-auto max-w-3xl">
        {/* Mission */}
        <motion.div className="text-center" {...fadeInUp}>
          <h1 className="text-4xl font-bold sm:text-5xl">
            About <span className="text-gold">aiumind</span>
          </h1>
          <p className="mx-auto mt-6 max-w-xl text-muted-foreground">
            We believe in connecting human knowledge with AI to unlock deeper
            understanding and faster insights.
          </p>
        </motion.div>

        {/* Mission Statement */}
        <motion.section className="mt-16" {...fadeInUp}>
          <h2 className="text-2xl font-bold">Our Mission</h2>
          <p className="mt-4 text-muted-foreground">
            aiumind exists to bridge the gap between how humans think and how
            information is stored. Traditional note-taking tools treat knowledge
            as isolated documents. We treat it as a connected graph where every
            idea can relate to every other idea, and AI helps you find patterns
            you might have missed.
          </p>
          <p className="mt-4 text-muted-foreground">
            By combining knowledge graphs with retrieval-augmented generation,
            aiumind lets you have conversations with your own knowledge base,
            getting answers that are grounded in what you actually know and have
            recorded.
          </p>
        </motion.section>

        {/* What aiumind does */}
        <motion.section className="mt-16" {...fadeInUp}>
          <h2 className="text-2xl font-bold">What we do</h2>
          <div className="mt-6 space-y-4">
            <div className="rounded-lg border border-border/50 bg-card p-4">
              <h3 className="font-semibold">Knowledge Capture</h3>
              <p className="mt-1 text-sm text-muted-foreground">
                Create nodes for any piece of knowledge: notes, ideas, links,
                concepts. Organize them with types and labels for easy
                retrieval.
              </p>
            </div>
            <div className="rounded-lg border border-border/50 bg-card p-4">
              <h3 className="font-semibold">Graph Visualization</h3>
              <p className="mt-1 text-sm text-muted-foreground">
                See your knowledge as an interactive graph. Explore connections,
                discover clusters, and understand the relationships between your
                ideas visually.
              </p>
            </div>
            <div className="rounded-lg border border-border/50 bg-card p-4">
              <h3 className="font-semibold">AI-Powered Q&A</h3>
              <p className="mt-1 text-sm text-muted-foreground">
                Ask questions in natural language. Our RAG system retrieves
                relevant context from your graph and generates accurate,
                grounded answers using multiple AI providers.
              </p>
            </div>
          </div>
        </motion.section>

        {/* Tech Stack */}
        <motion.section className="mt-16" {...fadeInUp}>
          <h2 className="text-2xl font-bold">Built with modern technology</h2>
          <p className="mt-4 text-muted-foreground">
            aiumind is built on a modern, open-source technology stack designed
            for performance, reliability, and scalability.
          </p>
          <div className="mt-8 grid gap-6 sm:grid-cols-2">
            {techStack.map((tech, i) => (
              <motion.div
                key={tech.name}
                className="rounded-lg border border-border/50 bg-card p-4"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.4, delay: i * 0.1 }}
              >
                <tech.icon className="size-6 text-cyan" />
                <h3 className="mt-3 font-semibold">{tech.name}</h3>
                <p className="mt-1 text-sm text-muted-foreground">
                  {tech.description}
                </p>
              </motion.div>
            ))}
          </div>
        </motion.section>
      </div>
    </div>
  );
}
