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

if __name__ == "__main__":
    app.run(debug=True)
