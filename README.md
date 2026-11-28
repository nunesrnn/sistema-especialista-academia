# Sistema Especialista de Recomendação de Planos de Academia
# Sistema Especialista de Recomendação de Plano para uma Academia

## 1\. Descrição do Projeto

Este projeto consiste no desenvolvimento de um sistema especialista capaz de recomendar planos de academia de acordo com a frequência de treino desejada pelo usuário.

O sistema utiliza regras simples para identificar o perfil do usuário e apresentar uma recomendação adequada.

## 2\. Objetivo

Facilitar a escolha de um plano de academia por meio de um sistema automatizado de recomendação.

## 3\. Planos Disponíveis

- **Plano Básico:** recomendado para quem deseja treinar poucas vezes por semana.
- **Plano Intermediário:** recomendado para quem deseja uma frequência moderada.
- **Plano Frequente:** recomendado para quem deseja treinar com maior frequência.

## 4\. Tecnologias Utilizadas

- Python 3
- GitHub
- Markdown

## 5\. Estrutura do Projeto

``` text
Projeto-Academia/
│
├── main.py
├── README.md
├── testes_integrados.py
└── Projeto_Completo_Academia_Codigos_e_Documentacao.pdf
```

## 6\. Como Executar

1. Instale o Python 3.
2. Baixe ou clone este repositório.
3. Abra o terminal na pasta do projeto.
4. Execute:

``` bash
python main.py
```

## 7\. Como Executar os Testes

Execute o comando:

``` bash
python -m unittest testes_integrados.py
```

Os testes verificam as recomendações dos planos e o tratamento de opções inválidas.

## 8\. Integração e Testes

O projeto reúne o código principal, a documentação e os testes integrados. Os testes devem ser executados para verificar se o sistema apresenta as recomendações esperadas.

## 9\. Conclusão

O sistema demonstra como a lógica de programação e as regras de decisão podem ser utilizadas para desenvolver uma ferramenta simples de recomendação de planos de academia.
Protótipo de sistema especialista desenvolvido em Python para apoiar a recomendação de planos de academia a partir do perfil, frequência semanal, preferência de horário, serviços desejados e orçamento do cliente.

## Contexto de Negócio

O sistema modela o catálogo de planos de uma rede de academias (ex.: *Plano Fit Essencial*, *Plano Fit Plus* e *Plano Fit Black*) e aplica um conjunto de regras de produção categorizadas para classificar opções, aplicar descartes, ajustar fatores de certeza, tratar exceções/validações e apoiar a recomendação final com justificativa.

## Estrutura do Repositório

- `src/base_conhecimento/facts.json`: base de fatos inicial com os planos disponíveis e seus atributos (`preco_mensal`, `horario`, `aulas_coletivas`, `permite_convidados`, `taxa_adesao`).
- `src/base_conhecimento/rules.json`: base de regras de produção organizadas por categoria, contendo ID, categoria, descrição, condições (`se`), conclusão/ação (`entao`) e fator de `certeza`.
- `src/base_conhecimento/carregador.py`: classe `CarregadorBaseConhecimento` responsável por carregar e validar os arquivos JSON da base de conhecimento.
- `docs/dicionario_regras.md`: dicionário com a identificação, categoria e significado de cada regra.
- *(Demais módulos do grupo: motor de inferência, interface, explicabilidade, validações, testes e ponto de entrada principal conforme integração da equipe).*

## Como Executar a Base de Conhecimento

Na pasta raiz do repositório, execute:

```bash
python src/base_conhecimento/carregador.py
