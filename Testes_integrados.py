import unittest
import subprocess
import sys

class TestSistemaAcademia(unittest.TestCase):

    def executar_sistema(self, respostas):
        resultado = subprocess.run(
            [sys.executable, "main.py"],
            input="\n".join(respostas) + "\n",
            capture_output=True,
            text=True
        )
        return resultado.stdout

    def test_plano_basico(self):
        saida = self.executar_sistema(["1", "1"])
        self.assertIn("Plano Básico", saida)

    def test_plano_intermediario(self):
        saida = self.executar_sistema(["2", "2"])
        self.assertIn("Plano Intermediário", saida)

    def test_plano_frequente(self):
        saida = self.executar_sistema(["3", "3"])
        self.assertIn("Plano Frequente", saida)

    def test_frequencia_invalida(self):
        saida = self.executar_sistema(["1", "9"])
        self.assertIn("Opção de frequência inválida", saida)

if __name__ == "__main__":
    unittest.main()
