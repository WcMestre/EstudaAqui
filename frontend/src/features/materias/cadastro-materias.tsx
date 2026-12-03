"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { consultarApi, ErroApi } from "@/lib/api/cliente";

type Professor = { id: number; nome: string };
type Materia = {
  id: number;
  nome: string;
  descricao: string;
  professor: Professor;
  ativo: boolean;
};

const rota = "/api/v1/admin/materias";
const chave = ["materias"];

function MensagemErro({ erro }: { erro: Error }) {
  return (
    <p role="alert">
      {erro.message}{" "}
      {erro instanceof ErroApi && erro.status === 401 && <Link href="/login">Entrar</Link>}
    </p>
  );
}

function Formulario({ materia, fechar }: { materia?: Materia; fechar: () => void }) {
  const cache = useQueryClient();
  const professores = useQuery({
    queryKey: [...chave, "professores", materia?.id],
    queryFn: () =>
      consultarApi<Professor[]>(
        rota + "/professores-disponiveis" + (materia ? `?materia_id=${materia.id}` : ""),
      ),
    retry: false,
  });
  const [professor, selecionar] = useState(String(materia?.professor.id ?? ""));
  const salvar = useMutation({
    mutationFn: (dados: FormData) =>
      consultarApi(materia ? `${rota}/${materia.id}` : rota, materia ? "PUT" : "POST", {
        nome: dados.get("nome"),
        descricao: dados.get("descricao"),
        professor_id: Number(professor),
      }),
    onSuccess: async () => {
      await cache.invalidateQueries({ queryKey: chave });
      fechar();
    },
    onError: async (erro) => {
      if (erro instanceof ErroApi && erro.status === 409) await professores.refetch();
    },
  });
  const selecaoValida = professores.data?.some((item) => String(item.id) === professor);
  function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    if (selecaoValida) salvar.mutate(new FormData(evento.currentTarget));
  }

  return (
    <form className="space-y-4 rounded-lg border p-4" onSubmit={enviar}>
      <h2 className="text-xl font-semibold">{materia ? "Editar matéria" : "Nova matéria"}</h2>
      <label className="block">
        Nome
        <Input name="nome" required maxLength={150} defaultValue={materia?.nome} />
      </label>
      <label className="block">
        Descrição
        <textarea
          name="descricao"
          className="block w-full rounded border p-2"
          maxLength={5000}
          defaultValue={materia?.descricao}
        />
      </label>
      <label className="block">
        Professor responsável
        <select
          className="block w-full rounded border p-2"
          required
          value={selecaoValida ? professor : ""}
          onChange={(evento) => selecionar(evento.target.value)}
        >
          <option value="">Selecione um professor</option>
          {professores.data?.map((item) => (
            <option key={item.id} value={item.id}>
              {item.nome}
            </option>
          ))}
        </select>
      </label>
      {professores.isPending && <p>Carregando professores…</p>}
      {professores.data?.length === 0 && <p>Nenhum professor ativo disponível.</p>}
      {professores.error && <MensagemErro erro={professores.error} />}
      {salvar.error && <MensagemErro erro={salvar.error} />}
      <div className="flex gap-2">
        <Button type="submit" disabled={!selecaoValida || salvar.isPending}>
          Salvar
        </Button>
        <Button type="button" variant="outline" onClick={fechar}>
          Cancelar
        </Button>
      </div>
    </form>
  );
}

export function CadastroMaterias() {
  const cache = useQueryClient();
  const [edicao, editar] = useState<Materia | "nova" | null>(null);
  const materias = useQuery({
    queryKey: chave,
    queryFn: () => consultarApi<Materia[]>(rota),
    retry: false,
  });
  const situacao = useMutation({
    mutationFn: (materia: Materia) =>
      consultarApi(`${rota}/${materia.id}/ativo`, "PATCH", { ativo: !materia.ativo }),
    onSuccess: () => cache.invalidateQueries({ queryKey: chave }),
  });
  if (materias.isPending) return <p>Carregando matérias…</p>;
  if (materias.error) return <MensagemErro erro={materias.error} />;

  return (
    <section className="space-y-4">
      {edicao === null ? (
        <Button onClick={() => editar("nova")}>Nova matéria</Button>
      ) : (
        <Formulario
          key={edicao === "nova" ? "nova" : edicao.id}
          materia={edicao === "nova" ? undefined : edicao}
          fechar={() => editar(null)}
        />
      )}
      {situacao.error && <MensagemErro erro={situacao.error} />}
      {materias.data.length === 0 && <p>Nenhuma matéria cadastrada.</p>}
      <div className="overflow-x-auto">
        <table className="w-full text-left">
          <thead>
            <tr>
              <th>Matéria</th>
              <th>Professor responsável</th>
              <th>Situação</th>
              <th>Ações</th>
            </tr>
          </thead>
          <tbody>
            {materias.data.map((materia) => (
              <tr key={materia.id} className="border-t">
                <td className="py-3">
                  <strong>{materia.nome}</strong>
                  <p>{materia.descricao}</p>
                </td>
                <td>{materia.professor.nome}</td>
                <td>{materia.ativo ? "Ativa" : "Inativa"}</td>
                <td>
                  <div className="flex flex-wrap gap-2">
                    <Button size="sm" variant="outline" onClick={() => editar(materia)}>
                      Editar
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      disabled={situacao.isPending}
                      onClick={() => situacao.mutate(materia)}
                    >
                      {materia.ativo ? "Inativar" : "Reativar"}
                    </Button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
