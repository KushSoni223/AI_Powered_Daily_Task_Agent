
import type { Metadata } from "next";
import { AuthProvider } from "@/src/features/auth/auth.context";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Daily Task Agent",
  description:
    "AI-powered daily task planning and productivity management for developers.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}
