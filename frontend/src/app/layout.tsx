import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";

import { LayoutBase } from "@/components/layout-base";

import { Providers } from "./providers";
import "./globals.css";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });

export const metadata: Metadata = {
  title: { default: "EstudaAqui", template: "%s | EstudaAqui" },
  description: "Gestão de conhecimento: matérias, turmas, materiais e atividades.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="pt-BR" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col">
        <Providers>
          <LayoutBase>{children}</LayoutBase>
        </Providers>
      </body>
    </html>
  );
}
