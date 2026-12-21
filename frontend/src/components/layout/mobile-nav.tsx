
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  FolderKanban,
  ListTodo,
  BrainCircuit,
} from "lucide-react";

const items = [
  { name: "Home", href: "/dashboard", icon: LayoutDashboard },
  { name: "Projects", href: "/dashboard/projects", icon: FolderKanban },
  { name: "Tasks", href: "/dashboard/tasks", icon: ListTodo },
  { name: "AI", href: "/dashboard/ai", icon: BrainCircuit },
];

export default function MobileNav() {
  const pathname = usePathname();

  return (
    <nav className="flex overflow-x-auto border-b border-slate-200 bg-white md:hidden">
      {items.map((item) => {
        const Icon = item.icon;
        const active = pathname === item.href;

        return (
          <Link
            key={item.href}
            href={item.href}
            className={`flex min-w-0 flex-1 flex-col items-center gap-1 px-3 py-3 text-xs ${
              active
                ? "font-semibold text-blue-600"
                : "text-slate-500"
            }`}
          >
            <Icon size={19} />
            {item.name}
          </Link>
        );
      })}
    </nav>
  );
}
