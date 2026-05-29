# 05 — Frontend Design

> Next.js 15 (App Router) + React 19 + TypeScript + Tailwind v4 + shadcn/ui. Pages, components, design system, routing, and state.

---

## 1. Information architecture

```
Public (marketing)
  /                     Landing page
  /pricing              Plans (free tier first)
  /about                About / mission
  /legal/privacy        Privacy policy
  /legal/terms          Terms

Auth
  /login                Sign in
  /register             Sign up
  /forgot-password      Request reset
  /reset-password       Set new password
  /verify-email         Email verification

App (authenticated, behind layout with sidebar)
  /dashboard            Overview & metrics
  /nodes                Node list + create/edit/CRUD
  /nodes/[id]           Node detail (content, edges, AI actions)
  /graph                Interactive knowledge graph
  /chat                 RAG chat (threads + streaming)
  /search               Hybrid search
  /settings             Profile, AI provider, theme, BYOK, export
```

Route groups (App Router): `(marketing)`, `(auth)`, `(app)`.

---

## 2. Pages in detail

### 2.1 Landing page `/`
Sections, top to bottom:
1. **Nav bar** — logo, links (Features, How it works, Pricing), `Log in` / `Get started`.
2. **Hero** — headline ("Connect ideas. Discover insights."), subtext, primary CTA, animated graph preview (Framer Motion). Mirrors the prototype's hero copy.
3. **Social proof / logos** (placeholder).
4. **Features grid** — Capture, Connect, Visualize, Ask (RAG), Multi-model AI, Fast.
5. **How it works** — 3 steps (Capture → Connect → Ask).
6. **AI providers** — "Powered by Cerebras, Groq & Gemini" with a note on speed/fallback.
7. **Interactive demo** — live mini knowledge-graph animation.
8. **Pricing teaser** → `/pricing`.
9. **FAQ** (accordion).
10. **Footer** — links, legal, social.

Rendered as **SSG/ISR** for SEO and speed. Metadata, OpenGraph images, sitemap.

### 2.2 Auth pages
- **Register / Login**: centered card, email+password, inline Zod validation, error toasts, OAuth button (Google) when enabled. Redirect to `/dashboard` on success.
- **Forgot / Reset**: token-based flows.
- Visual style: dark, "metallic" accents consistent with the brand.

### 2.3 Dashboard `/dashboard`
- **Metric cards**: Total Nodes, Connections, Avg Links, Most Common type (ported from prototype).
- **Distribution chart**: node-type donut (Recharts).
- **Recent nodes** list with type badges and link counts.
- **Quick actions**: New Node, Search, Open Graph, AI Chat.
- **AI status pill**: which provider is live (Cerebras/Groq/Gemini), like the prototype's AI engine pill.

### 2.4 Nodes `/nodes` and `/nodes/[id]`
- List with filters (type, tag), search box, sort.
- **Create/Edit** dialog: title, content (markdown editor), type select, tags input, **"Auto-tag with AI"** button.
- **Node detail**: rendered content, metadata (id, dates, link count), edges list, action bar:
  - ✨ Summarize (streams), 🔮 Suggest links (semantic), 🔗 Connect (create edge), ✏️ Edit, 🗑️ Delete.
- All actions optimistic via TanStack Query mutations.

### 2.5 Graph `/graph`
- **Force-directed** interactive graph (`react-force-graph`): nodes colored by type, sized by degree, hover tooltips, click to open node, drag/zoom/pan.
- Side panel: filters by type/tag, search-to-focus, connection list (table).
- Replaces the prototype's circular Plotly layout with a livelier, scalable web.

### 2.6 Chat `/chat`
- **Thread sidebar** (list, new, delete) + **message pane**.
- Streaming assistant messages (token-by-token), typing indicator.
- **Citations**: chips under each answer linking to the source nodes.
- Provider/model indicator; "regenerate" and "copy" actions.
- Empty state with suggested prompts ("What ML concepts have I documented?").

### 2.7 Search `/search`
- Single input; mode toggle (Hybrid / Semantic / Keyword).
- Result cards with snippet highlighting, type badge, score, and "open node".

### 2.8 Settings `/settings`
- **Profile**: name, avatar, email.
- **AI**: preferred provider (Auto/Cerebras/Groq/Gemini), preferred model, optional **BYOK** keys (stored encrypted server-side).
- **Appearance**: theme (dark default), density.
- **Data**: export (JSON/Markdown), danger zone (clear all, delete account).

---

## 3. Design system

