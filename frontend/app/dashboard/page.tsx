"use client";

import Link from "next/link";
import { useAuth } from "@/hooks/useAuth";
import { FolderGit, BookOpen, Trophy, ArrowRight } from "lucide-react";

export default function DashboardPage() {
  const { user } = useAuth();

  const stats = [
    { label: "Repositories", value: "0", icon: FolderGit, href: "/dashboard/repos" },
    { label: "Lessons", value: "0", icon: BookOpen, href: "/dashboard/learn" },
    { label: "Completed", value: "0", icon: Trophy, href: "/dashboard/learn" },
  ];

  return (
    <div>
      <h1 className="text-2xl font-bold mb-2">Welcome back{user?.full_name ? `, ${user.full_name}` : ""}</h1>
      <p className="text-slate-600 mb-8">Here&apos;s what&apos;s happening with your learning.</p>

      <div className="grid sm:grid-cols-3 gap-4 mb-8">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <Link
              key={stat.label}
              href={stat.href}
              className="p-4 rounded-xl border bg-slate-50/50 hover:bg-slate-50 transition group"
            >
              <div className="flex items-center justify-between mb-2">
                <Icon className="h-5 w-5 text-slate-500" />
                <ArrowRight className="h-4 w-4 text-slate-400 group-hover:text-primary transition" />
              </div>
              <div className="text-2xl font-bold">{stat.value}</div>
              <div className="text-sm text-slate-600">{stat.label}</div>
            </Link>
          );
        })}
      </div>

      <div className="border rounded-xl p-6 bg-gradient-to-br from-primary/5 to-transparent">
        <h2 className="text-lg font-semibold mb-2">Get Started</h2>
        <p className="text-slate-600 mb-4">
          Upload your first repository to begin your personalized learning journey.
        </p>
        <Link
          href="/dashboard/repos"
          className="inline-flex items-center gap-2 px-4 py-2 bg-primary text-primary-foreground rounded-lg font-medium hover:bg-primary/90 transition"
        >
          Upload Repository <ArrowRight className="h-4 w-4" />
        </Link>
      </div>
    </div>
  );
}
