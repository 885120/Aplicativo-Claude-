# Calculadora Doppler Obstétrico

Aplicativo web (PWA, arquivo HTML único) de apoio à decisão em ultrassonografia obstétrica:
biometria e peso fetal, Doppler (umbilical, cerebral média, CPR, uterinas, ducto venoso),
crescimento, gemelar, 1º trimestre e laudo. Uso clínico pelo autor no SUS (Alagoas).
Ferramenta de consulta durante o exame — **não substitui o julgamento clínico**.

Autor e responsável clínico: Dr. Diogo S. Ribeiro (CRM 5789-AL).

## Versão atual

| Arquivo | Versão | SHA-256 |
|---|---|---|
| `index.html` | R15.43 | `1218c1fa2fb4c31ab6364fd0bfd1c8ed6e4ad4e9ad4052c4b80592f8f612439a` |
| `manifest.json` | R15.8 | (novo) |
| `sw.js` | R14.23-SW2 | `868972f473094deafe00372b44de52f1e35b2ff15a576d6222d5b39f70fcc840` |

Endereço: <https://calculadora-doppler.vercel.app> (Vercel, branch `main`).

Versão anterior (no ar até esta; para voltar, reenvie aquele `index.html`): R15.2 `6fc209264d36558b58f7601b2fc173fe9b978bab9745554b1796a6333611b63c`. Backup mais antigo: R14.56 `969f8c93…`.

