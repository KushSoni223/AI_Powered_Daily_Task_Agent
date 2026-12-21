
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  FolderKanban,
  ListTodo,
  BrainCircuit,
  ChartNoAxesCombined,
  Settings,
  CalendarCheck,
  Sun,
  AlertTriangle,
} from "lucide-react";

const navigation = [
  {
    name: "Overview",
    href: "/dashboard",
    icon: LayoutDashboard,
  },
  {
    name: "Projects",
    href: "/dashboard/projects",
    icon: FolderKanban,
  },
  {
    name: "Tasks",
    href: "/dashboard/tasks",
    icon: ListTodo,
  },
  {
    name: "AI Assistant",
    href: "/dashboard/ai",
    icon: BrainCircuit,
  },
  {
    name: "Daily Planning",
    href: "/dashboard/planning",
    icon: CalendarCheck,
  },
  {
    name: "Daily Standup",
    href: "/dashboard/standup",
    icon: Sun,
  },
  {
    name: "Risk Analysis",
    href: "/dashboard/risk",
    icon: AlertTriangle,
  },
  {
    name: "Productivity",
    href: "/dashboard/productivity",
    icon: ChartNoAxesCombined,
  },
  {
    name: "Settings",
    href: "/dashboard/settings",
    icon: Settings,
  },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex h-full w-64 flex-col border-r border-slate-800 bg-slate-950 text-white">
      <div className="border-b border-slate-800 px-6 py-6">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600">
            <BrainCircuit size={22} />
          </div>

          <div>
            <h1 className="text-sm font-bold">
              AI Task Agent
            </h1>
            <p className="text-xs text-slate-400">
              Developer Workspace
            </p>
          </div>
        </div>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-6">
        <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
          Workspace
        </p>

        {navigation.map((item) => {
          const Icon = item.icon;

          const isActive =
            pathname === item.href ||
            (item.href !== "/dashboard" &&
              pathname.startsWith(item.href));

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-lg px-3 py-3 text-sm transition ${
                isActive
                  ? "bg-blue-600 text-white"
                  : "text-slate-400 hover:bg-slate-800 hover:text-white"
              }`}
            >
              <Icon size={19} />
              {item.name}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-slate-800 px-5 py-4">
        <p className="text-xs text-slate-500">
          AI Daily Task Agent
        </p>
        <p className="mt-1 text-xs text-slate-600">
          Version 1.0.0
        </p>
      </div>
    </aside>
  );
}
