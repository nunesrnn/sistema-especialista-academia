"""
Interface web (Feito com Flask) — Pessoa 3
Mostra as perguntas, valida as respostas e exibe o resultado do motor de inferência.
Integra o motor de inferência da Pessoa 2 (Motor_de_inferência/motor_inferencia.py).

Para rodar: instalar o Flask (py -m pip install flask), abrir o terminal na pasta do projeto,
digitar "py src/Interface/interface.py" e abrir http://127.0.0.1:8000 no navegador.
"""

import math
import os
import re
import sys

from flask import Flask, render_template, request

# mesmo esquema do motor_inferencia.py: acha os outros módulos mesmo se esse arquivo estiver numa outra pasta
_DIR_ATUAL = os.path.dirname(os.path.abspath(__file__))
for _pasta in (_DIR_ATUAL, os.path.dirname(_DIR_ATUAL), os.path.join(os.path.dirname(_DIR_ATUAL), "Motor_de_inferência")):
    if _pasta not in sys.path:
        sys.path.insert(0, _pasta)

from motor_inferencia import MotorInferencia


OBJETIVOS = {
    "hipertrofia": "Hipertrofia",
    "emagrecimento": "Emagrecimento",
    "condicionamento": "Condicionamento físico",
    "saude": "Saúde e qualidade de vida",
}

# valor q vai pro motor -> o texto que aparece na tela
HORARIOS = {
    "pico": "Horários de pico (antes ou depois do expediente)",
    "fora_pico": "Fora dos horários de pico (durante o dia ou à noite)",
    "indiferente": "Não tenho preferência de horário",
}

HORARIO_DO_PLANO = {
    "total": "Qualquer horário",
    "horario_livre_exceto_pico": "Fora do horário de pico",
}

ORCAMENTO_LIMITE = 10_000


# formatação (também usadas como os filtros nos template)

def reais(valor):
    texto = f"{valor:,.2f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return "R$ " + texto


def porcento(valor):
    return f"{round(valor * 100)}%"


def mostrar_valor(valor):
    if isinstance(valor, bool):
        return "sim" if valor else "não"
    if isinstance(valor, float):
        return f"{valor:.2f}".replace(".", ",")
    return str(valor)


def nome_curto(plano):
    return plano["nome"].removeprefix("Plano ")


def descrever_plano(plano):
    texto = HORARIO_DO_PLANO.get(plano["horario"], plano["horario"])
    texto += ", com aulas coletivas" if plano["aulas_coletivas"] else ", sem aulas coletivas"
    texto += ", aceita convidados." if plano["permite_convidados"] else ", sem convidados."
    taxa = plano.get("taxa_adesao", 0)
    texto += f" Adesão de {reais(taxa)}." if taxa else " Sem taxa de adesão."
    return texto


# validação das respostas

def ler_reais(texto):
    """Aceita 150, 149,90, 1.200, 1.200,50 ou R$ 99.90. Devolve None caso não der pra ler."""
    texto = texto.replace("R$", "").replace(" ", "")
    if "," in texto or re.fullmatch(r"\d{1,3}(\.\d{3})+", texto):
        texto = texto.replace(".", "").replace(",", ".")
    try:
        valor = float(texto)
    except ValueError:
        return None
    return valor if math.isfinite(valor) else None


def validar_respostas(form):
    """Confere o formulário, devolve os fatos pro motor e os erros de cada pergunta"""
    fatos, erros = {}, {}

    fatos["objetivo"] = form.get("objetivo", "")
    if fatos["objetivo"] not in OBJETIVOS:
        erros["objetivo"] = "Escolha um objetivo."

    dias = form.get("frequencia_semanal", "")
    fatos["frequencia_semanal"] = int(dias) if dias.isdigit() else 0
    if not 1 <= fatos["frequencia_semanal"] <= 7:
        erros["frequencia_semanal"] = "Informe quantos dias por semana pretende treinar (de 1 a 7)"

    fatos["horario_preferido"] = form.get("horario_preferido", "")
    if fatos["horario_preferido"] not in HORARIOS:
        erros["horario_preferido"] = "Escolha um horário."

    texto = form.get("orcamento_maximo", "").strip()
    valor = ler_reais(texto)
    if not texto:
        erros["orcamento_maximo"] = "Digite o valor máximo que você pode pagar mensalmente."
    elif valor is None:
        erros["orcamento_maximo"] = "Digite um valor válido."
    elif valor <= 0:
        erros["orcamento_maximo"] = "O valor tem que ser maior que zero."
    elif valor > ORCAMENTO_LIMITE:
        erros["orcamento_maximo"] = f"O valor informado ultrapassa o limite permitido. O máximo aceito é {reais(ORCAMENTO_LIMITE)}."
    fatos["orcamento_maximo"] = valor

    sim_ou_nao = {
        "quer_aulas_coletivas": "Informe se deseja participar de aulas coletivas.",
        "quer_convidados": "Informe se deseja levar amigos para treinar com você.",
        "aceita_ajuste_orcamento": "Informe se você estaria disposto(a) a aumentar o valor mensal.",
    }
    for campo, mensagem in sim_ou_nao.items():
        resposta = form.get(campo)
        if resposta not in ("sim", "nao"):
            erros[campo] = mensagem
        fatos[campo] = resposta == "sim"

    return fatos, erros


