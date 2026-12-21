
import { ReactNode } from "react";

import ProtectedRoute from "@/src/features/auth/protected-route";
import DashboardShell from "@/src/components/layout/dashboard-shell";

export default function DashboardLayout({
  children,
}: {
  children: ReactNode;
}) {
  return (
    <ProtectedRoute>
      <DashboardShell>
        {children}
      </DashboardShell>
    </ProtectedRoute>
  );
}
