"use client";

import { type FormEvent, useState } from "react";

import { CampoFormulario } from "@/components/campo-formulario";
import { Button } from "@/components/ui/button";

import type { DadosPublicacao } from "./api";
import { urlHttpExterna } from "./conteudo";
import { EditorAviso } from "./editor-aviso";

type Props = {
  topicos: readonly { id: number; titulo: string }[];
  inicial?: DadosPublicacao;
  salvar: (dados: DadosPublicacao) => Promise<unknown>;
};

// A #14 monta o formulário no painel e a #15 fornece os tópicos da matéria.
// O pai também conecta a mutação e atualiza a listagem após salvar.
export function FormularioPublicacao({ topicos, inicial, salvar }: Props) {
  const [tipo, definirTipo] = useState(inicial?.tipo ?? "aviso");
  const [conteudo, definirConteudo] = useState(inicial?.tipo === "aviso" ? inicial.conteudo : "");
  const [erro, definirErro] = useState("");
  const [salvando, definirSalvando] = useState(false);

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const campos = new FormData(evento.currentTarget);
    const titulo = String(campos.get("titulo")).trim();
    const topico = String(campos.get("topico"));
    const topico_id = topico === "" ? null : Number(topico);
    const descricao = String(campos.get("descricao") ?? "").trim();
    const url = urlHttpExterna(String(campos.get("url") ?? "").trim());
    if (!titulo) {
      definirErro("Informe o título da publicação.");
      return;
    }
    if (tipo === "aviso" ? !conteudo : !url || !descricao) {
      definirErro(
        tipo === "aviso"
          ? "Escreva o conteúdo do aviso."
          : "Informe a descrição e um endereço HTTP ou HTTPS válido.",
      );
      return;
    }

    definirErro("");
    definirSalvando(true);
    try {
      if (tipo === "aviso") await salvar({ tipo, titulo, topico_id, conteudo });
      else if (url) await salvar({ tipo, titulo, topico_id, descricao, url: url.href });
    } catch (falha) {
      definirErro(falha instanceof Error ? falha.message : "Não foi possível salvar a publicação.");
    } finally {
      definirSalvando(false);
    }
  }

  return (
    <form className="grid gap-4" onSubmit={enviar}>
      <label className="grid gap-2">
        Tipo de publicação
        <select
          value={tipo}
          onChange={(evento) => definirTipo(evento.target.value === "link" ? "link" : "aviso")}
          className="rounded-md border border-input p-2"
        >
          <option value="aviso">Aviso</option>
          <option value="link">Link externo</option>
        </select>
      </label>
      <CampoFormulario
        id="titulo-publicacao"
        name="titulo"
        rotulo="Título"
        defaultValue={inicial?.titulo}
        maxLength={150}
        required
      />
      <label className="grid gap-2">
        Tópico
        <select
          name="topico"
          defaultValue={inicial?.topico_id ?? ""}
          className="rounded-md border border-input p-2"
        >
          <option value="">Geral</option>
          {topicos.map((topico) => (
            <option key={topico.id} value={topico.id}>
              {topico.titulo}
            </option>
          ))}
        </select>
      </label>
      {tipo === "aviso" ? (
        <EditorAviso inicial={conteudo} atualizar={definirConteudo} />
      ) : (
        <>
          <label className="grid gap-2">
            Descrição
            <textarea
              name="descricao"
              maxLength={2000}
              defaultValue={inicial?.tipo === "link" ? inicial.descricao : undefined}
              className="rounded-md border border-input p-2"
              required
            />
          </label>
          <CampoFormulario
            id="url-publicacao"
            name="url"
            rotulo="Endereço"
            type="url"
            maxLength={2083}
            defaultValue={inicial?.tipo === "link" ? inicial.url : undefined}
            required
          />
        </>
      )}
      {erro && <p role="alert">{erro}</p>}
      <Button type="submit" disabled={salvando}>
        {salvando ? "Salvando…" : "Salvar publicação"}
      </Button>
    </form>
  );
}
