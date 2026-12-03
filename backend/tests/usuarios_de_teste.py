from secrets import token_urlsafe


def criar_e_logar(cliente, criar_usuario, **atributos):
    senha = token_urlsafe(24)
    usuario = criar_usuario(senha=senha, **atributos)
    resposta = cliente.post("/api/v1/auth/login", json={"email": usuario.email, "senha": senha})
    assert resposta.status_code == 200
    return usuario
