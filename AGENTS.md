# AGENTS.md — regras para qualquer agente (Codex, Claude e outros)

Este repositório é a **Calculadora Doppler Obstétrico**, um PWA de um arquivo (`index.html`) usado **ao vivo durante o
exame**, no iPhone do Dr. Diogo S. Ribeiro (obstetrícia/medicina fetal, CRM 5789-AL), único responsável clínico.
Erro aqui chega na paciente. O app não grava exame e não exporta laudo.

## 1. Antes de qualquer coisa

1. Leia o `CONTEXTO.md` (estado atual, decisões e portão de publicação) e, antes de mexer em número clínico, o
   `REFERENCIAS.md` (fonte da verdade das referências; acima dele, só o código).
2. **`main` é a única linha ativa.** Trabalhe sempre a partir do `main` atualizado (`git pull`).
   - Ramos `backup-*`: cópias de segurança de versões publicadas. Não mexa.
   - Ramos `r16-premium-*`: versão paralela de 01/12/2026, **arquivada**. Não publique e não mescle sem pedido do médico.
3. Rode a suíte antes de mudar qualquer coisa: `python3 suite_regressao_doppler.py index.html`.
   Se já começa falhando, descubra por quê antes de escrever uma linha.
4. Confirme a versão que está no ar (`APP_VERSAO` em https://calculadora-doppler.vercel.app) e compare com o
   `index.html` do `main`. Se divergirem, pare e avise: outra pessoa ou outro agente pode estar publicando.

## 2. Regras do médico (não negociáveis)

- **Nada é aplicado sem liberação explícita** ("pode fazer"), inclusive correção de bug achado por conta própria.
  Proponha primeiro, com o porquê e o risco.
- **Fontes, neste app:** FEBRASGO → CBR → ISUOG; FMF e demais fontes só complementam o que essa ordem não cobre
  (instrução de 30/09/2026, `CONTEXTO.md` §1). Corte, curva, fórmula ou texto clínico novo: cite a fonte e peça
  autorização antes.
- Fale com o médico em **português do Brasil**, em respostas curtas (ele lê no celular), sem jargão de programação.

## 3. Como mudar o app

1. Mudança por **script reproduzível** (`patch_rX_Y.py`) sobre o `index.html` atual, com assert do SHA-256 da base.
2. Suba `APP_VERSAO` e `APP_VERSAO_NOTA`.
3. **Teste novo na suíte** (grupo novo) para cada mudança. Digitação nos testes é tecla a tecla (`keyboard.type`),
   nunca só `fill()`.
4. **Portão de publicação** (obrigatório):
   `python3 suite_regressao_doppler.py index.html --ambos --comparar index_no_ar.html`
   → 0 falhas no Chromium **e** no WebKit; toda diferença no laudo dos 300 exames tem de ser mudança declarada.
5. **Backup antes de publicar:** copie o `index.html` que está no ar para `backup_RX_Y/index.html` (fica no ar como
   link de emergência) e crie o ramo `backup-RX.Y` no commit dele.
6. Atualize `CONTEXTO.md`, `README.md` e `REFERENCIAS.md` (versão, SHA-256, linha do tempo, como voltar).
7. Commit no `main` e push. A Vercel publica sozinha. Confira no ar que `APP_VERSAO` mudou.

## 4. Proibido

- Publicar com a suíte falhando, ou sem rodar nos dois motores.
- Apagar backups, reescrever histórico (`push --force`), mexer em ramos `backup-*`.
- Enfraquecer ou apagar teste para "passar". Se a expectativa mudou de propósito, declare no `CONTEXTO.md`.
- Mudar o `sw.js` sem necessidade. Ele só guarda páginas que contêm `<title>Doppler Obstétrico</title>`,
  `APP_VERSAO` e `id="sintRes"`: tirar uma dessas marcas quebra o uso sem internet.
- Gravar dados de paciente no aparelho (decisão R15.10) ou mandar dados para fora. O Word de emergência (R15.17) só monta o
  arquivo na hora: nome e idade não vão para `localStorage`.
- Tirar a assinatura embutida (`SIG_EMB`, R15.17) ou trocar o "tudo começa normal" do Word: são decisões do médico de 23/12/2026,
  registradas no `CONTEXTO.md`. A conclusão do app (peso, Doppler, achados) sempre prevalece sobre o normal do formulário.

## 5. Velocidade

Orçamento: cada tecla na biometria < 25 ms (mediana) e < 60 ms (p90) no computador de teste; abrir em < 1 s num
celular. Medido na R15.15: ~7 ms por tecla com processador 4× mais lento e ~0,5 s para abrir. O grupo 54 da suíte
cobra o orçamento.

## 6. Teste automático no GitHub

`.github/workflows/suite.yml` roda a suíte no Chromium e no WebKit a cada envio ao `main` (ou pull request) que mexa
no app. **Vermelho = não publique; conserte antes.** Aviso amarelo = o laudo mudou em algum dos 300 exames: confira se
é mudança declarada da versão.

## Review guidelines

Ao revisar uma mudança neste repositório, trate como **grave** e aponte sempre:
- corte, curva, fórmula, tabela ou percentil clínico alterado sem fonte citada e sem registro no `REFERENCIAS.md`;
- mudança no texto do laudo ou da conclusão que não esteja declarada no `CONTEXTO.md`;
- teste removido, afrouxado ou pulado; suíte não rodada nos dois motores;
- qualquer gravação de dado de paciente (localStorage, IndexedDB, rede);
- remoção das marcas exigidas pelo `sw.js`;
- `APP_VERSAO` não atualizada, ou documentos (`CONTEXTO`/`README`/`REFERENCIAS`) sem a versão nova;
- publicação sem backup da versão anterior.