**O que mudou na R15.0/R15.1 (14/10/2026):** abas em cima, presas ao rolar com a faixa da IG; o quadro da IG fica no cabeçalho, abaixo do título;
o tipo de exame saiu (o título do laudo vem do que foi preenchido e se corrige na aba Laudo); biometria completa na Morfologia,
na ordem do exame; velocidade de crescimento em Medidas; campo preenchido nunca some. Cálculos e laudo iguais à R14.56, exceto o título.
**R15.2 (15/10/2026):** no gemelar, o decimal digitado não se perde mais com o outro feto preenchido (defeito antigo); a tecla
apagar com o campo vazio volta ao campo anterior.
**R15.3 (15/10/2026):** PIG/RCF — o cartão cita todos os achados graves, a umbilical antes de 20 semanas não é mais pedida à toa e a
conclusão diz se a restrição é precoce ou tardia; "?" de explicação nos achados morfológicos, na placenta e no colo.
**R15.4 (15/10/2026):** corrigido erro crítico — com CCN vazio e exame anterior, o laudo podia dizer "perda gestacional" com
batimentos presentes; FCF e IP do ducto do 1º trimestre voltam ao laudo; textos ajustados (auditoria externa, lote 1).
**R15.5 (15/10/2026):** "marcador isolado" só sem anomalia/RCF; TAPS pelo consenso Delphi dito como critério preenchido; estágio 3
de TAPS com ducto alterado do doador; alertas gemelares aparecem sem os dois pesos (auditoria externa, lote 2).
**R15.6 (15/10/2026):** UTD A1 só com os componentes avaliados; "embrião" até 10+6; FCF de 10+0 a 10+2 sem percentil; colo
classificado de 16+0 a 23+6 e prega nucal de 16+0 a 24+6; valores no limite com mais casas (auditoria externa, lote 3).
**R15.7 (15/10/2026):** revisão — perda pela medida do CCN fica no laudo mesmo quando o exame anterior também fecha.
**R15.8 (17/11/2026):** botão **Nova paciente** (1 toque, com **Desfazer** por 6 s); aviso quando a IG muda mais de 4 semanas com
medidas preenchidas; **faixa normal sob cada campo vazio** (mesmos cortes do app); `manifest.json` para abrir como app.
Para voltar à R15.7: reenvie o `index.html` de `backup_R15_7`.
**R15.9 (11/12/2026):** tamanho do feto logo abaixo do peso (só com a biometria completa); o quadro "IG pela biometria" some enquanto falta CC ou fêmur.
Para voltar à R15.8: reenvie o `index.html` de `backup_R15_8`. A R15.8 também fica **no ar** em `/backup_R15_8/` (https://calculadora-doppler.vercel.app/backup_R15_8/ — link de emergência, sem modo offline próprio) e guardada no **branch `backup-R15.8`** do GitHub; na Vercel, o "Instant Rollback" volta para ela.
**R15.10 (11/12/2026):** o exame não é mais gravado (sem a barra "Exame não finalizado"); IG digitada leva o cursor ao DBP;
em mm a biometria avança com 1 casa; o campo com cursor fica no meio da parte visível (acima do teclado);
tamanho do bebê dentro do quadro do peso; cabeçalho mais baixo.
**R15.11 (15/12/2026):** o campo com cursor fica no meio também no Safari (a rolagem do navegador não cancela mais a nossa).
**R15.12 (20/12/2026):** no 1º trimestre, o aviso de redatar pelo CCN segue a FEBRASGO (Protocolo nº 63): 5 dias ou mais de diferença;
com a IG vinda de exame anterior, o aviso não manda redatar (vale o exame mais precoce). Laudo e conclusão não mudam.
Para voltar à R15.11: Vercel → Instant Rollback, ou reenvie o `index.html` do commit `18ec556`.
**R15.13 (20/12/2026):** megabexiga no 1º trimestre a partir de **acima de 6 mm** (FEBRASGO nº 63; antes 7 mm); o "?" da prega nucal,
cisterna magna, osso nasal e eixo cardíaco passa a citar a FEBRASGO. Nenhum outro corte mudou.
Para voltar à R15.12: Vercel → Instant Rollback, ou reenvie o `index.html` do commit `204f8c3`.
**R15.14 (23/12/2026):** a tela não pula mais ao digitar (um movimento só, e só se o campo estiver fora da faixa do meio;
dia → mês → ano ficam parados); "Exame apagado / Desfazer" some ao tocar num campo; "Próximo pendente" some com o teclado aberto.
Para voltar à R15.13: abra https://calculadora-doppler.vercel.app/backup_R15_13/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_13` (também no branch `backup-R15.13` do GitHub).
**R15.15 (23/12/2026):** ícone do tema desenhado (lua na tela clara, sol na escura); textos pequenos sem transparência
(contraste ≥ 4,5:1); `AGENTS.md` (regras que o Codex lê sozinho), `CLAUDE.md` e teste automático no GitHub
(`.github/workflows/suite.yml`: suíte no Chromium e no WebKit a cada envio). O `main` é a única linha ativa.
Para voltar à R15.14: abra https://calculadora-doppler.vercel.app/backup_R15_14/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_14` (também no branch `backup-R15.14` do GitHub).
**R15.16 (23/12/2026):** pós-datismo pelo "limite seguro": depois do fim da tabela (CA 40+0, peso 41+0), medida abaixo do
p3/p10 da última semana = abaixo também na IG real (PIG / restrição); acima = sem percentil (não exclui PIG).
Para voltar à R15.15: abra https://calculadora-doppler.vercel.app/backup_R15_15/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_15` (também no branch `backup-R15.15` do GitHub).
**R15.17 (23/12/2026):** laudo completo em Word para emergência (aba Laudo): tudo começa normal, toca-se só no alterado,
prévia da conclusão ao vivo, assinatura embutida, nada do paciente salvo.
Para voltar à R15.16: abra https://calculadora-doppler.vercel.app/backup_R15_16/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_16` (também no branch `backup-R15.16` do GitHub).
**R15.18 (24/12/2026):** contraste ≥ 4,5:1 em todos os botões (dois temas); no Word, a FC é interpretada pela IG
e há a dica "Salvar em Arquivos".
Para voltar à R15.17: abra https://calculadora-doppler.vercel.app/backup_R15_17/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_17` (também no branch `backup-R15.17` do GitHub).
**R15.19 (24/12/2026):** Word sem perguntas que o app já responde (estruturas, líquido, cordão e modelo vêm do app), dorso,
.docx abrindo editável no Word do iPhone, selo do percentil dentro da barra, "0," sem aviso falso ao digitar.
Para voltar à R15.18: abra https://calculadora-doppler.vercel.app/backup_R15_18/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_18` (também no branch `backup-R15.18` do GitHub).
**R15.20 (24/12/2026):** achados do colo marcáveis (afunilamento, sludge, eco glandular, variação, colo aberto, membranas
protrusas) no laudo e no Word; o colo alterado sempre na conclusão; colo aberto ou membranas protrusas em primeiro lugar.
Para voltar à R15.19: abra https://calculadora-doppler.vercel.app/backup_R15_19/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_19` (também no branch `backup-R15.19` do GitHub).
**R15.21 (24/12/2026):** no gemelar, o colo sai uma vez só no laudo e na conclusão, fora das linhas de cada feto.
Para voltar à R15.20: abra https://calculadora-doppler.vercel.app/backup_R15_20/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_20` (também no branch `backup-R15.20` do GitHub).
**R15.22 (24/12/2026):** FC fetal de 18+0 a 27+6 pela ISUOG 2023/FEBRASGO nº 43 (120–160; ≤ 110 e ≥ 180 se persistente);
14+0–17+6 sem classificação; a faixa da FIGO (110–160) só a partir de 28 semanas.
Para voltar à R15.21: abra https://calculadora-doppler.vercel.app/backup_R15_21/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_21` (também no branch `backup-R15.21` do GitHub).
**R15.23 (24/12/2026):** auditoria, etapa 1 — achados estruturais sempre na conclusão; megabexiga do 1º trimestre no laudo
e no Word; aviso de unidade (mm digitado em campo de cm) no colo, placenta–OI, átrio, MBV e ILA.
Para voltar à R15.22: abra https://calculadora-doppler.vercel.app/backup_R15_22/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_22` (também no branch `backup-R15.22` do GitHub).
**R15.24 (24/12/2026):** auditoria, etapa 2 — FC fora da faixa na conclusão do laudo do app; acima de 40 semanas, "CA sem
referência de percentil"; fêmur abaixo do p3 (Chitty & Altman 2002); contagem de marcadores corrigida.
Para voltar à R15.23: abra https://calculadora-doppler.vercel.app/backup_R15_23/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_23` (também no branch `backup-R15.23` do GitHub).
**R15.25 (24/12/2026):** auditoria, etapa 3 — PIG com as duas leituras (FEBRASGO e Delphi); oligoâmnio isolado sem presumir
causa; artéria umbilical única na conclusão; embrião/feto pelo CCN; UTD sem linhas repetidas; ajuda do Doppler.
Para voltar à R15.24: abra https://calculadora-doppler.vercel.app/backup_R15_24/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_24` (também no branch `backup-R15.24` do GitHub).
**R15.26 (25/12/2026):** vídeo de 24/12 — o campo com cursor não vai mais para trás do teclado do iPhone; IG pela biometria
com 1 toque junto das medidas; o Word diz ao abrir o que falta e deixa definir a IG ali.
Para voltar à R15.25: abra https://calculadora-doppler.vercel.app/backup_R15_25/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_25` (também no branch `backup-R15.25` do GitHub).
**R15.27 (25/12/2026):** bexiga no 2º/3º trimestre em três faixas — normal até IG + 2 mm, aumentada (confirmar se esvazia)
até IG + 12, megacistia acima; fonte da parede vesical; corionicidade entre 11 e 14 semanas (FEBRASGO nº 86).
Para voltar à R15.26: abra https://calculadora-doppler.vercel.app/backup_R15_26/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_26` (também no branch `backup-R15.26` do GitHub).
**R15.28 (25/12/2026):** "Gerar laudo" abre o laudo inteiro na tela para conferir e editar; depois, salvar ou encaminhar em PDF
ou Word; FC abaixo de 40 ou acima de 300 bpm pede correção ou confirmação (filtro de digitação).
Para voltar à R15.27: abra https://calculadora-doppler.vercel.app/backup_R15_27/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_27` (também no branch `backup-R15.27` do GitHub).
**R15.29 (25/12/2026):** com a IG estimada pela biometria do próprio exame, a conclusão avisa que a avaliação do crescimento deve
ser confirmada em exame subsequente.
Para voltar à R15.28: abra https://calculadora-doppler.vercel.app/backup_R15_28/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_28` (também no branch `backup-R15.28` do GitHub).
**R15.30 (25/12/2026):** óbito embrionário e fetal, abortamento retido, incompleto e completo, descolamento no 1º trimestre e
**Laudos da semana**: o laudo gerado fica 7 dias guardado, só no aparelho (some se o app for removido da tela de início).
Para voltar à R15.29: abra https://calculadora-doppler.vercel.app/backup_R15_29/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_29` (também no branch `backup-R15.29` do GitHub).
**R15.31 (25/12/2026):** a conclusão do descolamento sugere controle ultrassonográfico em 2 a 4 semanas, quando o laudo ainda não tem outro prazo.
Para voltar à R15.30: abra https://calculadora-doppler.vercel.app/backup_R15_30/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_30` (também no branch `backup-R15.30` do GitHub).
**R15.32 (25/12/2026):** laudo com seções, tabelas de biometria e Doppler e conclusão em destaque no fim, igual na tela, no PDF e no Word; "genitália externa"; "Começar novo laudo" sempre à vista.
Para voltar à R15.31: abra https://calculadora-doppler.vercel.app/backup_R15_31/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_31` (também no branch `backup-R15.31` do GitHub).
**R15.33 (25/12/2026):** auditoria do laudo novo: achados renais na conclusão, nada do que foi marcado some do laudo, medida normal não vira achado, "Começar novo laudo" volta para a Datação.
Para voltar à R15.32: abra https://calculadora-doppler.vercel.app/backup_R15_32/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_32` (também no branch `backup-R15.32` do GitHub).
**R15.34 (25/12/2026):** achados com um toque no "Completar o laudo" (marcadores, placenta e cordão, malformação, mioma): sem marcar, nada sai; marcado, entra na descrição e na conclusão. Medida ao lado do diagnóstico.
Para voltar à R15.33: abra https://calculadora-doppler.vercel.app/backup_R15_33/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_33` (também no branch `backup-R15.33` do GitHub).
**R15.35 (26/12/2026):** os menus viraram botões; "demais ausentes" nos marcadores e "restante normal" no trato urinário; onda a do ducto normal por padrão, com pergunta quando outro Doppler está alterado.
Para voltar à R15.34: abra https://calculadora-doppler.vercel.app/backup_R15_34/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_34` (também no branch `backup-R15.34` do GitHub).
**R15.36 (26/12/2026):** placenta que recobre o orifício interno: totalmente ou parcialmente, e quanto ultrapassa; onda a do ducto sempre normal até marcar outra opção, com aviso quando outro Doppler está alterado.
Para voltar à R15.35: abra https://calculadora-doppler.vercel.app/backup_R15_35/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_35` (também no branch `backup-R15.35` do GitHub).
**R15.37 (26/12/2026):** placenta prévia, acretismo, arritmia fetal e óbito passam a sair com sugestão no laudo; aviso quando a placenta é marcada fúndica e recobrindo o orifício.
Para voltar à R15.36: abra https://calculadora-doppler.vercel.app/backup_R15_36/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_36` (também no branch `backup-R15.36` do GitHub).
**R15.38 (26/12/2026):** bradicardia e taquicardia medidas, acretismo antes de 16 semanas, risco de vasa prévia, megabexiga, implantação baixa e vesícula vitelina aumentada passam a sair com sugestão no laudo.
Para voltar à R15.37: abra https://calculadora-doppler.vercel.app/backup_R15_37/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_37` (também no branch `backup-R15.37` do GitHub).
**R15.39 (26/12/2026):** circunferência cefálica com percentil e alerta, sugestão própria para cada achado, uterinas do 1º trimestre na curva da via marcada e nenhum valor digitado fora do laudo.
Para voltar à R15.38: abra https://calculadora-doppler.vercel.app/backup_R15_38/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_38` (também no branch `backup-R15.38` do GitHub).
**R15.40 (27/12/2026):** caixas de resultado curtas (valor, leitura, faixa normal e o que checar); a referência e a explicação ficam no botão "?". Laudo e cálculos iguais aos da R15.39.
Para voltar à R15.39: abra https://calculadora-doppler.vercel.app/backup_R15_39/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_39` (também no branch `backup-R15.39` do GitHub).
**R15.41 (27/12/2026):** malformação, hematoma, descolamento, circular de cordão e mioma são marcados nas abas do exame; "Completar o laudo" mostra só o que está marcado; a conclusão não traz mais autor nem ano. Cálculos iguais aos da R15.40.
Para voltar à R15.40: abra https://calculadora-doppler.vercel.app/backup_R15_40/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_40` (também no branch `backup-R15.40` do GitHub).
**R15.42 (27/12/2026):** na tela "Conferir laudo", o botão "+ curva de peso" acrescenta uma página com a curva do peso fetal ao PDF e ao Word. Começa desligado. Cálculos e texto do laudo iguais aos da R15.41.
Para voltar à R15.41: abra https://calculadora-doppler.vercel.app/backup_R15_41/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_41` (também no branch `backup-R15.41` do GitHub).
**R15.43 (30/12/2026):** a mesma sugestão não sai duas vezes na conclusão; quando dois achados pedem a mesma coisa, fica uma frase só, com os pedidos somados. Cálculos e classificações iguais aos da R15.42.
Para voltar à R15.42: abra https://calculadora-doppler.vercel.app/backup_R15_42/ (link de emergência), use o Instant Rollback
da Vercel, ou reenvie o `index.html` de `backup_R15_42` (também no branch `backup-R15.42` do GitHub).

## Arquivos

| Arquivo | Para que serve |
|---|---|
| `index.html` | O aplicativo inteiro (HTML + CSS + JavaScript, sem dependências externas). |
| `sw.js` | Service worker: guarda o app no aparelho para abrir **sem internet**. Não tem lógica clínica. |
| `CONTEXTO.md` | Leitura obrigatória antes de alterar qualquer coisa: decisões fechadas, armadilhas, pendências. |
| `manifest.json` | Manifesto do app instalado (nome, cor, abrir sem barra de endereço). Sem lógica clínica. |
| `AGENTS.md` | Regras para qualquer agente (Codex, Claude): linha única, liberação do médico, portão, backup, proibições e guia de revisão. |
| `CLAUDE.md` | Aponta para o `AGENTS.md`. |
| `.github/workflows/suite.yml` | Teste automático: roda a suíte no Chromium e no WebKit a cada envio ao `main` que mexa no app. |
| `suite_regressao_doppler.py` | Suíte de regressão, R14.24 a R15.43: 77 grupos de versão + 7 sentinelas (254.928 checagens no Chromium, 254.462 no WebKit; na R15.42, 247.639 checagens no Chromium, 247.173 no WebKit; na R15.41, 243.152 checagens no Chromium, 242.686 no WebKit; na R15.40, 242.189 checagens no Chromium, 241.723 no WebKit; na R15.39, 227.304 checagens no Chromium, 226.838 no WebKit; na R15.38, 218.937 checagens no Chromium, 218.499 no WebKit; na R15.37, 211.185 checagens no Chromium, 210.747 no WebKit; na R15.36, 208.071 checagens no Chromium, 207.633 no WebKit; na R15.35, 204.547 checagens no Chromium, 204.120 no WebKit; na R15.34, 203.345 checagens no Chromium, 202.922 no WebKit; na R15.33, 201962 checagens no Chromium, 201539 no WebKit; na R15.32, 189501 checagens no Chromium, 189078 no WebKit; na R15.31, 181864 checagens no Chromium, 181864 no WebKit; na R15.30, 181786 checagens no Chromium, 181786 no WebKit; na R15.29, 180050 checagens no Chromium, 180050 no WebKit; na R15.28, 179713 checagens no Chromium, 179713 no WebKit; na R15.27, 179610 checagens no Chromium, 179610 no WebKit; na R15.26, 179191 checagens no Chromium, 179191 no WebKit; na R15.25, 179149 checagens no Chromium, 179149 no WebKit; na R15.24, 179.140 checagens no Chromium, 179.140 no WebKit; na R15.23, 179.010 checagens no Chromium, 179.010 no WebKit; na R15.22, 178.843 checagens no Chromium, 178.843 no WebKit; na R15.21, 178.734 checagens no Chromium, 178.734 no WebKit; na R15.20, 177.526 checagens no Chromium, 177.526 no WebKit; na R15.19, 176.597 checagens no Chromium, 176.597 no WebKit) e o diferencial do portão de publicação (`--comparar`). |
| `REFERENCIAS.md` | De onde vem cada número do app: fontes, faixas, cortes e operadores, divergências, pendências e histórico. |

## Antes de publicar — portão (regra desde 15/10/2026)

Nenhuma versão vai ao ar sem os três passos.

1. **Suíte + diferencial (~15 min no computador).** Baixe do GitHub o `index.html` que está no ar, salve como
   `index_no_ar.html` ao lado do novo, e rode:
   ```bash
   python3 suite_regressao_doppler.py index.html --ambos --comparar index_no_ar.html
   ```
   Tem de terminar em **`PORTÃO DE PUBLICAÇÃO: suíte OK nos dois motores · diferencial IGUAL à versão no ar`**.
   Se o diferencial listar diferenças (código de saída 2), cada uma tem de ser mudança **declarada** da versão nova
   no `CONTEXTO.md` (ex.: título do laudo na R15.0). Diferença não declarada é regressão: **não publique**.
2. **iPhone, 5 minutos** — logo depois de subir e **antes do primeiro paciente**, com a internet ligada:
   - [ ] Rodapé mostra a versão que você subiu (se não, feche e reabra o app uma vez).
   - [ ] Role a Morfologia **com o teclado aberto**: abas e faixa da IG ficam presas no topo.
   - [ ] Gemelar com o feto A preenchido: no feto B, digite `7,4` no DBP → fica `7,4` (não `74`).
   - [ ] Campo vazio + tecla apagar → o cursor volta ao campo anterior.
   - [ ] Um exame simples até o fim: **Copiar laudo** e colar no sistema — texto completo, sem "NaN" ou "undefined".
   - [ ] Modo avião, feche e reabra o app: abre e calcula.
   - [ ] Toque num "?" da Morfologia: o painel abre por baixo e fecha no X e no gesto de voltar.

   Falhou algum item: volte à versão anterior (Vercel → *Deployments* → último deploy bom → **Instant Rollback**,
   ou reenvie o `index.html` do backup) e avise antes de usar.
3. **Só então** a versão está liberada para uso.

## Como publicar uma versão nova — sem repetir o erro de 02/10/2026

As versões são entregues com o número no nome (ex.: `Calculadora_Doppler_Obstetrico_R14_28.html`).
**A Vercel só abre a raiz do site se existir um arquivo chamado exatamente `index.html`.**
Em 02/10/2026 o site ficou fora do ar (404) porque o HTML estava como `Calculadora.html`.
Em 07/10/2026 o arquivo subiu como `index.html.html`: o iPhone esconde a extensão e mostra só
"index.html". Depois de enviar, abra o arquivo no GitHub e confira o nome completo.
Em 10/10/2026 os arquivos foram apagados e os novos não chegaram a subir (site em 404 por horas):
**envie primeiro, apague depois** — o upload de um arquivo com o mesmo nome já substitui o antigo.

1. **Antes de enviar**, renomeie o HTML novo para `index.html` (minúsculas, sem espaços).
2. No GitHub: **Add file → Upload files**, envie o `index.html` (ele **substitui** o antigo) e
   confirme em *Commit changes* direto na `main`. Não apague o `index.html` antigo antes.
3. Envie também `CONTEXTO.md`, `README.md`, `REFERENCIAS.md` e `suite_regressao_doppler.py` sempre que vierem na entrega —
   quem auditar o repositório precisa da documentação e da suíte da mesma versão do `index.html`.
   Só reenvie o `sw.js` se houver versão nova dele — e sempre com o nome `sw.js`.
4. A Vercel publica sozinha em segundos. Abra o endereço em **aba anônima** e confira a versão
   no app. Se der 404: Vercel → *Deployments* → último deploy bom → **Instant Rollback**.
5. No iPhone, abra uma vez com internet para o app atualizar o cache.

## Como testar

```bash
pip install playwright --break-system-packages
playwright install chromium          # opcional: playwright install webkit
python3 suite_regressao_doppler.py index.html            # Chromium
python3 suite_regressao_doppler.py index.html --webkit   # WebKit (não equivale a Safari/iPhone físico)
python3 suite_regressao_doppler.py index.html --ambos    # os dois, em sequência
python3 suite_regressao_doppler.py index.html --ambos --comparar index_no_ar.html   # portão de publicação
```

Grupos 36–40 e 43 são **sentinelas**: não protegem um defeito específico, procuram classes de erro (digitação tecla a
tecla com vírgula, texto proibido e coerência entre cartão, faixa, laudo e conclusão, salvar → recuperar,
gravidade clínica monotônica, toques aleatórios, classificação PIG/RCF contra o consenso Delphi). Têm de passar em qualquer versão.

Saída silenciosa: placar por grupo e detalhes só das falhas. Antes de "consertar" o app por
causa de uma falha, confirme que a expectativa do teste não está desatualizada (ver `CONTEXTO.md`).

## Limites

Candidata técnica: não há declaração de aprovação científica global, validação em
iPhone/Safari físico nem validação clínica formal. Hierarquia de fontes do app:
**FEBRASGO → CBR → ISUOG** (demais fontes complementam lacunas, com atribuição explícita).
