# Inspeção do NVIDIA Broadcast — referência

Tudo que foi extraído do executável do NVIDIA Broadcast v2.3.0, em rodadas
de engenharia reversa documentadas em tempo real. Fonte principal: o
próprio executável. A internet só entra como complemento.

## Arquivos principais

- `BROADCAST_ANALISE.md` — arquivo único com TUDO sobre o Broadcast.
- `MAPEAMENTO_COMPLETO.md` — mapeamento completo, função por função.
- `PLANO_MESTRE.md` — objetivo, regras, limitações e fluxo do projeto.
- `PIPELINE_BROADCAST.md` — o pipeline de 10 passos do contato visual.
- `INSPECAO_BROADCAST_RODADA<N>.md` — relatório de cada rodada.

## Contagem dos 8 DESCONHECIDOS originais

3 resolvidos, 5 parciais, 0 desconhecidos. Os parciais vivem dentro do
modelo, que não está no instalador — por isso não há pesos nem código do
modelo aqui, e nunca haverá: nada foi copiado, burlado ou decifrado.

## Regras

- Não recriar os arquivos do Broadcast nem burlar a checagem deles.
- O caminho é o nosso próprio sistema, em `../projeto-contato-visual/`,
  com a mesma estrutura, sem trava, rodando em CPU.
