"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Search as SearchIcon } from "lucide-react";
import { useSearch } from "@/hooks/use-search";
import { SearchResultCard } from "@/components/search/search-result-card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Select } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import type { SearchParams } from "@/lib/search";

const NODE_TYPES = [
  { value: "", label: "All Types" },
  { value: "note", label: "Note" },
  { value: "idea", label: "Idea" },
  { value: "research", label: "Research" },
  { value: "meeting", label: "Meeting" },
  { value: "code", label: "Code" },
  { value: "article", label: "Article" },
  { value: "book", label: "Book" },
  { value: "person", label: "Person" },
];

const MODES = [
  { value: "hybrid", label: "Hybrid" },
  { value: "semantic", label: "Semantic" },
  { value: "lexical", label: "Keyword" },
] as const;

export default function SearchPage() {
  const [searchInput, setSearchInput] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [mode, setMode] = useState<"hybrid" | "semantic" | "lexical">("hybrid");
  const [typeFilter, setTypeFilter] = useState("");

  // Debounce search input
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    return () => {
      if (timerRef.current) {
        clearTimeout(timerRef.current);
      }
    };
  }, []);

  const handleSearchChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const value = e.target.value;
      setSearchInput(value);
      if (timerRef.current) {
        clearTimeout(timerRef.current);
      }
      timerRef.current = setTimeout(() => {
        setDebouncedSearch(value);
      }, 300);
    },
    []
  );

  const searchParams: SearchParams | undefined = debouncedSearch
    ? {
        q: debouncedSearch,
        mode,
        type: typeFilter || undefined,
        limit: 20,
      }
    : undefined;

  const { data, isLoading } = useSearch(searchParams);

  return (
    <div className="flex flex-1 flex-col gap-6 p-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-foreground">Search</h1>
      </div>

      {/* Search input */}
      <div className="flex flex-col gap-4">
        <div className="relative max-w-xl">
          <SearchIcon className="absolute left-2.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search your knowledge base..."
            value={searchInput}
            onChange={handleSearchChange}
            className="pl-9"
          />
        </div>

        {/* Controls row */}
        <div className="flex flex-wrap items-center gap-3">
          {/* Mode toggle */}
          <div className="flex items-center rounded-lg border border-border/50 p-0.5">
            {MODES.map((m) => (
              <Button
                key={m.value}
                variant={mode === m.value ? "default" : "ghost"}
                size="sm"
                onClick={() => setMode(m.value)}
                className="h-7 px-3 text-xs"
              >
                {m.label}
              </Button>
            ))}
          </div>

          {/* Type filter */}
          <Select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="w-[140px]"
          >
            {NODE_TYPES.map((t) => (
              <option key={t.value} value={t.value}>
                {t.label}
              </option>
            ))}
          </Select>
        </div>
      </div>

      {/* Results section */}
      {debouncedSearch && (
        <div className="flex flex-col gap-4">
          {/* Results header */}
          {data && (
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <span>
                {data.total} result{data.total !== 1 ? "s" : ""}
              </span>
              <span className="text-border">|</span>
              <span className="capitalize">{data.mode} mode</span>
            </div>
          )}

          {/* Loading state */}
          {isLoading ? (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {Array.from({ length: 6 }).map((_, i) => (
                <Skeleton key={i} className="h-[180px] rounded-xl" />
              ))}
            </div>
          ) : data && data.results.length > 0 ? (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {data.results.map((result) => (
                <SearchResultCard key={result.node.id} result={result} />
              ))}
            </div>
          ) : (
            data && (
              <div className="flex flex-col items-center justify-center gap-2 py-12">
                <p className="text-sm text-muted-foreground">
                  No results found for &ldquo;{debouncedSearch}&rdquo;
                </p>
              </div>
            )
          )}
        </div>
      )}

      {/* Initial state */}
      {!debouncedSearch && (
        <div className="flex flex-1 flex-col items-center justify-center gap-4 rounded-xl border border-dashed border-border/50 p-12">
          <div className="flex size-16 items-center justify-center rounded-full bg-muted">
            <SearchIcon className="size-8 text-gold" />
          </div>
          <div className="text-center">
            <h2 className="text-lg font-medium text-foreground">
              Search your knowledge
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              Use hybrid, semantic, or keyword search to find relevant nodes.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
