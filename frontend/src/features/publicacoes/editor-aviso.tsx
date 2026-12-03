"use client";

import { EditorContent, useEditor } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import { useState } from "react";

import { CampoFormulario } from "@/components/campo-formulario";
import { Button } from "@/components/ui/button";

import { urlHttpExterna } from "./conteudo";

type Props = { inicial?: string; atualizar: (html: string) => void };

export function EditorAviso({ inicial, atualizar }: Props) {
  const [adicionandoLink, definirAdicionandoLink] = useState(false);
  const [erro, definirErro] = useState("");
  const [endereco, definirEndereco] = useState("");
  const editor = useEditor({
    extensions: [
      StarterKit.configure({ heading: { levels: [2, 3] }, link: { openOnClick: false } }),
    ],
    immediatelyRender: false,
    content: inicial,
    editorProps: {
      attributes: {
        role: "textbox",
        "aria-label": "Conteúdo do aviso",
        "aria-multiline": "true",
        class: "min-h-32 rounded-md border border-input p-3",
      },
    },
    onUpdate: ({ editor }) => atualizar(editor.isEmpty ? "" : editor.getHTML()),
  });

  function inserirLink() {
    const url = urlHttpExterna(endereco.trim());
    if (!url) {
      definirErro("Informe um endereço HTTP ou HTTPS válido.");
      return;
    }
    if (!editor) return;
    if (editor.state.selection.empty) {
      // Inserir texto e marca como estrutura do editor, sem interpolar HTML.
      editor
        .chain()
        .focus()
        .insertContent({
          type: "text",
          text: url.href,
          marks: [{ type: "link", attrs: { href: url.href } }],
        })
        .run();
    } else {
      editor.chain().focus().setLink({ href: url.href }).run();
    }
    definirErro("");
    definirEndereco("");
    definirAdicionandoLink(false);
  }

  if (!editor) return <p role="status">Carregando editor…</p>;
  return (
    <div className="grid gap-2">
      <div role="group" aria-label="Formatação do aviso" className="flex flex-wrap gap-2">
        <Button
          type="button"
          variant="outline"
          onClick={() => editor.chain().focus().toggleBold().run()}
        >
          Negrito
        </Button>
        <Button
          type="button"
          variant="outline"
          onClick={() => editor.chain().focus().toggleItalic().run()}
        >
          Itálico
        </Button>
        <Button
          type="button"
          variant="outline"
          onClick={() => editor.chain().focus().toggleHeading({ level: 2 }).run()}
        >
          Título
        </Button>
        <Button
          type="button"
          variant="outline"
          onClick={() => editor.chain().focus().toggleBulletList().run()}
        >
          Lista
        </Button>
        <Button
          type="button"
          variant="outline"
          onClick={() => editor.chain().focus().toggleOrderedList().run()}
        >
          Lista numerada
        </Button>
        <Button
          type="button"
          variant="outline"
          aria-expanded={adicionandoLink}
          onClick={() => definirAdicionandoLink(!adicionandoLink)}
        >
          Link
        </Button>
      </div>
      {adicionandoLink && (
        <div className="grid gap-2">
          <CampoFormulario
            id="link-aviso"
            rotulo="Endereço do link"
            erro={erro}
            value={endereco}
            onChange={(evento) => definirEndereco(evento.target.value)}
          />
          <Button type="button" onClick={inserirLink}>
            Inserir link
          </Button>
        </div>
      )}
      <EditorContent editor={editor} />
    </div>
  );
}
