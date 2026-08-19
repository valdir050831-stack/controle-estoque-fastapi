from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Sistema de Controle de Estoque")


class Produto(BaseModel):
    id: int
    nome: str
    preco: float
    quantidade: int


class DadosVenda(BaseModel):
    quantidade_vendida: int


banco_produtos = [
    {"id": 1, "nome": "Teclado Mecânico", "preco": 150.00, "quantidade": 10},
    {"id": 2, "nome": "Mouse Gamer", "preco": 80.00, "quantidade": 5},
]


@app.get("/")
def inicio():
    return {"mensagem": "Bem-vindo ao Sistema de Estoque da Empresa!"}


@app.get("/produtos")
def listar_produtos():
    return banco_produtos


@app.post("/produtos")
def criar_produto(novo_produto: Produto):
    produto_dict = novo_produto.model_dump()
    banco_produtos.append(produto_dict)
    return {"mensagem": "Produto cadastrado com sucesso!", "produto": produto_dict}


@app.put("/produtos/{produto_id}/venda")
def registrar_venda(produto_id: int, dados: DadosVenda):
    for produto in banco_produtos:
        if produto["id"] == produto_id:
            if produto["quantidade"] < dados.quantidade_vendida:
                raise HTTPException(
                    status_code=400, detail="Estoque insuficiente para esta venda!"
                )

            produto["quantidade"] -= dados.quantidade_vendida

            aviso = None
            if produto["quantidade"] <= 3:
                aviso = f"⚠️ ATENÇÃO: O estoque de '{produto['nome']}' está baixo! Restam apenas {produto['quantidade']} unidades."

            return {
                "mensagem": "Venda realizada com sucesso!",
                "produto_atualizado": produto,
                "alerta": aviso,
            }

    raise HTTPException(status_code=404, detail="Produto não encontrado.")


# 🔴 NOVA ROTA: Criamos a rota para DELETAR um produto pelo ID
@app.delete("/produtos/{produto_id}")
def deletar_produto(produto_id: int):
    # Procuramos o produto na nossa lista usando o ID dele
    for produto in banco_produtos:
        if produto["id"] == produto_id:
            # Se encontrarmos o produto, nós o removemos da lista
            banco_produtos.remove(produto)
            return {"mensagem": f"Produto '{produto['nome']}' deletado com sucesso!"}

    # Se o ID não existir, avisamos que o produto não foi encontrado
    raise HTTPException(status_code=404, detail="Produto não encontrado.")
