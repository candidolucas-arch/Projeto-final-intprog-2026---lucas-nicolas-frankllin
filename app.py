from flask import Flask, render_template, request, redirect
app = Flask(__name__)


# minha parte (lucas) - dados e CSV


NOME = 0
CONTA = 1
SENHA = 2
CHAVE = 3
SALDO = 4
COFRINHO = 5
LIMITE = 6
FATURA = 7
ERROS = 8
BLOQUEADA = 9

def carregar_usuarios():
    usuarios = []
    with open("usuarios.csv", "r", encoding="utf-8") as arquivo:
        for linha in arquivo:
            partes = linha.strip().split(";")
            if partes[0] == "":
                continue
            usuario = [partes[0], partes[1], partes[2], partes[3], float(partes[4]), float(partes[5]), float(partes[6]), float(partes[7]), int(partes[8]), partes[9] == "True"]
            usuarios.append(usuario)
    return usuarios

def salvar_usuarios():
    with open("usuarios.csv", "w", encoding="utf-8") as arquivo:
        for i in range(len(usuarios)):
            linha = ""
            for j in range(len(usuarios[i])):
                if j > 0:
                    linha = linha + ";"
                linha = linha + str(usuarios[i][j])
            arquivo.write(linha + "\n")

def carregar_historico():
    historico = []
    with open("historico.csv", "r", encoding="utf-8") as arquivo:
        for linha in arquivo:
            partes = linha.strip().split(";")
            if partes[0] == "":
                continue
            historico.append([partes[0], partes[1], partes[2], float(partes[3])])
    return historico

def salvar_historico():
    with open("historico.csv", "w", encoding="utf-8") as arquivo:
        for i in range(len(historico)):
            linha = ""
            for j in range(len(historico[i])):
                if j > 0:
                    linha = linha + ";"
                linha = linha + str(historico[i][j])
            arquivo.write(linha + "\n")

usuarios = carregar_usuarios()
historico = carregar_historico()
boletos = [
    ["Enel Distribuicao Ceara", "Vence em 10 Dez - R$ 189,54", 189.54, "fa-bolt"],
    ["Internet Fibra Optica", "Vence em 15 Dez - R$ 119,90", 119.90, "fa-wifi"],
    ["Cagece - Agua e Esgoto", "Vence em 20 Dez - R$ 84,20", 84.20, "fa-droplet"],
    ["Mensalidade Faculdade", "Vence em 25 Dez - R$ 650,00", 650.00, "fa-graduation-cap"],
]

usuario_logado = -1


