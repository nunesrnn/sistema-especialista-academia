# Sistema Especialista de Recomendação de Plano para Academia
# Sistema Especialista de Recomendação de Plano para Academia

print("===================================")
print(" SISTEMA DE RECOMENDACAO DE ACADEMIA")
print("===================================")

print("\nQual é o seu objetivo?")
print("1 - Melhorar o condicionamento")
print("2 - Criar uma rotina de atividade física")
print("3 - Praticar atividades com mais frequência")

objetivo = input("Digite a opção desejada: ")

print("\nQuantos dias por semana pretende frequentar a academia?")
print("1 - 1 a 2 dias")
print("2 - 3 a 4 dias")
print("3 - 5 dias ou mais")

frequencia = input("Digite a opção desejada: ")

# Regras do sistema especialista

if frequencia == "1":
    plano = "Plano Básico"
    justificativa = "Ideal para quem deseja começar aos poucos."

elif frequencia == "2":
    plano = "Plano Intermediário"
    justificativa = "Adequado para quem pretende manter uma rotina regular."

elif frequencia == "3":
    plano = "Plano Frequente"
    justificativa = "Indicado para quem pretende frequentar a academia frequentemente."

else:
    plano = "Não foi possível recomendar um plano"
    justificativa = "Opção de frequência inválida."

# Exibição do resultado

print("\n========== RESULTADO ==========")
print("Objetivo informado:", objetivo)
print("Plano recomendado:", plano)
print("Justificativa:", justificativa)
print("==============================")

print("\nRecomendação de plano não substitui")
print("orientação de profissionais da academia.")
