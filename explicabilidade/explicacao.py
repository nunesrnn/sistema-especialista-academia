def gerar_explicacao(resultado, regras):
    """Retorna as regras acionadas, recomendação e justificativa.

    O `resultado` é o dicionário retornado por MotorInferencia.inferir.
    `regras` é a lista do rules.json.
    """
    if not isinstance(resultado, dict):
        raise TypeError("resultado deve ser um dicionário retornado pelo motor.")

    regras_por_id = {regra.get("id"): regra for regra in (regras or [])}
    fatos = resultado.get("fatos_considerados") or {}
    derivados = resultado.get("fatos_derivados") or {}
    recomendacao = resultado.get("plano_recomendado")

    regras_acionadas = []
    ids_vistos = set()
    for acionada in resultado.get("regras_acionadas") or []:
        regra_id = acionada.get("id")
        regra_base = regras_por_id.get(regra_id, {})
        # O motor pode registrar a mesma regra mais de uma vez ao avaliar planos.
        chave = (regra_id, acionada.get("descricao"))
        if chave in ids_vistos:
            continue
        ids_vistos.add(chave)
        regras_acionadas.append({
            "id": regra_id,
            "categoria": regra_base.get("categoria", "não informada"),
            "descricao": regra_base.get("descricao") or acionada.get("descricao", "Regra sem descrição."),
            "certeza": acionada.get("certeza"),
            "conclusao_gerada": next(
                (f"{nome} = {dados.get('valor')}" for nome, dados in derivados.items()
                 if dados.get("regra") == regra_id),
                None,
            ),
        })

    if resultado.get("status") == "sucesso" and recomendacao:
        status_texto = "Recomendação gerada com sucesso."
        justificativa = (
            f"O plano {recomendacao.get('nome', recomendacao.get('id'))} foi selecionado "
            "entre os planos que atenderam às condições avaliadas pelo sistema."
        )
    elif resultado.get("status") == "sem_conclusao":
        status_texto = "Não foi possível encontrar um plano compatível."
        justificativa = resultado.get("motivo_inconclusao") or (
            "Nenhum plano atendeu simultaneamente às condições informadas."
        )
    elif resultado.get("status") == "entrada_invalida":
        status_texto = "A entrada foi considerada inválida."
        justificativa = resultado.get("motivo_inconclusao") or "As regras de validação identificaram dados inválidos."
    elif resultado.get("status") == "informacao_incompleta":
        status_texto = "Faltam informações para concluir a análise."
        justificativa = resultado.get("motivo_inconclusao") or "Preencha as informações essenciais."
    else:
        status_texto = f"Resultado com status: {resultado.get('status', 'desconhecido')}."
        justificativa = resultado.get("motivo_inconclusao") or "O motor não forneceu uma justificativa adicional."

    descartes = []
    for item in resultado.get("planos_descartados") or []:
        plano = item.get("plano", {})
        descartes.append({
            "plano": plano.get("nome", plano.get("id", "Plano não identificado")),
            "motivos": [motivo.get("descricao", "Motivo não informado") for motivo in item.get("motivos", [])],
        })

    return {
        "status": resultado.get("status"),
        "status_texto": status_texto,
        "justificativa": justificativa,
        "recomendacao": recomendacao,
        "certeza": resultado.get("certeza"),
        "fatos_considerados": fatos,
        "fatos_derivados": derivados,
        "regras_acionadas": regras_acionadas,
        "planos_descartados": descartes,
    }
