# R16 — Original Premium · candidato RC2

Estado: candidato de lançamento, visual aprovado pelo titular no RC1. RC2 restaura apenas a espessura de 4 px das barras individuais das uterinas, corrigindo o contrato visual histórico. NÃO homologado para uso clínico nem promovido à produção.

## Integridade e retorno
- Base de retorno R15.8 (`main`): `2a212ea4c475ebcb02ddb3967a6cd35ef1bc6816`.
- RC1: `9c2986faa46c7127f47ed1c64965547decd49818` (preservado).
- RC2 `index.html`: SHA-256 `abb27db7bd0b6f873003b97fe0b57cab2faf2b3c2d6d94656d3d8c2e5538edd5` (691793 bytes, CRLF). Diferença de exatamente um byte em relação ao RC1: 6→4 na altura CSS das barras individuais. Nenhuma alteração do motor clínico, manifesto ou service worker. APP_VERSAO interno permanece R15.8.
- `suite_premium.py`: cópia exata da suíte usada na auditoria, SHA-256 `70e55f9681d2b71a9f034147c5efaa06ca73049ab1e61fcec7b1beae3e34ab45`; grupo 18 adaptado ao comprimento fetal informativo. Suíte original preservada. Não usar SO_DELTAS para homologação integral; conferir contagens e resultados nos dois motores.

## Evidências (01/12/2026)
- RC1: 169985 verificações por motor, uma falha visual no grupo 27 em cada; diferencial de 300 exames sintéticos (71 gemelares) idêntico em ambos.
- RC2: grupo 27 original, 10/10 em Chromium e 10/10 em WebKit, zero falhas. Regressão integral RC2 concluída em 01/12/2026 às 17:19:08 (UTC−03): Chromium 169985 verificações, WebKit 169985 verificações, zero falhas em ambos; diferencial de 300 exames sintéticos (71 gemelares) idêntico à versão em produção em cada motor. Código de saída 0; portão automatizado aprovado. SHA-256 do log: `059bdcf08ff80a730db7afbd5a0dfba87dfe9e06ea27b0e407bc797d54c1e067`.
- Revisão clínica humana, checklist funcional no iPhone, persistência/privacidade/offline ainda pendentes. Não confundir resultados sintéticos e aprovação estética com homologação clínica.

## Publicação
Não promover nem substituir main antes dos gates de publicação. Usar dados fictícios na avaliação. Sem dados de pacientes ou credenciais neste registro.
