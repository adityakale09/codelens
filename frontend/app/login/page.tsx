
# 3D Neumorphism Login Page
login_3d = '''"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { useRedirectIfAuth } from "@/hooks/useAuth";
import { Loader2 } from "lucide-react";

export default function LoginPage() {
  useRedirectIfAuth();
  const router = useRouter();
  const { setAuth } = useAuthStore();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const { data: tokenData } = await authApi.login(email, password);
      const { data: userData } = await authApi.me();
      setAuth(userData, tokenData.access_token);
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Invalid credentials");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#e0e5ec] flex items-center justify-center relative overflow-hidden">
      {/* Animated 3D Background Elements */}
      <div className="absolute inset-0 pointer-events-none">
        {/* Floating Sphere 1 - Top Left */}
        <div 
          className="absolute top-[10%] left-[8%] w-24 h-24 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[8px_8px_16px_#b8b9be,-8px_-8px_16px_#ffffff] animate-float-slow"
          style={{ transform: "translateZ(40px)" }}
        />
        
        {/* Floating Sphere 2 - Top Right */}
        <div 
          className="absolute top-[15%] right-[12%] w-16 h-16 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[6px_6px_12px_#b8b9be,-6px_-6px_12px_#ffffff] animate-float-medium"
          style={{ transform: "translateZ(60px)" }}
        />

        {/* Floating Sphere 3 - Bottom Left */}
        <div 
          className="absolute bottom-[20%] left-[15%] w-20 h-20 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[7px_7px_14px_#b8b9be,-7px_-7px_14px_#ffffff] animate-float-fast"
          style={{ transform: "translateZ(30px)" }}
        />

        {/* Floating Sphere 4 - Bottom Right */}
        <div 
          className="absolute bottom-[12%] right-[8%] w-28 h-28 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[9px_9px_18px_#b8b9be,-9px_-9px_18px_#ffffff] animate-float-slow"
          style={{ transform: "translateZ(50px)" }}
        />

        {/* 3D Cube - Left side */}
        <div 
          className="absolute top-[40%] left-[5%] w-12 h-12 rounded-xl bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[5px_5px_10px_#b8b9be,-5px_-5px_10px_#ffffff] animate-rotate-slow"
          style={{ transform: "perspective(500px) rotateY(25deg) rotateX(15deg)" }}
        />

        {/* 3D Cylinder - Right side */}
        <div 
          className="absolute top-[55%] right-[6%] w-14 h-14 rounded-full bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[5px_5px_10px_#b8b9be,-5px_-5px_10px_#ffffff] animate-pulse-glow"
          style={{ transform: "perspective(500px) rotateY(-20deg)" }}
        />

        {/* Platform/Stage */}
        <div 
          className="absolute bottom-[8%] left-1/2 -translate-x-1/2 w-[500px] h-[120px] rounded-[50%] bg-gradient-to-b from-[#d1d9e6] to-[#e0e5ec] shadow-[inset_0_-8px_16px_#b8b9be,0_8px_16px_#b8b9be]"
          style={{ transform: "perspective(800px) rotateX(60deg)" }}
        />
      </div>

      {/* Main 3D Card */}
      <div 
        className="relative z-10 w-full max-w-[420px] mx-4"
        style={{ perspective: "1000px" }}
      >
        <div 
          className="bg-[#e0e5ec] rounded-[32px] p-10 shadow-[20px_20px_60px_#b8b9be,-20px_-20px_60px_#ffffff] border border-[#ffffff40]"
          style={{ transform: "translateZ(80px)" }}
        >
          {/* Logo */}
          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-[#f0f3f8] to-[#d1d9e6] shadow-[6px_6px_12px_#b8b9be,-6px_-6px_12px_#ffffff] mb-4">
              <svg className="w-8 h-8 text-[#3b82f6]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <polyline points="16 18 22 12 16 6" />
                <polyline points="8 6 2 12 8 18" />
              </svg>
            </div>
            <h1 className="text-2xl font-bold text-[#2d3748] tracking-tight">CodeLens</h1>
            <p className="text-[#718096] text-sm mt-1">Welcome back</p>
          </div>

          {error && (
            <div className="mb-5 p-3 rounded-xl bg-red-50/80 text-red-600 text-sm shadow-[inset_2px_2px_5px_#fecaca,inset_-2px_-2px_5px_#ffffff]">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Email Input - Neumorphism */}
            <div>
              <label className="block text-sm font-semibold text-[#4a5568] mb-2 ml-1">Email</label>
              <div className="relative">
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full px-5 py-3.5 bg-[#e0e5ec] rounded-2xl text-[#2d3748] placeholder-[#a0aec0] outline-none transition-all duration-300 shadow-[inset_4px_4px_8px_#b8b9be,inset_-4px_-4px_8px_#ffffff] focus:shadow-[inset_6px_6px_12px_#b8b9be,inset_-6px_-6px_12px_#ffffff]"
                  placeholder="you@example.com"
                />
              </div>
            </div>

            {/* Password Input - Neumorphism */}
            <div>
              <label className="block text-sm font-semibold text-[#4a5568] mb-2 ml-1">Password</label>
              <div className="relative">
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full px-5 py-3.5 bg-[#e0e5ec] rounded-2xl text-[#2d3748] placeholder-[#a0aec0] outline-none transition-all duration-300 shadow-[inset_4px_4px_8px_#b8b9be,inset_-4px_-4px_8px_#ffffff] focus:shadow-[inset_6px_6px_12px_#b8b9be,inset_-6px_-6px_12px_#ffffff]"
                  placeholder="••••••••"
                />
              </div>
            </div>

            {/* Sign In Button - 3D Press Effect */}
            <button
              type="submit"
              disabled={loading}
              className="w-full py-4 mt-2 bg-gradient-to-r from-[#3b82f6] to-[#2563eb] text-white rounded-2xl font-semibold text-sm tracking-wide shadow-[6px_6px_12px_#1d4ed880,-6px_-6px_12px_#60a5fa40] hover:shadow-[4px_4px_8px_#1d4ed880,-4px_-4px_8px_#60a5fa40] active:shadow-[inset_4px_4px_8px_#1e40af,inset_-4px_-4px_8px_#3b82f6] active:translate-y-[2px] transition-all duration-200 disabled:opacity-60 flex items-center justify-center gap-2"
            >
              {loading ? (
                <Loader2 className="h-5 w-5 animate-spin" />
              ) : (
                "Sign In"
              )}
            </button>
          </form>

          <p className="text-center text-sm text-[#718096] mt-6">
            Don&apos;t have an account?{" "}
            <Link href="/register" className="text-[#3b82f6] font-semibold hover:text-[#2563eb] transition-colors">
              Sign up
            </Link>
          </p>
        </div>
      </div>

      {/* CSS Animations */}
      <style jsx global>{`
        @keyframes float-slow {
          0%, 100% { transform: translateY(0px) translateZ(40px) rotate(0deg); }
          50% { transform: translateY(-20px) translateZ(40px) rotate(5deg); }
        }
        @keyframes float-medium {
          0%, 100% { transform: translateY(0px) translateZ(60px) rotate(0deg); }
          50% { transform: translateY(-15px) translateZ(60px) rotate(-5deg); }
        }
        @keyframes float-fast {
          0%, 100% { transform: translateY(0px) translateZ(30px) rotate(0deg); }
          50% { transform: translateY(-25px) translateZ(30px) rotate(8deg); }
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

with open('/mnt/agents/output/frontend/app/login/page.tsx', 'w') as f:
    f.write(login_3d)

print("✅ Created: 3D Neumorphism Login Page")
