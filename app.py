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

# minha parte (nicolas) - conta, login e extrato


def gerar_extrato_html():
    conta_atual = usuarios[usuario_logado][CONTA]
    movimentacoes = []
    entradas = 0
    saidas = 0
    for i in range(len(historico)):
        if historico[i][0] == conta_atual:
            movimentacoes.append([historico[i][1], historico[i][2], historico[i][3]])
            if historico[i][3] > 0:
                entradas = entradas + historico[i][3]
            else:
                saidas = saidas + (historico[i][3] * -1)
    return render_template("extrato.html", saldo=usuarios[usuario_logado][SALDO], movimentacoes=movimentacoes, entradas=entradas, saidas=saidas)

def registrar_historico(conta, descricao, valor):
    historico.insert(0, [conta, descricao, "Agora", valor])
    salvar_historico()

def buscar_conta(dado):
    for i in range(len(usuarios)):
        if usuarios[i][CONTA] == dado or usuarios[i][CHAVE] == dado:
            return i
    return -1

def cadastrar_conta(nome, conta, senha, chave_pix):
    usuarios.append([nome, conta, senha, chave_pix, 1000.00, 0.00, 500.00, 0.00, 0, False])
    salvar_usuarios()
    registrar_historico(conta, "Bonus de Abertura de Conta", 1000.00)
    return len(usuarios) - 1

def autenticar_usuario(conta_digitada, senha_digitada):
    indice = buscar_conta(conta_digitada)
    if indice == -1:
        return -1, "Conta ou CPF nao encontrado!"
    if usuarios[indice][BLOQUEADA]:
        return -1, "Conta bloqueada apos 3 tentativas incorretas!"
    if usuarios[indice][SENHA] == senha_digitada:
        usuarios[indice][ERROS] = 0
        salvar_usuarios()
        return indice, ""
    usuarios[indice][ERROS] = usuarios[indice][ERROS] + 1
    salvar_usuarios()
    if usuarios[indice][ERROS] >= 3:
        usuarios[indice][BLOQUEADA] = True
        salvar_usuarios()
        return -1, "Senha incorreta! Conta bloqueada por seguranca (3 erros)."
    return -1, "Senha incorreta! Tentativas restantes: " + str(3 - usuarios[indice][ERROS])

def alterar_senha(indice, senha_atual, nova_senha):
    if usuarios[indice][SENHA] == senha_atual:
        usuarios[indice][SENHA] = nova_senha
        salvar_usuarios()
        return True, "Senha alterada com sucesso!"
    return False, "Senha atual incorreta!"

def encerrar_conta(indice):
    if usuarios[indice][SALDO] == 0 and usuarios[indice][COFRINHO] == 0:
        usuarios.pop(indice)
        salvar_usuarios()
        return True, "Conta encerrada com sucesso!"
    return False, "Para encerrar, o saldo e o cofrinho precisam estar zerados!"
