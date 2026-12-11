from flask import Flask, render_template, request, redirect
from lib import *
app = Flask(__name__)
usuario_logado = -1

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

@app.route("/login", methods=["GET", "POST"])
def login():
    global usuario_logado
    if request.method == "POST":
        indice, mensagem = autenticar_usuario(request.form.get("cpf"), request.form.get("senha"))
        if indice != -1:
            usuario_logado = indice
            return redirect("/painel")
        return render_template("login.html", erro=mensagem)
    return render_template("login.html")

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    global usuario_logado
    if request.method == "POST":
        usuario_logado = cadastrar_conta(request.form.get("nome"), request.form.get("cpf"), request.form.get("senha"), request.form.get("email"))
        return redirect("/painel")
    return render_template("cadastro.html")

@app.route("/painel")
def painel():
    if usuario_logado == -1:
        return redirect("/login")
    return render_template("painel.html", nome=usuarios[usuario_logado][NOME], saldo=usuarios[usuario_logado][SALDO])

@app.route("/extrato")
def extrato():
    if usuario_logado == -1:
        return redirect("/login")
    return gerar_extrato_html()

@app.route("/perfil", methods=["GET", "POST"])
def perfil():
    global usuario_logado
    if usuario_logado == -1:
        return redirect("/login")
    mensagem = ""
    if request.method == "POST":
        acao = request.form.get("acao")
        if acao == "alterar_senha":
            ok, mensagem = alterar_senha(usuario_logado, request.form.get("senha_atual"), request.form.get("nova_senha"))
        elif acao == "encerrar":
            ok, mensagem = encerrar_conta(usuario_logado)
            if ok:
                usuario_logado = -1
                return redirect("/")
    return render_template("perfil.html", nome=usuarios[usuario_logado][NOME], conta=usuarios[usuario_logado][CONTA], chave_pix=usuarios[usuario_logado][CHAVE], mensagem=mensagem)
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/logout")
def logout():
    global usuario_logado
    usuario_logado = -1
    return redirect("/")

@app.route("/pix", methods=["GET", "POST"])
def pix():
    if usuario_logado == -1:
        return redirect("/login")
    if request.method == "POST":
        valor = float(request.form.get("valor") or 0)
        sucesso, mensagem = transferir_pix(usuario_logado, request.form.get("chave_pix"), valor)
        if sucesso:
            return redirect("/extrato")
        return render_template("pix.html", mensagem=mensagem)
    return render_template("pix.html")

@app.route("/cofrinho", methods=["GET", "POST"])
def cofrinho():
    if usuario_logado == -1:
        return redirect("/login")
    if request.method == "POST":
        valor = float(request.form.get("valor") or 0)
        gerenciar_cofrinho(usuario_logado, request.form.get("acao"), valor)
        return redirect("/cofrinho")
    return render_template("cofrinho.html", cofrinho=usuarios[usuario_logado][COFRINHO])

@app.route("/boleto", methods=["GET", "POST"])
def boleto():
    if usuario_logado == -1:
        return redirect("/login")
    mensagem = ""
    if request.method == "POST":
        descricao = request.form.get("descricao") or "Boleto"
        valor = float(request.form.get("valor") or 0)
        if valor > 0 and valor <= usuarios[usuario_logado][SALDO]:
            usuarios[usuario_logado][SALDO] = usuarios[usuario_logado][SALDO] - valor
            salvar_usuarios()
            registrar_historico(usuarios[usuario_logado][CONTA], "Pagamento Boleto - " + descricao, -valor)
            return redirect("/extrato")
        mensagem = "Saldo insuficiente para pagar esse boleto!"
    return render_template("boleto.html", boletos=boletos, mensagem=mensagem)

@app.route("/emprestimo", methods=["GET", "POST"])
def emprestimo():
    if usuario_logado == -1:
        return redirect("/login")
    if request.method == "POST":
        valor = float(request.form.get("valor") or 0)
        parcelas = int(request.form.get("parcelas") or 12)
        if simular_emprestimo(usuario_logado, valor, parcelas):
            return redirect("/extrato")
    return render_template("emprestimo.html")

@app.route("/cartoes")
def cartoes():
    if usuario_logado == -1:
        return redirect("/login")
    fatura = usuarios[usuario_logado][FATURA]
    disponivel = usuarios[usuario_logado][LIMITE] - fatura
    return render_template("cartoes.html", fatura=fatura, disponivel=disponivel)

if __name__ == "__main__":
    app.run(debug=True)
