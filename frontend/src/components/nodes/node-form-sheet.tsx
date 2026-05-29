"use client";

import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { Loader2, Wand2 } from "lucide-react";
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetBody } from "@/components/ui/sheet";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select } from "@/components/ui/select";
import { useCreateNode, useUpdateNode } from "@/hooks/use-nodes";
import { useTags } from "@/hooks/use-ai";
import type { Node } from "@/lib/nodes";

const NODE_TYPES = [
  "note",
  "idea",
  "research",
  "meeting",
  "code",
  "article",
  "book",
  "person",
] as const;

const nodeFormSchema = z.object({
  title: z.string().min(1, "Title is required"),
  content: z.string().optional(),
  node_type: z.string().default("note"),
  tags: z.string().optional(),
});

type NodeFormValues = z.infer<typeof nodeFormSchema>;

interface NodeFormSheetProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  editNode?: Node | null;
}

export function NodeFormSheet({ open, onOpenChange, editNode }: NodeFormSheetProps) {
  const createMutation = useCreateNode();
  const updateMutation = useUpdateNode();
  const tagsMutation = useTags();
  const isEditing = !!editNode;

  const {
    register,
    handleSubmit,
    reset,
    watch,
    setValue,
    formState: { errors },
  } = useForm<NodeFormValues>({
    defaultValues: {
      title: "",
      content: "",
      node_type: "note",
      tags: "",
    },
  });

  const titleValue = watch("title");
  const contentValue = watch("content");

  const handleAutoTag = async () => {
    if (!titleValue) return;
    const result = await tagsMutation.mutateAsync({
      title: titleValue,
      content: contentValue || undefined,
    });
    setValue("tags", result.tags.join(", "));
  };

  useEffect(() => {
    if (editNode) {
      reset({
        title: editNode.title,
        content: editNode.content || "",
        node_type: editNode.node_type,
        tags: editNode.tags?.join(", ") || "",
      });
    } else {
      reset({
        title: "",
        content: "",
        node_type: "note",
        tags: "",
      });
    }
  }, [editNode, reset]);

  const onSubmit = async (values: NodeFormValues) => {
    const tags = values.tags
      ? values.tags.split(",").map((t) => t.trim()).filter(Boolean)
      : undefined;

    if (isEditing && editNode) {
      await updateMutation.mutateAsync({
        id: editNode.id,
        data: {
          title: values.title,
          content: values.content || undefined,
          node_type: values.node_type,
          tags,
        },
      });
    } else {
      await createMutation.mutateAsync({
        title: values.title,
        content: values.content || undefined,
        node_type: values.node_type,
        tags,
      });
    }
    onOpenChange(false);
  };

  const isPending = createMutation.isPending || updateMutation.isPending;

  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent onClose={() => onOpenChange(false)}>
        <SheetHeader>
          <SheetTitle>{isEditing ? "Edit Node" : "Create Node"}</SheetTitle>
        </SheetHeader>
        <SheetBody>
          <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-4">
            <div className="flex flex-col gap-2">
              <Label htmlFor="title">Title</Label>
              <Input
                id="title"
                placeholder="Enter node title..."
                {...register("title", { required: "Title is required" })}
              />
              {errors.title && (
                <p className="text-xs text-destructive">{errors.title.message}</p>
              )}
            </div>

            <div className="flex flex-col gap-2">
              <Label htmlFor="node_type">Type</Label>
              <Select id="node_type" {...register("node_type")}>
                {NODE_TYPES.map((type) => (
                  <option key={type} value={type}>
                    {type.charAt(0).toUpperCase() + type.slice(1)}
                  </option>
                ))}
              </Select>
            </div>

            <div className="flex flex-col gap-2">
              <Label htmlFor="content">Content</Label>
              <Textarea
                id="content"
                placeholder="Write your content..."
                rows={6}
                {...register("content")}
              />
            </div>

            <div className="flex flex-col gap-2">
              <div className="flex items-center justify-between">
                <Label htmlFor="tags">Tags</Label>
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  onClick={handleAutoTag}
                  disabled={!titleValue || tagsMutation.isPending}
                  className="h-6 px-2 text-xs"
                >
                  {tagsMutation.isPending ? (
                    <Loader2 className="size-3 animate-spin" data-icon="inline-start" />
                  ) : (
                    <Wand2 className="size-3" data-icon="inline-start" />
                  )}
                  Auto-tag
                </Button>
              </div>
              <Input
                id="tags"
                placeholder="ai, research, ideas (comma-separated)"
                {...register("tags")}
              />
            </div>

            <Button type="submit" disabled={isPending} className="mt-2">
              {isPending
                ? "Saving..."
                : isEditing
                  ? "Update Node"
                  : "Create Node"}
            </Button>
          </form>
        </SheetBody>
      </SheetContent>
    </Sheet>
  );
}
