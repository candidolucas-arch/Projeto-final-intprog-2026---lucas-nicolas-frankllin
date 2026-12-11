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
def transferir_pix(indice_origem, destino_busca, valor):
    if valor <= 0 or valor > usuarios[indice_origem][SALDO]:
        return False, "Saldo insuficiente ou valor invalido!"
    indice_destino = buscar_conta(destino_busca)
    if indice_destino == -1 or indice_destino == indice_origem:
        return False, "Destinatario nao encontrado!"
    usuarios[indice_origem][SALDO] = usuarios[indice_origem][SALDO] - valor
    usuarios[indice_destino][SALDO] = usuarios[indice_destino][SALDO] + valor
    salvar_usuarios()
    registrar_historico(usuarios[indice_origem][CONTA], "Pix enviado - " + usuarios[indice_destino][NOME], -valor)
    registrar_historico(usuarios[indice_destino][CONTA], "Pix recebido - " + usuarios[indice_origem][NOME], valor)
    return True, "Transferencia realizada!"

def gerenciar_cofrinho(indice, acao, valor):
    if acao == "guardar" and valor > 0 and valor <= usuarios[indice][SALDO]:
        usuarios[indice][SALDO] = usuarios[indice][SALDO] - valor
        usuarios[indice][COFRINHO] = usuarios[indice][COFRINHO] + valor
        salvar_usuarios()
        registrar_historico(usuarios[indice][CONTA], "Guardado no Cofrinho", -valor)
        return True
    if acao == "resgatar" and valor > 0 and valor <= usuarios[indice][COFRINHO]:
        usuarios[indice][COFRINHO] = usuarios[indice][COFRINHO] - valor
        usuarios[indice][SALDO] = usuarios[indice][SALDO] + valor
        salvar_usuarios()
        registrar_historico(usuarios[indice][CONTA], "Resgate do Cofrinho", valor)
        return True
    if acao == "rendimento":
        ganho = usuarios[indice][COFRINHO] * 0.01
        usuarios[indice][COFRINHO] = usuarios[indice][COFRINHO] + ganho
        salvar_usuarios()
        registrar_historico(usuarios[indice][CONTA], "Rendimento Cofrinho (1%)", ganho)
        return True
    return False

def simular_emprestimo(indice, valor, parcelas):
    if valor > 0 and valor <= 10000:
        usuarios[indice][SALDO] = usuarios[indice][SALDO] + valor
        salvar_usuarios()
        registrar_historico(usuarios[indice][CONTA], "Emprestimo (" + str(parcelas) + "x)", valor)
        return True
    return False
