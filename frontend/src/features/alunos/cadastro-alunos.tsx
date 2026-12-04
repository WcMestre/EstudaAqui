"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useState, type FormEvent } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { consultarApi, ErroApi } from "@/lib/api/cliente";

type Aluno = {
  id: number;
  nome: string;
  email: string;
  matricula: string | null;
  ativo: boolean;
};

const rota = "/api/v1/admin/alunos";
const chave = ["alunos"];

function MensagemErro({ erro }: { erro: Error }) {
  return (
    <p role="alert">
      {erro.message}{" "}
      {erro instanceof ErroApi && erro.status === 401 && <Link href="/login">Entrar</Link>}
    </p>
  );
}

function Formulario({ aluno, fechar }: { aluno?: Aluno; fechar: () => void }) {
  const cache = useQueryClient();
  const salvar = useMutation({
    mutationFn: (dados: FormData) => {
      const corpo = {
        nome: dados.get("nome"),
        email: dados.get("email"),
        matricula: dados.get("matricula"),
      };
      return aluno
        ? consultarApi(`${rota}/${aluno.id}`, "PUT", corpo)
        : consultarApi(rota, "POST", { ...corpo, senha_provisoria: dados.get("senha_provisoria") });
    },
    onSuccess: async () => {
      await cache.invalidateQueries({ queryKey: chave });
      fechar();
    },
  });

  function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    salvar.mutate(new FormData(evento.currentTarget));
  }

  return (
    <form className="space-y-4 rounded-lg border p-4" onSubmit={enviar}>
      <h2 className="text-xl font-semibold">{aluno ? "Editar aluno" : "Novo aluno"}</h2>
      <label className="block">
        Nome
        <Input name="nome" required maxLength={150} defaultValue={aluno?.nome} />
      </label>
      <label className="block">
        E-mail
        <Input name="email" type="email" required maxLength={254} defaultValue={aluno?.email} />
      </label>
      <label className="block">
        Matrícula
        <Input
          name="matricula"
          required
          maxLength={30}
          pattern="[A-Za-z0-9._\-]+"
          title="Use só letras, números, ponto, hífen ou sublinhado."
          defaultValue={aluno?.matricula ?? ""}
        />
      </label>
      {!aluno && (
        <label className="block">
          Senha provisória
          <Input name="senha_provisoria" type="password" required minLength={8} maxLength={128} />
          <span className="text-sm">Mínimo de 8 caracteres. O aluno poderá trocá-la depois.</span>
        </label>
      )}
      {salvar.error && <MensagemErro erro={salvar.error} />}
      <div className="flex gap-2">
        <Button type="submit" disabled={salvar.isPending}>
          Salvar
        </Button>
        <Button type="button" variant="outline" onClick={fechar}>
          Cancelar
        </Button>
      </div>
    </form>
  );
}

export function CadastroAlunos() {
  const cache = useQueryClient();
  const [edicao, editar] = useState<Aluno | "novo" | null>(null);
  const alunos = useQuery({
    queryKey: chave,
    queryFn: () => consultarApi<Aluno[]>(rota),
    retry: false,
  });
  const situacao = useMutation({
    mutationFn: (aluno: Aluno) =>
      consultarApi(`${rota}/${aluno.id}/ativo`, "PATCH", { ativo: !aluno.ativo }),
    onSuccess: () => cache.invalidateQueries({ queryKey: chave }),
  });
  if (alunos.isPending) return <p>Carregando alunos…</p>;
  if (alunos.error) return <MensagemErro erro={alunos.error} />;

  return (
    <section className="space-y-4">
      {edicao === null ? (
        <Button onClick={() => editar("novo")}>Novo aluno</Button>
      ) : (
        <Formulario
          key={edicao === "novo" ? "novo" : edicao.id}
          aluno={edicao === "novo" ? undefined : edicao}
          fechar={() => editar(null)}
        />
      )}
      {situacao.error && <MensagemErro erro={situacao.error} />}
      {alunos.data.length === 0 && <p>Nenhum aluno cadastrado.</p>}
      <div className="overflow-x-auto">
        <table className="w-full text-left">
          <thead>
            <tr>
              <th>Aluno</th>
              <th>Matrícula</th>
              <th>Situação</th>
              <th>Ações</th>
            </tr>
          </thead>
          <tbody>
            {alunos.data.map((aluno) => (
              <tr key={aluno.id} className="border-t">
                <td className="py-3">
                  <strong>{aluno.nome}</strong>
                  <p>{aluno.email}</p>
                </td>
                <td>{aluno.matricula}</td>
                <td>{aluno.ativo ? "Ativo" : "Inativo"}</td>
                <td>
                  <div className="flex flex-wrap gap-2">
                    <Button size="sm" variant="outline" onClick={() => editar(aluno)}>
                      Editar
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      disabled={situacao.isPending}
                      onClick={() => situacao.mutate(aluno)}
                    >
                      {aluno.ativo ? "Inativar" : "Reativar"}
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
