from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import Field, SQLModel, create_engine, Session, select
from typing import List, Optional
from pydantic import BaseModel

# 1. Configuração do Banco de Dados
DATABASE_URL = "sqlite:///estoque.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


# 2. Tabela do Banco de Dados
class ProdutoTabela(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nome: str
    preco: float
    quantidade: int


# 3. Fôrma simples que o FastAPI vai ler no navegador (Igual ontem!)
class ProdutoEntrada(BaseModel):
    nome: str
    preco: float
    quantidade: int


class DadosVenda(BaseModel):
    quantidade_vendida: int


def criar_banco_e_tabelas():
    SQLModel.metadata.create_all(engine)


def obter_sessao():
    with Session(engine) as sessao:
        yield sessao


app = FastAPI(title="Sistema de Controle de Estoque Professional")


@app.on_event("startup")
def on_startup():
    criar_banco_e_tabelas()


@app.get("/")
def inicio():
    return {"mensagem": "Bem-vindo ao Sistema de Estoque com Banco de Dados!"}


@app.get("/produtos")
def listar_produtos(db: Session = Depends(obter_sessao)):
    produtos = db.exec(select(ProdutoTabela)).all()
    return produtos


# ✨ ROTA DO POST ATUALIZADA E SUPER FÁCIL:
@app.post("/produtos")
def criar_produto(novo_produto: ProdutoEntrada, db: Session = Depends(obter_sessao)):
    # Transforma os dados recebidos em um formato que o banco de dados entende
    produto_banco = ProdutoTabela(
        nome=novo_produto.nome,
        preco=novo_produto.preco,
        quantidade=novo_produto.quantidade,
    )
    db.add(produto_banco)  # Salva no banco de dados
    db.commit()  # Confirma o salvamento
    db.refresh(produto_banco)  # Atualiza
    return {"mensagem": "Produto cadastrado com sucesso!", "produto": produto_banco}


@app.put("/produtos/{produto_id}/venda")
def registrar_venda(
    produto_id: int, dados: DadosVenda, db: Session = Depends(obter_sessao)
):
    produto = db.get(ProdutoTabela, produto_id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    if produto.quantidade < dados.quantidade_vendida:
        raise HTTPException(status_code=400, detail="Estoque insuficiente!")

    produto.quantidade -= dados.quantidade_vendida
    db.add(produto)
    db.commit()
    db.refresh(produto)

    aviso = None
    if produto.quantidade <= 3:
        aviso = f"⚠️ ATENÇÃO: Estoque baixo para '{produto.nome}'!"

    return {
        "mensagem": "Venda realizada com sucesso!",
        "produto_atualizado": produto,
        "alerta": aviso,
    }


@app.delete("/produtos/{produto_id}")
def deletar_produto(produto_id: int, db: Session = Depends(obter_sessao)):
    produto = db.get(ProdutoTabela, produto_id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    db.delete(produto)
    db.commit()
    return {"mensagem": f"Produto deletado com sucesso!"}
