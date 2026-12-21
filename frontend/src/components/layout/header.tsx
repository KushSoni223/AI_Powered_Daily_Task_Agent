
"use client";

import { useRouter } from "next/navigation";
import { LogOut, UserCircle } from "lucide-react";

import { useAuth } from "@/src/features/auth/auth.context";

export default function Header() {
  const { user, logout } = useAuth();
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.replace("/login");
  };

  return (
    <header className="flex h-16 items-center justify-between border-b border-slate-200 bg-white px-4 md:px-8">
      <div>
        <h2 className="text-sm font-semibold text-slate-800 md:text-base">
          Developer Workspace
        </h2>
        <p className="hidden text-xs text-slate-500 sm:block">
          Manage your projects and daily tasks
        </p>
      </div>

      <div className="flex items-center gap-4">
        <div className="hidden items-center gap-2 sm:flex">
          <UserCircle size={22} className="text-slate-500" />

          <div>
            <p className="text-sm font-medium text-slate-800">
              {user?.name || "User"}
            </p>
            <p className="text-xs text-slate-500">
              {user?.email}
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={handleLogout}
          className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-600 transition hover:bg-slate-100 hover:text-red-600"
        >
          <LogOut size={17} />
          <span className="hidden sm:inline">Logout</span>
        </button>
      </div>
    </header>
  );
}
