"""
Motor de Inferência (Encadeamento para Frente) — Pessoa 2
Integra a base de conhecimento da Pessoa 1 (base_conhecimento/carregador.py).
"""

import os
import sys

# Garante o import de base_conhecimento mesmo quando este arquivo está em uma subpasta
_DIR_ATUAL = os.path.dirname(os.path.abspath(__file__))
_DIR_PAI = os.path.dirname(_DIR_ATUAL)
for _pasta in (_DIR_ATUAL, _DIR_PAI):
    if _pasta not in sys.path:
        sys.path.insert(0, _pasta)

from base_conhecimento.carregador import CarregadorBaseConhecimento


OPERADORES = {
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    ">":  lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
    "<":  lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
}


class MotorInferencia:
    def __init__(self, base_dir=None):
        carregador = CarregadorBaseConhecimento(base_dir=base_dir)
        self.fatos_base = carregador.carregar_fatos()
        self.regras = carregador.carregar_regras()
        self.planos = self.fatos_base.get("planos_disponiveis", [])

    def _avaliar_condicao(self, cond, memoria):
        fato, op = cond["fato"], cond["op"]
        if fato not in memoria or op not in OPERADORES:
            return False

        esq = memoria[fato]
        if "fato_comparacao" in cond:
            comp = cond["fato_comparacao"]
            if comp not in memoria:
                return False
            dir_ = memoria[comp]
        else:
            dir_ = cond["valor"]

        if isinstance(esq, str) and isinstance(dir_, str):
            esq, dir_ = esq.strip().lower(), dir_.strip().lower()
        try:
            return OPERADORES[op](esq, dir_)
        except TypeError:
            return False

    def _avaliar_regra(self, regra, memoria, certezas):
        condicoes = regra.get("se", [])
        if not condicoes:
            return False, 0.0

        cfs = []
        for cond in condicoes:
            if not self._avaliar_condicao(cond, memoria):
                return False, 0.0
            cfs.append(certezas.get(cond["fato"], 1.0))

        cf_final = round(min(cfs) * regra.get("certeza", 1.0), 4)
        return True, cf_final

    def inferir(self, fatos_usuario):
        """Executa o encadeamento para frente (Forward Chaining) e recomenda um plano."""
        memoria = {
            k: (v.strip().lower() if isinstance(v, str) else v)
            for k, v in fatos_usuario.items()
        }
        certezas = {k: 1.0 for k in memoria}
        fatos_derivados = {}
        regras_acionadas = []
        disparadas = set()

        
        for regra in self.regras:
            if regra.get("categoria") != "validacao":
                continue
            ok, cf = self._avaliar_regra(regra, memoria, certezas)
            if ok:
                entao = regra["entao"]
                memoria[entao["fato"]] = entao["valor"]
                regras_acionadas.append({"id": regra["id"], "descricao": regra["descricao"], "certeza": cf})

        if memoria.get("entrada_invalida"):
            return self._resultado("entrada_invalida", None, 0.0, [], fatos_usuario, fatos_derivados, regras_acionadas,
                                   "Entrada inválida detectada pelas regras de validação.")
        if memoria.get("informacao_incompleta"):
            return self._resultado("informacao_incompleta", None, 0.0, [], fatos_usuario, fatos_derivados, regras_acionadas,
                                   "Informação essencial ausente (preencha o objetivo).")

        
        candidatos = {} 
        ajuste_certeza = 0.0
        houve_nova = True

        while houve_nova:
            houve_nova = False
            for regra in self.regras:
                rid = regra["id"]
                if rid in disparadas or regra.get("categoria") in ("validacao", "descarte"):
                    continue

                ok, cf = self._avaliar_regra(regra, memoria, certezas)
                if not ok:
                    continue

                disparadas.add(rid)
                houve_nova = True
                entao = regra["entao"]
                fato, valor = entao["fato"], entao["valor"]

                memoria[fato] = valor
                certezas[fato] = cf
                fatos_derivados[fato] = {"valor": valor, "certeza": cf, "regra": rid}
                regras_acionadas.append({"id": rid, "descricao": regra["descricao"], "certeza": cf})

                if fato in ("recomendacao_direta", "recomendacao_final"):
                    candidatos[valor] = max(candidatos.get(valor, 0.0), cf)
                elif fato == "fator_ajuste_certeza":
                    ajuste_certeza += float(valor)

        
        regras_descarte = [r for r in self.regras if r.get("categoria") == "descarte"]
        planos_elegiveis = []
        planos_descartados = []

        for plano in self.planos:
            mem_plano = {**memoria, "plano_candidato": plano["id"], "preco_plano": plano["preco_mensal"]}
            motivos = []

            for regra in regras_descarte:
                ok, cf = self._avaliar_regra(regra, mem_plano, certezas)
                if ok and regra["entao"].get("valor") is True:
                    motivos.append({"regra_id": regra["id"], "descricao": regra["descricao"]})
                    regras_acionadas.append({"id": regra["id"], "descricao": regra["descricao"], "certeza": cf})

            if memoria.get("exige_horario") == "total" and plano["horario"] != "total":
                motivos.append({"regra_id": "R02/R06", "descricao": "Plano possui restrição de horário, mas o perfil exige horário total."})

            if motivos:
                planos_descartados.append({"plano": plano, "motivos": motivos})
            else:
                cf_plano = candidatos.get(plano["id"], certezas.get("teto_orcamento_plano", 0.75))
                cf_final = round(max(0.0, min(1.0, cf_plano + ajuste_certeza)), 4)
                planos_elegiveis.append({"plano": plano, "certeza": cf_final, "direta": plano["id"] in candidatos})

       
        if memoria.get("conclusao_final") == "sem_conclusao" or memoria.get("status_conclusao") == "sem_cobertura_orcamento" or not planos_elegiveis:
            return self._resultado("sem_conclusao", None, 0.0, planos_descartados, fatos_usuario, fatos_derivados, regras_acionadas,
                                   "Nenhum plano atende simultaneamente ao orçamento e às preferências informadas.")

        planos_elegiveis.sort(key=lambda x: (x["direta"], x["certeza"], -x["plano"]["preco_mensal"]), reverse=True)
        melhor = planos_elegiveis[0]
        return self._resultado("sucesso", melhor["plano"], melhor["certeza"], planos_descartados,
                               fatos_usuario, fatos_derivados, regras_acionadas, None)

    @staticmethod
    def _resultado(status, plano, certeza, descartados, entrada, derivados, regras, motivo):
        return {
            "status": status,
            "plano_recomendado": plano,
            "certeza": certeza,
            "planos_descartados": descartados,
            "fatos_considerados": entrada,
            "fatos_derivados": derivados,
            "regras_acionadas": regras,
            "motivo_inconclusao": motivo,
        }


if __name__ == "__main__":
    motor = MotorInferencia()
    exemplo = {
        "objetivo": "hipertrofia",
        "frequencia_semanal": 5,
        "horario_preferido": "pico",
        "orcamento_maximo": 200.0,
        "quer_aulas_coletivas": True,
        "quer_convidados": False,
    }
    res = motor.inferir(exemplo)
    print("Status:", res["status"])
    if res["plano_recomendado"]:
        print(f"Plano: {res['plano_recomendado']['nome']} (certeza: {res['certeza']*100:.0f}%)")
    print("Regras acionadas:", [r["id"] for r in res["regras_acionadas"]])
    print("Descartados:", [(d["plano"]["nome"], [m["regra_id"] for m in d["motivos"]]) for d in res["planos_descartados"]])