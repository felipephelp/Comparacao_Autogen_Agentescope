# Resumo para Apresentacao

## Mensagem central

Os dois frameworks conseguem chegar ao mesmo resultado final nos cenarios escolhidos, mas chegam la com filosofias diferentes:

- AutoGen prioriza demos reprodutiveis e fluxos curtos.
- AgentScope prioriza composicao explicita e extensibilidade arquitetural.

## Frases-chave por slide

### Slide de abertura

- Comparacao orientada por codigo e por saida.
- Exemplos baseados no AutoGen.
- Equivalentes em AgentScope construidos quando necessario.

### Slide de metodologia

- 6 cenarios selecionados.
- Mesmo input, mesmos arquivos, mesma saida final esperada.
- AutoGen com artefatos de referencia.
- AgentScope com equivalentes executaveis offline.

### Slide de codigo

- AutoGen: menos codigo por exemplo quando replay e round-robin ja resolvem o caso.
- AgentScope: mais explicito sobre pipeline, hub e tool blocks.

### Slide de saida

- Resultado final textual alinhado nos 6 cenarios.
- Diferencas ficaram no transcript e na representacao dos eventos.

### Slide de pontos fortes

- AutoGen: objetividade, replay, demos e testes.
- AgentScope: flexibilidade, pipelines, observabilidade e ecossistema.

### Slide de pontos fracos

- AutoGen: mais opinado.
- AgentScope: mais boilerplate para o mesmo demo offline.

### Slide final

- Se o objetivo e ensinar ou validar um padrao rapidamente, AutoGen foi melhor.
- Se o objetivo e montar uma arquitetura de agentes mais customizavel, AgentScope foi melhor.
