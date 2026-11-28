# Sistema Especialista de Recomendação de Planos de Academia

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
