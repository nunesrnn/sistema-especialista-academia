"""Valida os dados enviados pelo formulário da academia.

A função validar_respostas mantém o contrato utilizado pela interface atual:
retorna uma tupla (fatos, erros). Se erros estiver vazio, os fatos podem ser
encaminhados ao MotorInferencia.inferir().
"""

import math
import re

OBJETIVOS = {
    "hipertrofia": "Hipertrofia",
    "emagrecimento": "Emagrecimento",
    "condicionamento": "Condicionamento físico",
    "saude": "Saúde e qualidade de vida",
}

HORARIOS = {
    "pico": "Horários de pico (antes ou depois do expediente)",
    "fora_pico": "Fora dos horários de pico (durante o dia ou à noite)",
    "indiferente": "Não tenho preferência de horário",
}

ORCAMENTO_LIMITE = 10_000


def ler_reais(texto):
    """Converte valores como 150, 149,90, 1.200, 1.200,50 ou R$ 99.90 e retorna float quando o valor é reconhecido; caso contrário, retorna None.
    """
    if texto is None:
        return None
    texto = str(texto).strip()
    if texto.startswith("R$"):
        texto = texto[2:].strip()
    if re.fullmatch(r"[0-9]{1,3}(\.[0-9]{3})+(,[0-9]{1,2})?", texto):
        texto = texto.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"[0-9]+,[0-9]{1,2}", texto):
        texto = texto.replace(",", ".")
    elif not re.fullmatch(r"[0-9]+(\.[0-9]{1,2})?", texto):
        return None
    try:
        valor = float(texto)
    except (TypeError, ValueError, OverflowError):
        return None
    return valor if math.isfinite(valor) else None


def validar_respostas(form):
    """Valida os campos do formulário e retorna (fatos, erros_por_campo)."""
    fatos, erros = {}, {}

    objetivo = form.get("objetivo", "")
    fatos["objetivo"] = objetivo
    if objetivo not in OBJETIVOS:
        erros["objetivo"] = "Escolha um objetivo válido."

    dias_texto = str(form.get("frequencia_semanal", "")).strip()
    try:
        # Não aceita decimal, sinal, texto ou campo vazio.
        if not re.fullmatch(r"\d+", dias_texto):
            raise ValueError
        dias = int(dias_texto)
    except ValueError:
        dias = 0
    fatos["frequencia_semanal"] = dias
    if not 1 <= dias <= 7:
        erros["frequencia_semanal"] = (
            "Informe quantos dias por semana pretende treinar (de 1 a 7)."
        )

    horario = form.get("horario_preferido", "")
    fatos["horario_preferido"] = horario
    if horario not in HORARIOS:
        erros["horario_preferido"] = "Escolha um horário válido."

    texto_orcamento = str(form.get("orcamento_maximo", "")).strip()
    valor = ler_reais(texto_orcamento)
    if not texto_orcamento:
        erros["orcamento_maximo"] = (
            "Digite o valor máximo que você pode pagar mensalmente."
        )
    elif valor is None:
        erros["orcamento_maximo"] = "Digite um valor válido."
    elif valor <= 0:
        erros["orcamento_maximo"] = "O valor tem que ser maior que zero."
    elif valor > ORCAMENTO_LIMITE:
        erros["orcamento_maximo"] = (
            f"O valor informado ultrapassa o limite permitido. "
            f"O máximo aceito é R$ 10.000,00."
        )
    fatos["orcamento_maximo"] = valor

    campos_sim_nao = {
        "quer_aulas_coletivas": "Informe se deseja participar de aulas coletivas.",
        "quer_convidados": "Informe se deseja levar amigos para treinar com você.",
        "aceita_ajuste_orcamento": "Informe se estaria disposto(a) a aumentar o valor mensal.",
    }
    for campo, mensagem in campos_sim_nao.items():
        resposta = form.get(campo)
        if resposta not in ("sim", "nao"):
            erros[campo] = mensagem
        fatos[campo] = resposta == "sim"

    return fatos, erros
