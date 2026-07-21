"use client";

import { useState } from "react";
import { useSearchParams } from "next/navigation";
import { useQuery, useMutation } from "@tanstack/react-query";
import { learningApi, repoApi } from "@/lib/api";
import type { Lesson, Roadmap } from "@/types";
import {
  BookOpen,
  Loader2,
  Play,
  CheckCircle,
  Circle,
  Clock,
  ChevronRight,
  GraduationCap,
} from "lucide-react";

export default function LearningPage() {
  const searchParams = useSearchParams();
  const repoId = searchParams.get("repo");
  const [selectedRepo, setSelectedRepo] = useState(repoId || "");
  const [generating, setGenerating] = useState(false);

  const { data: repos } = useQuery({
    queryKey: ["repositories"],
    queryFn: async () => {
      const { data } = await repoApi.list();
      return data;
    },
  });

  const { data: lessons, isLoading: lessonsLoading } = useQuery({
    queryKey: ["lessons", selectedRepo],
    queryFn: async () => {
      if (!selectedRepo) return [];
      const { data } = await learningApi.listLessons(selectedRepo);
      return data as Lesson[];
    },
    enabled: !!selectedRepo,
  });

  const { data: progress } = useQuery({
    queryKey: ["progress", selectedRepo],
    queryFn: async () => {
      if (!selectedRepo) return [];
      const { data } = await learningApi.getProgress(selectedRepo);
      return data;
    },
    enabled: !!selectedRepo,
  });

  const generateMutation = useMutation({
    mutationFn: (id: string) => learningApi.generateRoadmap(id),
    onSuccess: () => setGenerating(false),
    onError: () => setGenerating(false),
  });

  const handleGenerate = () => {
    if (!selectedRepo) return;
    setGenerating(true);
    generateMutation.mutate(selectedRepo);
  };

  const completedRepos = repos?.filter((r: any) => r.status === "completed") || [];

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">My Learning</h1>

      {/* Repo Selector */}
      <div className="mb-6">
        <label className="block text-sm font-medium mb-2">Select Repository</label>
        <select
          value={selectedRepo}
          onChange={(e) => setSelectedRepo(e.target.value)}
          className="w-full max-w-md px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary/50"
        >
          <option value="">Choose a repository...</option>
          {completedRepos.map((repo: any) => (
            <option key={repo.id} value={repo.id}>
              {repo.name}
            </option>
          ))}
        </select>
      </div>

      {selectedRepo && (
        <div className="mb-6 flex items-center gap-3">
          <button
            onClick={handleGenerate}
            disabled={generating}
            className="inline-flex items-center gap-2 px-4 py-2 bg-primary text-primary-foreground rounded-lg font-medium hover:bg-primary/90 transition disabled:opacity-50"
          >
            {generating ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <GraduationCap className="h-4 w-4" />
            )}
            {generating ? "Generating..." : "Generate Curriculum"}
          </button>
        </div>
      )}

      {/* Lessons List */}
      {lessonsLoading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="h-8 w-8 animate-spin text-primary" />
        </div>
      ) : lessons && lessons.length > 0 ? (
        <div className="space-y-3">
          {lessons.map((lesson, index) => (
            <div
              key={lesson.id}
              className="flex items-center gap-4 p-4 border rounded-xl hover:bg-slate-50 transition group"
            >
              <div className="flex-shrink-0">
                {lesson.status === "completed" ? (
                  <CheckCircle className="h-6 w-6 text-green-600" />
                ) : (
                  <Circle className="h-6 w-6 text-slate-300" />
                )}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs font-medium px-2 py-0.5 bg-slate-100 rounded-full text-slate-600">
                    {lesson.difficulty}
                  </span>
                  <span className="text-xs text-slate-400 flex items-center gap-1">
                    <Clock className="h-3 w-3" /> {lesson.estimated_minutes} min
                  </span>
                </div>
                <h3 className="font-medium truncate">{lesson.title}</h3>
                {lesson.description && (
                  <p className="text-sm text-slate-500 truncate">{lesson.description}</p>
                )}
              </div>
              <a
                href={`/dashboard/learn/lesson/${lesson.id}`}
                className="flex-shrink-0 p-2 text-slate-400 hover:text-primary hover:bg-primary/10 rounded-lg transition"
              >
                <ChevronRight className="h-5 w-5" />
              </a>
            </div>
          ))}
        </div>
      ) : selectedRepo ? (
        <div className="text-center py-12 text-slate-500">
          <BookOpen className="h-12 w-12 mx-auto mb-3 text-slate-300" />
          <p>No lessons yet. Generate a curriculum first.</p>
        </div>
      ) : (
        <div className="text-center py-12 text-slate-500">
          <BookOpen className="h-12 w-12 mx-auto mb-3 text-slate-300" />
          <p>Select a repository to view your learning path.</p>
        </div>
      )}
    </div>
  );
}
