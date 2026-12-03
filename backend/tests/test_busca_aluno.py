from tests.test_painel_aluno import cenario_aluno as cenario_aluno


def test_busca_por_titulo_e_descricao_sem_acentos_com_paginacao(cliente, cenario_aluno):
    materia, outra = cenario_aluno
    rota = "/api/v1/aluno/busca"
    parametros = {"q": "INTRODUCAO", "materia_id": materia, "tamanho": 1}
    primeira = cliente.get(rota, params=parametros)
    assert primeira.status_code == 200, primeira.text
    assert primeira.json()["total"] == 2
    segunda = cliente.get(rota, params={**parametros, "pagina": 2})
    assert segunda.json()["itens"][0]["id"] != primeira.json()["itens"][0]["id"]
    global_ = cliente.get(rota, params={"q": "introducao"}).json()
    assert {item["id"] for item in global_["itens"]} == {1, 2}
    assert cliente.get(rota, params={"q": "introducao", "materia_id": outra}).json()["itens"] == []
    assert cliente.get(rota, params={"q": "%_"}).json()["total"] == 0
    assert cliente.get(rota, params={"q": " x "}).status_code == 422


def test_busca_requer_sessao(cliente):
    assert cliente.get("/api/v1/aluno/busca", params={"q": "dados"}).status_code == 401
