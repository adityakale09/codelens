"use client";

import { useState, useCallback } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { repoApi } from "@/lib/api";
import type { Repository } from "@/types";
import {
  FolderGit,
  Github,
  Upload,
  Trash2,
  Loader2,
  CheckCircle,
  AlertCircle,
  Clock,
  ExternalLink,
} from "lucide-react";

export default function RepositoriesPage() {
  const queryClient = useQueryClient();
  const [githubUrl, setGithubUrl] = useState("");
  const [repoName, setRepoName] = useState("");
  const [activeTab, setActiveTab] = useState<"github" | "zip">("github");

  const { data: repos, isLoading } = useQuery({
    queryKey: ["repositories"],
    queryFn: async () => {
      const { data } = await repoApi.list();
      return data as Repository[];
    },
  });

  const createGithubMutation = useMutation({
    mutationFn: (url: string) => repoApi.createFromGithub({ source_url: url }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["repositories"] });
      setGithubUrl("");
    },
  });

  const uploadZipMutation = useMutation({
    mutationFn: (formData: FormData) => repoApi.uploadZip(formData),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["repositories"] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => repoApi.delete(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["repositories"] }),
  });

  const handleGithubSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (githubUrl) createGithubMutation.mutate(githubUrl);
  };

  const handleZipUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    formData.append("name", repoName || file.name.replace(".zip", ""));
    uploadZipMutation.mutate(formData);
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "completed":
        return <CheckCircle className="h-4 w-4 text-green-600" />;
      case "failed":
        return <AlertCircle className="h-4 w-4 text-red-600" />;
      case "analyzing":
        return <Loader2 className="h-4 w-4 text-amber-600 animate-spin" />;
      default:
        return <Clock className="h-4 w-4 text-slate-400" />;
    }
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Repositories</h1>

      {/* Upload Section */}
      <div className="border rounded-xl p-6 mb-8 bg-slate-50/50">
        <div className="flex gap-4 mb-4">
          <button
            onClick={() => setActiveTab("github")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
              activeTab === "github"
                ? "bg-primary text-primary-foreground"
                : "bg-white border hover:bg-slate-50"
            }`}
          >
            <Github className="h-4 w-4 inline mr-2" />
            GitHub URL
          </button>
          <button
            onClick={() => setActiveTab("zip")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
              activeTab === "zip"
                ? "bg-primary text-primary-foreground"
                : "bg-white border hover:bg-slate-50"
            }`}
          >
            <Upload className="h-4 w-4 inline mr-2" />
            ZIP Upload
          </button>
        </div>

        {activeTab === "github" ? (
          <form onSubmit={handleGithubSubmit} className="flex gap-3">
            <input
              type="url"
              required
              placeholder="https://github.com/username/repo"
              value={githubUrl}
              onChange={(e) => setGithubUrl(e.target.value)}
              className="flex-1 px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary/50"
            />
            <button
              type="submit"
              disabled={createGithubMutation.isPending}
              className="px-4 py-2 bg-primary text-primary-foreground rounded-lg font-medium hover:bg-primary/90 transition disabled:opacity-50 flex items-center gap-2"
            >
              {createGithubMutation.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Github className="h-4 w-4" />
              )}
              Clone
            </button>
          </form>
        ) : (
          <div className="space-y-3">
            <input
              type="text"
              placeholder="Repository name"
              value={repoName}
              onChange={(e) => setRepoName(e.target.value)}
              className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary/50"
            />
            <label className="flex items-center justify-center w-full h-32 border-2 border-dashed rounded-lg cursor-pointer hover:bg-slate-100 transition">
              <div className="text-center">
                <Upload className="h-8 w-8 text-slate-400 mx-auto mb-2" />
                <span className="text-sm text-slate-600">
                  {uploadZipMutation.isPending ? "Uploading..." : "Click to upload ZIP"}
                </span>
              </div>
              <input
                type="file"
                accept=".zip"
                className="hidden"
                onChange={handleZipUpload}
                disabled={uploadZipMutation.isPending}
              />
            </label>
          </div>
        )}

        {(createGithubMutation.isError || uploadZipMutation.isError) && (
          <div className="mt-3 p-3 rounded-lg bg-red-50 text-red-700 text-sm">
            {(createGithubMutation.error as any)?.response?.data?.detail ||
              (uploadZipMutation.error as any)?.response?.data?.detail ||
              "Upload failed"}
          </div>
        )}
      </div>

      {/* Repository List */}
      {isLoading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="h-8 w-8 animate-spin text-primary" />
        </div>
      ) : repos && repos.length > 0 ? (
        <div className="space-y-3">
          {repos.map((repo) => (
            <div
              key={repo.id}
              className="flex items-center justify-between p-4 border rounded-xl hover:bg-slate-50 transition"
            >
              <div className="flex items-center gap-3">
                <FolderGit className="h-5 w-5 text-slate-500" />
                <div>
                  <h3 className="font-medium">{repo.name}</h3>
                  <div className="flex items-center gap-2 text-sm text-slate-500">
                    {getStatusIcon(repo.status)}
                    <span className="capitalize">{repo.status}</span>
                    {repo.status_message && (
                      <span className="text-slate-400">· {repo.status_message}</span>
                    )}
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-2">
                {repo.status === "completed" && (
                  <a
                    href={`/dashboard/learn?repo=${repo.id}`}
                    className="px-3 py-1.5 text-sm bg-primary/10 text-primary rounded-lg hover:bg-primary/20 transition"
                  >
                    Learn
                  </a>
                )}
                <button
                  onClick={() => deleteMutation.mutate(repo.id)}
                  disabled={deleteMutation.isPending}
                  className="p-2 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12 text-slate-500">
          <FolderGit className="h-12 w-12 mx-auto mb-3 text-slate-300" />
          <p>No repositories yet. Upload one to get started.</p>
        </div>
      )}
    </div>
  );
}
