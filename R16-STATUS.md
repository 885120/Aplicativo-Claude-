# R16 — Original Premium · candidato RC1

Estado: candidato de avaliação visual, aprovado quanto à aparência; NÃO homologado para uso clínico e NÃO promovido à produção.

## Base e integridade
- Base de retorno R15.8: `2a212ea4c475ebcb02ddb3967a6cd35ef1bc6816` (main preservada).
- `index.html`: SHA-256 `e574537db9c9ef0c95f23315ec49e1ac7d16a75422fedf9dd2ed0189a89825d4` (691793 bytes, CRLF). Mantida a cópia exata avaliada; rótulo interno APP_VERSAO ainda R15.8.
- Manifesto, service worker, referências, documentação e suíte original preservados.

## Mudanças
- Refinamento visual discreto da interface original, cabeçalho e indicação amarela da origem da IG preservados.
- Apresentação do comprimento fetal estimado sempre visível, inclusive gemelares, exclusivamente informativa, sem alimentar laudo.
- Explicação detalhada da IG biométrica recolhida; resultados permanecem visíveis.

## Evidências e bloqueios (01/12/2026)
- Testes focais Chromium e WebKit: 208 verificações funcionais e 150 visuais, zero falhas.
- Regressão integral Chromium: 169985 verificações, uma falha no grupo 27 (dimensão relativa das barras uterinas); código de saída 1. Comparação com versão em produção: 300 exames sintéticos, incluindo 71 gemelares, resultados iguais. Causa da falha ainda não reconciliada.
- Resultado final WebKit integral ainda não verificado. Revisão clínica humana, verificação funcional em iPhone e validação de persistência/offline pendentes.
- A suíte original preservada usa contrato de apresentação anterior para o grupo 18. A cópia de auditoria adaptada foi mantida separadamente; não tratar este arquivo original como gate integral aprovado.

## Publicação
Não promover esta branch nem substituir main antes de reconciliar o gate, concluir a revisão clínica e confirmar o lançamento. Usar exclusivamente dados fictícios para avaliação. Não confundir aprovação estética com homologação. Nenhuma informação de paciente ou configuração local é necessária neste repositório.
