"use client";

import { Menu, X } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState, type ReactNode } from "react";

import { Button, buttonVariants } from "@/components/ui/button";

const LINKS_NAVEGACAO = [
  { href: "/", rotulo: "Início" },
  { href: "/admin", rotulo: "Administrador" },
  { href: "/professor", rotulo: "Professor" },
  { href: "/aluno", rotulo: "Aluno" },
];

export function LayoutBase({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const [menuAberto, setMenuAberto] = useState(false);

  return (
    <div className="flex min-h-dvh flex-col bg-background text-foreground">
      <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b bg-card px-4">
        <div className="flex items-center gap-2">
          <Button
            type="button"
            variant="ghost"
            size="icon"
            className="md:hidden"
            aria-label={menuAberto ? "Fechar menu lateral" : "Abrir menu lateral"}
            aria-expanded={menuAberto}
            onClick={() => setMenuAberto((prev) => !prev)}
          >
            {menuAberto ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </Button>
          <Link href="/" className="text-base font-semibold tracking-tight text-foreground">
            EstudaAqui
          </Link>
        </div>

        <Link href="/login" className={buttonVariants({ size: "sm" })}>
          Entrar
        </Link>
      </header>

      <div className="flex flex-1">
        <aside
          aria-label="Menu lateral"
          className={`${
            menuAberto
              ? "fixed inset-y-14 left-0 z-20 block w-60 border-r bg-sidebar p-4 shadow-sm"
              : "hidden"
          } md:block md:w-56 md:shrink-0 md:border-r md:bg-sidebar md:p-4`}
        >
          <nav className="flex flex-col gap-1">
            {LINKS_NAVEGACAO.map((item) => {
              const ativo = item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);

              return (
                <Link
                  key={item.href}
                  href={item.href}
                  aria-current={ativo ? "page" : undefined}
                  onClick={() => setMenuAberto(false)}
                  className={`rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                    ativo
                      ? "bg-primary/12 text-primary"
                      : "text-sidebar-foreground/85 hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
                  }`}
                >
                  {item.rotulo}
                </Link>
              );
            })}
          </nav>
        </aside>

        <main className="flex flex-1 flex-col p-4 md:p-6">{children}</main>
      </div>
    </div>
  );
}
