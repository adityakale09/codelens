
# 3D Neumorphism Register Page
register_3d = '''"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { useRedirectIfAuth } from "@/hooks/useAuth";
import { Loader2 } from "lucide-react";

export default function RegisterPage() {
  useRedirectIfAuth();
  const router = useRouter();
  const { setAuth } = useAuthStore();
  const [form, setForm] = useState({
    email: "",
    password: "",
    full_name: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      await authApi.register(form.email, form.password, form.full_name || undefined);
      const { data: tokenData } = await authApi.login(form.email, form.password);
      const { data: userData } = await authApi.me();
      setAuth(userData, tokenData.access_token);
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Registration failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#e0e5ec] flex items-center justify-center relative overflow-hidden">
      {/* Animated 3D Background Elements */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-[8%] left-[10%] w-20 h-20 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[7px_7px_14px_#b8b9be,-7px_-7px_14px_#ffffff] animate-float-slow" />
        <div className="absolute top-[12%] right-[15%] w-14 h-14 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[5px_5px_10px_#b8b9be,-5px_-5px_10px_#ffffff] animate-float-medium" />
        <div className="absolute bottom-[18%] left-[12%] w-24 h-24 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[8px_8px_16px_#b8b9be,-8px_-8px_16px_#ffffff] animate-float-fast" />
        <div className="absolute bottom-[10%] right-[10%] w-16 h-16 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[6px_6px_12px_#b8b9be,-6px_-6px_12px_#ffffff] animate-float-slow" />
        <div className="absolute top-[45%] left-[6%] w-10 h-10 rounded-xl bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[4px_4px_8px_#b8b9be,-4px_-4px_8px_#ffffff] animate-rotate-slow" />
        <div className="absolute top-[50%] right-[8%] w-12 h-12 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[5px_5px_10px_#b8b9be,-5px_-5px_10px_#ffffff] animate-pulse-glow" />
        <div className="absolute bottom-[6%] left-1/2 -translate-x-1/2 w-[480px] h-[100px] rounded-[50%] bg-gradient-to-b from-[#d1d9e6] to-[#e0e5ec] shadow-[inset_0_-6px_12px_#b8b9be,0_6px_12px_#b8b9be]" style={{ transform: "perspective(800px) rotateX(60deg)" }} />
      </div>

      {/* Main 3D Card */}
      <div className="relative z-10 w-full max-w-[420px] mx-4" style={{ perspective: "1000px" }}>
        <div className="bg-[#e0e5ec] rounded-[32px] p-10 shadow-[20px_20px_60px_#b8b9be,-20px_-20px_60px_#ffffff] border border-[#ffffff40]" style={{ transform: "translateZ(80px)" }}>
          {/* Logo */}
          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[6px_6px_12px_#b8b9be,-6px_-6px_12px_#ffffff] mb-4">
              <svg className="w-8 h-8 text-[#3b82f6]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <polyline points="16 18 22 12 16 6" />
                <polyline points="8 6 2 12 8 18" />
              </svg>
            </div>
            <h1 className="text-2xl font-bold text-[#2d3748] tracking-tight">CodeLens</h1>
            <p className="text-[#718096] text-sm mt-1">Create your account</p>
          </div>

          {error && (
            <div className="mb-5 p-3 rounded-xl bg-red-50/80 text-red-600 text-sm shadow-[inset_2px_2px_5px_#fecaca,inset_-2px_-2px_5px_#ffffff]">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-semibold text-[#4a5568] mb-2 ml-1">Full Name</label>
              <input
                type="text"
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                className="w-full px-5 py-3.5 bg-[#e0e5ec] rounded-2xl text-[#2d3748] placeholder-[#a0aec0] outline-none transition-all duration-300 shadow-[inset_4px_4px_8px_#b8b9be,inset_-4px_-4px_8px_#ffffff] focus:shadow-[inset_6px_6px_12px_#b8b9be,inset_-6px_-6px_12px_#ffffff]"
                placeholder="John Doe"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-[#4a5568] mb-2 ml-1">Email</label>
              <input
                type="email"
                required
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                className="w-full px-5 py-3.5 bg-[#e0e5ec] rounded-2xl text-[#2d3748] placeholder-[#a0aec0] outline-none transition-all duration-300 shadow-[inset_4px_4px_8px_#b8b9be,inset_-4px_-4px_8px_#ffffff] focus:shadow-[inset_6px_6px_12px_#b8b9be,inset_-6px_-6px_12px_#ffffff]"
                placeholder="you@example.com"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-[#4a5568] mb-2 ml-1">Password</label>
              <input
                type="password"
                required
                minLength={8}
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                className="w-full px-5 py-3.5 bg-[#e0e5ec] rounded-2xl text-[#2d3748] placeholder-[#a0aec0] outline-none transition-all duration-300 shadow-[inset_4px_4px_8px_#b8b9be,inset_-4px_-4px_8px_#ffffff] focus:shadow-[inset_6px_6px_12px_#b8b9be,inset_-6px_-6px_12px_#ffffff]"
                placeholder="Min 8 characters"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full py-4 mt-2 bg-gradient-to-r from-[#3b82f6] to-[#2563eb] text-white rounded-2xl font-semibold text-sm tracking-wide shadow-[6px_6px_12px_#1d4ed880,-6px_-6px_12px_#60a5fa40] hover:shadow-[4px_4px_8px_#1d4ed880,-4px_-4px_8px_#60a5fa40] active:shadow-[inset_4px_4px_8px_#1e40af,inset_-4px_-4px_8px_#3b82f6] active:translate-y-[2px] transition-all duration-200 disabled:opacity-60 flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 className="h-5 w-5 animate-spin" /> : "Create Account"}
            </button>
          </form>

          <p className="text-center text-sm text-[#718096] mt-6">
            Already have an account?{" "}
            <Link href="/login" className="text-[#3b82f6] font-semibold hover:text-[#2563eb] transition-colors">
              Sign in
            </Link>
          </p>
        </div>
      </div>

      <style jsx global>{`
        @keyframes float-slow {
          0%, 100% { transform: translateY(0px) rotate(0deg); }
          50% { transform: translateY(-20px) rotate(5deg); }
        }
        @keyframes float-medium {
          0%, 100% { transform: translateY(0px) rotate(0deg); }
          50% { transform: translateY(-15px) rotate(-5deg); }
        }
        @keyframes float-fast {
          0%, 100% { transform: translateY(0px) rotate(0deg); }
          50% { transform: translateY(-25px) rotate(8deg); }
        }
        @keyframes rotate-slow {
          0% { transform: perspective(500px) rotateY(25deg) rotateX(15deg) rotateZ(0deg); }
          100% { transform: perspective(500px) rotateY(25deg) rotateX(15deg) rotateZ(360deg); }
        }
        @keyframes pulse-glow {
          0%, 100% { box-shadow: 5px 5px 10px #b8b9be, -5px -5px 10px #ffffff; }
          50% { box-shadow: 8px 8px 16px #b8b9be, -8px -8px 16px #ffffff, 0 0 20px rgba(59, 130, 246, 0.15); }
        }
        .animate-float-slow { animation: float-slow 8s ease-in-out infinite; }
        .animate-float-medium { animation: float-medium 6s ease-in-out infinite; }
        .animate-float-fast { animation: float-fast 5s ease-in-out infinite; }
        .animate-rotate-slow { animation: rotate-slow 20s linear infinite; }
        .animate-pulse-glow { animation: pulse-glow 4s ease-in-out infinite; }
      `}</style>
    </div>
  );
}
'''

