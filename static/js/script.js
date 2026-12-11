// Mostra ou esconde o valor quando clica no botao do olho.
function ligarOlho(idBotao, idValor) {
    var botao = document.getElementById(idBotao);
    var valor = document.getElementById(idValor);
    if (!botao || !valor) {
        return;
    }
    var textoOriginal = valor.textContent;
    botao.addEventListener("click", function () {
        if (valor.textContent === "••••••") {
            valor.textContent = textoOriginal;
        } else {
            valor.textContent = "••••••";
        }
    });
}

ligarOlho("btn-olho", "valor-saldo");
ligarOlho("btn-olho-extrato", "valor-extrato");
ligarOlho("btn-olho-cofrinho", "valor-cofrinho");
