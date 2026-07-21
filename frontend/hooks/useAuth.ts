"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/store/authStore";
import { authApi } from "@/lib/api";

export function useAuth() {
  const router = useRouter();
  const { user, isAuthenticated, isLoading, setAuth, logout, setLoading } = useAuthStore();

  useEffect(() => {
    const initAuth = async () => {
      const token = localStorage.getItem("codelens_token");
      if (!token) {
        setLoading(false);
        return;
      }

      try {
        const { data } = await authApi.me();
        setAuth(data, token);
      } catch {
        logout();
      }
    };

    initAuth();
  }, [setAuth, logout, setLoading]);

  const requireAuth = () => {
    if (!isLoading && !isAuthenticated) {
      router.push("/login");
    }
  };

  return { user, isAuthenticated, isLoading, logout, requireAuth };
}

export function useRedirectIfAuth() {
  const router = useRouter();
  const { isAuthenticated, isLoading } = useAuthStore();

  useEffect(() => {
    if (!isLoading && isAuthenticated) {
      router.push("/dashboard");
    }
  }, [isAuthenticated, isLoading, router]);
}