with open('/mnt/agents/output/frontend/app/register/page.tsx', 'w') as f:
    f.write(register_3d)

# Update landing page to match 3D neumorphism
landing_3d = '''"use client";

import Link from "next/link";
import { useAuthStore } from "@/store/authStore";
import { ArrowRight, Code2, Brain, GitBranch, Zap } from "lucide-react";

export default function LandingPage() {
  const { isAuthenticated } = useAuthStore();

  return (
    <div className="min-h-screen bg-[#e0e5ec] relative overflow-hidden">
      {/* 3D Background Elements */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-[5%] left-[5%] w-32 h-32 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[10px_10px_20px_#b8b9be,-10px_-10px_20px_#ffffff] animate-float-slow" />
        <div className="absolute top-[10%] right-[8%] w-24 h-24 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[8px_8px_16px_#b8b9be,-8px_-8px_16px_#ffffff] animate-float-medium" />
        <div className="absolute bottom-[15%] left-[8%] w-28 h-28 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[9px_9px_18px_#b8b9be,-9px_-9px_18px_#ffffff] animate-float-fast" />
        <div className="absolute bottom-[10%] right-[5%] w-20 h-20 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[7px_7px_14px_#b8b9be,-7px_-7px_14px_#ffffff] animate-float-slow" />
        <div className="absolute top-[40%] left-[3%] w-14 h-14 rounded-xl bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[5px_5px_10px_#b8b9be,-5px_-5px_10px_#ffffff] animate-rotate-slow" />
        <div className="absolute top-[60%] right-[4%] w-16 h-16 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[6px_6px_12px_#b8b9be,-6px_-6px_12px_#ffffff] animate-pulse-glow" />
      </div>

      {/* Navbar */}
      <nav className="relative z-10 bg-[#e0e5ec]/80 backdrop-blur-sm sticky top-0 border-b border-[#ffffff30]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-2">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[4px_4px_8px_#b8b9be,-4px_-4px_8px_#ffffff] flex items-center justify-center">
                <Code2 className="h-5 w-5 text-[#3b82f6]" />
              </div>
              <span className="text-xl font-bold text-[#2d3748]">CodeLens</span>
            </div>
            <div className="flex items-center gap-4">
              {isAuthenticated ? (
                <Link
                  href="/dashboard"
                  className="inline-flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-[#3b82f6] to-[#2563eb] text-white rounded-2xl font-medium shadow-[4px_4px_8px_#1d4ed880,-4px_-4px_8px_#60a5fa40] hover:shadow-[2px_2px_6px_#1d4ed880,-2px_-2px_6px_#60a5fa40] active:translate-y-[1px] transition-all"
                >
                  Dashboard <ArrowRight className="h-4 w-4" />
                </Link>
              ) : (
                <>
                  <Link href="/login" className="text-sm font-medium text-[#4a5568] hover:text-[#3b82f6] transition px-4 py-2 rounded-2xl shadow-[3px_3px_6px_#b8b9be,-3px_-3px_6px_#ffffff]">
                    Sign in
                  </Link>
                  <Link
                    href="/register"
                    className="inline-flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-[#3b82f6] to-[#2563eb] text-white rounded-2xl font-medium shadow-[4px_4px_8px_#1d4ed880,-4px_-4px_8px_#60a5fa40] hover:shadow-[2px_2px_6px_#1d4ed880,-2px_-2px_6px_#60a5fa40] active:translate-y-[1px] transition-all"
                  >
                    Get Started
                  </Link>
                </>
              )}
            </div>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative z-10 pt-20 pb-16 px-4">
        <div className="max-w-5xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[#e0e5ec] shadow-[inset_3px_3px_6px_#b8b9be,inset_-3px_-3px_6px_#ffffff] text-[#3b82f6] text-sm font-medium mb-8">
            <Zap className="h-4 w-4" /> AI-Powered Learning
          </div>
          <h1 className="text-5xl sm:text-6xl font-extrabold tracking-tight text-[#2d3748] mb-6">
            Learn from Any{" "}
            <span className="text-[#3b82f6]">Codebase</span>
          </h1>
          <p className="text-xl text-[#718096] max-w-2xl mx-auto mb-10">
            Upload a GitHub repository or ZIP file. CodeLens analyzes the code,
            builds a dependency graph, and generates a personalized learning path
            with lessons, quizzes, and hands-on challenges.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href={isAuthenticated ? "/dashboard" : "/register"}
              className="inline-flex items-center justify-center gap-2 px-8 py-4 bg-gradient-to-r from-[#3b82f6] to-[#2563eb] text-white rounded-2xl font-semibold text-lg shadow-[6px_6px_12px_#1d4ed880,-6px_-6px_12px_#60a5fa40] hover:shadow-[4px_4px_10px_#1d4ed880,-4px_-4px_10px_#60a5fa40] active:translate-y-[2px] transition-all"
            >
              Start Learning <ArrowRight className="h-5 w-5" />
            </Link>
            <a
              href="#how-it-works"
              className="inline-flex items-center justify-center gap-2 px-8 py-4 bg-[#e0e5ec] text-[#4a5568] rounded-2xl font-semibold text-lg shadow-[6px_6px_12px_#b8b9be,-6px_-6px_12px_#ffffff] hover:shadow-[4px_4px_10px_#b8b9be,-4px_-4px_10px_#ffffff] active:shadow-[inset_4px_4px_8px_#b8b9be,inset_-4px_-4px_8px_#ffffff] active:translate-y-[2px] transition-all"
            >
              How it Works
            </a>
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="how-it-works" className="relative z-10 py-20 px-4">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-center text-[#2d3748] mb-16">How CodeLens Works</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <FeatureCard
              icon={<GitBranch className="h-8 w-8" />}
              title="Upload Repository"
              description="Paste a GitHub URL or upload a ZIP. We clone, extract, and validate your code automatically."
            />
            <FeatureCard
              icon={<Brain className="h-8 w-8" />}
              title="AI Analysis"
              description="Our engine detects languages, parses ASTs, builds dependency graphs, and extracts symbols."
            />
            <FeatureCard
              icon={<Zap className="h-8 w-8" />}
              title="Learn Interactively"
              description="Get a custom curriculum with lessons, quizzes, and coding challenges tailored to the repo."
            />
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="relative z-10 py-20 px-4">
        <div className="max-w-3xl mx-auto text-center">
          <div className="bg-[#e0e5ec] rounded-[32px] p-10 shadow-[20px_20px_60px_#b8b9be,-20px_-20px_60px_#ffffff] border border-[#ffffff40]">
            <h2 className="text-3xl font-bold text-[#2d3748] mb-4">Ready to dive in?</h2>
            <p className="text-[#718096] mb-8">
              Join thousands of developers learning from real-world codebases.
            </p>
            <Link
              href={isAuthenticated ? "/dashboard" : "/register"}
              className="inline-flex items-center gap-2 px-8 py-4 bg-gradient-to-r from-[#3b82f6] to-[#2563eb] text-white rounded-2xl font-semibold text-lg shadow-[6px_6px_12px_#1d4ed880,-6px_-6px_12px_#60a5fa40] hover:shadow-[4px_4px_10px_#1d4ed880,-4px_-4px_10px_#60a5fa40] active:translate-y-[2px] transition-all"
            >
              Get Started Free <ArrowRight className="h-5 w-5" />
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="relative z-10 py-8 px-4 border-t border-[#ffffff30]">
        <div className="max-w-6xl mx-auto flex justify-between items-center">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[3px_3px_6px_#b8b9be,-3px_-3px_6px_#ffffff] flex items-center justify-center">
              <Code2 className="h-4 w-4 text-[#3b82f6]" />
            </div>
            <span className="font-semibold text-[#2d3748]">CodeLens</span>
          </div>
          <p className="text-sm text-[#718096]">© 2026 CodeLens. All rights reserved.</p>
        </div>
      </footer>

      <style jsx global>{`
        @keyframes float-slow {
          0%, 100% { transform: translateY(0px) rotate(0deg); }
          50% { transform: translateY(-20px) rotate(5deg); }
        }
        @keyframes float-medium {
          0%, 100% { transform: translateY(0px) rotate(0deg); }
          50% { transform: translateY(-15px) rotate(-5deg); }
        }
        @keyframes float-fast {
          0%, 100% { transform: translateY(0px) rotate(0deg); }
          50% { transform: translateY(-25px) rotate(8deg); }
        }
        @keyframes rotate-slow {
          0% { transform: perspective(500px) rotateY(25deg) rotateX(15deg) rotateZ(0deg); }
          100% { transform: perspective(500px) rotateY(25deg) rotateX(15deg) rotateZ(360deg); }
        }
        @keyframes pulse-glow {
          0%, 100% { box-shadow: 5px 5px 10px #b8b9be, -5px -5px 10px #ffffff; }
          50% { box-shadow: 8px 8px 16px #b8b9be, -8px -8px 16px #ffffff, 0 0 20px rgba(59, 130, 246, 0.15); }
        }
        .animate-float-slow { animation: float-slow 8s ease-in-out infinite; }
        .animate-float-medium { animation: float-medium 6s ease-in-out infinite; }
        .animate-float-fast { animation: float-fast 5s ease-in-out infinite; }
        .animate-rotate-slow { animation: rotate-slow 20s linear infinite; }
        .animate-pulse-glow { animation: pulse-glow 4s ease-in-out infinite; }
      `}</style>
    </div>
  );
}

function FeatureCard({
  icon,
  title,
  description,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
}) {
  return (
    <div className="p-6 rounded-[24px] bg-[#e0e5ec] shadow-[10px_10px_30px_#b8b9be,-10px_-10px_30px_#ffffff] border border-[#ffffff40] hover:shadow-[15px_15px_40px_#b8b9be,-15px_-15px_40px_#ffffff] transition-all duration-300">
      <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[5px_5px_10px_#b8b9be,-5px_-5px_10px_#ffffff] flex items-center justify-center text-[#3b82f6] mb-4">
        {icon}
      </div>
      <h3 className="text-xl font-semibold text-[#2d3748] mb-2">{title}</h3>
      <p className="text-[#718096]">{description}</p>
    </div>
  );
}
'''

with open('/mnt/agents/output/frontend/app/page.tsx', 'w') as f:
    f.write(landing_3d)

print("✅ Created: 3D Neumorphism Register Page")
print("✅ Updated: Landing Page with matching 3D style")
