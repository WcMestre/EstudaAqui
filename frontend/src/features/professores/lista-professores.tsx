"use client";

import { Dialog } from "@base-ui/react/dialog";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";

import { apiProfessores, type Professor } from "./api";
import { FormularioProfessor } from "./formulario-professor";

type Operacao = { tipo: "criar" } | { tipo: "editar" | "situacao"; professor: Professor };

// Montar em /admin/professores quando a #7 disponibilizar a proteção da
// página. A API aplica sua autorização própria, inclusive nas ações no diálogo.
export function ListaProfessores() {
  const [pagina, definirPagina] = useState(1);
  const [operacao, definirOperacao] = useState<Operacao>();
  const cliente = useQueryClient();
  const consulta = useQuery({
    queryKey: ["professores", pagina],
    queryFn: () => apiProfessores.listar(pagina),
    retry: false,
  });

  async function concluir() {
    definirOperacao(undefined);
    await cliente.invalidateQueries({ queryKey: ["professores"] });
  }

  if (consulta.isPending) return <p role="status">Carregando professores…</p>;
  if (consulta.isError) return <p role="alert">{consulta.error.message}</p>;

  const { itens, total, tamanho } = consulta.data;
  const acao =
    operacao?.tipo === "situacao"
      ? operacao.professor.ativo
        ? "Inativar"
        : "Reativar"
      : undefined;
  return (
    <section className="grid gap-4">
      <h1 className="text-xl font-semibold">Professores</h1>
      <Button onClick={() => definirOperacao({ tipo: "criar" })}>Cadastrar professor</Button>
      {itens.length === 0 ? (
        <p>Nenhum professor encontrado.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left">
            <thead>
              <tr>
                <th scope="col">Nome</th>
                <th scope="col">E-mail</th>
                <th scope="col">Situação</th>
                <th scope="col">Ações</th>
              </tr>
            </thead>
            <tbody>
              {itens.map((professor) => (
                <tr key={professor.id}>
                  <td>{professor.nome}</td>
                  <td>{professor.email}</td>
                  <td>{professor.ativo ? "Ativo" : "Inativo"}</td>
                  <td className="flex gap-2">
                    <Button
                      variant="outline"
                      onClick={() => definirOperacao({ tipo: "editar", professor })}
                    >
                      Editar
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() => definirOperacao({ tipo: "situacao", professor })}
                    >
                      {professor.ativo ? "Inativar" : "Reativar"}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <nav aria-label="Paginação de professores" className="flex items-center gap-2">
        <Button variant="outline" disabled={pagina === 1} onClick={() => definirPagina(pagina - 1)}>
          Anterior
        </Button>
        <span>Página {pagina}</span>
        <Button
          variant="outline"
          disabled={pagina * tamanho >= total}
          onClick={() => definirPagina(pagina + 1)}
        >
          Próxima
        </Button>
      </nav>
      <Dialog.Root
        open={operacao !== undefined}
        onOpenChange={(aberto) => {
          if (!aberto) definirOperacao(undefined);
        }}
      >
        <Dialog.Portal>
          <Dialog.Backdrop className="fixed inset-0 bg-black/35" />
          <Dialog.Popup className="fixed top-1/2 left-1/2 grid max-h-[90dvh] w-[min(92vw,28rem)] -translate-1/2 gap-4 overflow-y-auto rounded-lg bg-background p-5 shadow-lg">
            {operacao && (
              <>
                <Dialog.Title>
                  {acao
                    ? `${acao} professor`
                    : operacao.tipo === "criar"
                      ? "Cadastrar professor"
                      : "Editar professor"}
                </Dialog.Title>
                {operacao.tipo === "situacao" ? (
                  <ConfirmarSituacao
                    professor={operacao.professor}
                    acao={acao ?? ""}
                    confirmar={async () => {
                      await apiProfessores.alterarSituacao(
                        operacao.professor.id,
                        !operacao.professor.ativo,
                      );
                      await concluir();
                    }}
                  />
                ) : (
                  <FormularioProfessor
                    professor={operacao.tipo === "editar" ? operacao.professor : undefined}
                    salvar={async (dados, senha) => {
                      if (operacao.tipo === "editar")
                        await apiProfessores.editar(operacao.professor.id, dados);
                      else if (senha !== undefined)
                        await apiProfessores.criar({ ...dados, senha_provisoria: senha });
                      await concluir();
                    }}
                  />
                )}
                <Dialog.Close render={<Button variant="outline" />}>Cancelar</Dialog.Close>
              </>
            )}
          </Dialog.Popup>
        </Dialog.Portal>
      </Dialog.Root>
    </section>
  );
}

function ConfirmarSituacao({
  professor,
  acao,
  confirmar,
}: {
  professor: Professor;
  acao: string;
  confirmar: () => Promise<void>;
}) {
  const [erro, definirErro] = useState("");
  const [salvando, definirSalvando] = useState(false);

  return (
    <>
      <Dialog.Description>
        {acao} {professor.nome}?
      </Dialog.Description>
      {erro && (
        <Alert variant="destructive">
          <AlertDescription>{erro}</AlertDescription>
        </Alert>
      )}
      <Button
        disabled={salvando}
        onClick={async () => {
          definirSalvando(true);
          definirErro("");
          try {
            await confirmar();
          } catch (falha) {
            definirErro(
              falha instanceof Error ? falha.message : "Não foi possível alterar a situação.",
            );
          } finally {
            definirSalvando(false);
          }
        }}
      >
        Confirmar
      </Button>
    </>
  );
}