# o que aparece na caixa de resultado

def situacao_dos_planos(planos, resultado):
    if resultado is None:
        return [{"plano": p, "situacao": None, "motivos": []} for p in planos]

    descartados = {d["plano"]["id"]: d["motivos"] for d in resultado["planos_descartados"]}
    indicado = (resultado["plano_recomendado"] or {}).get("id")
    avaliou = resultado["status"] in ("sucesso", "sem_conclusao")

    linhas = []
    for plano in planos:
        if plano["id"] == indicado:
            situacao = "indicado"
        elif plano["id"] in descartados:
            situacao = "descartado"
        else:
            situacao = "atende" if avaliou else None
        linhas.append({"plano": plano, "situacao": situacao, "motivos": descartados.get(plano["id"], [])})
    return linhas


def regras_aplicadas(resultado, regras):
    """Regras aplicadas, na ordem do motor. As de descarte ficam de fora porque aparecem junto de cada plano."""
    por_id = {r["id"]: r for r in regras}
    indicado = (resultado["plano_recomendado"] or {}).get("id")

    lista = []
    for acionada in resultado["regras_acionadas"]:
        regra = por_id.get(acionada["id"], {})
        if regra.get("categoria") == "descarte":
            continue
        entao = regra.get("entao", {})
        decisiva = entao.get("fato") in ("recomendacao_final", "recomendacao_direta") and entao.get("valor") == indicado
        lista.append({**acionada, "decisiva": decisiva})
    return lista


def sugestao_de_orcamento(resultado, regras):
    """Se algum plano caiu só pelo preço, retorna o mais barato deles."""
    regras_de_preco = {
        r["id"] for r in regras
        if any(c.get("fato") == "preco_plano" for c in r.get("se", []))
    }
    so_pelo_preco = [
        d["plano"] for d in resultado["planos_descartados"]
        if d["motivos"] and all(m["regra_id"] in regras_de_preco for m in d["motivos"])
    ]
    return min(so_pelo_preco, key=lambda p: p["preco_mensal"], default=None)


def criar_app(motor=None):
    motor = motor or MotorInferencia()
    menor_preco = min(p["preco_mensal"] for p in motor.planos)

    app = Flask(__name__)
    for filtro in (reais, porcento, nome_curto):
        app.add_template_filter(filtro)
    app.add_template_filter(mostrar_valor, "valor")
    app.add_template_filter(descrever_plano, "descricao")

    @app.route("/", methods=["GET", "POST"])
    def pagina():
        respostas, erros, resultado = {}, {}, None
        if request.method == "POST":
            respostas = request.form
            fatos, erros = validar_respostas(respostas)
            if not erros:
                resultado = motor.inferir(fatos)

        sugestao = None
        if resultado and resultado["status"] == "sem_conclusao":
            sugestao = sugestao_de_orcamento(resultado, motor.regras)

        return render_template(
            "index.html",
            respostas=respostas,
            erros=erros,
            r=resultado,
            planos=situacao_dos_planos(motor.planos, resultado),
            regras=regras_aplicadas(resultado, motor.regras) if resultado else [],
            sugestao=sugestao,
            objetivos=OBJETIVOS,
            horarios=HORARIOS,
            menor_preco=menor_preco,
            total_regras=len(motor.regras),
        )

    return app


if __name__ == "__main__":
    criar_app().run(port=8000, debug=True)
