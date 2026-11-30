import type { ComponentProps } from "react";
import { cn } from "cn";

/** Lista de escolha do navegador, com a mesma aparência dos campos de texto (Input). */
function SelectNativo({ className, ...props }: ComponentProps<"select">) {
  return (
    <select
      data-slot="select-nativo"
      className={cn(
        "h-8 min-w-0 rounded-lg border border-input bg-transparent px-2.5 py-1 text-sm transition-colors outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 disabled:cursor-not-allowed disabled:opacity-50 dark:bg-input/30",
        className,
      )}
      {...props}
    />
  );
}

export { SelectNativo };