### Brand & theme
Keep the prototype's identity: **dark, futuristic, "metallic"** with gold/silver/white accents and sharp corners — re-implemented cleanly with Tailwind tokens.

```
Background    #080c18 / #0a0e1a (sidebar) / #0f1525 (cards)
Border        #1e2740 / #2d3a5c
Text          #f1f5f9 (primary) / #94a3b8 (muted) / #475569 (subtle)
Accent gold   #eab308 (primary action)
Accent silver #94a3b8
Accent cyan   #06b6d4
Success #10b981 · Warning #f59e0b · Danger #ef4444 · Purple #a78bfa
Fonts: Inter (UI), JetBrains Mono (labels/metadata)
Radius: 0px (sharp) for the "metallic" look; configurable token
```

These become CSS variables / Tailwind theme tokens so light mode and re-theming are easy later.

### Component library
Built on **shadcn/ui** (you own the components):
- Primitives: Button, Input, Textarea, Select, Dialog, Sheet, Tabs, Tooltip, Dropdown, Toast, Accordion, Badge, Card, Skeleton, Avatar.
- App components:
  - `NodeCard`, `NodeForm`, `NodeBadge` (type → color/icon mapping from prototype)
  - `MetricCard`, `DistributionChart`
  - `KnowledgeGraph` (force-graph wrapper)
  - `ChatThread`, `ChatMessage`, `CitationChip`, `StreamingText`
  - `SearchBar`, `ResultCard`
  - `ProviderStatusPill`
  - `AppSidebar`, `AppTopbar`

### Type → icon/color map (from prototype)
| Type | Icon | Accent |
|------|------|--------|
| note | 📝 | gold |
| idea | 💡 | purple |
| research | 🔬 | green |
| meeting | 🤝 | orange |
| code | 💻 | gold |
| article | 📄 | cyan |
| book | 📚 | red |
| person | 👤 | purple |

### Accessibility
- Radix primitives → keyboard nav, focus rings, ARIA out of the box.
- Color contrast checked (WCAG AA); don't rely on color alone (icons + labels).
- Respect `prefers-reduced-motion` for Framer Motion.

---

## 4. State management

| Kind of state | Tool | Examples |
|---------------|------|----------|
| Server data | **TanStack Query** | nodes, edges, graph, threads, search |
| Auth/session | TanStack Query + cookies | `/auth/me`, refresh on 401 |
| UI/local | **Zustand** | sidebar open, active filters, theme, command palette |
| Forms | **react-hook-form + Zod** | login, register, node form, settings |
| Streaming | local component state + reader | live chat tokens |

- **Optimistic updates** for create/edit/delete nodes & edges.
- **Query invalidation** keys: `['nodes']`, `['node', id]`, `['graph']`, `['threads']`.

---

## 5. API client & types

- A thin `apiClient` (fetch wrapper) handles base URL, credentials (cookies), JSON, and error normalization; auto-calls `/auth/refresh` on 401 then retries once.
- Types generated from backend OpenAPI (`openapi-typescript`) → no drift between front and back.
- SSE handled by a `streamChat()` helper using `fetch` + `ReadableStream`.

---

## 6. Performance & UX

- **Marketing**: SSG/ISR, optimized images, minimal JS.
- **App shell**: code-split routes; the heavy graph lib is dynamically imported (`next/dynamic`, `ssr:false`).
- **Loading**: skeletons + Suspense; never a blank screen.
- **Feedback**: toasts for mutations, inline validation, streaming for AI.
- **Empty states**: every list has a helpful empty state (mirrors prototype's "seed demo data" idea via a one-click "Load sample knowledge base").
- **Command palette** (⌘K) for quick navigation/creation (nice-to-have).

---

## 7. Folder structure (frontend)

```
frontend/src/
├── app/
│   ├── (marketing)/{page.tsx, pricing/, about/}
│   ├── (auth)/{login/, register/, forgot-password/, reset-password/}
│   ├── (app)/{layout.tsx, dashboard/, nodes/, graph/, chat/, search/, settings/}
│   ├── layout.tsx
│   └── globals.css
├── components/{ui/, shared/, graph/, chat/, nodes/, marketing/}
├── lib/{api-client.ts, auth.ts, sse.ts, utils.ts, types.gen.ts}
├── hooks/{use-nodes.ts, use-graph.ts, use-chat.ts, use-auth.ts}
└── stores/{ui-store.ts, theme-store.ts}
```

---

Next: **[06 — AI Integration](./06-ai-integration.md)**
