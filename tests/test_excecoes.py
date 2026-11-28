import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RAIZ, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from explicabilidade.validacoes import validar_respostas, ler_reais
from explicabilidade.explicacao import gerar_explicacao
from Motor_de_inferência.motor_inferencia import MotorInferencia


class TestValidacoes(unittest.TestCase):
    def formulario_valido(self):
        return {
            "objetivo": "hipertrofia",
            "frequencia_semanal": "3",
            "horario_preferido": "indiferente",
            "orcamento_maximo": "200,00",
            "quer_aulas_coletivas": "sim",
            "quer_convidados": "nao",
            "aceita_ajuste_orcamento": "nao",
        }

    def test_formulario_valido(self):
        fatos, erros = validar_respostas(self.formulario_valido())
        self.assertEqual(erros, {})
        self.assertEqual(fatos["orcamento_maximo"], 200.0)

    def test_frequencia_zero_invalida(self):
        form = self.formulario_valido()
        form["frequencia_semanal"] = "0"
        _, erros = validar_respostas(form)
        self.assertIn("frequencia_semanal", erros)

    def test_frequencia_acima_de_sete_invalida(self):
        form = self.formulario_valido()
        form["frequencia_semanal"] = "8"
        _, erros = validar_respostas(form)
        self.assertIn("frequencia_semanal", erros)

    def test_objetivo_vazio(self):
        form = self.formulario_valido()
        form["objetivo"] = ""
        _, erros = validar_respostas(form)
        self.assertIn("objetivo", erros)

    def test_orcamento_vazio(self):
        form = self.formulario_valido()
        form["orcamento_maximo"] = ""
        _, erros = validar_respostas(form)
        self.assertIn("orcamento_maximo", erros)

    def test_orcamento_texto(self):
        form = self.formulario_valido()
        form["orcamento_maximo"] = "duzentos"
        _, erros = validar_respostas(form)
        self.assertIn("orcamento_maximo", erros)

    def test_orcamento_zero(self):
        form = self.formulario_valido()
        form["orcamento_maximo"] = "0"
        _, erros = validar_respostas(form)
        self.assertIn("orcamento_maximo", erros)

    def test_opcao_sim_nao_ausente(self):
        form = self.formulario_valido()
        form.pop("quer_convidados")
        _, erros = validar_respostas(form)
        self.assertIn("quer_convidados", erros)

    def test_conversao_de_reais(self):
        self.assertEqual(ler_reais("1.200,50"), 1200.50)
        self.assertIsNone(ler_reais("valor inválido"))


    def test_orcamento_formato_invalido(self):
        form = self.formulario_valido()
        form["orcamento_maximo"] = '1.2,3'
        _, erros = validar_respostas(form)
        self.assertIn("orcamento_maximo", erros)

    def test_orcamento_negativo(self):
        form = self.formulario_valido()
        form["orcamento_maximo"] = '-150'
        _, erros = validar_respostas(form)
        self.assertIn("orcamento_maximo", erros)

    def test_orcamento_acima_do_limite(self):
        form = self.formulario_valido()
        form["orcamento_maximo"] = '10001'
        _, erros = validar_respostas(form)
        self.assertIn("orcamento_maximo", erros)

    def test_orcamento_no_limite(self):
        form = self.formulario_valido()
        form["orcamento_maximo"] = "10000"
        _, erros = validar_respostas(form)
        self.assertNotIn("orcamento_maximo", erros)

    def test_orcamento_notacao_cientifica(self):
        self.assertIsNone(ler_reais("1e3"))

    def test_orcamento_valores_especiais(self):
        for valor in ["NaN", "inf", "-inf", "1 50", "150R$", "12,345"]:
            with self.subTest(valor=valor):
                self.assertIsNone(ler_reais(valor))

    def test_formatos_monetarios_validos(self):
        for entrada, esperado in {"150":150, "150,50":150.5, "150.50":150.5,
                                  "R$ 150,50":150.5, "1.500,00":1500, "1.200":1200}.items():
            with self.subTest(entrada=entrada):
                self.assertEqual(ler_reais(entrada), esperado)

    def test_horario_invalido(self):
        form = self.formulario_valido()
        form["horario_preferido"] = "invalido"
        _, erros = validar_respostas(form)
        self.assertIn("horario_preferido", erros)

    def test_formulario_incompleto(self):
        _, erros = validar_respostas({})
        self.assertEqual(len(erros), 7)


class TestExplicabilidade(unittest.TestCase):
    def test_explica_recomendacao(self):
        motor = MotorInferencia()
        fatos, erros = validar_respostas(TestValidacoes().formulario_valido())
        self.assertEqual(erros, {})
        resultado = motor.inferir(fatos)
        explicacao = gerar_explicacao(resultado, motor.regras)
        self.assertIn("status_texto", explicacao)
        self.assertIn("fatos_considerados", explicacao)
        self.assertIsInstance(explicacao["regras_acionadas"], list)

    def test_explica_sem_conclusao(self):
        resultado = {
            "status": "sem_conclusao",
            "plano_recomendado": None,
            "certeza": 0,
            "fatos_considerados": {"orcamento_maximo": 10},
            "fatos_derivados": {},
            "regras_acionadas": [],
            "planos_descartados": [],
            "motivo_inconclusao": "Nenhum plano atende ao orçamento.",
        }
        explicacao = gerar_explicacao(resultado, [])
        self.assertEqual(explicacao["justificativa"], "Nenhum plano atende ao orçamento.")

    def test_motor_sem_conclusao(self):
        motor = MotorInferencia()
        form = TestValidacoes().formulario_valido()
        form["orcamento_maximo"] = "10"
        fatos, erros = validar_respostas(form)
        self.assertFalse(erros)
        resultado = motor.inferir(fatos)
        explicacao = gerar_explicacao(resultado, motor.regras)
        self.assertEqual(explicacao["status"], "sem_conclusao")
        self.assertTrue(explicacao["justificativa"])

    def test_motor_fatos_e_regras(self):
        motor = MotorInferencia()
        fatos, erros = validar_respostas(TestValidacoes().formulario_valido())
        self.assertFalse(erros)
        resultado = motor.inferir(fatos)
        explicacao = gerar_explicacao(resultado, motor.regras)
        self.assertEqual(explicacao["status"], "sucesso")
        self.assertEqual(explicacao["fatos_considerados"], resultado["fatos_considerados"])
        self.assertTrue(explicacao["regras_acionadas"])
        self.assertEqual({r["id"] for r in explicacao["regras_acionadas"]},
                         {r["id"] for r in resultado["regras_acionadas"]})


if __name__ == "__main__":
    unittest.main(verbosity=2)