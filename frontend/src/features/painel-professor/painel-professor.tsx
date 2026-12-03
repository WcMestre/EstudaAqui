"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { ErroApi } from "@/lib/api/cliente";
import {
  buscarMinhaMateria,
  CHAVE_PAINEL_PROFESSOR,
  type ConteudoDoPainel,
  type PainelMateria,
  type TurmaDoPainel,
} from "./api";

const TIPOS: Record<string, string> = {
  aviso: "Aviso",
  link: "Link externo",
  arquivo: "Arquivo",
  video: "Vídeo",
  questionario: "Questionário",
  entrega: "Entrega de arquivo",
};

const dataCurta = new Intl.DateTimeFormat("pt-BR", { dateStyle: "short" });

function Esqueleto() {
  return (
    <div aria-busy="true">
      <p role="status" className="sr-only">
        Carregando sua matéria…
      </p>
      <div aria-hidden="true" className="animate-pulse space-y-4">
        <div className="h-9 w-2/3 rounded bg-muted" />
        <div className="h-4 w-1/2 rounded bg-muted" />
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="h-24 rounded-lg bg-muted" />
          <div className="h-24 rounded-lg bg-muted" />
        </div>
      </div>
    </div>
  );
}

function Falha({ erro, tentarDeNovo }: { erro: Error; tentarDeNovo: () => void }) {
  if (erro instanceof ErroApi && erro.codigo === "professor_sem_materia") {
    return (
      <Alert>
        <AlertTitle>Nenhuma matéria vinculada</AlertTitle>
        <AlertDescription>
          Você ainda não é responsável por nenhuma matéria. Procure o administrador para que ele
          vincule a sua matéria.
        </AlertDescription>
      </Alert>
    );
  }
  const semSessao = erro instanceof ErroApi && erro.status === 401;
  return (
    <Alert variant="destructive">
      <AlertTitle>Não foi possível carregar a sua matéria</AlertTitle>
      <AlertDescription>
        <p>{erro.message}</p>
        {semSessao ? (
          <Link href="/login">Entrar novamente</Link>
        ) : (
          <Button type="button" variant="outline" className="mt-2" onClick={tentarDeNovo}>
            Tentar de novo
          </Button>
        )}
      </AlertDescription>
    </Alert>
  );
}

function CartaoTurma({ turma }: { turma: TurmaDoPainel }) {
  const alunos = turma.total_alunos === 1 ? "1 aluno" : `${turma.total_alunos} alunos`;
  return (
    <li className="rounded-lg border p-4">
      <h3 className="font-semibold">{turma.nome}</h3>
      <p className="text-sm text-muted-foreground">{turma.periodo}</p>
      <p className="mt-2 text-sm">{alunos}</p>
    </li>
  );
}

function ItemConteudo({ conteudo }: { conteudo: ConteudoDoPainel }) {
  return (
    <li className="rounded-lg border p-4">
      <h3 className="font-semibold">{conteudo.titulo}</h3>
      <p className="text-sm text-muted-foreground">
        {TIPOS[conteudo.tipo] ?? conteudo.tipo} · publicado em{" "}
        <time dateTime={conteudo.criado_em}>{dataCurta.format(new Date(conteudo.criado_em))}</time>
      </p>
    </li>
  );
}

function Painel({ materia }: { materia: PainelMateria }) {
  // A publicação chega com a #16/#37; até lá o botão fica indisponível nos dois casos,
  // e o bloqueio real da matéria inativa é feito no back-end (exigir_materia_ativa).
  const explicacao = materia.ativo
    ? "A criação de publicações estará disponível em breve."
    : "Esta matéria está inativa: novas publicações estão bloqueadas.";

  return (
    <div className="space-y-8">
      <header className="space-y-2">
        <p className="text-sm text-muted-foreground">Minha matéria</p>
        <h1 className="text-3xl font-bold">{materia.nome}</h1>
        <p>
          Situação: <strong>{materia.ativo ? "Ativa" : "Inativa"}</strong>
        </p>
        {materia.descricao && <p className="text-muted-foreground">{materia.descricao}</p>}
      </header>

      {!materia.ativo && (
        <Alert variant="destructive">
          <AlertTitle>Matéria inativa</AlertTitle>
          <AlertDescription>
            O conteúdo continua disponível para consulta, mas não é possível fazer novas
            publicações. Procure o administrador para reativar a matéria.
          </AlertDescription>
        </Alert>
      )}

      <section aria-labelledby="titulo-turmas" className="space-y-3">
        <h2 id="titulo-turmas" className="text-xl font-semibold">
          Turmas
        </h2>
        {materia.turmas.length === 0 ? (
          <p className="text-muted-foreground">Nenhuma turma vinculada ainda.</p>
        ) : (
          <ul className="grid gap-4 sm:grid-cols-2">
            {materia.turmas.map((turma) => (
              <CartaoTurma key={turma.id} turma={turma} />
            ))}
          </ul>
        )}
      </section>

      <section aria-labelledby="titulo-conteudos" className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 id="titulo-conteudos" className="text-xl font-semibold">
            Conteúdos publicados
          </h2>
          <Button
            type="button"
            disabled
            focusableWhenDisabled
            aria-describedby="explicacao-nova-publicacao"
            className="aria-disabled:cursor-not-allowed aria-disabled:opacity-50"
          >
            Nova publicação
          </Button>
        </div>
        <p id="explicacao-nova-publicacao" className="text-sm text-muted-foreground">
          {explicacao}
        </p>
        {materia.conteudos.length === 0 ? (
          <p className="text-muted-foreground">Nenhum conteúdo publicado ainda.</p>
        ) : (
          <ul className="space-y-3">
            {materia.conteudos.map((conteudo) => (
              <ItemConteudo key={conteudo.id} conteudo={conteudo} />
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}

export function PainelProfessor() {
  const consulta = useQuery({
    queryKey: CHAVE_PAINEL_PROFESSOR,
    queryFn: buscarMinhaMateria,
    retry: false,
  });

  return (
    <main className="mx-auto w-full max-w-4xl p-6">
      {consulta.isPending ? (
        <Esqueleto />
      ) : consulta.isError ? (
        <>
          <h1 className="mb-6 text-3xl font-bold">Minha matéria</h1>
          <Falha erro={consulta.error} tentarDeNovo={() => void consulta.refetch()} />
        </>
      ) : (
        <Painel materia={consulta.data} />
      )}
    </main>
  );
}
