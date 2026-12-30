#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SUÍTE DE REGRESSÃO — Calculadora Doppler Obstétrico (linhas R14–R15; validada na R15.16; sentinelas e portão em 15/10/2026)
===================================================================================
Um arquivo só com os testes que validaram as versões R14.24 a R15.2. Cada grupo protege
um defeito REAL que já existiu; nenhum grupo injeta classificação pronta em ST.

COMO USAR
    pip install playwright --break-system-packages
    playwright install chromium webkit
    python3 suite_regressao_doppler.py [index.html] [--webkit | --ambos] [--comparar no_ar.html [--n 300]]

Sem argumento, usa "index.html" no diretório atual. --webkit roda no motor do Safari;
--ambos roda Chromium e depois WebKit. A suíte sobe um servidor HTTP local próprio (porta
livre) só para servir esse arquivo. Saída silenciosa: placar por grupo e detalhe só das
falhas. Código de saída 1 se algo falhar. Tempo: ~6 min por navegador.

PORTÃO DE PUBLICAÇÃO (regra desde 15/10/2026 — nenhuma versão vai ao ar sem os três passos)
    1. python3 suite_regressao_doppler.py index.html --ambos --comparar index_no_ar.html
       → suíte inteira nos dois motores + diferencial de 300 exames (60 gemelares) contra a versão
         que está no ar hoje (baixe o index.html do site/GitHub antes de substituir). Código 2 =
         só diferenças: cada uma tem de ser mudança DECLARADA da versão nova; senão, é regressão.
         --so-comparar roda só o diferencial.
    2. Subir os arquivos (envie primeiro, apague depois).
    3. Checklist de 5 minutos no iPhone ANTES DO PRIMEIRO PACIENTE (README.md, "Antes de publicar");
       falhou, volta ao backup (Vercel → Instant Rollback).

ANTES DE "CONSERTAR" O APP POR CAUSA DE UMA FALHA AQUI
Confirme que a expectativa do teste não é que está desatualizada. Isso já aconteceu
várias vezes (ver CONTEXTO.md). As expectativas usam oráculos independentes do motor:
frações exatas, Decimal e erfc da biblioteca matemática do Python. Os grupos 10–12
conferem também textos de tela e de laudo: se a redação mudar de propósito, atualize
o teste na mesma versão.

GRUPOS
  1 Integridade            HTML carrega, sem erro de JS, IDs únicos, funções-chave presentes
  2 CA — fronteiras        p3/p10/p90/p97: 108 em semanas completas + todas as digitáveis por dia (R14.24)
  3 Ossos longos e DIO     p3 dos ossos; p10/p90 da DIO (R14.24)
  4 Gemelar — CA           fetoOutro() e critério sFGR na igualdade do p10 (R14.24)
  5 F01–F05 (R14.27)       gate de PFE do outro feto; Φ preciso no peso; IG ausente + AEDF/REDF;
                           escopo do outro feto; discordância (categoria e texto)
  6 Exibição da discordância (R14.28)  número exibido nunca cruza o corte; fallback <20%/<25%
  7 Φ preciso × erfc       phiPreciso() embarcado contra math.erfc
  8 Data do exame (R14.29–R14.31)  cartão visível nos dois contextos; dia/mês/ano; data
                           impossível, ano incompleto e futura; dd/mm/aaaa
  9 Rótulo de percentil (R14.32)  rotPfeQ() nunca mostra número do lado errado de p3/p10/
                           p90/p97; espaço fino depois de < e >; "< p10" visível no cartão e no laudo
 10 R14.33                 átrio 9–9,9 mm normal; colo por janela de IG; avisos da PSV ≥ 35 sem;
                           aviso de Hadlock (Roberts/Adu-Bredu); tela de referências
 11 R14.34                 osso nasal e tricúspide só de 11+0 a 13+6; osso nasal do 2º tri só
                           de 20+0 a 24+6; citações FEBRASGO
 12 R14.35                 valor × corte exibidos (PSV, CPR, AU, uterinas); colo como achado materno
 13 R14.36                 via das uterinas: transabdominal pré-selecionada em exame novo; aviso no
                           1º trimestre até o primeiro toque; compatibilidade curva × via × IG mantida
 14 R14.36                 barrinha de consulta sob cada artéria uterina: ao vivo, cor/rótulo pelo p95,
                           some sem via ou com curva incompatível, nunca entra em ST, laudo ou classificação
 15 R14.36                 incisura por quadradinho: marcado = presente; desmarcado com IP do lado = ausente;
                           sem IP = não avaliada; laudo cita só a presença; exames antigos
 16–35                     uma por versão (R14.37 a R15.2): ver o título de cada grupo na saída e o CONTEXTO.md

SENTINELAS (36–40) — não protegem um defeito específico: procuram CLASSES de erro, com sementes fixas.
Nasceram da auditoria de 15/10/2026 (o decimal perdido no gemelar passou anos porque os testes usavam
fill(), que não digita como o dedo). Regra: teste novo que envolva digitação usa keyboard.type.
 36 Digitação real         todo campo numérico visível, tecla a tecla, em 5 contextos; no WebKit, teclado
                           pt-BR com VÍRGULA (como o iPhone); o valor tem de ficar inteiro
 37 Coerência              150 exames aleatórios: sem NaN/undefined/null/[object/Infinity em tela, faixa e
                           laudo; laudo sem erro de formatação; PFE/percentil/IG/título/umbilical iguais
                           no cartão, na faixa, no laudo e na conclusão; gemelar: chips = laudo = conclusão
 38 Ida e volta            100 exames: salvar → Limpar → recuperar devolve laudo, avisos e estado idênticos
 39 Monotonicidade         18 campos varridos em passos finos: a gravidade só piora no sentido clínico certo
 40 Toques aleatórios      220 toques (botões, abas, listas, digitação) com 7 invariantes de interface
 41 R15.3                  PIG/RCF: achados graves no cartão, umbilical antes de 20 sem, forma e frases da conclusão
 42 "?" de explicação      abre/fecha (X, toque fora, Esc, voltar), não mexe no laudo, corte dito = corte do motor
 43 Sentinela RCF          160 exames: classificação PIG/RCF × consenso Delphi escrito de forma independente
 44 R15.4                  auditoria externa, lote 1: FCF e IP do ducto no laudo, forma tardia com ressalva, textos
 46 R15.5                  auditoria externa, lote 2: marcador isolado, TAPS pelo Delphi e estágio 3 com ducto, alerta gemelar
 47 R15.6                  auditoria externa, lote 3: UTD A1 pendente, embrião/feto, FCF, janelas do colo e da prega, casas no corte
 48 R15.8                  Nova paciente em 1 toque + Desfazer, aviso de salto de IG, faixa normal no campo = corte do motor
 55 R15.16                 Pós-datismo: limite seguro depois do fim da tabela (CA 40+0, peso 41+0)
 54 R15.15                 Ícone do tema e contraste; conferência clínica independente (Hadlock); velocidade
 53 R15.14                 Tela não pula ao digitar (1 movimento, faixa do meio); Desfazer e Próximo não tampam
 50 R15.10                 Sem gravação; IG → DBP; mm com 1 casa; campo com cursor no meio da tela (faixa do meio desde a R15.14)
 49 R15.9                  Tamanho do feto junto do peso (biometria completa) + quadro da IG sem aviso de falta
 45 Sentinela viabilidade  384 combinações: nunca "perda gestacional" com atividade presente ou não avaliada (N14)

NÃO COBRE (ver CONTEXTO.md e o pacote de testes de cada versão): tabelas-verdade de 104 casos,
Clinical Truth v3.1, varredura de 28.080 combinações, consumidores/razões/uterinas/TN das
R14.25–R14.26, worker (sw.js), iPhone/Safari físico, uso offline real, validação clínica.
"""
import hashlib, re, base64
import math
import sys, os, json, math, random, threading, socket, http.server, functools
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("Falta o playwright. Rode:\n  pip install playwright --break-system-packages\n  playwright install chromium")

RES={}          # grupo -> {'checks':n,'falhas':[...]}
def grupo(nome,n,f): RES[nome]={'checks':n,'falhas':f}

# ------------------------------------------------------------------ servidor local
def servir(html_path):
    pasta=os.path.dirname(os.path.abspath(html_path)); nome=os.path.basename(html_path)
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a): pass
        def translate_path(self,p):
            p=p.split('?')[0]
            if p in ('/',''): p='/'+nome
            return os.path.join(pasta,p.lstrip('/'))
    s=socket.socket(); s.bind(('127.0.0.1',0)); porta=s.getsockname()[1]; s.close()
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',porta),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
    return srv,'http://127.0.0.1:%d/'%porta

# ------------------------------------------------------------------ utilidades
EPS=2.220446049250313e-16
def cmpm(a,b):
    e=16*EPS*max(1,abs(a),abs(b)); return 0 if abs(a-b)<=e else (-1 if a<b else 1)
def discat(v): return 2 if cmpm(v,25)>=0 else (1 if cmpm(v,20)>=0 else 0)
def tofixed(v,p): return str(Decimal(v).quantize(Decimal(1).scaleb(-p),rounding=ROUND_HALF_UP))   # = Number.prototype.toFixed
def disc_oraculo(v):
    c=discat(v)
    for p in (0,2,3,4):
        s=tofixed(v,p)
        if discat(float(s))==c: return (s if p==0 else s.replace('.',','))+'%'
    return '<20%' if c==0 else ('<25%' if c==1 else tofixed(v,0)+'%')
Phi=lambda z:0.5*math.erfc(-z/math.sqrt(2))
def cl(x): return Fraction(str(round(x,1)))      # tabelas transcritas com 1 casa de mm

def reset(pg):
    pg.evaluate("()=>document.getElementById('bRst').click()"); pg.wait_for_timeout(20)

# ------------------------------------------------------------------ 1 integridade
def g_integridade(pg,erros):
    f=[]; n=0
    o=pg.evaluate("""()=>{var ids=[].map.call(document.querySelectorAll('[id]'),function(e){return e.id});var s={},d=[];ids.forEach(function(i){if(s[i])d.push(i);s[i]=1;});
      return {ver:(typeof APP_VERSAO!=='undefined')?APP_VERSAO:null,dup:d.slice(0,5),fn:['run','cmpMedida','phiPreciso','pctPesoFromZ','discCat','discFmt','fetoOutro','seletiva','discordancia','rotP','rotPfeQ','setDataExameISO','dtHojeSync','casasPar','fxVal','fxCorte','momTxt','achadosTxt','viaUtAviso','utLadoBar','incSt','incValor','chkParte','chkLn','textoConclusao','ancFixa','nivelaDuo','compValido','compPacTxt','gemVisual','gemQuadro','plEstadoAtual','laudoPlacenta','abasTipo','tituloExame','temDoppler','temMorfo'].filter(function(k){return typeof window[k]!=='function'})};}""")
    n+=3
    if not o['ver']: f.append(('APP_VERSAO ausente',))
    if o['dup']: f.append(('IDs duplicados',o['dup']))
    if o['fn']: f.append(('funções ausentes',o['fn']))
    n+=1
    if erros: f.append(('erros de JavaScript ao carregar',erros[:3]))
    grupo('1 Integridade (%s)'%o['ver'],n,f)

# ------------------------------------------------------------------ 2 CA fronteiras
def g_ca(pg):
    T=pg.evaluate("()=>({t:T_CA,p10:T_CA_P10,p90:T_CA_P90})")
    def col(tag,w):
        if tag=='p3': return cl(T['t'][str(w)][0])
        if tag=='p97': return cl(T['t'][str(w)][2])
        return cl(T[tag][str(w)])
    def cut(tag,w,d):
        c=col(tag,w); return c if d==0 else c+(col(tag,w+1)-c)*Fraction(d,7)
    def run1(w,d,cm):
        reset(pg); pg.evaluate("([w,d,cm])=>{AUTO_BIO=false;$('sem').value=w;$('dias').value=d;$('bCA').value=cm;run();}",[w,d,cm])
        return pg.evaluate("()=>({f:ST.ca?ST.ca.flag:null,a:ST.ca?ST.ca.acima90:null,l:$('ldT').textContent})")
    def chk(tag,off,r):
        below=off<0; above=off>0; bad=[]
        if tag=='p3' and (r['f']=='baixo3')!=below: bad.append('flag baixo3')
        if tag=='p3' and (('feto com restrição de crescimento' in r['l'] and 'segundo critérios' in r['l'])!=below): bad.append('conclusão RCF por CA<p3')   # R15.3: a forma (precoce/tardia) vem no meio
        if tag=='p10' and (r['f'] in('baixo3','baixo10'))!=below: bad.append('flag <p10')
        if tag=='p10' and (('circunferência abdominal abaixo do percentil 10' in r['l'])!=below): bad.append('conclusão CA<p10')
        if tag=='p90' and bool(r['a'])!=above: bad.append('acima90')
        if tag=='p90' and (('grande para a idade gestacional' in r['l'])!=above): bad.append('conclusão grande')
        if tag=='p97' and (r['f']=='alto')!=above: bad.append('flag alto')
        return bad
    for nome,ages in (('2a CA — semanas completas',[(w,0) for w in range(14,41)]),('2b CA — fronteiras decimais (todos os dias)',[divmod(x,7) for x in range(98,281)])):
        f=[]; n=0; fr=0
        for w,d in ages:
            for tag in ('p3','p10','p90','p97'):
                c=cut(tag,w,d)
                if (c*10).denominator!=1: continue
                fr+=1; k=int(c*10)
                for off in (-1,0,1):
                    cm='%.2f'%((k+off)/100.0); bad=chk(tag,off,run1(w,d,cm)); n+=1
                    if bad: f.append(('%d+%d'%(w,d),tag,cm,bad))
        grupo('%s (%d fronteiras)'%(nome,fr),n,f)

# ------------------------------------------------------------------ 3 ossos e DIO
def g_ossos_dio(pg):
    FT={'eUme':'T_UME','eRad':'T_RAD','eUln':'T_ULN','eTib':'T_TIB','eFib':'T_FIB'}; f=[]; n=0
    tabs=pg.evaluate("(ns)=>{var o={};ns.forEach(function(k){o[k]=window[k]});return o;}",list(FT.values()))
    for fld,tn in FT.items():
        for w in range(14,41):
            row=tabs[tn].get(str(w))
            if not row: continue
            k=int(Fraction(str(round(row[0],1)))*10)
            for off in (-1,0,1):
                cm='%.2f'%((k+off)/100.0); reset(pg)
                pg.evaluate("([f,w,cm])=>{AUTO_BIO=false;$('sem').value=w;$('dias').value=0;$(f).value=cm;run();}",[fld,w,cm])
                r=pg.evaluate("(f)=>({f:ST.ossosQ&&ST.ossosQ[f]?ST.ossosQ[f].flag:null,l:$('ldT').textContent})",fld); n+=1; below=off<0
                if ((r['f']=='baixo')!=below) or (('Osso longo abaixo do percentil 3' in r['l'])!=below): f.append((fld,w,cm,r['f']))
    T=pg.evaluate("()=>T_DIO")
    for w in range(15,41):
        row=T.get(str(w))
        if not row: continue
        for idx,tag in ((0,'p10'),(2,'p90')):
            c=Fraction(str(row[idx]))
            if (c*10).denominator!=1: continue
            k=int(c*10)
            for off in (-1,0,1):
                cm='%.2f'%((k+off)/100.0); reset(pg)
                pg.evaluate("([w,cm])=>{AUTO_BIO=false;$('sem').value=w;$('dias').value=0;$('eDio').value=cm;run();}",[w,cm])
                fl=pg.evaluate("()=>ST.estr?ST.estr.dio:null"); n+=1
                esp=('baixo' if (tag=='p10' and off<0) else ('alto' if (tag=='p90' and off>0) else 'ok'))
                if fl!=esp: f.append(('DIO',w,tag,cm,fl,esp))
    grupo('3 Ossos longos (p3) e DIO (p10/p90)',n,f)

# ------------------------------------------------------------------ 4 gemelar CA
def g_gemelar_ca(pg):
    JS="""x=>{setModo('bio');$('sem').value=x.w;$('dias').value=x.d;$('bCA').value=x.inp;caPercentil();FETO='A';DADOS={A:null,B:{modo:'bio',campos:{bCA:x.inp},chk:{}}};const other=fetoOutro();const original=fetoOutro;window.fetoOutro=function(){return{w:2000,q:50,modo:'bio',caAvaliada:true,caAbaixo10:false,auAvaliada:true,auAlto:false}};ST.gemelar={};ST.pfe={w:1500,q:9};ST.disc={formalComparavel:true,v:0};ST.au=null;$('corion').value='mc';seletiva();const criteria=ST.sfgr.crit;window.fetoOutro=original;return{other:other.caAbaixo10,criteria:criteria}}"""
    pg.evaluate("()=>{AUTO_BIO=false;}"); T=pg.evaluate("()=>T_CA_P10"); f=[]; n=0
    for day in range(98,281):
        w,d=divmod(day,7); lo=cl(T[str(w)]); c=lo if not d else lo+(cl(T[str(w+1)])-lo)*Fraction(d,7)
        if (c*10).denominator!=1: continue
        k=int(c*10)
        for off in (-1,0,1):
            inp='%.2f'%((k+off)/100.0); o=pg.evaluate(JS,{'w':w,'d':d,'inp':inp}); n+=2; below=off<0
            crit=any(t.startswith('CA d') and 'abaixo do p10' in t for t in o['criteria'])   # R14.46: critério nomeia o feto
            if o['other']!=below: f.append(('fetoOutro','%d+%d'%(w,d),inp))
            if crit!=below: f.append(('seletiva','%d+%d'%(w,d),inp))
    grupo('4 Gemelar — CA do outro feto e sFGR',n,f)

# ------------------------------------------------------------------ helpers de interface (gemelar)
SNAP="()=>({feto:FETO,pfe:ST.pfe,sfgr:ST.sfgr,disc:ST.disc,o:(function(){var o=fetoOutro();return o?{w:o.w,q:o.q}:null})(),rep:$('ldT').textContent})"
def gem(pg,ig,dias,corion,curva,wA,wB):
    pg.locator('#bRst').click(); abaDat(pg); pg.locator('#sem').fill(str(ig)); pg.locator('#dias').fill(str(dias))
    pg.evaluate("c=>{CURVA=c;}",curva); abaMed(pg); pg.locator('#mDir').click(); pg.locator('#pDir').fill(str(wA)); gemOn(pg,corion)
    pg.locator('#fB').click(); pg.locator('#pDir').fill(str(wB)); pg.locator('#pDir').blur()
    sB=pg.evaluate(SNAP); pg.locator('#fA').click(); sA=pg.evaluate(SNAP); return sA,sB
def abaDat(pg):
    pg.evaluate("()=>{var t=document.querySelector('.tab[data-p=\"p0\"]'); if(t&&t.className.indexOf('on')<0) t.click();}")
def gemOn(pg,corion=None):   # R15.0: "Gestação múltipla" e a corionicidade ficam no cartão Gestação da Datação
    abaDat(pg); pg.locator('#gemelar').check()
    if corion is not None: pg.locator('#corion').select_option(corion)
    abaMed(pg)
def abaMed(pg):   # R14.57/R15.0: ir para Medidas é tocar na aba (o botão Direto só põe o cursor na IG)
    pg.evaluate("()=>{var t=[].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p==='p1'&&!x.hidden}); if(t&&t.className.indexOf('on')<0) t.click();}")
def setdiast(pg,di):
    pg.evaluate("v=>{var e=document.getElementById('diast');e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));run();}",di)
def linhas(rep): return [x.strip() for x in rep.split('\n') if x.strip().startswith('Discordância de peso entre os fetos:')]

# ------------------------------------------------------------------ 5 F01–F05 (R14.27)
def g_r27(pg):
    # F01 — PFE inválido do outro feto não pode chegar ao classificador
    f=[]; n=0
    for corion in ('mc','dc',''):
        for curva in ('hadlock','ig21'):
            for ig in (22,30,36):
                for w in (1,49,50,7000,7001,9000):
                    wA=pg.evaluate("([c,ig])=>{CURVA=c;return Math.round(medAtivo(ig));}",[curva,ig])
                    sA,sB=gem(pg,ig,0,corion,curva,wA,w); n+=1; inval=(w<50 or w>7000)
                    if inval:
                        if sA['o']['w'] is not None: f.append(('outro inválido exposto',corion,curva,ig,w))
                        if sB['pfe'] is not None: f.append(('B aceitou PFE inválido',corion,curva,ig,w))
                        if sA['sfgr'] is not None or sB['sfgr'] is not None: f.append(('sFGR com PFE inválido',corion,curva,ig,w))
                        if sA['disc'] is not None: f.append(('discordância com PFE inválido',corion,curva,ig,w))
                    elif sA['o']['w']!=float(w): f.append(('PFE válido do outro feto não chegou',corion,curva,ig,w))
    for corion in ('mc','dc'):
        sA,sB=gem(pg,30,0,corion,'hadlock',600,49); n+=1
        for lado,s in (('A',sA),('B',sB)):
            if not (s['sfgr'] and s['sfgr'].get('cls')=='sfgr-solitario-pendente'): f.append(('<p3 válido + outro inválido deve ficar pendente',corion,lado))
    grupo('5a F01 gate de PFE do outro feto',n,f)
    # F02 — percentil de peso do lado certo do corte (Φ preciso), testemunhos e queda longitudinal
    f=[]; n=0
    r=pg.evaluate("""()=>{var cuts=[[Z_P3,3],[Z_P10,10],[Z_P90,90],[Z_P97,97]],bad=0,n=0;
      for(var c=0;c<cuts.length;c++){var Z=cuts[c][0],Q=cuts[c][1];for(var s=-1;s<=1;s+=2){for(var k=0;k<=300;k++){var off=s*Math.pow(10,-9+k*(3.5/300));
        var q=pctPesoFromZ(Z+off);n++;if(off<0? !(q<Q) : !(q>Q)) bad++;}}}return {n:n,bad:bad};}""")
    n+=r['n']
    if r['bad']: f.append(('vizinhanças dos 4 cortes: q do lado errado',r['bad']))
    for nome,w,d,dbp,cc,ca,fl,zk,cut in (('p3 30+3',30,3,'7.50','27.86','25.06','5.20','Z_P3',3),('p10 28+5',28,5,'8.00','27.76','22.69','5.17','Z_P10',10),('p90 36+0',36,0,'7.50','32.68','33.22','8.45','Z_P90',90)):
        pg.locator('#bRst').click(); abaDat(pg); pg.locator('#sem').fill(str(w)); pg.locator('#dias').fill(str(d)); abaMed(pg); pg.locator('#mBio').click()
        for i,v in (('bDBP',dbp),('bCC',cc),('bCA',ca),('bFL',fl)): pg.locator('#'+i).fill(v); pg.locator('#'+i).blur()
        o=pg.evaluate("(zk)=>{var g=getGA();return {q:ST.pfe.q,z:(Math.log(ST.pfe.w)-Math.log(medP(g)))/HADLOCK_SD_LN,zc:window[zk]}}",zk); n+=1
        if (o['q']>cut)!=(o['z']>o['zc']): f.append(('testemunho '+nome,o))
    L=pg.evaluate("()=>{var wn=hadlock4(9.00,28.45,29.94,6.55);return {wn:wn,dq:pctAtivo(wn,34)-pctAtivo(2000,31)};}")
    z=lambda w,g:(math.log(w)-(0.578+0.332*g-0.00354*g*g))/0.12
    dq=100*(Phi(z(L['wn'],34))-Phi(z(2000,31))); n+=1
    if abs(L['dq']-dq)>1e-9 or (L['dq']<-50)!=(dq<-50): f.append(('queda longitudinal',L['dq'],dq))
    grupo('5b F02 percentil de peso (Φ preciso)',n,f)
    # F03 — IG ausente/inválida + AEDF/REDF não presume forma tardia
    f=[]; n=0
    for sem in ('','3','50','46'):
        for di in ('zero','rev'):
            pg.locator('#bRst').click(); abaDat(pg); pg.locator('#sem').fill(sem); pg.locator('#dias').fill('0'); abaMed(pg); pg.locator('#mDir').click(); pg.locator('#pDir').fill('1800'); setdiast(pg,di)
            o=pg.evaluate("()=>({ga:getGA(),cls:ST.sint?ST.sint.cls:null,txt:document.body.innerText,card:$('sintRes').textContent.toLowerCase()})"); n+=1
            if o['ga'] is not None: continue
            if o['cls']!='aedf-ig-desconhecida' or 'informe a IG' not in o['txt'] or 'partir de 32' in o['card'] or 'forma precoce' in o['card']: f.append(('IG desconhecida',repr(sem),di,o['cls']))
            if ('Diástole '+('reversa' if di=='rev' else 'ausente')+' na umbilical') not in o['txt']: f.append(('achado de gravidade sumiu',repr(sem),di))
    for di in ('zero','rev'):
        pg.locator('#bRst').click(); abaDat(pg); pg.locator('#sem').fill('34'); pg.locator('#dias').fill('0'); abaMed(pg); pg.locator('#mDir').click(); setdiast(pg,di)
        o=pg.evaluate("()=>({cls:ST.sint?ST.sint.cls:null,txt:document.body.innerText})"); n+=1
        if o['cls']!='aedf-tardio' or 'A partir de 32 semanas este achado' not in o['txt']: f.append(('IG ≥32 válida mudou',di,o['cls']))
    grupo('5c F03 IG ausente/inválida + AEDF/REDF',n,f)
    # F04 — confirmação da AU do outro feto no escopo dele, em qualquer modo
    f=[]; n=0
    for mode in ('bio','dir'):
        for ac,bc in ((True,False),(False,True),(False,False),(True,True)):
            pg.evaluate("""x=>{$('bRst').click();AUTO_BIO=false;IGSRC='usant';$('sem').value=30;$('gemelar').checked=true;setModo('dir');$('pDir').value=1800;PLC={A:{auip:x.ac?[3.9]:[]},B:{auip:x.bc?[3.9]:[]}};DADOS.B={modo:x.mode,campos:{pDir:'1800',bDBP:'7',bCC:'26',bCA:'22',bFL:'5.2',auip:'3.9'},chk:{}};run();}""",{'mode':mode,'ac':ac,'bc':bc})
            a=pg.evaluate("()=>fetoOutro().auAvaliada"); pg.evaluate("()=>trocaFeto('B')"); b=pg.evaluate("()=>ST.au"); n+=1
            if a!=(b is not None): f.append(('escopo da AU',mode,ac,bc))
    grupo('5d F04 escopo do outro feto',n,f)

# ------------------------------------------------------------------ 6 exibição da discordância (R14.28)
def g_r28(pg):
    GET="()=>({v:ST.disc.v,card:$('discRes').textContent.replace(/\\s+/g,' '),rep:$('ldT').textContent})"
    f=[]; n=0; A=('7.80','28.50','26.00','5.80')
    for nome,B,show,catx,cc in (('B1',('7.00','26.00','22.62','5.96'),'19,997%','dentro do esperado',0),('B2',('7.00','26.00','22.00','5.81'),'24,998%','risco',1)):
        res={}
        for ori in ('A','B'):
            pg.locator('#bRst').click(); abaDat(pg); pg.locator('#sem').fill('30'); pg.locator('#dias').fill('0'); abaMed(pg); pg.locator('#mBio').click()
            for i,v in zip(('bDBP','bCC','bCA','bFL'),A): pg.locator('#'+i).fill(v); pg.locator('#'+i).blur()
            gemOn(pg,'dc'); pg.locator('#fB').click(); abaMed(pg); pg.locator('#mBio').click()
            for i,v in zip(('bDBP','bCC','bCA','bFL'),B): pg.locator('#'+i).fill(v); pg.locator('#'+i).blur()
            pg.locator('#f'+ori).click(); o=pg.evaluate(GET); res[ori]=o; n+=1
            if show not in o['card'] or catx not in o['card']: f.append(('cartão',nome,ori,o['card'][:80]))
            L=linhas(o['rep']); gx='Discordância de peso entre os fetos: '+show+'.'
            if (cc==0 and L!=[gx]) or (cc==1 and (gx not in L or len(L)!=2)): f.append(('corpo/guia',nome,ori,L))
        if res['A']['card']!=res['B']['card'] or linhas(res['A']['rep'])!=linhas(res['B']['rep']): f.append(('assimetria A/B',nome))
    for a,bw in ((2000,1601),(2000,1600),(2000,1599),(2000,1501),(2000,1500),(2000,1499),(1280,960),(2000,1700),(1000,801),(1000,800),(1000,751),(1000,750),(5000,'4000.0001'),(5000,'3750.0001')):
        pg.locator('#bRst').click(); abaDat(pg); pg.locator('#sem').fill('30'); pg.locator('#dias').fill('0'); abaMed(pg); pg.locator('#mDir').click(); pg.locator('#pDir').fill(str(a)); gemOn(pg,'dc')
        pg.locator('#fB').click(); pg.locator('#pDir').fill(str(bw)); pg.locator('#pDir').blur(); res={}
        for ori in ('A','B'):
            pg.locator('#f'+ori).click(); res[ori]=pg.evaluate(GET); n+=1
        v=(float(a)-float(bw))/float(a)*100; ex=disc_oraculo(v); o=res['A']; gx='Discordância de peso entre os fetos: '+ex+'.'; L=linhas(o['rep'])
        if ex not in o['card']: f.append(('cartão',a,bw,ex,o['card'][:70]))
        # R14.46: com a discordância já citada entre os critérios de restrição seletiva, a conclusão não a repete
        if discat(v)>=1 and gx not in L and ('discordância de peso de '+ex) not in o['rep']: f.append(('guia',a,bw,ex,L))
        if discat(v)==0 and L!=[gx]: f.append(('corpo',a,bw,ex,L))
        if res['A']['card']!=res['B']['card'] or linhas(res['A']['rep'])!=linhas(res['B']['rep']): f.append(('assimetria A/B',a,bw))
    vals=[]
    for c in (20.0,25.0):
        for e in (0.5,0.1,0.05,0.01,0.006,0.005,0.0049,0.003,0.001,5e-4,1e-4,5e-5,4e-5,1e-5,1e-6,1e-9,1e-12,1e-14,1e-15,0): vals+=[c-e,c+e]
    random.seed(28)
    for c in (20.0,25.0): vals+=[random.uniform(c-0.02,c+0.02) for _ in range(8000)]
    got=pg.evaluate("(vs)=>vs.map(function(v){return discFmt(v)})",vals); n+=len(vals)
    for v,g in zip(vals,got):
        if g!=disc_oraculo(v): f.append(('discFmt',repr(v),g,disc_oraculo(v)))
    grupo('6 Exibição da discordância (número nunca cruza o corte)',n,f)

# ------------------------------------------------------------------ 7 Φ preciso × erfc
def g_phi(pg):
    random.seed(7); zs=[i/500.0 for i in range(-4000,4001)]+[random.uniform(-6,6) for _ in range(20000)]
    v=pg.evaluate("(zs)=>zs.map(function(z){return phiPreciso(z)})",zs); ma=0.0; f=[]
    for z,x in zip(zs,v): ma=max(ma,abs(x-Phi(z)))
    if ma>=2e-15: f.append(('erro absoluto máximo',ma))
    grupo('7 Φ preciso × erfc (erro máx %.1e)'%ma,len(zs),f)

# ------------------------------------------------------------------ 8 data do exame (R14.29–R14.31)
def g_data(pg):
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    def digita(d,m,y):
        for i,v in (('dtHojeD',d),('dtHojeM',m),('dtHojeY',y)): pg.fill('#'+i,v)
        pg.wait_for_timeout(30)
        return pg.evaluate("()=>({iso:$('dtHoje').value, av:$('dtHojeAviso').style.display==='none'?'':$('dtHojeAviso').textContent})")
    for ctx in ('A','B'):
        v=pg.evaluate("(c)=>{setCtx(c);var e=$('dataExameCard');return !!(e&&e.offsetParent!==null);}",ctx)
        ok(v,('cartão da data do exame invisível no contexto',ctx))
    pg.evaluate("()=>setCtx('A')")
    ok(pg.evaluate("()=>$('dtHoje').type==='hidden' && $('dtHojeD').type==='number'"),('campos da data não são dia/mês/ano numéricos',))
    for d,m,y,iso,aviso in (('5','10','2026','2026-10-05',''),('29','2','2024','2024-02-29',''),('29','2','2026','','Data inválida'),
                            ('31','4','2026','','Data inválida'),('5','10','26','','4 dígitos'),('','10','2026','','Informe dia, mês e ano'),
                            ('5','10','2099','2099-10-05','futuro')):
        r=digita(d,m,y)
        ok(r['iso']==iso,('ISO da data do exame',d,m,y,r['iso']))
        ok((aviso in r['av']) if aviso else r['av']=='',('aviso da data',d,m,y,r['av'][:60]))
    r=pg.evaluate("()=>{setDataExameISO('2026-03-07');return [$('dtHojeD').value,$('dtHojeM').value,$('dtHojeY').value,dataExtenso('2026-03-07')];}")
    ok(r[:3]==['07','03','2026'],('setDataExameISO não preenche os três campos',r))
    ok(r[3]=='07/03/2026',('data exibida fora de dd/mm/aaaa',r[3]))
    grupo('8 Data do exame (R14.29–R14.31)',C[0],F)

# ------------------------------------------------------------------ 9 rótulo de percentil (R14.32)
def g_rotulo(pg):
    """Contrato: o rótulo exibido nunca contradiz a classe. Classe abaixo de um corte nunca
    mostra número >= corte; acima nunca mostra <= corte; '<'/'>' sempre seguidos de U+202F."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    qs=[c+k/1000.0 for c in (1,3,10,90,97,99) for k in range(-600,601,3)]+[0.2,0.5,50.0,99.6]
    R=pg.evaluate("(qs)=>qs.map(function(q){return rotPfeQ(q).p})",qs)
    for q,p in zip(qs,R):
        if p[0] in '<>':
            ok(p[1]==' ',('sem espaço fino depois de < ou >',q,p))
            c=float(p[2:].lstrip('p'))
            ok((q<c) if p[0]=='<' else (q>c),('lado exibido errado',q,p))
            continue
        x=float(p[1:].replace(',','.'))
        for c in (3,10,90,97):
            if q<c: ok(x<c,('número exibido cruza o corte por baixo',q,p,c))
            if q>c: ok(x>c,('número exibido cruza o corte por cima',q,p,c))
    # na tela: peso com q entre 9,95 e 10 aparece como "< p10" e o texto não some (innerHTML)
    import statistics
    mu=0.578+0.332*32-0.00354*32*32
    w=next(w for w in range(1000,3000) if 9.95<statistics.NormalDist().cdf((math.log(w)-mu)/0.12)*100<10)
    r=pg.evaluate("""(w)=>{$('bRst').click();$('sem').value=32;$('dias').value=0;IGSRC='mao';setModo('dir');$('pDir').value=String(w);run();
       return {q:ST.pfe?ST.pfe.q:null, tela:$('pRes').innerText, laudo:$('ldT').textContent};}""",w)
    ok(r['q'] is not None and r['q']<10,('peso de teste não ficou abaixo de p10',w,r['q']))
    ok('< p10' in r['tela'],('cartão do peso não mostra < p10',w,r['tela'][:120]))
    ok('(< p10)' in r['laudo'],('laudo não mostra (< p10)',w,r['laudo'][:200]))
    grupo('9 Rótulo de percentil nunca contradiz a classe (R14.32)',C[0],F)

# ------------------------------------------------------------------ 10 R14.33
JS_SET="""([g,d,fields])=>{$('bRst').click(); if(g===null){$('sem').value='';$('dias').value='';} else {$('sem').value=g;$('dias').value=d;} IGSRC='mao';
 for(var k in fields){$(k).value=fields[k];} run();
 return {E:JSON.parse(JSON.stringify(ST.estr||{})), psv:ST.psv?JSON.parse(JSON.stringify(ST.psv)):null,
  atr:($('eAtrRes')||{textContent:''}).textContent, colo:($('eColoRes')||{textContent:''}).textContent,
  psvR:($('psvRes')||{textContent:''}).textContent, chk:($('chk')||{textContent:''}).textContent,
  ld:($('ldT')||{textContent:''}).textContent, dif:document.body.innerText.indexOf('Comprimento cervical reduzido')>=0};}"""
def g_r33(pg):
    F=[]; C=[0]; nm=''
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    S=lambda g,d,f: pg.evaluate(JS_SET,[g,d,f])
    # --- átrio
    for cm,exp,sev in (('0.85','ok',None),('0.90','ok',None),('0.95','ok',None),('0.99','ok',None),('1.00','alt','leve'),('1.29','alt','leve'),('1.30','alt','moderada'),('1.50','alt','moderada'),('1.51','grave','grave')):
        r=S(22,0,{'eAtr':cm})
        ok(r['E'].get('atr')==exp,(nm,'atr estado',cm,r['E'].get('atr')))
        if sev: ok(r['E'].get('atrSev')==sev,(nm,'atr sev',cm,r['E'].get('atrSev')))
        ok('3–4 semanas' not in r['atr'] and 'limite superior' not in r['atr'],(nm,'atr texto antigo',cm))
        ok('limite superior' not in r['ld'],(nm,'atr laudo antigo',cm))
        if exp=='ok' and cm>='0.90': ok('perto do limite: confirme a medida' in r['atr'] and 'Normal' in r['atr'],(nm,'atr texto novo',cm,r['atr'][:80]))
        if exp!='ok': ok('ventriculomegalia' in r['ld'],(nm,'atr laudo vm',cm))
    # --- colo
    for g,d,cm,exp,lbl in ((20,0,'1.00','curto','Colo curto'),(20,0,'1.50','curto','Colo curto'),(20,0,'1.60','curto','Colo curto'),(20,0,'2.50','curto','Colo curto'),
                          (20,0,'2.60','lim','Limítrofe'),(20,0,'3.00','lim','Limítrofe'),(20,0,'3.10','ok','Adequado'),
                          (23,6,'2.00','curto','Colo curto'),(24,0,'2.00','red','Comprimento cervical reduzido'),(28,0,'1.00','red','Comprimento cervical reduzido'),
                          (28,0,'2.50','red','Comprimento cervical reduzido'),(28,0,'2.60','ok','Adequado'),(28,0,'3.00','ok','Adequado'),(None,None,'2.00','red','Comprimento cervical reduzido')):
        r=S(g,d,{'eColo':cm})
        ok(r['E'].get('colo')==exp,(nm,'colo estado',g,d,cm,r['E'].get('colo')))
        ok(lbl in r['colo'],(nm,'colo rótulo',g,d,cm,r['colo'][:90]))
        ok('muito curto' not in r['colo'].lower() and 'muito curto' not in r['ld'],(nm,'colo muito curto ainda aparece',g,cm))
        if exp=='red':
            if g is not None: ok('comprimento cervical reduzido' in r['ld'],(nm,'colo laudo red',g,cm))
            ok(('Sem IG' in r['colo'])==(g is None),(nm,'colo texto sem IG',g,cm))
            ok(('sinal da lama' in r['colo'])==(float(cm)<=1.5),(nm,'colo checar lama',g,cm))
        if exp=='curto': ok('colo curto' in r['ld'],(nm,'colo laudo curto',g,cm)); ok(('sinal da lama' in r['colo'])==(float(cm)<=1.5),(nm,'colo lama janela',cm))
    # --- PSV
    med=lambda g: pg.evaluate("(g)=>medPSV(g)",g)
    for g,mom,expflag,need,forbid in ((36,1.0,'ok',['não exclui anemia'],['transfusão']),(35,1.0,'ok',['não exclui anemia'],[]),(34,1.0,'ok',[],['não exclui anemia']),
                                     (36,1.6,'alto',['transfusão intrauterina'],['não exclui anemia']),(36,1.35,'lim',['transfusão intrauterina'],['não exclui anemia']),(30,1.6,'alto',[],['transfusão intrauterina','não exclui anemia'])):
        v=round(mom*med(g),1)
        r=S(g,0,{'psv':str(v)})
        ok(r['psv'] and r['psv'].get('flag')==expflag,(nm,'psv flag',g,mom,r['psv']))
        for s in need: ok(s in r['chk'],(nm,'psv aviso falta',g,mom,s))
        for s in forbid: ok(s not in r['chk'],(nm,'psv aviso indevido',g,mom,s))
        if expflag=='lim': ok('faixa de atenção do app; o corte diagnóstico é 1,5 MoM' in r['psvR'],(nm,'psv lim nota'))
    r=S(41,0,{'psv':'60'})
    ok(r['psv'] and r['psv'].get('flag')=='fora-faixa' and 'O MoM é calculado de 15+0 a 40+6 semanas' in r['psvR'],(nm,'psv fora-faixa texto',r['psvR'][:120]))
    # --- aviso Hadlock (peso baixo)
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=32;$('dias').value=0;IGSRC='mao';setModo('dir');$('pDir').value='1450';run();return {q:ST.pfe?ST.pfe.q:null,chk:$('chk').textContent};}""")
    ok(r['q'] is not None and r['q']<20,(nm,'hadlock q',r['q']))
    ok('Adu-Bredu' in r['chk'] and '5,1%' in r['chk'] and 'das pacientes' in r['chk'] and 'p16' not in r['chk'] and 'C0-A' in r['chk'],(nm,'hadlock aviso',r['chk'][:200]))
    # --- referências, versão, textos estáticos
    t=pg.evaluate("()=>({ref:$('refOv').innerText, ver:$('verFt').textContent, html:document.documentElement.outerHTML})")
    for s in ('Hadlock et al., AJOG 1985;151:333-337','Adu-Bredu','Table S1','NHS England','Salomon et al., UOG 2019;53:715-723','validação diagnóstica entre 15 e 36 semanas','Maisonneuve','10.61622/0100-7254536202507','Malinger','SMFM Consult Series #45','Colo uterino','Coutinho'):
        ok(s in t['ref'],(nm,'ref falta',s))
    ok('Protocolo nº 43' not in t['ref'],(nm,'ref nº43 ainda'))
    ok('apoiado na ISUOG 2019' in t['ref'].replace('\xa0',' '),(nm,'21 dias ISUOG'))
    grupo('10 Átrio, colo, PSV, Hadlock, referências (R14.33)',C[0],F)

# ------------------------------------------------------------------ 11 R14.34
R1="""([s,d,on,tr,dur])=>{$('bRst').click();$('sem').value=s;$('dias').value=d;IGSRC='mao';run();
 $('rON').value=on; $('rTR').value=tr; $('rTRdur').value=dur; run();
 var L=($('ldT')||{textContent:''}).textContent;
 return {on:ST.on, tr:ST.tr, onR:$('rONRes').textContent, trR:$('rTRRes').textContent, ldON:/osso nasal ausente/i.test(L), ldTR:/regurgitação tricúspide presente/i.test(L), ldConc:/marcadores ultrassonográficos alterados/i.test(L)};}"""
R2="""([s,d,on,pfn])=>{$('bRst').click();$('sem').value=s;$('dias').value=d;IGSRC='mao';$('eON').value=on;$('ePFN').value=pfn;run();
 var L=($('ldT')||{textContent:''}).textContent;
 return {on:ST.estr.on, card:$('eONRes').textContent, ld:/osso nasal/i.test(L)};}"""
def g_r34(pg):
    F=[]; C=[0]; nm=''
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    # E1
    for s,d,dentro in ((8,0,False),(9,3,False),(10,0,False),(10,6,False),(11,0,True),(12,0,True),(13,6,True)):
        r=pg.evaluate(R1,[s,d,'aus','70','maior'])
        if dentro:
            ok(r['on'] and r['on']['flag']=='alt',(nm,'E1 on dentro',s,d,r['on']))
            ok(r['tr'] and r['tr']['flag']=='alt',(nm,'E1 tr dentro',s,d,r['tr']))
            ok(r['ldON'] and r['ldTR'] and r['ldConc'],(nm,'E1 laudo dentro',s,d))
        else:
            ok(r['on'] is None and r['tr'] is None,(nm,'E1 estado fora',s,d,r['on'],r['tr']))
            ok('Fora da janela' in r['onR'] and 'Fora da janela' in r['trR'],(nm,'E1 cartão fora',s,d))
            ok(not r['ldON'] and not r['ldTR'] and not r['ldConc'],(nm,'E1 laudo fora',s,d))
        r=pg.evaluate(R1,[s,d,'pres','40','menor'])
        if dentro: ok(r['on'] and r['on']['flag']=='ok' and r['tr'] and r['tr']['flag']=='ok',(nm,'E1 normais dentro',s,d))
        else: ok(r['on'] is None and r['tr'] is None,(nm,'E1 normais fora',s,d))
    # E2
    for s,d,on,pfn,exp in ((17,0,'0.38','',None),(19,6,'0.38','',None),(20,0,'0.38','','alt'),(22,0,'0.38','','alt'),(24,6,'0.38','','alt'),(25,0,'0.38','',None),(30,0,'0.38','',None),
                           (22,0,'0.50','','ok'),(22,0,'0.50','0.45','alt'),(17,0,'0.50','0.45',None),(20,0,'0.45','','ok')):
        r=pg.evaluate(R2,[s,d,on,pfn])
        ok(r['on']==exp,(nm,'E2 estado',s,d,on,pfn,r['on']))
        if exp is None: ok('Fora da janela' in r['card'] and not r['ld'],(nm,'E2 fora texto/laudo',s,d,r['card'][:60]))
        if exp=='alt': ok(r['ld'],(nm,'E2 laudo alt',s,d))
    # D1/D2
    t=pg.evaluate("()=>({ref:$('refOv').innerText, ver:$('verFt').textContent})")
    for s in ('O app não sugere intervalos de seguimento','o app não automatiza a vigilância','Ultrassonografia morfológica do segundo trimestre (Protocolo de Obstetrícia nº 43, 2025; antes nº 78, 2018)','classificados só entre 11+0 e 13+6'):
        ok(s in t['ref'],(nm,'ref',s))
    ok('Protocolo 78 (Femina, 2025)' not in t['ref'],(nm,'ref 78 ainda'))
    r=pg.evaluate("()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';$('mbv').value='5';$('ila').value='12';run();return document.body.textContent}")
    ok('Ultrassonografia obstétrica do 3º trimestre (2025), Tabela 1' in r,(nm,'líquido citação'))
    grupo('11 Janelas de IG dos marcadores (R14.34)',C[0],F)

# ------------------------------------------------------------------ 12 R14.35
num=lambda s: float(s.replace('<','').replace('\u202f','').replace(',','.').strip())
def g_r35(pg):
    F=[]; C=[0]; nm=''
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    # PSV: todos os valores de 0,1 cm/s cujo MoM fica a < 0,01 de 1,3 ou 1,5, em 4 IGs
    cases=pg.evaluate("""()=>{var o=[];[16,25,30,38].forEach(function(g){var md=medPSV(g);for(var v10=100;v10<=1300;v10++){var m=v10/10/md;
       if(Math.abs(m-1.5)<0.01||Math.abs(m-1.3)<0.01) o.push([g,v10/10]);}});return o;}""")
    for g,v in cases:
        r=pg.evaluate("""([g,v])=>{$('bRst').click();$('sem').value=g;$('dias').value=0;IGSRC='mao';$('psv').value=v.toFixed(1);run();
          var L=$('ldT').textContent, m=L.match(/PSV da ACM: [\\d,]+ cm\\/s \\(([\\d,]+) MoM\\)/);
          return {f:ST.psv.flag, mom:ST.psv.mom, out:$('psvV').textContent.replace(' MoM',''), ld:m?m[1]:null};}""",[g,v])
        x=num(r['out']); f=r['f']
        good=(f=='alto' and x>=1.5) or (f=='lim' and 1.3<=x<1.5) or (f=='ok' and x<1.3)
        ok(good,(nm,'PSV exibido x classe',g,v,r))
        if r['ld']: ok(r['ld']==r['out'],(nm,'PSV laudo≠cartão',g,v,r))
    ok(len(cases)>50,(nm,'PSV poucos casos',len(cases)))
    # CPR: colisões com p5 e com 1,0
    cc=pg.evaluate("""()=>{var o=[];for(var g=20;g<=40;g+=4){var pc=ciobanuCPRref(gaDiasCiobanu(g));
       for(var ai=50;ai<=300;ai+=1)for(var ui=50;ui<=300;ui+=1){var c=(ai/100)/(ui/100);
        if((n2(c)===n2(pc[0])&&c!==pc[0])||(n2(c)==='1,00'&&c<1)) {o.push([g,ai/100,ui/100]); if(o.length%7) {} }}} return o.filter(function(_,i){return i%25===0;}).slice(0,60);}""")
    for g,a,u in cc:
        r=pg.evaluate("""([g,a,u])=>{$('bRst').click();$('sem').value=g;$('dias').value=0;IGSRC='mao';$('acmip').value=a.toFixed(2);$('auip').value=u.toFixed(2);run();
          var t=$('cprRes').textContent, m=t.match(/p5 nesta IG \\(Ciobanu 2019\\/FMF\\) = ([\\d,]+)/);
          var L=$('ldT').textContent, l=L.match(/Relação cerebroplacentária: ([\\d,]+)/);
          if(!ST.cpr) return null;
          return {v:ST.cpr.v, below:ST.cpr.baixoP5, out:$('cprV').textContent, p5:m?m[1]:null, ld:l?l[1]:null};}""",[g,a,u])
        if r is None: continue
        x=num(r['out'])
        if r['p5']: ok((x<num(r['p5']))==r['below'] or (not r['below'] and x==num(r['p5'])),(nm,'CPR valor×p5',g,a,u,r))
        if r['v']<1: ok(x<1,(nm,'CPR <1 exibido como 1',g,a,u,r))
        if r['ld']: ok(r['ld']==r['out'],(nm,'CPR laudo≠cartão',g,a,u,r))
    ok(len(cc)>10,(nm,'CPR poucos casos',len(cc)))
    # AU: valor = p95 arredondado
    for g in range(20,41):
        r=pg.evaluate("""(g)=>{var pc=ciobanuAU(gaDiasCiobanu(g));var v=Math.round(pc[2]*100)/100;
          $('bRst').click();$('sem').value=g;$('dias').value=0;IGSRC='mao';$('auip').value=v.toFixed(2);run();
          var t=$('auRes').textContent, m=t.match(/p95 ([\\d,]+)/); return {v:v,raw:pc[2],f:ST.au?ST.au.flag:null,p95:m?m[1]:null};}""",g)
        if not r['p95']: continue
        s=num(r['p95'])
        if r['v']>r['raw']: ok(s<r['v'],(nm,'AU p95 exibido',g,r))
        elif r['v']<r['raw']: ok(s>r['v'],(nm,'AU p95 exibido <',g,r))
    # Uterinas: média de dois lados perto do p95 interpolado
    for g in (20.43,26.71,33.14):
        r=pg.evaluate("""(g)=>{var p=interp(T_UT,g); var out=[];
          for(var k=-3;k<=3;k++){var m=Math.round(p[2]*200)/200+k*0.005; var d=Math.round(m*100)/100, e=Math.round((2*m-d)*100)/100;
           $('bRst').click();$('sem').value=Math.floor(g);$('dias').value=Math.round((g-Math.floor(g))*7);IGSRC='mao';CURVA_UT='gomez';VIA_UT='ta';$('utD').value=d.toFixed(2);$('utE').value=e.toFixed(2);run();
           var t=$('utRes').textContent, mm=t.match(/p95 ([\\d,]+)/); out.push([ST.ut?ST.ut.v:null, ST.ut?ST.ut.flag:null, mm?mm[1]:null, $('utV').textContent]);}
          return out;}""",g)
        for v,f,p95,shown in r:
            if v is None or p95 is None: continue
            x=num(shown); c=num(p95)
            ok((f=='alto' and x>c) or (f=='ok' and x<=c),(nm,'UT exibido×p95',g,v,f,shown,p95))
    # Colo na conclusão
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=22;$('dias').value=0;IGSRC='mao';setModo('bio');
      $('bDBP').value='5.40';$('bCC').value='19.80';$('bCA').value='17.40';$('bFL').value='3.90';$('eColo').value='2.00';run();
      var a=[$('ldT').textContent,document.body.textContent.indexOf('Peso adequado, achado materno')>=0];
      $('eAtr').value='1.10';run(); return a.concat([$('ldT').textContent]);}""")
    ok('com achado materno: colo curto' in r[0] and 'morfológico' not in r[0].split('CONCLUSÃO')[1],(nm,'colo conclusão só materno',r[0][-260:]))
    ok(r[1],(nm,'título síntese achado materno'))
    ok('com achado morfológico: ventriculomegalia e achado materno: colo curto' in r[2],(nm,'conclusão mista',r[2][-260:]))   # R14.48: singular
    grupo('12 Valor × corte exibidos; colo materno (R14.35)',C[0],F)

# ------------------------------------------------------------------ 13 via das uterinas (R14.36)
def g_via(pg):
    """Exame novo começa em transabdominal; no 1º trimestre, aviso até o primeiro toque na via.
    A compatibilidade curva × via × IG continua decidindo se classifica."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    S="""([g,curva,toque,d,e])=>{$('bRst').click();
      if(g===null){$('sem').value='';$('dias').value='';} else {$('sem').value=g;$('dias').value=0;} IGSRC='mao';
      if(curva&&CURVA_UT!==curva){CURVA_UT=curva;renderCurvaUt();}
      run();
      if(toque){document.querySelector('.viaUtBtn[data-via="'+toque+'"]').click();}
      if(g!==null && g<14){$('rUtD').value=d;$('rUtE').value=e;} else {$('utD').value=d;$('utE').value=e;}
      run();
      var av=[].map.call(document.querySelectorAll('.viaUtAviso'),function(a){return a.style.display==='none'?'':a.textContent;});
      var on=[].map.call(document.querySelectorAll('.viaUtBtn.on'),function(b){return b.dataset.via;});
      var o=(g!==null && g<14)?ST.rut:ST.ut;
      return {via:VIA_UT,padrao:VIA_UT_PADRAO,av:av,on:on,cls:o?o.flag:null,
              res:((g!==null&&g<14)?$('rUtRes'):$('utRes')).textContent,laudo:$('ldT').textContent};}"""
    # 1º trimestre, Gómez, sem toque: aviso visível, Gómez 1º tri é transvaginal → não classifica
    r=pg.evaluate(S,[12,'gomez',None,'1.60','1.80'])
    ok(r['via']=='ta' and r['padrao'] is True,('exame novo não começa em transabdominal pré-selecionada',r['via'],r['padrao']))
    ok(r['on']==['ta','ta'],('botão transabdominal não aparece marcado nos dois cartões',r['on']))
    ok(all('Confirme a via' in a for a in r['av']),('aviso de 1º trimestre ausente',r['av']))
    ok(all('Confirme a via' in a and 'Transabdominal vem marcada' in a for a in r['av']),('aviso não indica a curva compatível com transabdominal',r['av']))
    ok(r['cls'] in ('ok','alto') and 'p5 1,07 · p50 1,73 · p95 2,88 · via transabdominal' in r['res'] and 'incompatível' not in r['res'],('Gómez + transabdominal no 1º tri não usou Cavoretto',r['cls'],r['res'][:80]))   # R15.39
    # toque em transvaginal: aviso some e Gómez classifica
    r=pg.evaluate(S,[12,'gomez','tv','1.60','1.80'])
    ok(r['padrao'] is False and all(a=='' for a in r['av']),('aviso não some depois do toque',r['av']))
    ok(r['cls'] in ('ok','alto'),('transvaginal confirmada no 1º tri não classificou',r['cls']))
    # toque em transabdominal também confirma
    r=pg.evaluate(S,[12,'gomez','ta','1.60','1.80'])
    ok(r['padrao'] is False and all(a=='' for a in r['av']),('toque em transabdominal não confirma',r['av']))
    # Cavoretto no 1º tri: aviso sem a frase de Gómez; classifica (curva transabdominal)
    r=pg.evaluate(S,[12,'cavoretto',None,'1.60','1.80'])
    ok(all('Confirme a via' in a and 'toque na via usada' in a for a in r['av']),('aviso com Cavoretto errado',r['av']))
    ok(r['cls'] in ('ok','alto'),('Cavoretto + transabdominal no 1º tri não classificou',r['cls']))
    # reset volta ao padrão (não herda a via da paciente anterior)
    r=pg.evaluate("()=>{document.querySelector('.viaUtBtn[data-via=\"tv\"]').click();$('bRst').click();return [VIA_UT,VIA_UT_PADRAO];}")
    ok(r==['ta',True],('reset não volta para transabdominal pré-selecionada',r))
    # 2º/3º trimestre sem toque: sem aviso, classifica, laudo cita a via
    r=pg.evaluate(S,[30,'gomez',None,'0.65','0.81'])
    ok(all(a=='' for a in r['av']),('aviso aparece fora do 1º trimestre',r['av']))
    ok(r['cls']=='ok',('2º/3º tri não classificou com a via padrão',r['cls']))
    ok('Artérias uterinas (via transabdominal)' in r['laudo'],('laudo não cita a via',r['laudo'][-200:]))
    # sem IG: aviso segue o contexto (1º tri só no contexto B)
    r=pg.evaluate("()=>{$('bRst').click();$('sem').value='';$('dias').value='';escolheCtx('B');run();var a=[].map.call(document.querySelectorAll('.viaUtAviso'),function(x){return x.style.display==='none'?'':x.textContent;});escolheCtx('A');run();var b=[].map.call(document.querySelectorAll('.viaUtAviso'),function(x){return x.style.display==='none'?'':x.textContent;});return [a,b];}")
    ok(all('Confirme a via' in a for a in r[0]),('sem IG no contexto de 1º tri: aviso ausente',r[0]))
    ok(all(a=='' for a in r[1]),('sem IG no contexto de 2º/3º tri: aviso indevido',r[1]))
    # persistência: o estado salvo guarda a marca; payload sem o campo é tratado como via escolhida
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=12;$('dias').value=0;IGSRC='mao';$('rUtD').value='1.6';run();
       var o=coletaEstado(); var tem=o&&('VIA_UT_PADRAO' in o)&&o.VIA_UT_PADRAO===true;
       var o2=JSON.parse(JSON.stringify(o)); delete o2.VIA_UT_PADRAO; aplicaEstado(o2);
       var a=VIA_UT_PADRAO; aplicaEstado(o); return [tem,a,VIA_UT_PADRAO];}""")
    ok(r[0],('estado salvo sem VIA_UT_PADRAO',r))
    ok(r[1] is False,('payload antigo sem o campo virou via pré-selecionada',r))
    ok(r[2] is True,('recuperação perdeu a marca de via pré-selecionada',r))
    grupo('13 Via das uterinas: transabdominal padrão + aviso no 1º tri (R14.36)',C[0],F)

# ------------------------------------------------------------------ 14 barrinha por lado (R14.36)
def g_lado(pg):
    """Barrinha de consulta sob cada artéria uterina: mesma curva/via/IG do IP médio, cor e
    rótulo no padrão do app, ao vivo, e NUNCA entra em ST, laudo ou classificação."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.evaluate("()=>{$('bRst').click();$('sem').value=30;$('dias').value=5;IGSRC='mao';run();}")
    # ao vivo: digitar só a direita (evento de input real) já desenha a barrinha dela
    digita=lambda i,v: pg.evaluate("([i,v])=>{var e=$(i);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));}",[i,v])
    digita('utD','0.65'); pg.wait_for_timeout(60)
    r=pg.evaluate("()=>({d:$('utDBar').className,e:$('utEBar').className,nota:$('utLadoNota').style.display,lbl:$('utDMk').textContent,ut:ST.ut})")
    ok('on' in r['d'] and 'on' not in r['e'],('barrinha não aparece ao vivo só no lado digitado',r))
    ok(r['nota'] in ('block','inline'),('legenda de consulta ausente',r['nota']))   # R14.37: trecho da legenda única
    ok(r['ut'] is None,('um lado só não pode gerar IP médio',r['ut']))
    digita('utE','0.81'); pg.wait_for_timeout(60)
    # contrato por valor, em volta do p95 de Gómez a 30s5d, e extremos
    vals=[round(0.30+0.01*k,2) for k in range(0,231)]
    R=pg.evaluate("""(vals)=>{var g=getGA(),p=interp(T_UT,g),o=[];
      vals.forEach(function(v){$('utD').value=v.toFixed(2);run();
        o.push({v:v,p95:p[2],cls:$('utDMk').className,lbl:$('utDMk').textContent,on:$('utDBar').className.indexOf('on')>=0,
                st:JSON.stringify(ST.utD),ut:ST.ut?ST.ut.v:null});});
      return o;}""",vals)
    for x in R:
        acima = x['v']>x['p95']+1e-9
        ok(x['on'],('barrinha sumiu',x['v']))
        ok(('alt' in x['cls'])==acima,('cor da barrinha não segue o p95',x['v'],x['p95'],x['cls']))
        l=x['lbl']
        if l[0] in '<>':
            ok(l[1]==' ',('sem espaço fino',x['v'],l))
            c=float(l[2:].lstrip('p'))
            if l[0]=='>': ok(acima or c<95,('rótulo > com valor não acima',x['v'],l))
            if l[0]=='<': ok(not acima,('rótulo < com valor acima do p95',x['v'],l))
        else:
            n=float(l[1:].replace(',','.'))
            ok((n>95)==acima or (n<95 and not acima),('número do rótulo cruza o p95',x['v'],l,x['p95']))
        ok(x['st']=='{"v":%s}'%(('%g'%x['v']) if x['v']!=int(x['v']) else int(x['v'])) or x['st'].startswith('{"v":'),('ST do lado ganhou classificação',x['st']))
        ok(abs(x['ut']-(x['v']+0.81)/2)<1e-9,('IP médio mudou de regra',x['v'],x['ut']))
    # não entra no laudo nem muda a classificação do IP médio
    r=pg.evaluate("""()=>{$('utD').value='1.80';$('utE').value='0.30';run();
       return {dAlt:$('utDMk').className, flag:ST.ut.flag, laudo:$('ldT').textContent};}""")
    ok('alt' in r['dAlt'] and r['flag']=='ok',('lado alto deveria pintar só a barrinha; IP médio normal',r['dAlt'],r['flag']))
    ok('direita' not in r['laudo'].lower().split('artérias uterinas')[-1][:120] if 'Artérias uterinas' in r['laudo'] else True,('laudo cita o lado',r['laudo'][-200:]))
    # sem via, ou curva incompatível: some
    r=pg.evaluate("()=>{VIA_UT=null;run();var a=[$('utDBar').className,$('utLadoNota').style.display];VIA_UT='ta';run();return a;}")
    ok('on' not in r[0] and r[1]=='none',('barrinha aparece sem via',r))
    r=pg.evaluate("()=>{VIA_UT='tv';run();var a=$('utDBar').className;VIA_UT='ta';run();return a;}")
    ok('on' not in r,('barrinha aparece com via incompatível (transvaginal a 30 sem)',r))
    # 1º trimestre: Gómez + transabdominal incompatível → sem barrinha; transvaginal → aparece
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=12;$('dias').value=0;IGSRC='mao';$('rUtD').value='1.6';$('rUtE').value='2.9';run();
       var a=[$('rUtDBar').className,$('rUtEBar').className];
       document.querySelector('.viaUtBtn[data-via="tv"]').click();
       var b=[$('rUtDBar').className,$('rUtEBar').className,$('rUtEMk').className,$('rUtLadoNota').style.display,ST.rut?ST.rut.flag:null];
       return [a,b];}""")
    ok(all('on' in x for x in r[0]),('1º tri transabdominal: barrinha ausente',r[0]))   # R15.39: pela curva de Cavoretto
    ok('on' in r[1][0] and 'on' in r[1][1] and r[1][3]=='block',('1º tri transvaginal: barrinhas ausentes',r[1]))
    ok('alt' in r[1][2],('1º tri: lado acima do p95 sem cor',r[1]))
    # Cavoretto também alimenta a barrinha
    r=pg.evaluate("""()=>{$('bRst').click();CURVA_UT='cavoretto';renderCurvaUt();$('sem').value=30;$('dias').value=0;IGSRC='mao';$('utD').value='0.70';run();
       var a=$('utDBar').className; CURVA_UT='gomez';renderCurvaUt();run(); return a;}""")
    ok('on' in r,('Cavoretto: barrinha ausente',r))
    grupo('14 Barrinha de consulta por artéria uterina (R14.36)',C[0],F)

# ------------------------------------------------------------------ 15 incisura por quadradinho (R14.36)
def g_inc(pg):
    """Marcado = presente; desmarcado com o IP daquele lado medido = ausente; desmarcado sem IP =
    não avaliada. O laudo cita só a presença. Antes de 24 sem a presença é fisiológica."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    S="""([g,d,e,cd,ce])=>{$('bRst').click();$('sem').value=g;$('dias').value=0;IGSRC='mao';
      $('utD').value=d;$('utE').value=e;
      [['incDChk',cd],['incEChk',ce]].forEach(function(p){var c=$(p[0]);if(c.checked!==p[1]){c.checked=p[1];c.dispatchEvent(new Event('change',{bubbles:true}));}});
      run();
      return {v:incValor(),d:incSt('incD'),e:incSt('incE'),res:$('incRes').textContent,
              laudo:$('ldT').textContent,cd:$('incDChk').checked,ce:$('incEChk').checked,
              ut:ST.ut?ST.ut.flag:null};}"""
    casos=[  # g, D, E, chkD, chkE, incValor esperado, frase no laudo (None = nenhuma)
      (30,'0.65','0.81',False,False,'aus',None),
      (30,'0.65','0.81',True,False,'uni','incisura protodiastólica unilateral'),
      (30,'0.65','0.81',False,True,'uni','incisura protodiastólica unilateral'),
      (30,'0.65','0.81',True,True,'bil','incisura protodiastólica bilateral'),
      (30,'0.65','',False,False,'parc',None),
      (30,'','',False,False,'na',None),
      (30,'','',True,False,'parc','incisura protodiastólica à direita; esquerda não avaliada'),
      (30,'0.65','',False,True,'uni','incisura protodiastólica unilateral'),
      (20,'1.10','1.20',True,True,'bil','incisura protodiastólica bilateral'),
    ]
    for g,d,e,cd,ce,exp,frase in casos:
        r=pg.evaluate(S,[g,d,e,cd,ce])
        ok(r['v']==exp,('estado da incisura',g,d,e,cd,ce,r['v'],exp))
        ok(r['cd']==cd and r['ce']==ce,('quadradinho não reflete o estado',cd,ce,r['cd'],r['ce']))
        low=r['laudo'].lower()
        if frase: ok(frase in low,('laudo sem a presença',g,d,e,cd,ce,low[-200:]))
        ok('ausência de incisura' not in low and 'sem incisura' not in low,('laudo cita ausência',g,d,e,cd,ce))
        if exp=='na': ok(r['res'].strip()=='',('cartão de incisura com nada avaliado',r['res'][:60]))
        if exp=='aus': ok('Sem incisura' in r['res'],('cartão não mostra sem incisura',r['res'][:60]))
        if exp=='bil' and g<24: ok('Esperado nesta fase' in r['res'],('antes de 24 sem não diz fisiológica',r['res'][:80]))
        ok(r['ut'] in (None,'ok','alto'),('incisura alterou a classificação do IP médio',r['ut']))
    # a classificação do IP médio não depende da incisura
    a=pg.evaluate(S,[30,'0.65','0.81',False,False])['ut']; b=pg.evaluate(S,[30,'0.65','0.81',True,True])['ut']
    ok(a==b=='ok',('incisura mudou a classificação das uterinas',a,b))
    # persistência e exames antigos: 'aus' explícito salvo antes vira regra do IP; 'pres' volta marcado
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';$('utD').value='0.65';$('utE').value='0.81';
       $('incDChk').checked=true;$('incDChk').dispatchEvent(new Event('change',{bubbles:true}));run();
       var o=coletaEstado(); var o2=JSON.parse(JSON.stringify(o)); o2.sel.incE='aus'; o2.campos.utE='';
       $('bRst').click(); aplicaEstado(o); run(); var a=[$('incDChk').checked,$('incEChk').checked,incValor()];
       $('bRst').click(); aplicaEstado(o2); run(); var b=[$('incDChk').checked,$('incEChk').checked,incValor(),incSt('incE')];
       return [a,b];}""")
    ok(r[0]==[True,False,'uni'],('recuperação perdeu a incisura',r[0]))
    ok(r[1][3]=='na' and r[1][2]=='parc',("'aus' antigo sem IP virou ausência",r[1]))
    # reset limpa os quadradinhos
    r=pg.evaluate("()=>{$('bRst').click();run();return [$('incDChk').checked,$('incEChk').checked,incValor()];}")
    ok(r==[False,False,'na'],('reset não limpa a incisura',r))
    grupo('15 Incisura por quadradinho (R14.36)',C[0],F)

# ------------------------------------------------------------------ 16 R14.37 ergonomia
def g_r37(pg):
    """Ergonomia aprovada em 10/10/2026: Medidas começa pela biometria; abas fixas no rodapé;
    avisos do Laudo dobrados sem perder texto; Copiar laudo | Copiar conclusão; simetria;
    campo em edição não é empurrado. Botões e fontes NÃO mudam (pedido explícito)."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.set_viewport_size({'width':390,'height':664})
    FILL="""()=>{$('bRst').click();$('sem').value=32;$('dias').value=2;IGSRC='mao';setModo('bio');
      $('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='26.40';$('bFL').value='6.10';$('mbv').value='4.2';
      $('auip').value='1.05';$('acmip').value='1.90';$('utD').value='0.70';$('utE').value='0.82';$('diast').value='pres';run();}"""
    TAB="(t)=>{var b=[].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p===t});b.click();window.scrollTo(0,0);}"
    pg.evaluate(FILL)
    # 1. Medidas começa pela biometria; síntese no fim
    r=pg.evaluate("""()=>{var k=[].slice.call($('p1').children).filter(function(x){return x.tagName!=='SCRIPT'});
      var i=function(id){return k.indexOf($(id));}; var c=k.filter(function(x){return x.classList.contains('card')||x.tagName==='DETAILS'});
      return {primeiro:k[0].querySelector('h2')?k[0].querySelector('h2').textContent:k[0].id, s:i('sintRes'),q:i('seqBox'),g:i('guiaBox'),ultimoCard:k.indexOf(c[c.length-1])};}""")
    ok(r['primeiro']=='Peso fetal',('Medidas não começa pelo peso',r))
    ok(r['s']>r['ultimoCard'] and r['q']>r['s'] and r['g']>r['q'],('síntese/sequência/guia fora do fim',r))
    # 2. abas no rodapé; fontes e botões do cabeçalho como estavam
    pg.evaluate(TAB,'p1')
    r=pg.evaluate("""()=>{var t=document.querySelector('.tabs'),cs=getComputedStyle(t),tb=document.querySelector('.tab');
      return {pos:cs.position,bot:Math.round(t.getBoundingClientRect().bottom),ih:innerHeight,fs:getComputedStyle(tb).fontSize,
        sub:getComputedStyle(document.querySelector('.hd-r h1 i')).display,rst:Math.round($('bRst').getBoundingClientRect().height),
        ic:[].map.call(document.querySelectorAll('.hd-b .ic'),function(e){return Math.round(e.getBoundingClientRect().height)})};}""")
    r0=pg.evaluate("()=>({p:getComputedStyle($('topo')).position, dentro:!!$('topo').querySelector('.tabs')})")
    ok(r0['p']=='sticky' and r0['dentro'] and r['pos']=='static',('R15.0: abas presas em cima, com a faixa',r0,r))
    ok(r['fs']=='13px',('fonte da aba mudou',r['fs']))
    ok(r['sub']=='none',('R15.10 (cabeçalho enxuto, opção A do médico): subtítulo escondido',r['sub']))
    ok(r['rst']==28 and all(h==30 for h in r['ic']) ,('tamanho de botão do cabeçalho mudou (R15.10: tema 30 px, toque 44 px pelo ::after)',r))
    r=pg.evaluate("""()=>{$('bCA').focus();var a=getComputedStyle(document.querySelector('.tabs')).display;$('bCA').blur();return a;}""")
    pg.wait_for_timeout(150)
    r2=pg.evaluate("()=>getComputedStyle(document.querySelector('.tabs')).display")
    ok(r!='none' and r2!='none',('R15.0: abas em cima ficam durante a digitação (não empurram o campo)',r,r2))
    # 3. barra de cópia só no Laudo; conclusão = trecho do laudo
    r=pg.evaluate("()=>document.querySelector('.barCopy').getBoundingClientRect().height")
    ok(r==0,('barra de cópia fora do Laudo',r))
    pg.evaluate(TAB,'p3')
    r=pg.evaluate("""()=>{var t=$('ldT').textContent;return {d:getComputedStyle(document.querySelector('.barCopy')).display,
      c:textoConclusao(),fim:t.slice(t.indexOf('CONCLUSÃO')).trim(),a:$('bCpy').textContent,b:$('bCpyC').textContent,
      tabsTop:document.querySelector('.tabs').getBoundingClientRect().top,barBot:document.querySelector('.barCopy').getBoundingClientRect().bottom};}""")
    ok(r['d']=='flex' and r['a']=='Copiar laudo' and r['b']=='Copiar conclusão',('barra de cópia',r))
    ok(r['c'].startswith('CONCLUSÃO') and r['c']==r['fim'],('conclusão copiada difere do laudo',r['c'][:80]))
    ok(abs(pg.evaluate("()=>innerHeight")-r['barBot'])<=1,('R15.0: barra de cópia encosta no rodapé',r))
    r=pg.evaluate("()=>{laudoIndisponivel(['x'],false);var a=[$('bCpy').disabled,$('bCpyC').disabled];run();return a.concat([$('bCpyC').disabled]);}")
    ok(r==[True,True,False],('cópia de conclusão não acompanha laudo indisponível',r))
    # 4. avisos dobrados: nada se perde, nada corta tag, abreviação não é frase
    r=pg.evaluate("""()=>{var o=[];
      var T=['Percentil de peso <b>colado no p10</b> (p10,4). Com margem de ±10% do método, o valor cruza o limiar nos dois sentidos — não trate como corte rígido.',
             'Curto. Fim.','Texto com <b>negrito. Que</b> continua por muitas e muitas palavras para passar de cinquenta letras.',
             'Segundo Roberts AW et al. Isso continua por muitas e muitas palavras para passar de cinquenta letras aqui.'];
      T.forEach(function(m){var p=chkParte(m);o.push(p?[p[0],p[1]]:null);});
      var h={r:'R',d:'D'}; o.push(chkParte(h)); return o;}""")
    ok(r[0] and r[0][0].endswith('(p10,4).') and (r[0][0]+' '+r[0][1])==("Percentil de peso <b>colado no p10</b> (p10,4). Com margem de ±10% do método, o valor cruza o limiar nos dois sentidos — não trate como corte rígido."),('divisão perdeu texto',r[0]))
    ok(r[1] is None,('aviso curto foi dobrado',r[1]))
    ok(r[2] is None or '<b>' not in r[2][0] or '</b>' in r[2][0],('cortou dentro do negrito',r[2]))
    ok(r[3] is None or not r[3][0].endswith('al.'),('cortou em "et al."',r[3]))
    ok(r[4]==['R','D'],('aviso com resumo explícito',r[4]))
    r=pg.evaluate("""()=>{var ls=[].slice.call(document.querySelectorAll('#chk .chk-ln'));
      var had=ls.filter(function(l){return l.textContent.indexOf('Hadlock 1991')>=0})[0]; if(!had) return null;
      var vis0=getComputedStyle(had.querySelector('.pqD')).display; had.querySelector('.pqT').click();
      var vis1=getComputedStyle(had.querySelector('.pqD')).display;
      return {res:had.firstChild.textContent+had.childNodes[1].textContent, d:had.querySelector('.pqD').textContent, v0:vis0, v1:vis1, t:had.querySelector('.pqT').textContent};}""")
    # R14.51: perto do p10 a nota de Hadlock entra no "por quê" do aviso único do percentil
    ok(r and 'perto do p10' in r['res'] and 'Roberts AW' in r['d'] and '5,1%' in r['d'],('aviso de Hadlock sem resumo/detalhe completo',r))
    ok(r and r['v0']=='none' and r['v1']=='block' and r['t']=='menos ‹',('por quê não abre',r))
    # 5. simetria
    pg.evaluate(TAB,'p2')
    r=pg.evaluate("""()=>{var o={};
      o.bar=$('auBar').getBoundingClientRect().top-$('acmBar').getBoundingClientRect().top;
      o.inp=$('auip').getBoundingClientRect().top-$('acmip').getBoundingClientRect().top;
      var pil=[];document.querySelectorAll('.pane .ch').forEach(function(h){var tg=h.querySelector('.tg'),q=h.querySelector('.qbtn');if(!tg)return;
        var p=h.closest('.pane'); var was=p.className; p.className='pane on';
        var r=h.getBoundingClientRect(),a=tg.getBoundingClientRect(); var nx=tg.nextElementSibling;
        var lim=(nx?nx.getBoundingClientRect().left:r.right); pil.push(Math.round(lim-a.right)); p.className=was;});
      o.pil=pil; return o;}""")
    ok(abs(r['bar'])<=1 and abs(r['inp'])<=1,('Doppler fetal desalinhado entre umbilical e cerebral',r))
    ok(all(x<=14 for x in r['pil']),('pílula solta no cabeçalho',r['pil']))
    pg.evaluate(TAB,'p1')
    r=pg.evaluate("""()=>{var o=[];document.querySelectorAll('#p1 details').forEach(function(d){d.open=true});
      document.querySelectorAll('.unit').forEach(function(u){var p=u.closest('.pane'); if(!p) return; var w=p.className; p.className='pane on';
        var i=u.querySelector('input'),s=u.querySelector('.u'); if(i&&s&&i.offsetParent){var a=i.getBoundingClientRect(),b=s.getBoundingClientRect();
        var d=(b.top+b.height/2)-(a.top+a.height/2); if(Math.abs(d)>1.5) o.push(i.id+':'+d.toFixed(1));} p.className=w;});
      var f=$('eFib').getBoundingClientRect().width, t=$('eTib').getBoundingClientRect().width;
      return {u:o,fib:f,tib:t};}""")
    ok(not r['u'],('unidade fora do centro do campo',r['u'][:5]))
    ok(abs(r['fib']-r['tib'])<=1,('Fíbula fora da grade dos ossos',r))
    # 6. campo em edição não é empurrado (o que muda acima dele é compensado)
    pg.evaluate(FILL); pg.evaluate(TAB,'p1')
    def empurra(id,v,inject=False):
        return pg.evaluate("""([id,v,inj])=>{var e=$(id); window.scrollTo(0,0); window.scrollBy(0,e.getBoundingClientRect().top-300);
          var tmp=null; if(inj){tmp=function(){var d=document.createElement('div');d.className='tmpEmp';d.style.height='180px';
            var p=e.closest('.pane'); p.insertBefore(d,p.firstChild);}; e.addEventListener('input',tmp);}
          var y0=e.getBoundingClientRect().top; e.value=v; e.dispatchEvent(new Event('input',{bubbles:true}));
          var d=e.getBoundingClientRect().top-y0; if(tmp){e.removeEventListener('input',tmp);document.querySelectorAll('.tmpEmp').forEach(function(x){x.remove()});}
          return d;}""",[id,v,inject])
    for id,v in (('bDBP','0.3'),('bCC','0.3'),('bFL','0.3'),('bCA','40')):
        d=empurra(id,v); ok(abs(d)<=2,('campo empurrado',id,v,d))
    d=empurra('bCA','26.40',True); ok(abs(d)<=2,('bloco novo acima empurrou o campo',d))
    grupo('16 Ergonomia, simetria e campo parado (R14.37)',C[0],F)

# ------------------------------------------------------------------ 17 R14.38 correções da bateria
def g_r38(pg):
    """Bateria de 10/10/2026: "Próximo pendente" e aviso rápido acima das barras do rodapé;
    "por quê" abre pelo teclado; em 320 px os pares de campos ficam nivelados e nada vaza."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    TAB="(t)=>{var b=[].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p===t});b.click();window.scrollTo(0,0);}"
    FILL="""()=>{$('bRst').click();$('sem').value=32;$('dias').value=2;IGSRC='mao';setModo('bio');
      $('bDBP').value='';$('bCC').value='29.50';$('bCA').value='26.40';$('bFL').value='6.10';$('mbv').value='4.2';
      $('auip').value='1.05';$('acmip').value='1.90';$('utD').value='0.70';$('utE').value='0.82';$('diast').value='pres';run();}"""
    pg.set_viewport_size({'width':390,'height':664}); pg.evaluate(FILL); pg.evaluate(TAB,'p3'); pg.wait_for_timeout(400)
    r=pg.evaluate("""()=>{var b=$('bProx'); if(b.hidden) return {vis:false}; var r=b.getBoundingClientRect();
      var e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2); return {vis:r.height>0, topo:(e===b||b.contains(e)), quem:e&&(e.id||e.className)};}""")
    ok(r.get('vis') and r.get('topo'),('Próximo pendente coberto no Laudo',r))
    pg.evaluate("()=>toast('x')"); pg.wait_for_timeout(300)
    r=pg.evaluate("""()=>{var t=document.querySelector('.toast').getBoundingClientRect();
      return [document.querySelector('.tabs'),document.querySelector('.barCopy'),$('bProx')].map(function(x){var c=x.getBoundingClientRect();
        return c.height>0 && !(t.bottom<=c.top||t.top>=c.bottom||t.right<=c.left||t.left>=c.right);});}""")
    ok(not any(r),('aviso rápido em cima de barra/botão',r))
    pg.evaluate("()=>{$('bDBP').value='8.10';run();}"); pg.wait_for_timeout(80)
    pg.evaluate("()=>{var t=document.querySelector('#chk .pqT'); t.focus();}"); pg.keyboard.press('Enter'); pg.wait_for_timeout(80)
    ok(pg.evaluate("()=>!!document.querySelector('#chk .chk-ln.ab')"),('por quê não abre com Enter',))
    pg.keyboard.press(' '); pg.wait_for_timeout(80)
    ok(pg.evaluate("()=>!document.querySelector('#chk .chk-ln.ab')"),('por quê não fecha com espaço',))
    for w in (320,390):
        pg.set_viewport_size({'width':w,'height':700}); pg.wait_for_timeout(120)
        for t in ('p1','p6','p2','p5','p3','p0','p4'):
            pg.evaluate(TAB,t); pg.wait_for_timeout(80)
            pg.evaluate("(t)=>{document.querySelectorAll('#'+t+' details').forEach(function(d){d.open=true});}",t); pg.wait_for_timeout(80)
            r=pg.evaluate("""()=>{var o=[]; if(document.documentElement.scrollWidth>innerWidth+1) o.push('rolagem horizontal');
              var p=document.querySelector('.pane.on'); p.querySelectorAll('*').forEach(function(e){ if(!e.offsetParent) return; var r=e.getBoundingClientRect();
                if(r.width>0&&(r.right>innerWidth+1||r.left<-1)) o.push('vaza '+(e.id||e.className));});
              p.querySelectorAll('.duo').forEach(function(d){var c=[].filter.call(d.children,function(x){return x.offsetParent&&!x.getAttribute('aria-hidden')}); if(c.length!==2) return;
                var i=c.map(function(x){return x.querySelector('input,select.sel')}); if(i[0]&&i[1]&&Math.abs(i[0].getBoundingClientRect().top-i[1].getBoundingClientRect().top)>1.5) o.push('desnivelado '+i[0].id);});
              return o.slice(0,4);}""")
            ok(not r,(w,t,r))
    pg.set_viewport_size({'width':1024,'height':850})
    grupo('17 Correções da bateria: flutuantes, teclado, 320 px (R14.38)',C[0],F)

# ------------------------------------------------------------------ 18 R14.39 tamanho do bebê + Próximo pendente
def g_r39(pg):
    """Tamanho do bebê (Vintzileos 1984: 6,18 + 0,59 × fêmur em mm) só para a paciente: aparece
    na aba Medidas com fêmur 3,0–9,0 cm, número redondo e faixa ±6%; nunca no laudo, na conclusão
    ou na cópia (o Modo Paciente foi removido na R14.43). "Próximo pendente" visível em todas as abas."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.set_viewport_size({'width':390,'height':664})
    S="""(fl)=>{$('bRst').click();$('sem').value=32;$('dias').value=2;IGSRC='mao';setModo('bio');
      $('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='26.40';$('bFL').value=fl;run();
      var e=$('pTam'), v=$('compPac'); return {on:!e.hidden && $('pCalc').contains(e) && v.textContent==='', t:e.textContent, ld:$('ldT').textContent, conc:textoConclusao(),
        comp:ST.comp, fv:val('bFL'), pfe:!!ST.pfe, semPac:!$('pacOv')&&!$('bPac')};}"""
    for k in range(0,1001):
        fl=round(1.0+k*0.01,2)                     # 1,00 a 11,00 cm
        r=pg.evaluate(S,'%.2f'%fl)
        dentro = 3-1e-9 <= fl <= 9+1e-9 and r['fv'] is not None   # fêmur barrado pela plausibilidade do app não mostra nada
        ok(r['on']==(dentro and r['pfe']),('linha do tamanho: só com fêmur 3–9 cm E peso calculado (R15.9)',fl,r['on'],r['pfe']))
        ok('Vintzileos' not in r['ld'] and 'tamanho do bebê' not in r['ld'].lower() and 'comprimento' not in r['ld'].lower(),('tamanho entrou no laudo',fl))
        ok('tamanho' not in r['conc'].lower(),('tamanho entrou na conclusão',fl))
        if dentro:
            c=6.18+0.59*fl*10
            ok(abs(r['comp']-c)<1e-9,('fórmula',fl,r['comp'],c))
            jr=lambda x: math.floor(x+0.5)          # = Math.round do JavaScript (meio arredonda para cima)
            cj=r['comp']
            if r['pfe']: ok(('≈ %d cm'%jr(cj)) in r['t'] and ('%d–%d cm'%(jr(cj*0.94),jr(cj*1.06))) in r['t'],('texto/faixa',fl,r['t']))
            ok(r['semPac'],('Modo Paciente voltou (removido na R14.43)',fl))
        else:
            ok(r['comp'] is None,('tamanho calculado fora da faixa do fêmur',fl,r['comp']))
    r=pg.evaluate("()=>{setModo('dir');$('pDir').value='1800';run();var a=$('pTam').hidden?'oculto':'on';setModo('bio');return a;}")
    ok('on' not in r,('tamanho aparece no peso informado direto',r))
    # Próximo pendente em todas as abas, por cima de tudo, e leva ao campo
    pg.evaluate("()=>{$('bRst').click();$('sem').value=32;$('dias').value=2;IGSRC='mao';$('bCC').value='29.5';$('bCA').value='26.4';$('bFL').value='6.1';run();}")
    for t in ('p0','p1','p2','p3'):
        pg.evaluate("(t)=>{var b=[].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p===t});b.click();window.scrollTo(0,0);}",t)
        pg.wait_for_timeout(350)
        r=pg.evaluate("""()=>{var b=$('bProx'), r=b.getBoundingClientRect(); if(b.hidden||!r.height) return {vis:false};
          var e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2); return {vis:true,topo:(e===b||b.contains(e)),pai:b.parentNode.tagName,quem:e&&(e.id||e.className),y:Math.round(r.top)};}""")
        ok(r.get('vis') and r.get('topo'),('Próximo pendente ausente/coberto',t,r))
        pg.evaluate("()=>toast('x')"); pg.wait_for_timeout(250)
        r=pg.evaluate("""()=>{var t=document.querySelector('.toast').getBoundingClientRect();
          return [document.querySelector('.tabs'),document.querySelector('.barCopy'),$('bProx')].map(function(x){var c=x.getBoundingClientRect();
            return c.height>0 && !(t.bottom<=c.top||t.top>=c.bottom||t.right<=c.left||t.left>=c.right);});}""")
        ok(not any(r),('aviso rápido em cima de barra/botão',t,r))
    pg.evaluate("()=>$('bProx').click()"); pg.wait_for_timeout(500)
    r=pg.evaluate("()=>[document.activeElement&&document.activeElement.id, document.querySelector('.pane.on').id]")
    ok(r==['bDBP','p1'],('Próximo pendente não leva ao campo que falta',r))
    pg.set_viewport_size({'width':1024,'height':850})
    grupo('18 Tamanho do bebê e Próximo pendente (R14.39)',C[0],F)

# ------------------------------------------------------------------ 19 R14.41 gemelar organizado
def g_r41(pg):
    """Gemelar: feto ativo sempre identificado (cor, etiqueta, faixa do topo), troca por toque em
    qualquer aba, quadro A × B coerente com o que cada feto mostra no próprio cartão; nada disso
    aparece sem gemelar nem entra no laudo."""
    import random
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.set_viewport_size({'width':390,'height':700})
    vis="(id)=>{var e=$(id); return !!(e&&e.offsetParent&&e.getBoundingClientRect().height>0);}"
    # sem gemelar: nada novo aparece
    pg.evaluate("()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';$('bDBP').value='7.6';$('bCC').value='27.5';$('bCA').value='25.4';$('bFL').value='5.7';$('auip').value='1.0';$('acmip').value='1.8';run();}")
    for t,ids in (('p1',['gemCmp','fTagMed','discRes','sfgrRes']),('p2',['segFetoDop','fTagDop'])):
        pg.evaluate("(t)=>{[].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p===t}).click()}",t); pg.wait_for_timeout(60)
        for i in ids: ok(not pg.evaluate(vis,i),('aparece sem gemelar',i))
    r=pg.evaluate("()=>[document.body.classList.contains('gemOn'),document.querySelectorAll('#estPfe .chipF').length,$('estPfe').textContent]")
    ok(r[0]==False and r[1]==0 and 'g' in r[2],('faixa/estado sem gemelar',r))
    # com gemelar: ordem do card e identidade
    pg.evaluate("()=>{var g=$('gemelar'); g.checked=true; g.dispatchEvent(new Event('change',{bubbles:true})); [].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p==='p1'}).click();}")
    r=pg.evaluate("""()=>{var y=function(id){return $(id).getBoundingClientRect().top};
      return {ord:[y('fA'),y('fTagMed'),y('mBio'),y('bDBP')], tag:$('fTagMed').textContent, faixa:getComputedStyle($('bDBP').closest('.card')).boxShadow};}""")
    ok(r['ord']==sorted(r['ord']) and r['ord'][0]>0,('ordem do card do peso',r['ord']))
    r0=pg.evaluate("""()=>{document.querySelector('.tab[data-p="p0"]').click(); var y=function(id){return $(id).getBoundingClientRect().top};
      var o=[y('gemelar'),y('corion')]; document.querySelector('.tab[data-p="p1"]').click(); return o;}""")
    ok(r0[0]>0 and r0[1]>r0[0],('R15.0: gemelar e corionicidade no cartão Gestação',r0))
    ok(r['tag'].strip()=='Medidas do Feto A' and 'inset' in r['faixa'],('identidade do feto A',r))
    random.seed(19)
    LBL=r"""()=>{var t=function(id){var e=$(id); return e?e.textContent.trim():''}; var rows={};
      document.querySelectorAll('#gemCmp tr').forEach(function(tr){var c=tr.children; if(c.length===3) rows[c[0].textContent]=[c[1].textContent,c[2].textContent];});
      return {feto:FETO, rows:rows, pfe:ST.pfe?Math.round(ST.pfe.w)+' g':'—', pq:ST.pfe?rotPfe().p:'—', ca:(ST.ca&&MODO==='bio')?rotCA().p:'—',
        au:/\bon\b/.test($('auBar').className)?(n2(parseFloat($('auip').value))+' · '+t('auMk')):'—', acm:/\bon\b/.test($('acmBar').className)?(n2(parseFloat($('acmip').value))+' · '+t('acmMk')):'—',
        chips:[].map.call(document.querySelectorAll('#estPfe .chipF'),function(x){return x.textContent})};}"""
    for k in range(40):
        g=random.randint(22,37)
        A={'bDBP':'%.2f'%random.uniform(5.5,9.5),'bCC':'%.2f'%random.uniform(20,34),'bCA':'%.2f'%random.uniform(17,36),'bFL':'%.2f'%random.uniform(4,7.5),
           'auip':'%.2f'%random.uniform(0.6,1.9),'acmip':'%.2f'%random.uniform(0.9,2.5)}
        B={'bDBP':'%.2f'%random.uniform(5.5,9.5),'bCC':'%.2f'%random.uniform(20,34),'bCA':'%.2f'%random.uniform(17,36),'bFL':'%.2f'%random.uniform(4,7.5),
           'auip':'%.2f'%random.uniform(0.6,1.9),'acmip':'%.2f'%random.uniform(0.9,2.5)}
        if k%5==0: B['auip']=''; B['acmip']=''
        pg.evaluate("""([g,A,B])=>{$('bRst').click();$('sem').value=g;$('dias').value=3;IGSRC='mao';run();
          var c=$('gemelar'); c.checked=true; c.dispatchEvent(new Event('change',{bubbles:true}));
          [['A',A],['B',B]].forEach(function(p){trocaFeto(p[0]); Object.keys(p[1]).forEach(function(i){$(i).value=p[1][i];}); run();}); trocaFeto('A'); run();}""",[g,A,B])
        a=pg.evaluate(LBL)
        pg.evaluate("()=>document.querySelector('#estPfe .chipF.fB').click()"); pg.wait_for_timeout(20)
        b=pg.evaluate(LBL)
        ok(b['feto']=='B',('toque no chip não trocou',k))
        for cur,col in ((a,0),(b,1)):
            rw=cur['rows']
            ok(rw.get('Peso',['',''])[col]==cur['pfe'],('peso do quadro ≠ cartão',k,cur['feto'],rw.get('Peso'),cur['pfe']))
            ok(rw.get('Percentil',['',''])[col]==cur['pq'],('percentil ≠ cartão',k,cur['feto'],rw.get('Percentil'),cur['pq']))
            ok(rw.get('CA',['',''])[col]==cur['ca'],('CA ≠ cartão',k,cur['feto'],rw.get('CA'),cur['ca']))
            ok(rw.get('Umbilical IP',['',''])[col]==cur['au'],('umbilical ≠ cartão',k,cur['feto'],rw.get('Umbilical IP'),cur['au']))
            ok(rw.get('Cerebral IP',['',''])[col]==cur['acm'],('cerebral ≠ cartão',k,cur['feto'],rw.get('Cerebral IP'),cur['acm']))
        # o quadro mostra o mesmo para cada feto, esteja ele na tela ou guardado
        ok(a['rows']==b['rows'],('quadro muda conforme o feto na tela',k,a['rows'],b['rows']))
        ok(a['chips']==b['chips'],('faixa do topo muda conforme o feto na tela',k,a['chips'],b['chips']))
        ok('Quadro' not in pg.evaluate("()=>$('ldT').textContent"),('quadro no laudo',k))
    # seletor do Doppler troca o feto e a etiqueta acompanha
    pg.evaluate("()=>{[].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p==='p2'}).click(); document.querySelector('#segFetoDop button[data-f=\"A\"]').click();}")
    r=pg.evaluate("()=>[FETO,$('fTagDop').textContent.trim(),document.querySelector('#segFetoDop button.on').getAttribute('data-f'),$('fA').className]")
    ok(r==['A','Doppler do Feto A','A','on'],('seletor do Doppler',r))
    # faixa do topo cabe numa linha em 320 px
    pg.set_viewport_size({'width':320,'height':640}); pg.wait_for_timeout(80); pg.evaluate("()=>run()")
    r=pg.evaluate("()=>{window.scrollTo(0,0); var e=$('estBar'),h=document.querySelector('.hd'); return [e.getBoundingClientRect().top, h.getBoundingClientRect().bottom, e.getBoundingClientRect().height];}")
    ok(r[0]>=r[1]-1 and r[2]<=44,('R15.0: faixa abaixo do título, numa linha',r))
    pg.set_viewport_size({'width':1024,'height':850})
    grupo('19 Gemelar organizado: identidade, troca e quadro A × B (R14.41)',C[0],F)

# ------------------------------------------------------------------ 20 R14.42 placenta
def g_r42(pg):
    """Placenta por exceção: vazio não muda nada; prévia = borda ≤ 2,0 cm ou recobrindo (FEBRASGO 2025);
    < 16 sem sem classificação; 16–27+6 suspeita + reavaliar com 32 sem; ≥ 28 placenta prévia;
    cesárea/acretismo só valem com prévia; vasa prévia; uma linha só no gemelar."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    S=r"""(a)=>{ $('bRst').click(); if(a.g!==null){$('sem').value=a.g[0];$('dias').value=a.g[1];IGSRC='mao';}
      $('bDBP').value='8.1';$('bCC').value='29.5';$('bCA').value='26.4';$('bFL').value='6.1';
      $('plOI').value=(a.d===null?'':a.d); $('plRec').checked=a.rec; $('plVia').value=a.via;
      $('plCes').checked=!!a.ces; $('plAcr').checked=!!a.acr; $('plForma').value=a.forma||''; $('plVel').checked=!!a.vel;
      if(a.gem){ var gg=$('gemelar'); gg.checked=true; gg.dispatchEvent(new Event('change',{bubbles:true})); }
      run();
      var t=$('ldT').textContent, P=ST.estr.plac;
      return {cls:P.cls, prev:P.prev, vazio:P.vazio, box:$('plPrev').style.display, res:$('plRes').textContent, resOn:/\bon\b/.test($('plRes').className),
        ld:t, conc:textoConclusao(), chk:$('chk').textContent, guia:$('guiaBox').textContent};}"""
    GAS=[None,(12,0),(15,6),(16,0),(20,3),(27,6),(28,0),(32,0),(38,2)]
    DS=[None,'0','1.0','2.0','2.01','3.0']
    n=0
    for g in GAS:
        for d in DS:
            for rec in (False,True):
                for via in ('ta','tv'):
                    if d is None and not rec and via=='tv': continue
                    r=pg.evaluate(S,{'g':g,'d':d,'rec':rec,'via':via,'ces':True,'acr':False})
                    n+=1
                    dmm=None if d is None else float(d)*10
                    prev = rec or (dmm is not None and dmm<=20+1e-9)
                    ga=None if g is None else g[0]+g[1]/7
                    exp = (None if not prev and dmm is None else ('longe' if not prev else
                          ('semIG' if ga is None else ('precoce' if ga<16 else ('susp' if ga<28 else 'pp')))))
                    tag=(g,d,rec,via)
                    ok(r['cls']==exp,('classe',tag,r['cls'],exp))
                    ok(r['prev']==prev,('prévia',tag,r['prev']))
                    ok((r['box']!='none')==prev,('campos de via/cesárea',tag,r['box']))
                    vazio = (dmm is None and not rec)
                    ok(r['vazio']==vazio and (r['resOn']==(not vazio)),('vazio',tag,r['vazio'],r['resOn']))
                    if g is not None and g[0]<14: continue   # 1º trimestre: laudo próprio, sem o cartão de placenta
                    if g is None:   # sem IG o app não monta laudo (comportamento anterior) — só a tela importa
                        ok(('Informe a IG' in r['res'])==prev,('sem IG: pede a IG',tag,r['res'][:80])); continue
                    ok(('Placenta:' in r['ld'])==(not vazio),('linha do corpo',tag))
                    ok(('Antecedente de cesárea' in r['ld'])==prev,('cesárea só com prévia',tag))
                    concl=r['conc']
                    if exp=='pp':
                        ok('Placenta prévia,' in concl and 'transvaginal com 32 semanas' not in concl,('conclusão ≥ 28',tag,concl[-160:]))   # R15.3: "tardia (a partir de 32 semanas)" pode aparecer na linha do feto
                    elif exp=='susp':
                        ok('Suspeita de placenta prévia' in concl and 'transvaginal com 32 semanas' in concl,('conclusão 16–27+6',tag,concl[-160:]))
                    else:
                        ok('placenta prévia' not in concl.lower(),('conclusão sem prévia',tag,concl[-160:]))
                    tam = prev and via=='ta' and exp in ('susp','pp')
                    ok(('avaliada por via transabdominal' in r['chk'])==tam,('confira: via transabdominal',tag))
                    ok((('Placenta prévia' in r['guia']) or ('Suspeita de placenta prévia' in r['guia']))==(exp in ('susp','pp')),('o que investigar',tag))
                    if exp in ('susp','pp'): ok('vasa prévia' in r['guia'],('vasa prévia no investigar',tag))
                    if d is not None and not rec and dmm<=20: ok(('sem recobri-lo' in r['ld']),('sem recobrir no laudo',tag))
                    if rec: ok('recobrindo o orifício interno' in r['ld'],('recobre no laudo',tag))
    # acretismo só com prévia; forma e velamentosa
    r=pg.evaluate(S,{'g':(33,0),'d':'1.2','rec':False,'via':'tv','ces':True,'acr':True})
    ok('Sinais ultrassonográficos sugestivos de acretismo' in r['ld'] and 'acretismo' in r['conc'],('acretismo com prévia',r['conc'][-200:]))
    r=pg.evaluate(S,{'g':(33,0),'d':'3.0','rec':False,'via':'tv','ces':True,'acr':True})
    ok('acretismo' not in r['ld'],('acretismo sem prévia entrou',))
    for forma,txt in (('bilob','Placenta bilobada.'),('acess','Lobo placentário acessório')):
        r=pg.evaluate(S,{'g':(30,0),'d':None,'rec':False,'via':'ta','forma':forma})
        ok(txt in r['ld'] and 'vasa prévia' in r['res'] and 'vasa prévia' in r['guia'],('forma',forma))
    r=pg.evaluate(S,{'g':(30,0),'d':None,'rec':False,'via':'ta','vel':True})
    ok('Inserção velamentosa do cordão umbilical.' in r['ld'] and 'Inserção velamentosa' in r['conc'],('velamentosa',r['conc'][-120:]))
    # gemelar: uma vez só
    r=pg.evaluate(S,{'g':(33,0),'d':'1.0','rec':False,'via':'tv','gem':True})
    ok(r['ld'].count('Placenta prévia,')==1 and r['ld'].count('Placenta: ')==1,('gemelar repetiu a placenta',r['ld'].count('Placenta prévia,'),r['ld'].count('Placenta: ')))
    ok('Gestação múltipla' in r['guia'] and 'vasa prévia' in r['guia'],('gemelar sem vasa prévia no investigar',))
    # sem nada preenchido: nada muda
    r=pg.evaluate(S,{'g':(33,0),'d':None,'rec':False,'via':'ta'})
    ok('Placenta' not in r['ld'] and not r['resOn'] and r['box']=='none',('vazio mexeu no laudo',))
    # distância negativa é implausível → ignorada
    r=pg.evaluate(S,{'g':(33,0),'d':'-1','rec':False,'via':'ta'})
    ok('Placenta' not in r['ld'],('distância negativa entrou no laudo',))
    # recuperação mantém a placenta; Limpar zera
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';$('plOI').value='1.1';$('plRec').checked=false;
      document.querySelector('.plViaSeg button[data-via="tv"]').click(); $('plVel').checked=true; run();
      var o=coletaEstado(); $('bRst').click(); var limpo=[$('plOI').value,$('plVia').value,$('plVel').checked];
      aplicaEstado(o); return {limpo:limpo, depois:[$('plOI').value,$('plVia').value,$('plVel').checked,ST.estr.plac.cls]};}""")
    ok(r['limpo']==['','ta',False],('Limpar não zerou a placenta',r['limpo']))
    ok(r['depois']==['1.1','tv',True,'pp'],('recuperação perdeu a placenta',r['depois']))
    grupo('20 Placenta por exceção: prévia, janelas, acretismo, vasa prévia (R14.42)',C[0],F)

# ------------------------------------------------------------------ 21 R14.44 tipo de exame
def g_r44(pg):
    """R14.44 → R15.0: o seletor de tipo de exame saiu. Abas do 2º/3º tri sempre as 5; título vem dos dados (Doppler
    preenchido; praxe → morfológica); a frase do Doppler segue o antigo "Obstétrico": peso adequado sem Doppler não
    cita Doppler, feto pequeno sem Doppler cita "não avaliado"; preencher não apaga nada; 1º tri automático."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    ST_=r"""()=>({abas:[].filter.call(document.querySelectorAll('.tab'),function(t){return !t.hidden}).map(function(t){return t.dataset.p}),
      t1:$('ldT').textContent.split('\n')[0], conc:textoConclusao(), sint:$('sintRes').textContent, est:$('estBar').textContent.replace(/\s+/g,' ').trim(),
      jan:$('morfoJanela').style.display, seq:getComputedStyle($('seqBox')).display})"""
    BASE=r"""(a)=>{$('bRst').click();$('sem').value=a[0];$('dias').value=a[1];IGSRC='mao';setModo('bio');
      $('bDBP').value=a[2][0];$('bCC').value=a[2][1];$('bCA').value=a[2][2];$('bFL').value=a[2][3];$('mbv').value='4.2';run();}"""
    AIG22=['5.30','19.80','17.20','3.90']
    pg.evaluate(BASE,[22,2,AIG22]); r=pg.evaluate(ST_)
    ok(r['abas']==['p0','p1','p6','p2','p3'],('abas do 2º/3º tri',r['abas']))
    ok(r['t1'].startswith('Ultrassonografia obstétrica — '),('título obstétrico',r['t1']))
    ok('Doppler' not in r['conc'] and 'Sugere-se' not in r['conc'],('conclusão do obstétrico normal',r['conc']))
    ok('Doppler fetal não avaliado' not in r['sint'] and r['seq']=='none',('síntese/territórios sem Doppler',r['sint'][:80],r['seq']))
    pg.evaluate("()=>{$('eUme').value='3.40';run();}"); r=pg.evaluate(ST_)
    ok(r['t1'].startswith('Ultrassonografia morfológica do 2º trimestre — ') and r['jan']=='none',('morfológico pela praxe',r['t1'],r['jan']))
    pg.evaluate("()=>{$('sem').value=30;run();}"); r=pg.evaluate(ST_)
    ok(r['t1'].startswith('Ultrassonografia morfológica do 3º trimestre — ') and r['jan']=='none',('morfológico do 3º tri, sem aviso de janela',r['t1'],r['jan']))
    pg.evaluate(BASE,[22,2,AIG22]); pg.evaluate("()=>{$('utD').value='0.9';$('utE').value='1.0';$('eAtr').value='1.2';run();}")
    r=pg.evaluate(ST_)
    ok('com Dopplervelocimetria' in r['t1'] and r['t1'].startswith('Ultrassonografia obstétrica'),('uterinas medidas: com Doppler; átrio não faz morfológico',r['t1']))
    pg.evaluate("()=>{document.querySelector('.tab[data-p=\"p2\"]').click(); document.querySelector('.tab[data-p=\"p6\"]').click(); document.querySelector('.tab[data-p=\"p1\"]').click();}")
    r=pg.evaluate("()=>[$('utD').value,$('utE').value,$('eAtr').value]")
    ok(r==['0.9','1.0','1.2'],('trocar de aba apagou dado',r))
    pg.evaluate(BASE,[30,2,['7.40','27.00','22.00','5.40']]); r=pg.evaluate(ST_)
    ok('Doppler fetal não avaliado' in r['conc'],('feto pequeno perdeu a frase do Doppler',r['conc'][:200]))
    pg.evaluate("()=>{$('bRst').click();$('sem').value=12;$('dias').value=3;IGSRC='mao';run();}"); r=pg.evaluate(ST_)
    ok(r['abas']==['p0','p4','p5','p3'] and 'Obstétrico' not in r['est'],('1º trimestre',r))
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=25;$('dias').value=0;IGSRC='mao';$('eDbo').value='5.0';run();
      var o=coletaEstado(); $('bRst').click(); aplicaEstado(o);
      return [$('ldT').textContent.split('\\n')[0],[].filter.call(document.querySelectorAll('.tab'),function(t){return !t.hidden}).map(function(t){return t.dataset.p})];}""")
    ok(r[0].startswith('Ultrassonografia morfológica do 2º trimestre') and r[1]==['p0','p1','p6','p2','p3'],('recuperação',r))
    grupo('21 Sem tipo de exame: abas, título pelos dados, frase do Doppler (R14.44 → R15.0)',C[0],F)

# ------------------------------------------------------------------ 22 R14.45 → R15.0 faixa do topo
def g_r45(pg):
    """A faixa nunca mostra tipo de exame. R15.0: presa às abas, sempre visível; sem IG diz "IG não definida"; com IG,
    "IG <s d> · origem · trimestre"; o 1º item nunca começa com "·"; peso só no 2º/3º tri."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    EST=r"""()=>{var b=$('estBar'), vis=[].filter.call(b.children,function(x){return getComputedStyle(x).display!=='none'});
      return {txt:b.textContent.replace(/\s+/g,' ').trim(), hidden:b.hidden, n:vis.length, ig:$('estIG').textContent,
        first:vis.length?getComputedStyle(vis[0],'::before').content:'none', hb:b.getBoundingClientRect().height};}"""
    ARM=r"""(a)=>{$('bRst').click(); if(a.ig){$('sem').value=a.ig[0];$('dias').value=a.ig[1];IGSRC='mao';}
      if(a.bio){setModo('bio');$('bDBP').value='5.30';$('bCC').value='19.80';$('bCA').value='17.20';$('bFL').value='3.90';}
      if(a.dop){$('auip').value='1.10';} if(a.morfo){$('eUme').value='3.40';}
      run();}"""
    for dop in (False,True):
        for morfo in (False,True):
            for ig in (None,[22,2],[32,0]):
                for bio in (False,True):
                    pg.evaluate(ARM,{'ig':ig,'bio':bio,'dop':dop,'morfo':morfo}); r=pg.evaluate(EST)
                    tag=(dop,morfo,ig,bio)
                    ok(not any(w in r['txt'] for w in ('Obstétrico','Doppler','Morfológ')),('tipo na faixa',tag,r['txt']))
                    ok(not r['hidden'] and r['n']>=1 and r['hb']>0,('faixa sempre visível',tag,r))
                    ok(r['first'] in ('none','normal'),('ponto solto no 1º item',tag,r))
                    ok(r['ig']==('IG não definida' if ig is None else 'IG %ds %dd · informada · 2º/3º tri'%(ig[0],ig[1])),('IG na faixa',tag,r['ig']))
    pg.evaluate("()=>{$('bRst').click();escolheCtx('B');run();}"); r=pg.evaluate(EST)
    ok(r['txt']=='IG não definida' and not r['hidden'],('1º tri sem IG',r))
    pg.evaluate("()=>{$('bRst').click();$('sem').value=25;$('dias').value=0;IGSRC='mao';$('eUme').value='3.4';run(); var o=coletaEstado(); $('bRst').click(); aplicaEstado(o); run();}")
    r=pg.evaluate(EST)
    ok(r['txt'].startswith('IG 25s 0d') and r['first'] in ('none','normal'),('recuperado',r))
    grupo('22 Faixa do topo: sempre visível, sem tipo de exame (R14.45 → R15.0)',C[0],F)

# ------------------------------------------------------------------ 23 R14.46 gemelar revisado
def g_r46(pg):
    """Gemelar revisado: transfusão feto-fetal (FEBRASGO <2/>8; limítrofe no corte; discordância ≥ 4 cm),
    TAPS (estágios 1/2/3; Delphi = limítrofe), conclusão de cada feto descritiva, início precoce/tardio pela
    corionicidade, Gratacós, falso "incompleto", fetos nomeados, amnionicidade, peso informado × informado,
    datação pelo maior feto, laudo sem frases do aplicativo, simetria A/B e faixa do topo."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    ARM=r"""(c)=>{ $('bRst').click(); $('sem').value=c.sem; $('dias').value=c.dias||0; IGSRC='mao'; run();
      var g=$('gemelar'); g.checked=true; g.dispatchEvent(new Event('change',{bubbles:true}));
      $('corion').value=c.cor; $('corion').dispatchEvent(new Event('change',{bubbles:true}));
      ['A','B'].forEach(function(f){ trocaFeto(f); var d=c[f]; if(d.pDir) setModo('dir'); else setModo('bio');
        if(d.diast==='int') diastIntOpt(true); Object.keys(d).forEach(function(k){$(k).value=d[k];}); run(); });
      trocaFeto(c.fim||'A'); run();
      var ld=$('ldT').textContent, i=ld.indexOf('CONCLUSÃO');
      return {T:ST.gemT, s:ST.sfgr, disc:ST.disc, ld:ld, conc:i>=0?ld.slice(i):'', sint:$('sintRes').innerText};}"""
    N4={'bDBP':'8.20','bCC':'29.50','bCA':'28.00','bFL':'6.20'}
    N22A={'bDBP':'5.30','bCC':'19.80','bCA':'17.20','bFL':'3.90'}; N22B={'bDBP':'5.40','bCC':'20.00','bCA':'17.80','bFL':'4.00'}
    N30={'bDBP':'7.70','bCC':'28.00','bCA':'26.00','bFL':'5.80'}
    def cas(sem,cor,A,B,fim='A'): return pg.evaluate(ARM,{'sem':sem,'cor':cor,'A':A,'B':B,'fim':fim})
    # 1. transfusão feto-fetal
    for (a,b,esp) in (('1.5','9.0','stff'),('1.9','8.1','stff'),('2.0','8.0','stff-lim'),('1.5','8.0','stff-lim'),
                      ('2.0','9.0','stff-lim'),('2.1','7.9','disc-la'),('2.5','6.5','disc-la'),('2.5','6.4',None),('3.0','6.9',None),('9.0','1.5','stff')):
        r=cas(22,'mc',dict(N22A,mbv=a),dict(N22B,mbv=b)); st=(r['T'] or {}).get('la',{}) or {}
        ok(st.get('st')==esp,('STFF',a,b,st,esp))
        if esp=='stff':
            ok('compatível com síndrome de transfusão feto-fetal' in r['conc'] and 'Achado de alta gravidade (critério de transfusão feto-fetal)' in r['conc'],('STFF laudo',a,b))
            ok(st.get('don')==('A' if float(a)<float(b) else 'B'),('doador',a,b,st))
    for cor in ('dc','mcma'):
        r=cas(22,cor,dict(N22A,mbv='1.5'),dict(N22B,mbv='9.0'))
        ok(not ((r['T'] or {}).get('la')),('STFF fora da MC diamniótica',cor,r['T']))
    r=cas(22,'mc',dict(N22A,mbv='1.5',diast='pres'),dict(N22B,mbv='10.5',dv='rev'))
    ok(r['T']['la']['q3']==['B'] and 'estágio III de Quintero' in r['conc'],('Quintero III',r['T']['la']))
    # 2. TAPS — PSV em cm/s escolhida para o MoM desejado em 30+0 (mediana Mari)
    med=pg.evaluate("()=>medPSV(30)")
    for (ma,mb,est,lim) in ((1.6,0.79,1,False),(1.8,0.7,2,False),(1.72,0.85,1,False),(1.45,0.40,0,True),(1.4,0.9,0,False)):
        r=cas(30,'mc',dict(N30,psv='%.4f'%(ma*med)),dict(N30,bCC='28.10',psv='%.4f'%(mb*med)))
        tp=(r['T'] or {}).get('taps')
        ok((tp or {}).get('est',0)==est and bool((tp or {}).get('lim'))==lim,('TAPS',ma,mb,tp))
    r=cas(30,'mc',dict(N30,psv='%.4f'%(1.8*med),auip='1.2',diast='zero'),dict(N30,bCC='28.10',psv='%.4f'%(0.7*med)))
    ok(r['T']['taps']['est3'] and 'estágio 3' in r['conc'],('TAPS 3',r['T']['taps']))
    r=cas(30,'dc',dict(N30,psv='%.4f'%(1.8*med)),dict(N30,bCC='28.10',psv='%.4f'%(0.7*med)))
    ok(r['T'] is None,('TAPS na dicoriônica',r['T']))
    # 3. conclusão de cada feto descritiva; 5. fetos nomeados; 7. sem frases do aplicativo; 8. amnionicidade
    B2={'bDBP':'7.70','bCC':'27.80','bCA':'24.20','bFL':'5.80','auip':'1.45','acmip':'1.50','diast':'pres'}
    r=cas(32,'dc',dict(N4,auip='0.95',acmip='1.90',diast='pres'),B2)
    ok('segundo critérios Delphi/ISUOG' not in r['ld'] and 'Feto B: PFE 1395 g' in r['conc'],('feto descritivo',r['conc'][:300]))
    ok(r['s']['cls']=='sfgr' and r['s']['feto']=='B' and all('um dos fetos' not in x for x in r['s']['crit']),('nomeado',r['s']))
    ok('de início tardio' in r['conc'] and 'dicoriônica e diamniótica' in r['ld'],('início/amnionicidade',r['conc'][:200]))
    ok(not any(w in r['ld'] for w in ('aplicativo','este módulo','transfusor')),('frase do app no laudo',))
    ok(r['conc'].count('discordância de peso')+r['conc'].count('Discordância de peso')==1,('discordância repetida',r['conc']))
    rB=cas(32,'dc',dict(N4,auip='0.95',acmip='1.90',diast='pres'),B2,fim='B')
    ok(rB['ld']==r['ld'],('simetria A/B do laudo',))
    r=cas(32,'mc',{'bDBP':'7.90','bCC':'28.30','bCA':'25.50','bFL':'5.90'},{'bDBP':'7.80','bCC':'28.00','bCA':'25.00','bFL':'5.85'})
    ok(r['s']['cls']=='both-sga-overlap' and 'restrição de crescimento segundo' not in r['ld'],('ambos PIG',r['s']['cls']))
    # 6 + 10. início pela corionicidade e Gratacós
    A26={'bDBP':'6.50','bCC':'24.00','bCA':'21.50','bFL':'4.80','auip':'1.10','diast':'pres'}
    for cor,d,ini,gr in (('mc','int','tardio','III'),('mc','zero','tardio','II'),('mc','pres','tardio','I'),('dc','zero','precoce',None)):
        r=cas(26,cor,A26,{'bDBP':'6.10','bCC':'22.50','bCA':'18.80','bFL':'4.40','auip':'1.90','diast':d})
        ok(r['s']['cls']=='sfgr' and ('início '+ini) in r['conc'],('início',cor,d,r['conc'][:250]))
        ok((('tipo '+gr+' de Gratacós') in r['conc']) if gr else ('Gratacós' not in r['conc']),('Gratacós',cor,d))
    # 4. "incompleto" só quando ainda poderia fechar
    r=cas(22,'mc',dict(N22A),dict(N22B))
    ok(r['s']['cls']=='sem-criterio' and 'incompleta' not in r['ld'],('só a umbilical faltando',r['s']))
    r=cas(30,'mc',dict(N30,auip='1.00',diast='pres'),dict(N30,auip='1.05',diast='pres'))
    ok(r['s']['cls']=='sem-criterio',('pesos iguais, umbilicais normais',r['s']))
    r=cas(30,'mc',{'pDir':'1500'},{'pDir':'1400'})
    ok(r['s']['cls']=='incompleto' and len(r['s']['falta'])==2,('dois em aberto = incompleto',r['s']))
    # 9. dois pesos informados = comparáveis
    ok(r['disc']['formalComparavel'] is True,('dir×dir',r['disc']))
    r=cas(30,'dc',{'pDir':'1500'},dict(N30))
    ok(r['disc']['formalComparavel'] is False,('bio×dir',r['disc']))
    # 11. datação pelo maior feto
    d=pg.evaluate(r"""()=>{ $('bRst').click(); var g=$('gemelar'); g.checked=true; g.dispatchEvent(new Event('change',{bubbles:true}));
      $('corion').value='dc'; run();
      function fill(v){ ['bDBP','bCC','bCA','bFL'].forEach(function(i,k){$(i).value=v[k];}); run(); }
      fill(['7.40','26.80','23.00','5.50']); $('bBioApply').click(); var ig1=sdT(getGA());
      trocaFeto('B'); fill(['8.20','29.50','28.00','6.20']);
      var aviso=$('igbRes').innerText, bt=$('bBioApply').textContent, vis=$('bBioApply').style.display!=='none';
      $('bBioApply').click(); return {ig1:ig1, aviso:aviso, bt:bt, vis:vis, ig2:sdT(getGA()), depois:$('igbRes').innerText};}""")
    ok(d['vis'] and 'feto menor' in d['aviso'] and d['bt']=='Datar pelo feto B (maior CC)' and d['ig2']!=d['ig1'] and d['depois']=='',('datação pelo maior',d))
    # 13. faixa do topo: gemelar sem IG sem "·" solto; faixa vazia some
    f=pg.evaluate(r"""()=>{ $('bRst').click(); var g=$('gemelar'); g.checked=true; g.dispatchEvent(new Event('change',{bubbles:true})); run();
      var b=$('estBar'), vis=[].filter.call(b.children,function(x){return getComputedStyle(x).display!=='none'});
      var r={txt:b.textContent.trim(), first:vis.length?getComputedStyle(vis[0],'::before').content:'none'};
      g.checked=false; g.dispatchEvent(new Event('change',{bubbles:true})); run();
      r.vazia=getComputedStyle(b).display; r.txt2=b.textContent.trim(); return r;}""")
    ok(f['txt']!='' and f['first'] in ('none','normal') and f['vazia']!='none' and f['txt2']=='IG não definida',('faixa (R15.0: sempre visível)',f))
    grupo('23 Gemelar revisado: transfusão feto-fetal, TAPS, conclusão por feto, Gratacós, datação (R14.46)',C[0],F)

# ------------------------------------------------------------------ 24 R14.47 auditoria geral
def g_r47(pg):
    """Auditoria geral: laudo do 1º tri com a IG do exame e CCN em mm; campo em branco fora do laudo (vai ao
    Confira); UTD por exceção; percentil da conclusão = rótulo do corpo; conclusão sem achados repetidos;
    contraste do tema claro; resumo nos cartões recolhidos; textos sem jargão."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    CHK="()=>[].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){return l.textContent})"
    # 1º tri: IG do exame, origem, mm, sem instrução; aviso de redatação com 5 dias ou mais (FEBRASGO nº 63 — R15.12;
    # até a R15.11 era o limiar ACOG e 13+2 × CCN 12+4 = 5 dias não avisava). IG de exame anterior: não sugere redatar (R15.12)
    for sem,dias,src,bcf,redata in ((13,2,'dum','',True),(13,6,'dum','pres',True),(12,4,'mao','pres',False),(10,0,'usant','',False)):
        r=pg.evaluate("""(a)=>{$('bRst').click();$('sem').value=a[0];$('dias').value=a[1];IGSRC=a[2];run();
          $('rCCN').value='6.10';$('rTN').value='0.16';$('semBcf').value=a[3];run();
          return {ld:$('ldT').textContent, ig:sdT(getGA())};}""",[sem,dias,src,bcf])
        chk=' '.join(pg.evaluate(CHK)); l0=r['ld'].split('\n')[0]
        ok(l0.startswith('Ultrassonografia de primeiro trimestre — %d semanas e %d %s'%(sem,dias,'dia' if dias==1 else 'dias')),('IG do exame no laudo',l0))   # R14.48: sem "dia(s)"
        ok(('datada pelo comprimento' not in l0) and (('última menstruação' in l0) if src=='dum' else True),('origem',src,l0))
        ok('preencha' not in r['ld'] and 'CCN de 61,0 mm' in r['ld'] and 'cm.' not in r['ld'].split('\n')[2],('texto do 1º tri',r['ld'][:300]))
        ok(('Atividade cardíaca' in chk)==(bcf==''),('aviso da atividade cardíaca',bcf,chk[:200]))
        ok(('redata-se pelo CCN' in chk)==redata,('aviso de redatação',sem,dias,chk[:300]))
        if src=='usant': ok('exame anterior' in chk and 'não a recalcula' in chk,('exame anterior: aviso sem redatar',chk[:300]))
    # UTD por exceção
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=22;$('dias').value=3;IGSRC='mao';setModo('bio');
      $('bDBP').value='5.30';$('bCC').value='19.80';$('bCA').value='17.20';$('bFL').value='3.90';$('ePel').value='0.6';run();
      return $('ldT').textContent;}""")
    chk=' '.join(pg.evaluate(CHK))
    ok('APRPD de 0,60 cm, na faixa de UTD A1; classificação UTD completa pendente' in r and 'classificada como UTD A1' not in r,('UTD A1 por exceção → pendente (R15.6, N04)',r[:400]))
    ok('considera sem alteração o que ficou em branco' in chk,('UTD no Confira',chk[:300]))
    r=pg.evaluate("()=>{$('ePel').value='0.8';run();return $('ldT').textContent;}")
    ok('UTD A2-3' in r,('A2-3 pela pelve continua',r[:300]))
    # percentil da conclusão = rótulo do corpo; achados uma vez só; diástole em branco fora do laudo
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=32;$('dias').value=2;IGSRC='mao';setModo('bio');
      $('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='26.40';$('bFL').value='6.10';$('mbv').value='4.2';
      $('auip').value='1.30';$('acmip').value='1.50';$('diast').value='pres';run(); return $('ldT').textContent;}""")
    conc=r[r.index('CONCLUSÃO'):]
    ok('(percentil 10,4)' in conc and 'PFE: 1730 g (p10,4)' in r,('percentil da conclusão',conc[:200]))
    ok(conc.count('relação cerebroplacentária abaixo do p5')==1 and 'Ciobanu' not in conc and 'associado a' not in conc and 'alteração placentária: ' in conc,('achados repetidos',conc[:400]))
    r=pg.evaluate("()=>{$('mbv').value='9.5';run();var l=$('ldT').textContent;return l.slice(l.indexOf('CONCLUSÃO'));}")
    ok('associado a polidrâmnio' in r,('polidrâmnio fica como associado',r[:400]))
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';$('auip').value='1.00';$('diast').value='na';run();return $('ldT').textContent;}""")
    chk=' '.join(pg.evaluate(CHK))
    ok('Fluxo diastólico' not in r and 'fluxo diastólico não foi avaliado' in chk,('diástole em branco',r[-200:],chk[:200]))
    # gemelar: "falta avaliar" e "não avaliados" fora do laudo
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';run();
      var g=$('gemelar'); g.checked=true; g.dispatchEvent(new Event('change',{bubbles:true})); $('corion').value='mc'; run();
      setModo('dir'); $('pDir').value='1500'; run(); trocaFeto('B'); setModo('dir'); $('pDir').value='1400'; run(); trocaFeto('A'); run();
      return $('ldT').textContent;}""")
    chk=' '.join(pg.evaluate(CHK))
    ok('falta avaliar' not in r and 'não avaliados' not in r and 'incompleta' not in r,('gemelar sem falta no laudo',r[-400:]))
    ok('Restrição seletiva — falta avaliar' in chk,('gemelar no Confira',chk[:300]))
    # tela: contraste, botão da TN, resumo dos cartões, textos
    t=pg.evaluate("""()=>{$('bRst').click();$('sem').value=32;$('dias').value=2;IGSRC='mao';$('mbv').value='1.5';run();
      var s=document.querySelector('#laBox > summary'); $('laBox').open=false; var r1=$('resLA').textContent, v1=getComputedStyle($('resLA')).display;
      $('laBox').open=true; var v2=getComputedStyle($('resLA')).display; $('laBox').open=false;
      return {ink3:getComputedStyle(document.documentElement).getPropertyValue('--ink3').trim(), tn:$('bCurvaTN').className,
        r1:r1, v1:v1, v2:v2, alt:$('resLA').className, txt:document.body.innerText};}""")
    ok(t['ink3'].lower() in ('#647079',) or t['ink3']=='',('cinza terciário',t['ink3']))
    ok('tgb' in t['tn'],('botão da TN',t['tn']))
    ok(t['r1']=='· MBV 1,5 cm · oligoâmnio' and t['v1']!='none' and t['v2']=='none' and 'alt' in t['alt'],('resumo do líquido',t['r1'],t['v1'],t['v2']))
    ok(not any(w in t['txt'] for w in ('política do app','estatística indeterminada','heurística interna','pulsatility index')),('jargão na tela',))
    d=pg.evaluate("""()=>{$('bRst').click();$('sem').value=22;$('dias').value=0;IGSRC='mao';setModo('bio');
      $('bDBP').value='5.30';$('bCC').value='19.80';$('bCA').value='17.20';$('bFL').value='3.90';run();
      var g=getGA(), gb=igBio(val('bDBP'),val('bCC'),val('bCA'),val('bFL')); var o=sd(gb); $('sem').value=o.s; $('dias').value=o.d; run();
      return $('igRes').innerText+' | '+(document.querySelector('#igRes .s')||{}).textContent;}""")
    ok('0s 0d' not in d,('diferença zero',d[:200]))
    grupo('24 Auditoria geral: 1º tri, campo em branco, UTD, conclusão, contraste, resumos (R14.47)',C[0],F)

# ------------------------------------------------------------------ 25 R14.48 avaliação em 8 etapas
def g_r48(pg):
    """FCF embrionária no laudo; FCF com a atividade em branco = presente; FCF com atividade ausente vai ao Confira;
    "2 dias" e singular/plural no laudo; "Ducto venoso"; CCN fora da faixa; leitura integrada com o termo do laudo;
    rótulos ligados aos campos; área de toque dos botões de curva; referências novas; pq() removida. E ramos raros
    que a suíte não exercitava: velocidade com queda, uterinas do 1º tri acima do p95, viabilidade transabdominal,
    saco pequeno para o embrião, FCF em 6s2d, gemelar com os dois fetos pequenos."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    CHK="()=>[].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){return l.textContent}).join(' ')"
    V1="""(a)=>{$('bRst').click();$('sem').value=a[0];$('dias').value=a[1];IGSRC='mao';run();VIA_VIAB='tv';
      $('rCCN').value=a[2];$('semBcf').value=a[3];$('fcf1').value=a[4];if(a[5])$('rTN').value=a[5];run();
      return {ld:$('ldT').textContent, bcf:$('semBcf').value, badge:$('ldBadge').textContent};}"""
    # FCF com atividade presente
    r=pg.evaluate(V1,[7,0,'1.0','pres','140',''])
    ok('Embrião com CCN de 10,0 mm e atividade cardíaca presente, com frequência de 140 bpm.' in r['ld'],('FCF no laudo',r['ld']))
    ok(r['ld'].startswith('Ultrassonografia obstétrica — 7 semanas e 0 dias.'),('"0 dias"',r['ld'][:80]))
    bPres=r['badge']
    # FCF com a atividade em branco: vira "Presente"
    r=pg.evaluate(V1,[7,0,'1.0','','140','']); chk=pg.evaluate(CHK)
    ok(r['bcf']=='pres' and 'frequência de 140 bpm' in r['ld'] and 'Atividade cardíaca' not in chk,('FCF com atividade em branco',r['bcf'],r['ld'],chk[:200]))
    # FCF com atividade ausente: contradição no Confira, FCF fora do laudo, fora do contador
    r=pg.evaluate(V1,[7,0,'1.0','aus','140','']); chk=pg.evaluate(CHK)
    ok('marcada como ausente' in chk and 'frequência de' not in r['ld'] and r['bcf']=='aus',('FCF com atividade ausente',r['ld'],chk[:300]))
    ok(int(r['badge'] or 0)==int(bPres or 0)-1,('contador sem a FCF fora do laudo',bPres,r['badge']))
    # sem FCF: texto antigo, sem mudança
    r=pg.evaluate(V1,[7,0,'1.0','pres','',''])
    ok('Embrião com atividade cardíaca presente e CCN de 10,0 mm.' in r['ld'],('sem FCF',r['ld']))
    # rastreio 11-14 com FCF e TN
    r=pg.evaluate(V1,[12,4,'6.10','pres','158','0.16'])
    ok('Feto com CCN de 61,0 mm e atividade cardíaca presente, com frequência de 158 bpm.' in r['ld'] and 'Translucência nucal de 1,6 mm' in r['ld'],('FCF no rastreio',r['ld']))
    ok(r['ld'].startswith('Ultrassonografia de primeiro trimestre — 12 semanas e 4 dias'),('"4 dias"',r['ld'][:90]))
    # CCN fora da faixa de cálculo
    r=pg.evaluate(V1,[12,4,'61','','',''])
    ok(r['ld'].startswith('CCN de 61,00 cm fora da faixa de cálculo da referência (0,2 a 12,0 cm)') and 'Preencha' not in r['ld'],('CCN fora da faixa',r['ld']))
    # "1 dia" no laudo do 2º/3º tri; nenhum "dia(s)"
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=30;$('dias').value=1;IGSRC='mao';setModo('bio');
      $('bDBP').value='7.70';$('bCC').value='28.00';$('bCA').value='25.50';$('bFL').value='5.70';run();return $('ldT').textContent;}""")
    ok(r.startswith('Ultrassonografia obstétrica — 30 semanas e 1 dia.') and 'dia(s)' not in r,('"1 dia"',r[:80]))
    # Ducto venoso com maiúscula; singular/plural dos parâmetros em atenção
    B="""$('bRst').click();$('sem').value=32;$('dias').value=2;IGSRC='mao';setModo('bio');
      $('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='28.40';$('bFL').value='6.10';$('auip').value='0.95';$('acmip').value='1.90';$('diast').value='pres';"""
    r=pg.evaluate("()=>{"+B+"$('psv').value='68';$('dvip').value='0.55';run();var l=$('ldT').textContent;return l;}")
    ok('\nDucto venoso: IP 0,55' in r and '\nducto venoso' not in r,('Ducto venoso',r))
    ok('Há parâmetro Doppler fetal limítrofe ou de atenção, descrito acima.' in r,('singular',r[r.find('CONCLUS'):]))
    r=pg.evaluate("()=>{"+B+"$('auip').value='1.22';$('psv').value='68';run();var l=$('ldT').textContent;return l;}")
    ok('Há parâmetros Doppler fetais limítrofes ou de atenção, descritos acima.' in r and '(s)' not in r,('plural',r[r.find('CONCLUS'):]))
    # achados morfológicos: singular e plural
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=22;$('dias').value=3;IGSRC='mao';setModo('bio');
      $('bDBP').value='5.30';$('bCC').value='19.80';$('bCA').value='17.20';$('bFL').value='3.90';$('eAtr').value='1.1';run();
      var a=$('ldT').textContent; $('eCT').value='10.0'; run(); return [a,$('ldT').textContent];}""")
    ok('com achado morfológico: ventriculomegalia.' in r[0],('singular morfológico',r[0][-200:]))
    ok('com achados morfológicos: ' in r[1] and '(s)' not in r[1],('plural morfológico',r[1][-260:]))
    # leitura integrada com o termo do laudo
    t=pg.evaluate("()=>{"+B.replace("'0.95'","'1.30'").replace("'1.90'","'1.50'")+"run();abasTipo();return $('dopBox').innerText;}")
    ok('Sinais de alteração placentária com redistribuição' in t and 'nsuficiência' not in t,('leitura integrada',t[:200]))
    # rótulos ligados; nome acessível; foco ao tocar no nome
    r=pg.evaluate("""()=>{ var sem=[]; ['sem','dias','bDBP','bCA','mbv','auip','acmip','utD','dvip','dv','corion','eColo','eAtr','rTN','rCCN','semBcf','fcf1','ePla','dtHojeM','dtDumY'].forEach(function(i){
        var e=$(i); if(!e||!((e.labels&&e.labels.length)||e.getAttribute('aria-label'))) sem.push(i); });
      var ov=[].find.call(document.querySelectorAll('label'),function(x){return /O que você está vendo/.test(x.textContent)});
      $('bRst').click(); $('sem').value=32; run(); abasTipo();
      [].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p==='p2'&&!x.hidden}).click();
      document.querySelector('label[for=acmip]').click();
      return {sem:sem, ov:ov?ov.htmlFor:'?', foco:document.activeElement.id};}""")
    ok(not r['sem'] and r['ov']=='' and r['foco']=='acmip',('rótulos',r))
    # área de toque dos botões de curva (6 px acima e abaixo do botão ainda é o botão)
    r=pg.evaluate("""()=>{[].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p==='p1'&&!x.hidden}).click();
      var b=$('bCurva'); b.scrollIntoView({block:'center'}); var q=b.getBoundingClientRect(), x=q.left+q.width/2;
      var e1=document.elementFromPoint(x,q.top-6), e2=document.elementFromPoint(x,q.bottom+6);
      return [!!(e1&&e1.closest('.tgb')===b), !!(e2&&e2.closest('.tgb')===b)];}""")
    ok(r==[True,True],('área de toque',r))
    # referências novas, pq() removida, versão
    r=pg.evaluate("()=>({ref:$('refOv').innerHTML, pq:typeof pq, v:APP_VERSAO})")
    for k in ('Committee Opinion 700','Papageorghiou','Gemelar — transfusão feto-fetal','Gemelar — TAPS','Gemelar — início e tipo','Placenta e orifício interno','<i>Pediatr Radiol</i> 2022;52:740-751'):
        ok(k in r['ref'],('referência',k))
    ok(r['pq']=='undefined',('pq removida',r['pq']))   # versão conferida no grupo da versão atual
    # ---- ramos raros
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=32;$('dias').value=0;IGSRC='mao';setModo('bio');
      $('bDBP').value='7.60';$('bCC').value='28.00';$('bCA').value='25.00';$('bFL').value='5.80';run();
      $('dtHojeD').value='11';$('dtHojeM').value='10';$('dtHojeY').value='2026';
      $('vPeso').value='1500';$('vD').value='13';$('vM').value='09';$('vY').value='2026';
      ['dtHojeD','vPeso','vD','vM','vY'].forEach(function(i){$(i).dispatchEvent(new Event('input',{bubbles:true}));});run();
      return {dias:ST.vel&&ST.vel.dias, dq:ST.vel&&ST.vel.dq, ld:$('ldT').textContent};}""")
    ok(r['dias']==28 and r['dq']<-50 and 'queda do percentil de peso de p96 para' in r['ld'] and 'desaceleração do crescimento fetal' in r['ld'],('velocidade',r))
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=12;$('dias').value=4;IGSRC='mao';run();VIA_UT='tv';
      $('rCCN').value='6.10';$('semBcf').value='pres';$('rUtD').value='2.6';$('rUtE').value='2.8';run();return {f:ST.rut&&ST.rut.flag, ld:$('ldT').textContent};}""")
    ok(r['f']=='alto' and 'acima do percentil 95 para a idade gestacional (Gómez 2008)' in r['ld'] and 'O achado isolado não determina risco individual' in r['ld'],('uterinas do 1º tri',r))
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=7;$('dias').value=0;IGSRC='mao';run();VIA_VIAB='ta';$('rCCN').value='1.0';$('semBcf').value='aus';run();
      return {c:ST.tri1&&ST.tri1.cls, ld:$('ldT').textContent};}""")
    ok(r['c']=='suspeito' and 'abaixo do critério transabdominal (15 mm), não permitindo diagnóstico definitivo' in r['ld'],('viabilidade transabdominal',r))
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=7;$('dias').value=0;IGSRC='mao';run();VIA_VIAB='tv';$('rCCN').value='1.0';$('semBcf').value='pres';
      setSacRelEnabled(true);$('dmsg').value='1.3';run();return {f:ST.rel&&ST.rel.flag, t:$('relRes').innerText};}""")
    ok(r['f']=='peq' and 'Repetir em 7 a 10 dias' in r['t'],('saco pequeno',r))
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=6;$('dias').value=2;IGSRC='mao';run();$('rCCN').value='0.5';$('semBcf').value='pres';$('fcf1').value='105';run();
      return {p:ST.fcf1&&ST.fcf1.prog, t:$('fcf1Res').innerText, ld:$('ldT').textContent};}""")
    ok(r['p'] is None and 'Com 6s2d o limite prognóstico não é aplicado' in r['t'] and 'frequência de 105 bpm' in r['ld'],('FCF em 6s2d',r))
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';run();
      var g=$('gemelar'); g.checked=true; g.dispatchEvent(new Event('change',{bubbles:true})); $('corion').value=''; run();
      setModo('dir'); $('pDir').value='1050'; run(); trocaFeto('B'); setModo('dir'); $('pDir').value='1000'; run(); trocaFeto('A'); run();
      return {c:ST.sfgr&&ST.sfgr.cls, ld:$('ldT').textContent};}""")
    ok(r['c']=='both-sga-overlap' and 'Ambos os fetos com PFE abaixo do percentil 10' in r['ld'] and 'a classificação final depende de revisão clínica' in r['ld'],('gemelar com os dois pequenos',r['c'],r['ld'][-400:]))
    grupo('25 Avaliação em 8 etapas: FCF no laudo, plural, rótulos, toque, referências + ramos raros (R14.48)',C[0],F)

# ------------------------------------------------------------------ 26 R14.49 auditoria externa
def g_r49(pg):
    """Queda longitudinal no percentil bruto (sem o corte de exibição p0,4–p99,4) e com "≥ 2 quartis" (FEBRASGO nº 90,
    2026), 21 dias mantidos; CPR sem o corte de 1,3 (só < p5 é atenção; < 1,0 acima do p5 é alerta só na tela; sem
    referência = não classificável); Hadlock acima de 40 semanas como extensão (Confira); referências de RCF."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    CHK="()=>[].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){return l.textContent}).join(' ')"
    mu=lambda g:0.578+0.332*g-0.00354*g*g
    pr=lambda w,g:100*Phi((math.log(w)-mu(g))/0.12)
    VEL="""(a)=>{$('bRst').click();$('sem').value=a[0];$('dias').value=0;IGSRC='mao';setModo('dir');$('pDir').value=String(a[1]);
      if(a[4]){CURVA='ig21';}run();
      $('dtHojeD').value='11';$('dtHojeM').value='10';$('dtHojeY').value='2026';
      var d=new Date(2026,9,11-a[3]); $('vPeso').value=String(a[2]);$('vD').value=String(d.getDate());$('vM').value=String(d.getMonth()+1);$('vY').value=String(d.getFullYear());
      ['dtHojeD','vPeso','vD','vM','vY','pDir'].forEach(function(i){$(i).dispatchEvent(new Event('input',{bubbles:true}));});run();
      return {v:ST.vel, t:$('vRes').textContent, rawN:pctAtivoRaw(a[1],a[0]), rawP:pctAtivoRaw(a[2],a[0]-a[3]/7)};}"""
    # caso da auditoria: 32+0 2758 g (p99,80) → 36+0 2810 g (p49,59), 28 dias
    r=pg.evaluate(VEL,[36,2810,2758,28,False]); dq=pr(2810,36)-pr(2758,32)
    ok(abs(r['v']['dq']-dq)<1e-9 and r['v']['delphi'] is True and r['v']['qPrev']==99.4 and abs(r['v']['qPrevRaw']-pr(2758,32))<1e-9,('queda no bruto',dq,r['v']))
    # cauda inferior: o atual abaixo de p0,4 entra bruto na conta
    wPrev=round(math.exp(mu(32)+0.12*0.0),0); wNow=round(math.exp(mu(36)+0.12*(-2.9)),0)
    r=pg.evaluate(VEL,[36,int(wNow),int(wPrev),28,False]); dq=pr(wNow,36)-pr(wPrev,32)
    ok(r['v']['qNow']==0.4 and r['v']['qNowRaw']<0.4 and abs(r['v']['dq']-dq)<1e-9,('cauda inferior',dq,r['v']))
    # INTERGROWTH: mesma regra (bruto)
    r=pg.evaluate(VEL,[36,2810,2700,28,True])
    ok(r['v']['qPrevRaw']>99.4 and abs(r['v']['dq']-(r['rawN']-r['rawP']))<1e-12,('INTERGROWTH bruto',r['v']))
    # operador ≥ 50 e os 21 dias: fronteira exata (percentil bruto substituído só neste teste)
    B="""(a)=>{var o=window.pctAtivoRaw; window.pctAtivoRaw=function(w,g){return g>=a[1]-0.01?a[2]:a[3];};
      try{ $('bRst').click();$('sem').value=a[1];$('dias').value=0;IGSRC='mao';setModo('dir');$('pDir').value='2500';run();
      $('dtHojeD').value='11';$('dtHojeM').value='10';$('dtHojeY').value='2026';
      var d=new Date(2026,9,11-a[0]); $('vPeso').value='2400';$('vD').value=String(d.getDate());$('vM').value=String(d.getMonth()+1);$('vY').value=String(d.getFullYear());
      ['dtHojeD','vPeso','vD','vM','vY'].forEach(function(i){$(i).dispatchEvent(new Event('input',{bubbles:true}));});run();
      return {d:ST.vel.delphi, dq:ST.vel.dq, t:$('vRes').textContent}; } finally { window.pctAtivoRaw=o; run(); } }"""
    for dias,qn,qp,esp in ((21,25,75,True),(21,25.01,75,False),(20,10,75,False),(28,24.99,75,True)):
        r=pg.evaluate(B,[dias,36,qn,qp])
        ok(r['d']==esp,('operador/intervalo',dias,qn,qp,r))
        if esp: ok('Redução de 2 quartis ou mais' in r['t'] and 'Queda de 50 percentis ou mais em' in r['t'],('texto do critério',r['t'][:300]))
        if dias<21 and qp-qn>=50: ok('Intervalo insuficiente' in r['t'],('menos de 21 dias',r['t'][:200]))
    # CPR
    CP="""(a)=>{$('bRst').click();$('sem').value=a[0];$('dias').value=0;IGSRC='mao';setModo('dir');$('pDir').value=String(Math.round(medP(a[0])));
      $('auip').value=a[1];$('acmip').value=a[2];$('diast').value='pres';run();var l=$('ldT').textContent;var sd=statusDopplerFetal();
      return {f:ST.cpr.flag,ref:ST.cpr.temRef,au:ST.au&&ST.au.flag,acm:ST.acm&&ST.acm.flag,at:sd.atencao,n:sd.nAtencao,nc:sd.naoClassificaveis,cls:$('cprRes').className,card:$('cprRes').innerText,ld:l};}"""
    r=pg.evaluate(CP,[20,'1.25','1.50'])   # CPR 1,20 com p5 ≈ 0,846
    ok(r['f']=='ok' and not r['at'] and 'atenção' not in r['ld'] and 'sem alterações' in r['ld'] and 'p5 0,85' in r['card'],('CPR 1,20 em 20 sem',r))
    r=pg.evaluate(CP,[24,'1.25','1.55'])   # CPR 1,24 com p5 ≈ 1,094
    ok(r['f']=='ok' and not r['at'] and 'atenção' not in r['ld'],('CPR 1,24 em 24 sem',r['f'],r['ld'][-200:]))
    r=pg.evaluate(CP,[20,'1.40','1.26'])   # CPR 0,90: abaixo de 1,0, acima do p5
    ok(r['f']=='inv-abs' and 'wr' in r['cls'] and not r['at'] and 'atenção' not in r['ld'],('CPR < 1,0 acima do p5',r))
    r=pg.evaluate(CP,[30,'1.20','1.40'])   # CPR abaixo do p5
    ok(r['f']=='inv' and r['at'] and 'abaixo do p5' in r['ld'],('CPR < p5',r['f'],r['ld'][-250:]))
    r=pg.evaluate(CP,[18,'1.25','1.50'])   # sem referência (Ciobanu começa em 20+0)
    ok(r['f']=='semref' and not r['ref'] and 'CPR' in r['nc'] and 'Sem referência aplicável' in r['card'],('CPR sem referência',r))
    # Hadlock acima de 40 semanas: aviso de extensão no Confira
    H="""(a)=>{$('bRst').click();$('sem').value=a[0];$('dias').value=a[1];IGSRC='mao';setModo('dir');$('pDir').value='3500';if(a[2])CURVA='ig21';run();return 1;}"""
    for sem,dias,ig21,esp in ((40,3,False,'Hadlock 1991 (tabela original de 10 a 40 semanas'),(41,0,False,'Hadlock 1991'),(40,3,True,'INTERGROWTH-21st'),(40,0,False,None),(39,6,False,None)):
        pg.evaluate(H,[sem,dias,ig21]); chk=pg.evaluate(CHK)
        ok((esp is None and 'extensão' not in chk) or (esp is not None and 'extensão' in chk and esp in chk),('Hadlock > 40 sem',sem,dias,ig21,chk[:300]))
    # textos e referências
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=34;$('dias').value=0;IGSRC='mao';setModo('bio');
      $('bDBP').value='8.40';$('bCC').value='30.50';$('bCA').value='28.00';$('bFL').value='6.40';$('auip').value='0.90';$('acmip').value='1.80';$('diast').value='pres';run();
      return {s:$('sintRes').innerText, ref:$('refOv').innerHTML, v:APP_VERSAO};}""")
    ok('Protocolo nº 90, 2026' in r['s'] and 'Tabela 2' in r['s'],('leitura FEBRASGO',r['s'][:400]))
    for k in ('Protocolo de Obstetrícia nº 90','Queda de 2 quartis','sem o corte de exibição','O antigo corte de 1,3 saiu','tabela original de 10 a 40 semanas','substitui o protocolo de RCF de 2018'):
        ok(k in r['ref'],('referência',k))
    ok('Martinelli' not in r['ref'],('referência antiga',))   # versão conferida no grupo da versão atual
    grupo('26 Auditoria externa: queda no bruto e ≥ 50, CPR sem 1,3, Hadlock > 40 sem, FEBRASGO nº 90 (R14.49)',C[0],F)

# ------------------------------------------------------------------ 27 R14.50 apresentação (plano UX/UI mobile)
def g_r50(pg):
    """Só apresentação: Confira com cor própria (não o vermelho de alterado); laudo em fonte proporcional; normal
    compacto sem fundo; letra mínima das etiquetas; barrinhas das uterinas mais finas que a da média; incisura em
    linha; cabeçalho mais baixo; todas as listas de opções com 16 px ou mais."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.set_viewport_size({'width':390,'height':844})
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=32;$('dias').value=2;IGSRC='dum';setModo('bio');
      $('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='26.40';$('bFL').value='6.10';$('auip').value='0.95';$('acmip').value='1.90';
      $('utD').value='0.70';$('utE').value='0.82';VIA_UT='ta';$('incDChk').checked=true;$('diast').value='pres';run();abasTipo();
      var cs=function(e,ps){return getComputedStyle(e,ps||null)}, chk=document.querySelector('#chk .chk-i'), bad=cs(document.documentElement).getPropertyValue('--bad').trim();
      [].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p==='p2'&&!x.hidden}).click();
      var mini=$('utDBar').querySelector('.bt').getBoundingClientRect().height, med=$('utBar').querySelector('.bt').getBoundingClientRect().height;
      var sels=[].filter.call(document.querySelectorAll('select.sel,select.selI'),function(e){return e.style.display!=='none';}).map(function(e){return [e.id,parseFloat(cs(e).fontSize)];});
      var tg=[].filter.call(document.querySelectorAll('.tg'),function(e){return e.offsetParent;}).map(function(e){return parseFloat(cs(e).fontSize);});
      var auOk=$('auRes'); 
      return {chkBorder:chk?cs(chk).borderLeftColor:null, badRgb:bad, chkGlyph:chk?cs(chk.querySelector('.chk-t'),'::before').content:null, miniCls:$('utDBar').className,
        ldFont:cs($('ldT')).fontFamily, mini:mini, med:med, sels:sels, tg:tg, gaLbl:parseFloat(cs(document.querySelector('.ga label')).fontSize),
        auCls:auOk.className, auBg:cs(auOk).backgroundColor, inc:cs($('incRes'),'::before').content, incBg:cs($('incRes')).backgroundColor,
        hd:Math.round(document.querySelector('.hd').getBoundingClientRect().height), v:APP_VERSAO};}""")
    def rgb(hx): hx=hx.lstrip('#'); return 'rgb(%d, %d, %d)'%tuple(int(hx[i:i+2],16) for i in (0,2,4))
    ok(r['chkBorder'] and r['chkBorder']!=rgb(r['badRgb']) and '?' in (r['chkGlyph'] or ''),('Confira com cor própria',r['chkBorder'],r['badRgb'],r['chkGlyph']))
    ok('mono' not in r['ldFont'].lower() and 'menlo' not in r['ldFont'].lower(),('laudo proporcional',r['ldFont']))
    ok(r['mini']<r['med'] and r['mini']<=4.5 and 'barMini' in r['miniCls'] and 'on' in r['miniCls'].split(),('barrinhas das uterinas',r['mini'],r['med'],r['miniCls']))
    ok(all(f>=16 for _,f in r['sels']) and len(r['sels'])>=15,('listas ≥ 16 px',[x for x in r['sels'] if x[1]<16],len(r['sels'])))
    ok(all(f>=10.5 for f in r['tg']) and r['gaLbl']>=10.5,('letra mínima',r['tg'],r['gaLbl']))
    ok('ok' in r['auCls'] and r['auBg'] in ('rgba(0, 0, 0, 0)','transparent'),('normal compacto',r['auCls'],r['auBg']))
    ok('Incisura' in (r['inc'] or '') and r['incBg'] in ('rgba(0, 0, 0, 0)','transparent'),('incisura em linha',r['inc'],r['incBg']))
    ok(r['hd']<=220,('cabeçalho mais baixo (era 241 px)',r['hd']))
    ok(r['v'] not in ('R14.47','R14.48','R14.49'),('versão anterior à R14.50',r['v']))   # versão exata conferida no grupo da versão atual
    # tema escuro: Confira continua distinto do vermelho
    r=pg.evaluate("""()=>{document.documentElement.setAttribute('data-tema','escuro'); var cs=getComputedStyle(document.documentElement);
      var o={conf:cs.getPropertyValue('--conf').trim(), bad:cs.getPropertyValue('--bad').trim()}; document.documentElement.removeAttribute('data-tema'); return o;}""")
    ok(r['conf'] and r['conf']!=r['bad'],('tema escuro',r))
    pg.set_viewport_size({'width':1024,'height':850})
    grupo('27 Apresentação: Confira, laudo, normal compacto, letra, uterinas, cabeçalho, listas (R14.50)',C[0],F)

# ------------------------------------------------------------------ 28 R14.51 avisos do peso e Confira tocável
def g_r51(pg):
    """Um problema, uma mensagem: perto do p10 um aviso só (margem, equação × tabela, < 1000 g no "por quê"); peso
    < 1000 g sem aviso solto no Confira (linha no cartão do peso); nota de Hadlock só com a curva de Hadlock; itens
    do Confira só texto (os atalhos da R14.51 saíram na R14.56)."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.set_viewport_size({'width':390,'height':844})
    CHK="()=>[].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){return {t:l.textContent,go:l.getAttribute('data-go')};})"
    B="$('bRst').click();$('sem').value=%d;$('dias').value=%d;IGSRC='mao';setModo('bio');$('bDBP').value='%s';$('bCC').value='%s';$('bCA').value='%s';$('bFL').value='%s';"
    def caso(js): pg.evaluate("()=>{"+js+"run();}"); return pg.evaluate(CHK)
    r=caso(B%(32,2,'8.10','29.50','26.40','6.10')+"$('auip').value='1.30';$('acmip').value='1.50';$('diast').value='pres';")
    pfe=[x for x in r if 'p10' in x['t'] or 'Hadlock' in x['t']]
    ok(len(pfe)==1 and 'perto do p10' in pfe[0]['t'] and 'Roberts AW' in pfe[0]['t'] and 'colado' not in pfe[0]['t'],('aviso único perto do p10',[x['t'][:80] for x in r]))
    r=caso(B%(24,0,'5.80','21.50','18.20','4.20'))
    pfe=[x for x in r if 'perto do p10' in x['t']]
    ok(len(pfe)==1 and '1000 g' in pfe[0]['t'] and not any(x['t'].startswith('Peso estimado abaixo de 1000') for x in r),('< 1000 g dentro do aviso perto do p10',[x['t'][:90] for x in r]))
    r=caso(B%(22,0,'5.30','19.80','17.20','3.90'))
    card=pg.evaluate("()=>$('pRes').textContent")
    ok(not any('1000 g' in x['t'] for x in r) and '1000 g' not in card and '1.000 g' not in card,('< 1000 g só no cartão',[x['t'][:80] for x in r],card[-160:]))
    r=caso(B%(32,2,'8.10','29.50','26.40','6.10')+"CURVA='ig21';")
    ok(not any('Hadlock 1991' in x['t'] for x in r),('nota de Hadlock com INTERGROWTH',[x['t'][:80] for x in r]))
    # nota de Hadlock fora da janela do p10 continua sozinha (p < 6)
    r=caso("$('bRst').click();$('sem').value=32;$('dias').value=0;IGSRC='mao';setModo('dir');$('pDir').value=String(Math.round(Math.exp(hadlockMuLn(32)-0.12*2.0)));")
    ok(any(x['t'].startswith('Este app usa a equação de Hadlock 1991') for x in r),('nota de Hadlock abaixo do p6',[x['t'][:80] for x in r]))
    # R14.56: atalhos retirados — os avisos continuam (diástole, uterina de um lado), sem seta e sem navegar
    r=caso(B%(30,0,'7.70','28.00','25.50','5.70')+"$('auip').value='0.95';$('acmip').value='9.9';$('utD').value='0.8';")
    t=' '.join(x['t'] for x in r)
    ok('fluxo diastólico não foi avaliado' in t and 'Só um lado da uterina' in t and not any(x['go'] for x in r) and '›' not in t.replace('por quê ›',''),('Confira sem atalhos',[x['t'][:70] for x in r]))
    r=pg.evaluate("""()=>{[].find.call(document.querySelectorAll('.tab'),function(x){return x.dataset.p==='p3'&&!x.hidden}).click();
      var l=[].find.call(document.querySelectorAll('#chk .chk-ln'),function(x){return x.querySelector('.pqT')}); l.click(); var a0=document.querySelector('.pane.on').id;
      l.querySelector('.pqT').click(); return {aba:a0, ab:l.classList.contains('ab'), nav:typeof irParaAlvo};}""")
    ok(r['aba']=='p3' and r['ab'] and r['nav']=='undefined',('toque no item não navega; por quê abre',r))
    r=pg.evaluate("()=>APP_VERSAO"); ok(r not in ('R14.48','R14.49','R14.50'),('versão anterior à R14.51',r))
    pg.set_viewport_size({'width':1024,'height':850})
    grupo('28 Avisos do peso num item só, < 1000 g no cartão (R14.51; Confira sem atalhos desde a R14.56)',C[0],F)

# ------------------------------------------------------------------ 29 R14.52 auditoria setorial final
def g_r52(pg):
    """R14.52 tratava da seta do Confira para a umbilical. Desde a R14.56 o Confira não tem atalhos: o aviso "peso abaixo
    do p10 sem Doppler" continua em todo tipo de exame, sem seta e sem navegação."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.set_viewport_size({'width':390,'height':844})
    for tipo in ('obst','morfo','dop'):
        r=pg.evaluate("""(t)=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';setModo('dir');$('pDir').value='1100';run();abasTipo();
          var it=[].find.call(document.querySelectorAll('#chk .chk-ln'),function(l){return l.textContent.indexOf('sem Doppler')>=0});
          return {tem:!!it, go:!!(it&&(it.getAttribute('data-go')||it.querySelector('.chkSeta')||it.getAttribute('role')==='link'))};}""",tipo)
        ok(r['tem'] and not r['go'],('aviso sem Doppler, sem atalho',tipo,r))
    pg.set_viewport_size({'width':1024,'height':850})
    grupo('29 Aviso do peso < p10 sem Doppler em todo tipo de exame, sem atalho (R14.52 → R14.56)',C[0],F)

# ------------------------------------------------------------------ 30 R14.53 auditoria independente da R14.52
def g_r53(pg):
    """Título da trajetória com 1 casa TRUNCADA: o número exibido nunca cruza os cortes 10/15/20/50 (antes, 49,97
    aparecia como "Queda de 50"); decisão no bruto, ≥ 50 e 21 dias sem mudança. Confira inteiro em violeta
    (divisórias e negrito). Cinza terciário do tema escuro ≥ 4,5:1 em todos os fundos. Comentário antigo superado."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    lbl=lambda dq:('%.1f'%(math.floor(abs(dq)*10)/10)).replace('.',',')
    # 1) formatador: vizinhança de cada corte em passos de 1 ulp, 1e-12…0,1 e 2 000 valores aleatórios
    r=pg.evaluate("""()=>{var f=new Float64Array(1), u=new BigInt64Array(f.buffer);
      function viz(x,k){f[0]=x;u[0]+=BigInt(k);return f[0];}
      var vals=[], cuts=[10,15,20,50];
      cuts.forEach(function(c){ for(var k=-60;k<=60;k++) vals.push(viz(c,k));
        [1e-12,1e-9,1e-6,1e-3,0.01,0.04,0.05,0.06,0.09,0.0999999,0.1].forEach(function(e){vals.push(c-e,c+e);}); });
      var s=12345; function rnd(){s=(s*16807)%2147483647; return s/2147483647;}
      for(var i=0;i<2000;i++) vals.push(rnd()*100);
      var bad=[], n=0;
      vals.forEach(function(x){ [x,-x].forEach(function(y){ var t=ptsTrunc(y), d=parseFloat(t.replace(',','.')), a=Math.abs(y);
        n++; if(!/^\\d+,\\d$/.test(t)) bad.push(['formato',y,t]);
        n++; if(d>a+1e-12 || a-d>=0.1+1e-9) bad.push(['truncagem',y,t]);
        cuts.forEach(function(c){ n++; if((d>=c)!==(a>=c)) bad.push(['cruza o corte',c,y,t]); }); }); });
      return {n:n,bad:bad.slice(0,5),nb:bad.length};}""")
    C[0]+=r['n']-1; ok(r['nb']==0,('formatador',r['nb'],r['bad']))
    # 2) casos da auditoria, pelo motor real (Hadlock, 32+0 → 36+0, 28 dias)
    mu=lambda g:0.578+0.332*g-0.00354*g*g
    pr=lambda w,g:100*Phi((math.log(w)-mu(g))/0.12)
    VEL="""(a)=>{$('bRst').click();$('sem').value=a[0];$('dias').value=0;IGSRC='mao';setModo('dir');$('pDir').value=String(a[1]);run();
      $('dtHojeD').value='11';$('dtHojeM').value='10';$('dtHojeY').value='2026';
      var d=new Date(2026,9,11-a[3]); $('vPeso').value=String(a[2]);$('vD').value=String(d.getDate());$('vM').value=String(d.getMonth()+1);$('vY').value=String(d.getFullYear());
      ['dtHojeD','vPeso','vD','vM','vY','pDir'].forEach(function(i){$(i).dispatchEvent(new Event('input',{bubbles:true}));});run();
      return {v:ST.vel, t:$('vRes').querySelector('.t').textContent, s:($('vRes').querySelector('.s')||{}).textContent||''};}"""
    for w,cls in ((2810,'2q'),(2812,'imp'),(2813,'imp'),(2814,'imp'),(2815,'imp')):
        r=pg.evaluate(VEL,[36,w,2758,28]); dq=pr(w,36)-pr(2758,32)
        ok(abs(r['v']['dq']-dq)<1e-9 and r['t']=='Queda de %s percentis'%lbl(r['v']['dq']),('título',w,dq,r['t']))
        ok(r['v']['delphi']==(cls=='2q') and (('Redução de 2 quartis ou mais' in r['s'])==(cls=='2q')) and (('Desaceleração importante' in r['s'])==(cls=='imp')),('classe',w,r['v']['delphi'],r['s']))
    ok(pg.evaluate(VEL,[36,2812,2758,28])['t']=='Queda de 49,9 percentis',('49,968 → 49,9',))
    ok(pg.evaluate(VEL,[36,2810,2758,28])['t']=='Queda de 50,2 percentis',('50,205 → 50,2',))
    # varredura: 2760–2950 g (acima do peso anterior); número do título ≥ corte ⇔ ramo do motor
    r=pg.evaluate("""()=>{var out=[];for(var w=2760;w<=2950;w++){$('pDir').value=String(w);$('pDir').dispatchEvent(new Event('input',{bubbles:true}));run();
      out.push([w,ST.vel.dq,ST.vel.delphi,ST.vel.flag,$('vRes').querySelector('.t').textContent]);} return out;}""")
    for w,dq,de,fl,t in r:
        m=t.replace('Queda de ','').replace('Subiu ','').replace(' percentis','')
        try: x=float(m.replace(',','.'))
        except ValueError: x=None
        ok((x is None and -10<dq<15) or (x is not None and (x>=50)==(dq<=-50) and (x>=20)==(dq<=-20) and (t==('Queda de ' if dq<0 else 'Subiu ')+lbl(dq)+' percentis')),('varredura',w,dq,t))
        ok(de==(dq<=-50),('delphi na varredura',w,dq,de))
    # 3) fronteiras exatas com o percentil bruto substituído só neste teste (20 e 21 dias)
    B="""(a)=>{var o=window.pctAtivoRaw; window.pctAtivoRaw=function(w,g){return g>=a[1]-0.01?a[2]:a[3];};
      try{ $('bRst').click();$('sem').value=a[1];$('dias').value=0;IGSRC='mao';setModo('dir');$('pDir').value='2500';run();
      $('dtHojeD').value='11';$('dtHojeM').value='10';$('dtHojeY').value='2026';
      var d=new Date(2026,9,11-a[0]); $('vPeso').value='2400';$('vD').value=String(d.getDate());$('vM').value=String(d.getMonth()+1);$('vY').value=String(d.getFullYear());
      ['dtHojeD','vPeso','vD','vM','vY'].forEach(function(i){$(i).dispatchEvent(new Event('input',{bubbles:true}));});run();
      return {d:ST.vel.delphi, dq:ST.vel.dq, f:ST.vel.flag, t:$('vRes').querySelector('.t').textContent, s:($('vRes').querySelector('.s')||{}).textContent||''}; } finally { window.pctAtivoRaw=o; run(); } }"""
    for qd in (49.49,49.50,49.96,49.99,50.00,50.01,50.2,19.99,20.0,20.01,9.99,10.0,10.01):
        for dias in (20,21):
            qp=75.0; qn=qp-qd; dq=qn-qp
            r=pg.evaluate(B,[dias,36,qn,qp])
            ok(abs(r['dq']-dq)<1e-12 and r['d']==(dq<=-50 and dias>=21),('decisão na fronteira',qd,dias,r))
            if dq<=-10: ok(r['t']=='Queda de %s percentis'%lbl(dq),('título na fronteira',qd,dias,r['t']))
            else: ok(r['t']=='Trajetória mantida',('abaixo de 10',qd,dias,r['t']))
            esp=('Redução de 2 quartis ou mais' if dias>=21 else 'Intervalo insuficiente') if dq<=-50 else ('Desaceleração importante' if dq<=-20 else ('Trajetória em desaceleração' if dq<=-10 else 'Crescimento proporcional'))
            ok(esp in r['s'],('subtítulo na fronteira',qd,dias,r['s']))
    for qd,esp in ((14.99,'Trajetória mantida'),(15.0,'Subiu 15,0 percentis'),(15.04,'Subiu 15,0 percentis')):
        r=pg.evaluate(B,[28,36,40+qd,40.0]); ok(r['t']==esp,('subida',qd,r['t']))
    # 4) Confira inteiro em violeta (claro e escuro); vermelho continua no cartão alterado
    CF="""(tema)=>{ if(tema) document.documentElement.setAttribute('data-tema',tema); else document.documentElement.removeAttribute('data-tema');
      $('bRst').click();$('sem').value=24;$('dias').value=0;IGSRC='mao';setModo('bio');
      $('bDBP').value='5.90';$('bCC').value='21.80';$('bCA').value='18.60';$('bFL').value='4.20';$('auip').value='1.10';$('utD').value='0.9';VIA_UT='ta';run();
      var pr=document.createElement('i'); pr.style.color='var(--conf)'; pr.style.borderTopColor='var(--confln)'; pr.style.borderTopStyle='solid'; document.body.appendChild(pr);
      var cs=getComputedStyle(pr), conf=cs.color, confln=cs.borderTopColor; pr.remove();
      var ln=[].slice.call(document.querySelectorAll('#chk .chk-ln')), bs=[].slice.call(document.querySelectorAll('#chk .chk-ln b'));
      var r={n:ln.length, nb:bs.length, conf:conf, confln:confln,
        bord:ln.slice(1).map(function(e){return getComputedStyle(e).borderTopColor}), cor:bs.map(function(e){return getComputedStyle(e).color})};
      document.documentElement.removeAttribute('data-tema'); return r;}"""
    for tema in (None,'escuro'):
        r=pg.evaluate(CF,tema)
        ok(r['n']>=2 and r['nb']>=1,('cenário do Confira sem itens suficientes',tema,r['n'],r['nb']))
        ok(all(x==r['confln'] for x in r['bord']),('divisória do Confira',tema,r['bord'],r['confln']))
        ok(all(x==r['conf'] for x in r['cor']),('negrito do Confira',tema,r['cor'],r['conf']))
    # 5) cinza terciário do tema escuro (tema forçado e tema do sistema) ≥ 4,5:1 nos fundos de texto
    def lum(h):
        h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
        c=[x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4 for x in c]; return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
    def cr(a,b): x,y=sorted([lum(a),lum(b)],reverse=True); return (x+0.05)/(y+0.05)
    TK="""()=>{var cs=getComputedStyle(document.documentElement),o={};['--ink3','--ink2','--card','--bg','--fld','--ntbg','--okbg','--wrbg','--badbg','--confbg'].forEach(function(k){o[k]=cs.getPropertyValue(k).trim()});return o;}"""
    pg.evaluate("()=>document.documentElement.setAttribute('data-tema','escuro')"); t1=pg.evaluate(TK)
    pg.evaluate("()=>document.documentElement.removeAttribute('data-tema')"); pg.emulate_media(color_scheme='dark'); t2=pg.evaluate(TK); pg.emulate_media(color_scheme='light')
    for t in (t1,t2):
        # R14.53: #6d7c86 → #7f8e98 (≥ 4,69:1); R15.15 (pedido do médico, contraste): #7f8e98 → #909ea8 (≈ 6:1), ainda abaixo de --ink2
        ok(t['--ink3'].lower()=='#909ea8',('cinza terciário escuro',t['--ink3']))
        for k in ('--card','--bg','--fld','--ntbg','--okbg','--wrbg','--badbg','--confbg'):
            ok(cr(t['--ink3'],t[k])>=4.5,('contraste --ink3',k,t[k],round(cr(t['--ink3'],t[k]),2)))
        ok(lum(t['--ink3'])<lum(t['--ink2']),('hierarquia ink3 < ink2',t['--ink3'],t['--ink2']))
    # 6) comentário antigo marcado como superado; versão
    src=pg.evaluate("()=>fetch(location.href).then(function(r){return r.text()})")
    ok('Mantida a decisao do proprietario' not in src and 'HISTÓRICO SUPERADO' in src and 'toFixed(0)+\' percentis\'' not in src,('comentários/rótulo antigo',))
    r=pg.evaluate("()=>APP_VERSAO"); ok(r not in ('R14.48','R14.49','R14.50','R14.51','R14.52'),('versão anterior à R14.53',r))
    grupo('30 Título da trajetória nunca cruza o corte; Confira violeta; cinza escuro (R14.53)',C[0],F)

# ------------------------------------------------------------------ 31 R14.54 Valores da IG (consulta inversa)
def g_r54(pg):
    """"Valores da IG": cada corte exibido, digitado no campo de verdade, cai do lado certo no motor (peso nas duas
    curvas, CA, umbilical, cerebral média, uterinas, ducto venoso, PSV), de 10+0 a 41+6; só leitura (estado e laudo
    iguais com o painel aberto); botão só com IG, sem aumentar o cabeçalho de 360 a 430 px."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    r=pg.evaluate("""()=>{$('bRst').click(); var semIG=$('bVIG').hidden;
      $('sem').value=30;$('dias').value=0;IGSRC='mao';run(); return {semIG:semIG, comIG:!$('bVIG').hidden};}""")
    ok(r['semIG'] and r['comIG'],('botão só com IG',r))
    # fronteiras pelo motor real
    r=pg.evaluate("""()=>{var F=[],n=0; function ck(c,m){n++; if(!c) F.push(m);}
      function fx(k,d){return (k/d).toFixed(d===100?2:(d===10?1:3));}
      for(var gd=70; gd<=293; gd+=3){ var s=Math.floor(gd/7), d=gd%7;
        $('bRst').click(); $('sem').value=s; $('dias').value=d; IGSRC='mao'; run(); var g=getGA();
        ['hadlock','ig21'].forEach(function(cv){ CURVA=cv; var L=vigLimites(g); if(!L.peso) return; setModo('dir');
          var P=[['p3',function(q){return q<3},'baixo'],['p10',function(q){return q<10},'baixo'],['p90',function(q){return q>90},'alto'],['p97',function(q){return q>97},'alto']];
          P.forEach(function(x){ var w=L.peso[x[0]];
            if(w===null){ $('pDir').value='50'; run(); var a50=ST.pfe&&x[1](ST.pfe.q);   // "—": corte fora de 50–7000 g
              ck(x[2]==='baixo'?a50===false:a50===true,['peso nulo sem motivo',cv,gd,x[0]]); return; }
            $('pDir').value=String(w); run(); var a=ST.pfe&&x[1](ST.pfe.q);
            $('pDir').value=String(x[2]==='baixo'?w+1:w-1); run(); var b=ST.pfe&&x[1](ST.pfe.q);
            ck(a===true && b===false,['peso',cv,gd,x[0],w]); }); });
        CURVA='hadlock'; $('pDir').value=''; var L=vigLimites(g);
        if(L.ca){ setModo('bio');
          [['p3',['baixo3'],'baixo'],['p10',['baixo3','baixo10'],'baixo'],['p90',null,'alto'],['p97',['alto'],'alto']].forEach(function(x){
            var k=L.ca[x[0]]; if(k===null){ck(false,['ca nulo',gd,x[0]]);return;}
            var test=function(kk){ $('bCA').value=fx(kk,100); run(); if(!ST.ca) return null;
              return x[0]==='p90' ? ST.ca.acima90 : x[1].indexOf(ST.ca.flag)>=0; };
            ck(test(k)===true && test(x[2]==='baixo'?k+1:k-1)===false,['CA',gd,x[0],k]); });
          $('bCA').value=''; setModo('dir'); }
        if(L.au){ var t=function(k){$('auip').value=fx(k,100);run();return ST.au&&ST.au.flag==='alto';};
          ck(t(L.au.p95)===true && t(L.au.p95-1)===false,['AU',gd,L.au.p95]); $('auip').value='';
          t=function(k){$('acmip').value=fx(k,100);run();return ST.acm&&ST.acm.flag==='baixo';};
          ck(t(L.acm.p5)===true && t(L.acm.p5+1)===false,['ACM',gd,L.acm.p5]); $('acmip').value='';
          ck(Math.abs(L.cpr.p5-ciobanuCPRref(gaDiasCiobanu(g))[0])<1e-15,['CPR',gd]); }
        else ck(gd<140||gd>293,['Ciobanu ausente',gd]);
        if(L.ut){ VIA_UT=L.ut.via; var tu=function(k){var a=Math.floor(k/2); $('utD').value=(a/100).toFixed(2); $('utE').value=((k-a)/100).toFixed(2); run();
            return ST.ut?ST.ut.flag:null;};
          ck(tu(L.ut.p95)==='alto' && tu(L.ut.p95-1)==='ok',['uterinas',gd,L.ut.via,L.ut.p95,tu(L.ut.p95),tu(L.ut.p95-1)]);
          $('utD').value='';$('utE').value=''; VIA_UT=null; }
        if(L.dv){ var tv=function(k){$('dvip').value=fx(k,100);run();return ST.dvip&&ST.dvip.flag==='alto';};
          ck(tv(L.dv.p95)===true && tv(L.dv.p95-1)===false,['DV',gd,L.dv.p95]); $('dvip').value=''; }
        if(L.psv){ var tp=function(k){$('psv').value=fx(k,10);run();return ST.psv&&ST.psv.flag;};
          ck(tp(L.psv.m15)==='alto' && tp(L.psv.m15-1)==='lim' && tp(L.psv.m13)==='lim' && tp(L.psv.m13-1)==='ok',['PSV',gd,L.psv.m15,L.psv.m13]); $('psv').value=''; }
      }
      return {n:n,F:F.slice(0,6),nf:F.length};}""")
    C[0]+=r['n']-1; ok(r['nf']==0,('fronteiras',r['nf'],r['F']))
    # painel: só leitura, textos e fechamento
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=32;$('dias').value=3;IGSRC='mao';setModo('dir');$('pDir').value='1800';
      $('auip').value='1.10';$('acmip').value='1.60';$('diast').value='pres';run();
      var st=JSON.stringify(ST), ld=$('ldT').textContent; $('bVIG').click(); var on=$('vigOv').className.indexOf('on')>=0, h=$('vigBd').innerText;
      run(); var st2=JSON.stringify(ST), ld2=$('ldT').textContent; $('bVigX').click();
      return {on:on, fechou:$('vigOv').className.indexOf('on')<0, igual:st===st2&&ld===ld2, h:h, L:vigLimites(getGA())};}""")
    ok(r['on'] and r['fechou'] and r['igual'],('abre/fecha/só leitura',r['on'],r['fechou'],r['igual']))
    L=r['L']; h=r['h']
    for k in ('IG usada: 32s 3d','Hadlock 1991','INTERGROWTH-21st','Ciobanu 2019/FMF','Gómez 2008','Tongprasert 2012','Mari 2000','nada aqui entra no laudo',
              'até %d g'%L['peso']['p10'],'a partir de %d g'%L['peso']['p90'],'até '+('%.2f'%(L['ca']['p10']/100)).replace('.',','),
              'a partir de '+('%.2f'%(L['au']['p95']/100)).replace('.',','),'até '+('%.2f'%(L['acm']['p5']/100)).replace('.',','),
              'a partir de '+('%.3f'%(L['ut']['p95']/200)).replace('.',',')):
        ok(k in h,('texto do painel',k))
    # 1º trimestre: sem CA/Ciobanu/DV/PSV, com uterinas por via transvaginal (Gómez)
    r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=12;$('dias').value=2;IGSRC='mao';run();$('bVIG').click();var h=$('vigBd').innerText;$('bVigX').click();return h;}""")
    ok('Cavoretto 2023 · via transabdominal' in r and 'Sem referência nesta IG' in r and 'CA (14 a 40 semanas)' in r and 'ARTÉRIA UMBILICAL' not in r.upper().replace('ARTÉRIAS','') ,('1º trimestre',r[:300]))
    # cabeçalho: botão na linha da origem, sem aumentar a altura de 360 a 430 px
    for w in (360,375,390,430):
        pg.set_viewport_size({'width':w,'height':844})
        r=pg.evaluate("""()=>{$('bRst').click();var h0=Math.round(document.querySelector('.hd').getBoundingClientRect().height);
          $('sem').value=32;$('dias').value=3;IGSRC='mao';run();
          var b=$('bVIG').getBoundingClientRect(), t=$('origAtual').getBoundingClientRect();
          return {mesma:!$('bVIG').hidden && Math.abs(b.top-t.top)<12, hd:Math.round(document.querySelector('.hd').getBoundingClientRect().height), sw:document.documentElement.scrollWidth};}""")
        ok(r['mesma'] and r['hd']<=217 and r['sw']<=w,('cabeçalho',w,r))
    pg.set_viewport_size({'width':1024,'height':850})
    r=pg.evaluate("()=>APP_VERSAO"); ok(r not in ('R14.48','R14.49','R14.50','R14.51','R14.52','R14.53'),('versão anterior à R14.54',r))
    grupo('31 Valores da IG: cada corte cai do lado certo no motor; só leitura (R14.54)',C[0],F)

# ------------------------------------------------------------------ 32 R14.55 chave cm | mm
def g_r55(pg):
    """Chave cm | mm: abre em cm; troca ao vivo deslocando a vírgula no texto; o número que entra no motor é idêntico
    ao digitado em cm (exames aleatórios digitados em cm e em mm → estado e laudo iguais); exame salvo e feto guardado em
    cm; recuperação na unidade da tela; trava do mínimo de digitação no modo mm (TN conferida contra o CCN); cabeçalho
    da mesma altura de 360 a 430 px."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    r=pg.evaluate("""()=>({u:UNIDADE, on:$('unCm').classList.contains('on')&&!$('unMm').classList.contains('on'),
      us:Object.keys(UN_CAMPO).filter(function(i){var e=$(i);return !e||!e.parentNode.querySelector('.u')||e.parentNode.querySelector('.u').textContent!=='cm'}),
      n:Object.keys(UN_CAMPO).length})""")
    ok(r['u']=='cm' and r['on'] and r['n']==34 and not r['us'],('abre em cm',r))
    # 1) deslocamento da vírgula: o mm digitado vira exatamente o mesmo número do cm digitado
    r=pg.evaluate("""()=>{var bad=[],n=0;
      for(var k=1;k<=60000;k++){ var cm=(k/100).toFixed(2), mm=(k/10).toFixed(1); n++;   // 0,01 a 600 cm: uma checagem por valor
        if(parseFloat(desloca(mm,-1))!==parseFloat(cm)) bad.push(['mm→cm',mm,cm,desloca(mm,-1)]);
        if(parseFloat(desloca(cm,+1))!==parseFloat(mm)) bad.push(['cm→mm',cm,mm,desloca(cm,+1)]);
        if(parseFloat(desloca(desloca(cm,+1),-1))!==parseFloat(cm)) bad.push(['ida e volta',cm]); }
      [['0.35','3.5'],['28','280'],['5','50'],['.5','5'],['8.4','84'],['0.05','0.5'],['10','100'],['284.5','2845'],['0','0']].forEach(function(x){ n++;
        if(desloca(x[0],+1)!==x[1]) bad.push(['caso',x,desloca(x[0],+1)]); });
      return {n:n,bad:bad.slice(0,5),nb:bad.length};}""")
    C[0]+=r['n']-1; ok(r['nb']==0,('deslocamento',r['bad']))
    # 2) exames aleatórios digitados em cm e em mm → estado, laudo, conclusão e avisos idênticos
    r=pg.evaluate("""()=>{var s=4242; function rnd(){s=(s*16807)%2147483647; return s/2147483647;}
      function U(a,b,c){var x=a+rnd()*(b-a); return x.toFixed(c===undefined?2:c);}
      var bad=[],n=0;
      function caso(){ var g=20+Math.floor(rnd()*20), c={sem:g,dias:Math.floor(rnd()*7)};
        c.bDBP=U(5,10); c.bCC=U(18,36); c.bCA=U(15,40); c.bFL=U(3,8); c.mbv=U(1,12,1); c.ila=U(5,25,1);
        if(rnd()<.7){ c.eCer=U(1.8,5.5); c.eAtr=U(0.3,1.4); c.eCis=U(0.2,1.2); c.ePrg=U(0.2,0.8); c.eDbo=U(3,6); c.eDio=U(1,2); c.eON=U(0.5,1.2); c.ePFN=U(0.2,0.7); }
        if(rnd()<.5){ c.ePel=U(0.3,1.5); c.eBex=U(1.1,4); c.ePar=U(0.1,0.5); c.eUre=U(0.2,0.9); c.eCT=U(12,30); }   // acima dos mínimos da trava
        if(rnd()<.5){ c.eUme=U(2,6.5); c.eRad=U(1.8,5.5); c.eUln=U(2,6); c.eTib=U(2,6.5); c.eFib=U(2,6.2); }
        if(rnd()<.5){ c.eColo=U(1,5); c.ePla=U(1.5,4.5); c.plOI=U(0.5,6); }
        c.auip=U(0.6,1.6); c.acmip=U(1,2.4); return c; }
      function digita(c,u){ $('bRst').click(); setUnidade(u); $('sem').value=c.sem; $('dias').value=c.dias; IGSRC='mao'; setModo('bio');
        Object.keys(c).forEach(function(k){ if(k==='sem'||k==='dias') return; $(k).value = (u==='mm'&&UN_CAMPO[k]) ? desloca(c[k],+1) : c[k]; });
        $('diast').value='pres'; run();
        return {st:JSON.stringify(ST), ld:$('ldT').textContent, conc:$('ldConc').textContent, chk:[].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){return l.textContent}).join('|')}; }
      for(var i=0;i<120;i++){ var c=caso(), a=digita(c,'cm'), b=digita(c,'mm'); n+=4;
        if(a.st!==b.st) bad.push([i,'estado']); if(a.ld!==b.ld) bad.push([i,'laudo']); if(a.conc!==b.conc) bad.push([i,'conclusão']);
        if(a.chk!==b.chk) bad.push([i,'avisos',a.chk.slice(0,120),b.chk.slice(0,120)]); }
      setUnidade('cm'); return {n:n,bad:bad.slice(0,4),nb:bad.length};}""")
    C[0]+=r['n']-1; ok(r['nb']==0,('cm × mm',r['nb'],r['bad']))
    # 3) troca ao vivo: tela convertida, motor igual, volta igual
    r=pg.evaluate("""()=>{$('bRst').click();setUnidade('cm');$('sem').value=32;$('dias').value=3;IGSRC='mao';setModo('bio');
      $('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='28.45';$('bFL').value='6.1';$('mbv').value='4.5';$('eAtr').value='0.65';run();
      var st=JSON.stringify(ST), ld=$('ldT').textContent; $('unMm').click();
      var o={tela:[$('bCA').value,$('bFL').value,$('mbv').value,$('eAtr').value], u:$('bCA').parentNode.querySelector('.u').textContent,
        igual:JSON.stringify(ST)===st&&$('ldT').textContent===ld, corpo:document.body.classList.contains('unMm'), on:$('unMm').classList.contains('on')};
      $('unCm').click(); o.volta=[$('bCA').value,$('bFL').value,$('mbv').value,$('eAtr').value]; o.igual2=JSON.stringify(ST)===st; return o;}""")
    ok(r['tela']==['284.5','61','45','6.5'] and r['u']=='mm' and r['igual'] and r['corpo'] and r['on'],('troca ao vivo',r))
    ok(r['volta']==['28.45','6.1','4.5','0.65'] and r['igual2'],('volta ao cm',r))
    # 4) trava do modo mm: abaixo do mínimo pede confirmação; laudo indisponível até confirmar; cm não tem trava
    MIN={'ePrg':0.15,'ePFN':0.15,'eUre':0.20,'ePar':0.06,'eCis':0.20,'eAtr':0.30,'ePel':0.30,'eBex':0.72,'eDio':0.40,'ePla':0.60}   # bexiga: (24+12)/50
    for k,m in MIN.items():
        r=pg.evaluate("""(a)=>{$('bRst').click();setUnidade('mm');$('sem').value=24;$('dias').value=0;IGSRC='mao';setModo('dir');$('pDir').value='650';
          var mm=desloca(String(a[1]),+1), abaixo=desloca(String(Math.round(a[1]*100-1)/100),+1);
          if(a[0]==='ePar') $('eBex').value='50';   // parede vesical só aparece com megabexiga
          $(a[0]).value=abaixo; run(); var o={b:[val(a[0]),$('unAv_'+a[0]).className,LAUDO_INDISP]};
          $(a[0]).value=mm; run(); o.m=[val(a[0]),$('unAv_'+a[0]).className];
          $(a[0]).value=abaixo; run(); $('unAv_'+a[0]).querySelector('[data-unc]').click(); o.c=[val(a[0]),$('unAv_'+a[0]).className];
          $('bRst').click(); setUnidade('cm'); if(a[0]==='ePar') $('eBex').value='5'; $(a[0]).value=desloca(abaixo,-1); $('sem').value=24;$('dias').value=0;IGSRC='mao';run(); o.cm=val(a[0]); return o;}""",[k,m])
        ok(r['b'][0] is None and 'on' in r['b'][1] and r['b'][2] is True,('trava abaixo do mínimo',k,r))
        ok(r['m'][0] is not None and abs(r['m'][0]-m)<1e-12 and 'on' not in r['m'][1],('no mínimo passa',k,r))
        ok(r['c'][0] is not None and 'on' not in r['c'][1] and r['cm'] is not None,('confirmação e modo cm',k,r))
    # TN contra o CCN (1º trimestre): mínimo = metade da mediana da TN para o CCN (abaixo do p5); sem CCN, 0,6 mm
    r=pg.evaluate("""()=>{var o=[]; [45,60,84].forEach(function(ccn){ $('bRst').click(); setCtx('B'); setUnidade('mm'); $('sem').value=12;$('dias').value=3;IGSRC='mao';
        $('rCCN').value=String(ccn); run(); var t=interp(tabTN(),ccn), med=t[1], lim=0.5*med;
        $('rTN').value='0.18'; run(); var a=[val('rTN'),LAUDO_INDISP,$('unAv_rTN').className];
        $('rTN').value=(Math.ceil(lim*100)/100).toFixed(2); run(); var b=val('rTN');
        $('rTN').value='1.8'; run(); var c=val('rTN');
        o.push({ccn:ccn,lim:lim,a:a,b:b,c:c,p5:lim<t[0]}); }); setCtx('A'); setUnidade('cm'); return o;}""")
    for x in r:
        ok(x['a'][0] is None and x['a'][1] is True and 'on' in x['a'][2] and x['b'] is not None and abs(x['c']-0.18)<1e-12 and x['p5'],('TN × CCN',x))
    # 5) exame salvo sempre em cm; recuperação na unidade da tela
    r=pg.evaluate("""()=>{$('bRst').click();setUnidade('mm');$('sem').value=30;$('dias').value=0;IGSRC='mao';setModo('bio');
      $('bDBP').value='77.5';$('bCC').value='280';$('bCA').value='262.4';$('bFL').value='58';run();
      var o=coletaEstado(); return [o.campos.bDBP,o.campos.bCC,o.campos.bCA,o.campos.bFL,o.campos.sem];}""")
    ok(r==['7.75','28','26.24','5.8','30'],('salvo em cm',r))
    r=pg.evaluate("""()=>{var o=coletaEstado(); $('bRst').click(); setUnidade('cm'); aplicaEstado(o); var a=[$('bCA').value,UNIDADE];
      $('bRst').click(); setUnidade('mm'); aplicaEstado(o); var b=[$('bCA').value,UNIDADE]; run(); var w=ST.pfe&&ST.pfe.w;
      $('bRst').click(); setUnidade('cm'); aplicaEstado(o); run(); var w2=ST.pfe&&ST.pfe.w; setUnidade('cm'); return {a:a,b:b,w:w,w2:w2};}""")
    ok(r['a']==['26.24','cm'] and r['b']==['262.4','mm'] and r['w'] is not None and r['w']==r['w2'],('recuperação',r))
    # 6) gemelar: o feto guardado fica em cm; trocar de feto no modo mm preserva os valores
    r=pg.evaluate("""()=>{$('bRst').click();setUnidade('mm');$('sem').value=30;$('dias').value=0;IGSRC='mao';$('gemelar').checked=true;
      $('gemelar').dispatchEvent(new Event('change',{bubbles:true}));setModo('bio');
      $('bDBP').value='77.5';$('bCC').value='280';$('bCA').value='262.4';$('bFL').value='58';$('eAtr').value='1.9';run();
      trocaFeto('B'); var guardado=DADOS.A.campos.bCA, conf=$('ldT').textContent;   // bloqueio vai para o texto do laudo
      trocaFeto('A'); var volta=[$('bCA').value,$('eAtr').value];
      $('gemelar').checked=false; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); setUnidade('cm');
      return {g:guardado, v:volta, conf:conf};}""")
    ok(r['g']=='26.24' and r['v']==['262.4','1.9'],('gemelar',r['g'],r['v']))
    ok('Feto A' in r['conf'] and 'mínimo esperado em milímetros' in r['conf'],('trava do outro feto no laudo indisponível',r['conf'][:300]))
    # 7) mensagem de plausibilidade na unidade da chave; Valores da IG em mm; Limpar mantém a unidade
    r=pg.evaluate("""()=>{$('bRst').click();setUnidade('mm');$('sem').value=30;$('dias').value=0;IGSRC='mao';setModo('bio');$('bCA').value='26.24';run();
      var t=$('pRes')?$('pRes').innerText:''; var c=[].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){return l.textContent}).join('|');
      $('bVIG').click(); var h=$('vigBd').innerText; $('bVigX').click(); $('bRst').click(); var u=UNIDADE; setUnidade('cm');
      return {t:t+' '+c, h:h, u:u};}""")
    ok('26,24 mm' in r['t'] and 'unidade' in r['t'],('aviso de plausibilidade em mm',r['t'][:300]))
    ok(' mm' in r['h'].split('CIRCUNFERÊNCIA')[1][:200] if 'CIRCUNFERÊNCIA' in r['h'] else False,('Valores da IG em mm',r['h'][:200]))
    ok(r['u']=='mm',('Limpar mantém a unidade',r['u']))
    # 8) cabeçalho da mesma altura e sem rolagem lateral, com a chave
    for w in (360,375,390,430):
        pg.set_viewport_size({'width':w,'height':844})
        r=pg.evaluate("""()=>{$('bRst').click();$('sem').value=32;$('dias').value=3;IGSRC='mao';run();
          var c=$('unMm').getBoundingClientRect();
          return {hd:Math.round(document.querySelector('.hd').getBoundingClientRect().height), sw:document.documentElement.scrollWidth, alvo:Math.round(c.height)};}""")
        ok(r['hd']<=217 and r['sw']<=w and r['alvo']>=32,('cabeçalho com a chave',w,r))
    pg.set_viewport_size({'width':1024,'height':850})
    # 9) sempre abre em cm (mesmo saindo em mm)
    pg.evaluate("()=>{setUnidade('mm');}"); pg.reload(); pg.wait_for_timeout(400)
    ok(pg.evaluate("()=>UNIDADE")=='cm',('reabre em cm',))
    r=pg.evaluate("()=>APP_VERSAO"); ok(r not in ('R14.48','R14.49','R14.50','R14.51','R14.52','R14.53','R14.54'),('versão anterior à R14.55',r))
    grupo('32 Chave cm | mm: motor idêntico, salvo em cm, trava do modo mm (R14.55)',C[0],F)

# ------------------------------------------------------------------ 33 R14.56 Confira sem atalhos
def g_r56(pg):
    """Atalhos do Confira retirados a pedido do médico: em exames aleatórios dos dois contextos, nenhum item tem seta,
    papel de link ou destino; o "por quê" continua; nenhum código de navegação sobrou."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    r=pg.evaluate("""()=>{var s=777; function rnd(){s=(s*16807)%2147483647; return s/2147483647;}
      function U(a,b){return (a+rnd()*(b-a)).toFixed(2);}
      var n=0,bad=[],pq=0,itens=0;
      for(var i=0;i<80;i++){ $('bRst').click(); var b=i%4===0; if(b){ setCtx('B'); $('sem').value=8+Math.floor(rnd()*5); $('dias').value=0; IGSRC='mao'; run();
          $('rCCN').value=U(0.4,6); if(rnd()<.5){$('fcf1').value='150';} if(rnd()<.5) $('rTN').value=U(0.1,0.4); }
        else { setCtx('A'); $('sem').value=20+Math.floor(rnd()*20); $('dias').value=Math.floor(rnd()*7); IGSRC='mao'; setModo('bio');
          $('bDBP').value=U(4,10);$('bCC').value=U(15,36);$('bCA').value=U(12,40);$('bFL').value=U(2,8);
          if(rnd()<.6){$('auip').value=U(0.5,1.8);} if(rnd()<.4){$('acmip').value=U(0.8,2.5);} if(rnd()<.4){$('utD').value=U(0.4,2);} }
        run();
        [].forEach.call(document.querySelectorAll('#chk .chk-ln'),function(l){ itens++; n++;
          if(l.getAttribute('data-go')||l.classList.contains('chk-go')||l.getAttribute('role')==='link'||l.querySelector('.chkSeta')) bad.push([i,l.textContent.slice(0,60)]);
          if(l.querySelector('.pqT')) pq++; }); }
      setCtx('A');
      return {n:n,itens:itens,pq:pq,bad:bad.slice(0,4),nb:bad.length,
        restos:['chkAlvo','irParaAlvo'].filter(function(k){return typeof window[k]!=='undefined'}),
        css:[].some.call(document.styleSheets,function(sh){try{return [].some.call(sh.cssRules,function(r){return (r.selectorText||'').indexOf('chk-go')>=0})}catch(e){return false}})};}""")
    C[0]+=max(r['n'],1)-1
    ok(r['nb']==0 and r['itens']>20 and r['pq']>0,('itens do Confira sem atalho',r['nb'],r['itens'],r['pq'],r['bad']))
    ok(not r['restos'] and not r['css'],('código de navegação sobrando',r['restos'],r['css']))
    r=pg.evaluate("()=>APP_VERSAO"); ok(r not in ('R14.48','R14.49','R14.50','R14.51','R14.52','R14.53','R14.54','R14.55'),('versão anterior à R14.56',r))
    grupo('33 Confira sem atalhos: só texto, "por quê" mantido (R14.56)',C[0],F)

# ------------------------------------------------------------------ 34 R15.0–R15.1 reorganização (abas em cima, IG no cabeçalho, título deduzido)
def g_r15(pg):
    """Reorganização liberada em 14/10/2026: faixa + abas presas no topo; IG/origem na Datação; seletor de trimestre e
    tipo de exame fora; Biometria pergunta o trimestre sem IG; título deduzido (praxe/IG<28) com correção no Laudo;
    biometria completa na Morfologia (mesmos campos); velocidade em Medidas; Gestação na Datação; campo preenchido
    nunca some (prega fora da janela, aviso do outro trimestre); campos com janela somem vazios fora dela."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.set_viewport_size({'width':390,'height':844})
    ABAS="()=>[].filter.call(document.querySelectorAll('.tab'),function(t){return !t.hidden}).map(function(t){return t.dataset.p+':'+t.textContent.replace(/\\d+$/,'').trim()})"
    ATIVA="()=>document.querySelector('.tab.on').dataset.p"
    TAB="(t)=>{document.querySelector('.tab[data-p=\"'+t+'\"]').click();}"
    T1="()=>$('ldT').textContent.split('\\n')[0]"
    # ---------- 1. estrutura
    r=pg.evaluate("""()=>{$('bRst').click(); return {ctx:!!document.querySelector('.ctx,#tipoEx,#cA,#cB,#tipoEx button'), tipo:typeof TIPO_EX,
      topo:getComputedStyle($('topo')).position, tabsIn:!!$('topo').querySelector('.tabs'), estIn:$('estBar').parentNode.id,
      estHid:$('estBar').hidden, est:$('estBar').textContent.trim(), semIG:$('estIG').className,
      sem:($('sem').closest('.hd')?'hd':'?'), orig:$('origemBox').closest('.hd')!==null, antes:$('origemBox').compareDocumentPosition($('topo'))&Node.DOCUMENT_POSITION_FOLLOWING,
      p0:[].map.call($('p0').children,function(x){return x.id}).join(','),
      vel:$('velBox').closest('.pane').id, velPrev:($('velBox').previousElementSibling||{}).querySelector?!!$('velBox').previousElementSibling.querySelector('#bDBP,#pCalc,#boxBio'):false,
      gem:$('gemelar').closest('.pane').id, cor:$('corion').closest('#gestCard')!==null, fs:$('segFeto').closest('.pane').id,
      corBox:$('corionBox').style.display, prax:$('praxeCard').querySelector('h2').textContent, dtVis:$('dtBox').style.display};}""")
    ok(not r['ctx'] and r['tipo']=='undefined',('seletor de trimestre/tipo de exame sobrando',r))
    ok(r['topo']=='sticky' and r['tabsIn'] and r['estIn']=='topo',('faixa+abas presas',r))
    ok(not r['estHid'] and r['est']=='IG não definida' and r['semIG']=='semIG',('faixa sem IG',r))
    ok(r['sem']=='hd' and r['orig'] and r['antes'],('R15.1: quadro da IG no cabeçalho, acima da faixa e das abas',r))
    ok(r['p0']=='outroTri,gestCard,dataExameCard,dtBox,viabCard,segAntBox,datasCard',('ordem da Datação',r['p0']))
    ok(r['vel']=='p1' and r['velPrev'],('velocidade logo abaixo do peso',r))
    ok(r['gem']=='p0' and r['cor'] and r['fs']=='p1' and r['corBox']=='none',('gemelar na Datação; troca de feto em Medidas',r))
    ok(r['prax']=='Biometria' and r['dtVis']=='none',('título do cartão / cartão DUM oculto',r))
    ok(pg.evaluate(ABAS)==['p0:Datação','p1:Medidas','p6:Morfologia','p2:Doppler','p3:Laudo'],('abas 2º/3º',pg.evaluate(ABAS)))
    pg.evaluate("()=>{$('bRst').click();$('sem').value=12;$('dias').value=3;IGSRC='mao';run();}")
    ok(pg.evaluate(ABAS)==['p0:Datação','p4:Medidas','p5:Doppler','p3:Laudo'],('abas 1º tri',pg.evaluate(ABAS)))
    r=pg.evaluate("()=>({g:$('gestCard').style.display, t:$('titCard').style.display, est:$('estIG').textContent})")
    ok(r['g']=='none' and r['t']=='none' and r['est']=='IG 12s 3d · informada · 1º tri',('1º tri: sem Gestação/título; faixa',r))
    # presas ao rolar; sem rolagem lateral em 4 larguras e 5 abas
    pg.evaluate("""()=>{$('bRst').click();$('sem').value=32;$('dias').value=2;IGSRC='mao';setModo('bio');
      $('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='26.40';$('bFL').value='6.10';$('mbv').value='4.2';$('auip').value='1.05';$('acmip').value='1.90';run();}""")
    pg.evaluate(TAB,'p1'); pg.evaluate("()=>window.scrollTo(0,1400)"); pg.wait_for_timeout(250)
    r=pg.evaluate("()=>{var t=$('topo').getBoundingClientRect(), h=document.querySelector('.hd').getBoundingClientRect(); return {top:Math.round(t.top), hb:Math.round(h.bottom), y:scrollY, tab:document.elementFromPoint(195,Math.round(t.bottom)-15).closest('.tab')!==null};}")
    ok(r['top']==0 and r['hb']<=0 and r['y']>0 and r['tab'],('abas presas ao rolar',r))
    for w in (320,375,390,430):
        pg.set_viewport_size({'width':w,'height':760})
        for t in ('p0','p1','p6','p2','p3'):
            pg.evaluate(TAB,t); pg.wait_for_timeout(60)
            sw=pg.evaluate("()=>document.documentElement.scrollWidth")
            ok(sw<=w,('rolagem lateral',w,t,sw))
        r=pg.evaluate("""()=>{var q=[].filter.call(document.querySelectorAll('.tab'),function(t){return !t.hidden}).map(function(t){return t.getBoundingClientRect()});
          var e=$('estBar').getBoundingClientRect(); return {lin:q.every(function(c){return Math.abs(c.top-q[0].top)<2}), dentro:q.every(function(c){return c.left>=0&&c.right<=innerWidth+0.5}), est:Math.round(e.height)};}""")
        ok(r['lin'] and r['dentro'] and r['est']<=44,('abas numa linha',w,r))
    pg.set_viewport_size({'width':390,'height':844})
    pg.evaluate(TAB,'p3'); pg.wait_for_timeout(150)
    r=pg.evaluate("""()=>{var b=document.querySelector('.barCopy').getBoundingClientRect(), t=$('topo').getBoundingClientRect();
      return {vis:getComputedStyle(document.querySelector('.barCopy')).display!=='none', fundo:Math.round(innerHeight-b.bottom), cruza:!(b.top>=t.bottom)};}""")
    ok(r['vis'] and r['fundo']==0 and not r['cruza'],('barra de cópia no rodapé, só no Laudo',r))
    # ---------- 2. origem da IG
    def foco(): return pg.evaluate("()=>document.activeElement&&document.activeElement.id")
    pg.evaluate("()=>{$('bRst').click();window.scrollTo(0,0);}"); pg.evaluate(TAB,'p0'); pg.locator('#origBio').click(); pg.wait_for_timeout(120)
    r=pg.evaluate("()=>({pk:$('origPick').hidden, pend:ORIG_PEND, ctx:CTX})")
    ok(not r['pk'] and r['pend']=='bio' and r['ctx']=='A',('Biometria sem IG pergunta o trimestre',r))
    pg.locator('#pickCCN').click(); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>({ctx:CTX, man:CTXMAN, pk:$('origPick').hidden, aba:document.querySelector('.tab.on').dataset.p, f:document.activeElement.id, viab:$('viabCard').style.display})")
    ok(r['ctx']=='B' and r['man']=='B' and r['pk'] and r['aba']=='p0' and r['f']=='rCCN' and r['viab']!='none',('CCN → 1º tri, foco no CCN',r))
    pg.evaluate("()=>{$('rCCN').value='6.10';run();}"); pg.locator('#bCCNApply').click(); pg.wait_for_timeout(150)
    r=pg.evaluate("()=>({src:IGSRC, pend:ORIG_PEND, bio:$('origBio').className, est:$('estIG').textContent})")
    ok(r['src']=='ccn' and r['pend'] is None and r['est'].endswith('· CCN · 1º tri'),('CCN aplicado resolve a pendência',r))
    pg.evaluate("()=>{$('bRst').click();}"); pg.evaluate(TAB,'p0')
    r=pg.evaluate("()=>({ctx:CTX, man:CTXMAN, pk:$('origPick').hidden, t:TITULO_MAN})")
    ok(r['ctx']=='A' and r['man'] is None and r['pk'] and r['t'] is None,('Limpar volta ao padrão',r))
    pg.locator('#origBio').click(); pg.locator('#pickBio').click(); pg.wait_for_timeout(300)
    r=pg.evaluate("()=>({ctx:CTX, aba:document.querySelector('.tab.on').dataset.p, f:document.activeElement.id, auto:AUTO_BIO})")
    ok(r['ctx']=='A' and r['aba']=='p1' and r['f']=='bDBP' and r['auto'],('DBP·CC·CA·F → Medidas, foco no DBP',r))
    pg.evaluate("()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';run();}"); pg.evaluate(TAB,'p0')
    pg.locator('#bOrig').click(); pg.locator('#origBio').click(); pg.wait_for_timeout(250)
    r=pg.evaluate("()=>({pk:$('origPick').hidden, aba:document.querySelector('.tab.on').dataset.p, f:document.activeElement.id})")
    ok(r['pk'] and r['aba']=='p1' and r['f']=='bDBP',('Biometria com IG vai direto',r))
    pg.evaluate("()=>{$('bRst').click();$('sem').value=12;$('dias').value=0;IGSRC='mao';run();}"); pg.evaluate(TAB,'p0')
    pg.locator('#bOrig').click(); pg.locator('#origBio').click(); pg.wait_for_timeout(250)
    r=pg.evaluate("()=>({aba:document.querySelector('.tab.on').dataset.p, f:document.activeElement.id})")
    ok(r['aba']=='p0' and r['f']=='rCCN',('1º tri com IG: Biometria leva ao CCN (Datação)',r))
    pg.evaluate("()=>{$('bRst').click();window.scrollTo(0,0);}"); pg.evaluate(TAB,'p0'); pg.locator('#origDireto').click(); pg.wait_for_timeout(150)
    ok(pg.evaluate(ATIVA)=='p0' and foco()=='sem',('Direto: cursor na IG, mesma aba',pg.evaluate(ATIVA),foco()))
    pg.locator('#origDum').click(); pg.wait_for_timeout(200)
    r=pg.evaluate("()=>({d:$('dtBox').style.display, o:$('dtBox').open, m:$('dtModo').value, s:$('dtSum').textContent, dum:$('dtDUM').style.display, us:$('dtUS').style.display, row:$('dtModoRow').style.display, f:document.activeElement.id})")
    ok(r=={'d':'','o':True,'m':'dum','s':'IG pela DUM','dum':'','us':'none','row':'none','f':'dtDumD'},('DUM: só o campo da DUM',r))
    pg.locator('#origDireto').click(); pg.wait_for_timeout(100)
    ok(pg.evaluate("()=>$('dtBox').style.display")=='none',('Direto depois de DUM vazio: cartão some',))
    pg.locator('#origUs').click(); pg.wait_for_timeout(200)
    r=pg.evaluate("()=>({d:$('dtBox').style.display, s:$('dtSum').textContent, us:$('dtUS').style.display, dum:$('dtDUM').style.display, f:document.activeElement.id})")
    ok(r=={'d':'','s':'IG pelo exame anterior','us':'','dum':'none','f':'dtDataD'},('Exame anterior: só data e IG',r))
    r=pg.evaluate("""()=>{$('dtHojeD').value='14';$('dtHojeM').value='10';$('dtHojeY').value='2026';$('dtDataD').value='01';$('dtDataM').value='09';$('dtDataY').value='2026';$('dtSem').value='20';$('dtDias').value='0';
      ['dtHojeD','dtDataD','dtSem'].forEach(function(i){$(i).dispatchEvent(new Event('input',{bubbles:true}));}); run(); $('bApply').click(); run();
      return {src:IGSRC, ig:sdT(getGA()), d:$('dtBox').style.display, est:$('estIG').textContent};}""")
    ok(r['src']=='usant' and r['ig']=='26s 1d' and r['d']=='' and r['est']=='IG 26s 1d · US anterior · 2º/3º tri',('IG pelo exame anterior',r))
    pg.evaluate("()=>{$('bRst').click();}"); ok(pg.evaluate("()=>$('dtBox').style.display")=='none',('Limpar esconde o cartão',))
    # ---------- 3. título deduzido
    B="$('bRst').click();$('sem').value=%d;$('dias').value=%d;IGSRC='mao';setModo('bio');$('bDBP').value='5.40';$('bCC').value='20.00';$('bCA').value='17.50';$('bFL').value='3.90';"
    pg.evaluate("()=>{"+B%(22,3)+"run();}")
    ok(pg.evaluate(T1).startswith('Ultrassonografia obstétrica — 22 semanas'),('obstétrica',pg.evaluate(T1)))
    pg.evaluate("()=>{$('eCer').value='2.30';run();}")
    ok(pg.evaluate(T1).startswith('Ultrassonografia obstétrica —'),('cerebelo sozinho não faz morfológico',pg.evaluate(T1)))
    for idc in ('eDbo','eUme','eRad','eUln','eTib','eFib'):
        pg.evaluate("(i)=>{"+B%(22,3)+"$(i).value='3.50';run();}",idc)
        ok(pg.evaluate(T1).startswith('Ultrassonografia morfológica do 2º trimestre — 22 semanas'),('praxe',idc,pg.evaluate(T1)))
    for (s,d,tri) in ((27,6,'2º'),(28,0,'3º'),(36,2,'3º'),(14,0,'2º')):
        pg.evaluate("()=>{"+B%(s,d)+"$('eUme').value='3.50';run();}")
        ok(pg.evaluate(T1).startswith('Ultrassonografia morfológica do %s trimestre — %d semanas'%(tri,s)),('trimestre do título',s,d,pg.evaluate(T1)))
    pg.evaluate("()=>{$('auip').value='1.05';run();}")
    ok(pg.evaluate(T1).startswith('Ultrassonografia morfológica do 2º trimestre com Dopplervelocimetria —'),('morfo + Doppler',pg.evaluate(T1)))
    pg.evaluate(TAB,'p3'); pg.locator('#segTit button[data-t="obst"]').click(); pg.wait_for_timeout(80)
    r=pg.evaluate("()=>({t:$('ldT').textContent.split('\\n')[0], m:TITULO_MAN, on:document.querySelector('#segTit .on').dataset.t, a:!!$('titAuto')})")
    ok(r['t'].startswith('Ultrassonografia obstétrica com Dopplervelocimetria') and r['m']=='obst' and r['on']=='obst' and r['a'],('correção no Laudo',r))
    r=pg.evaluate("()=>{var o=coletaEstado(); $('bRst').click(); var l=TITULO_MAN; aplicaEstado(o); return [l,TITULO_MAN,$('ldT').textContent.split('\\n')[0]];}")
    ok(r[0] is None and r[1]=='obst' and r[2].startswith('Ultrassonografia obstétrica com'),('escolha salva e recuperada',r))
    pg.evaluate(TAB,'p3'); pg.locator('#titAuto').click(); pg.wait_for_timeout(80)
    ok(pg.evaluate("()=>TITULO_MAN") is None and pg.evaluate(T1).startswith('Ultrassonografia morfológica'),('voltar ao automático',pg.evaluate(T1)))
    pg.evaluate("()=>{"+B%(30,0)+"run();}"); pg.evaluate(TAB,'p3'); pg.locator('#segTit button[data-t="morfo"]').click()
    ok(pg.evaluate(T1).startswith('Ultrassonografia morfológica do 3º trimestre — 30 semanas'),('morfológica escolhida à mão',pg.evaluate(T1)))
    r=pg.evaluate("()=>{"+B%(30,0)+"run(); var o=coletaEstado(); o.TIPO_EX='morfo'; $('bRst').click(); aplicaEstado(o); return [$('ldT').textContent.split('\\n')[0], typeof TIPO_EX];}")
    ok(r[0].startswith('Ultrassonografia obstétrica —') and r[1]=='undefined',('exame salvo com tipo antigo: tipo ignorado',r))
    # Doppler fora do exame: sem Doppler preenchido, peso adequado não cita Doppler; peso < p10 continua citando
    pg.evaluate("()=>{"+B%(30,0)+"$('bDBP').value='7.60';$('bCC').value='27.80';$('bCA').value='26.00';$('bFL').value='5.80';run();}")
    r=pg.evaluate("()=>[textoConclusao(), ST.sint&&ST.sint.cls]")
    ok('Doppler' not in r[0] and r[1] in ('aig','aig-la'),('AIG sem Doppler: conclusão sem Doppler',r))
    pg.evaluate("()=>{"+B%(32,0)+"$('bDBP').value='7.40';$('bCC').value='26.80';$('bCA').value='24.00';$('bFL').value='5.60';run();}")
    r=pg.evaluate("()=>[textoConclusao(), ST.sint&&ST.sint.cls]")
    ok('Doppler fetal não avaliado' in r[0] or 'não avaliad' in r[0],('peso < p10 sem Doppler: cita que não foi avaliado',r))
    # gemelar: praxe só no feto B ainda faz morfológico olhando o feto A
    r=pg.evaluate("""()=>{"""+B%(24,0)+"""$('gemelar').checked=true; run(); trocaFeto('B'); $('eUme').value='4.20'; run(); trocaFeto('A'); run();
      return [FETO, $('eUme').value, $('ldT').textContent.split('\\n')[0]];}""")
    ok(r[0]=='A' and r[1]=='' and 'morfológica do 2º trimestre' in r[2],('gemelar: praxe do outro feto conta',r))
    # ---------- 4. biometria completa na Morfologia (mesmos campos)
    pg.evaluate("()=>{"+B%(22,3)+"$('eCer').value='2.30';run();}")
    pg.evaluate(TAB,'p6'); pg.wait_for_timeout(120)
    r=pg.evaluate("""()=>({ord:[].map.call($('praxeCard').querySelectorAll('input.num'),function(i){return i.id}).join(','),
      calc:$('pCalc').closest('#praxeCard')!==null, ultimo:$('praxeCard').lastElementChild.id||$('praxeCard').lastElementChild.className,
      v:$('bDBP').value, pv:$('pV').textContent, bm:BIO_MORFO})""")
    ok(r['ord']=='bDBP,bCC,eCer,eDbo,bCA,bFL,eUme,eRad,eUln,eTib,eFib' and r['calc'] and r['v']=='5.40' and r['bm'],('ordem na Morfologia',r))
    pv0=r['pv']; pg.locator('#bCA').fill('18.20'); pg.wait_for_timeout(80)
    r=pg.evaluate("()=>({pv:$('pV').textContent, st:ST.pfe&&Math.round(ST.pfe.w)})")
    ok(r['pv']!=pv0 and str(r['st']) in r['pv'].replace('.',''),('digitar na Morfologia recalcula o peso',r,pv0))
    pg.evaluate(TAB,'p1'); pg.wait_for_timeout(120)
    r=pg.evaluate("""()=>({ord:[].map.call($('boxBio').querySelectorAll('input'),function(i){return i.id}).join(','), duo:[].filter.call($('boxBio').children,function(x){return x.classList.contains('duo')}).length,
      calc:$('pCalc').nextElementSibling.id, ca:$('bCA').value, bm:BIO_MORFO, mv:$('mvA').children.length+$('mvB').children.length+$('mvC').children.length+$('mvT').children.length})""")
    ok(r=={'ord':'bDBP,bCC,bCA,bFL','duo':2,'calc':'pBar','ca':'18.20','bm':False,'mv':0},('volta para Medidas no lugar',r))
    for _ in range(3):   # ida e volta repetida não duplica nada
        pg.evaluate(TAB,'p6'); pg.evaluate(TAB,'p2'); pg.evaluate(TAB,'p6'); pg.evaluate(TAB,'p1')
    ok(pg.evaluate("()=>document.querySelectorAll('#bDBP').length+$('boxBio').querySelectorAll('.duo').length+document.querySelectorAll('#pCalc').length")==4,('idas e voltas',))
    pg.evaluate(TAB,'p6'); pg.evaluate("()=>{$('bCC').focus();}")
    pg.locator('#bCC').fill(''); pg.locator('#bCC').type('20.00'); pg.wait_for_timeout(80)
    ok(foco()=='eCer',('Morfologia: CC → cerebelo',foco()))
    pg.locator('#eDbo').fill(''); pg.locator('#eDbo').type('3.50'); pg.wait_for_timeout(80)
    ok(foco()=='bCA',('Morfologia: DBO → CA',foco()))
    pg.locator('#bFL').fill(''); pg.locator('#bFL').type('3.90'); pg.wait_for_timeout(80)
    ok(foco()=='eUme',('Morfologia: fêmur → úmero',foco()))
    pg.evaluate("()=>{$('bCC').focus();}"); pg.keyboard.press('Enter'); pg.wait_for_timeout(60)
    ok(foco()=='eCer',('Enter segue a ordem da Morfologia',foco()))
    pg.evaluate(TAB,'p1'); pg.locator('#bCC').fill(''); pg.locator('#bCC').type('20.00'); pg.wait_for_timeout(80)
    ok(foco()=='bCA',('Medidas: CC → CA',foco()))
    pg.evaluate("()=>{setModo('dir');}"); pg.evaluate(TAB,'p6')
    r=pg.evaluate("()=>({a:getComputedStyle($('mvA')).display, b:getComputedStyle($('mvB')).display, c:$('pCalc').closest('#praxeCard')!==null})")
    ok(r['a']=='none' and r['b']=='none' and r['c'],('peso informado: as 4 medidas somem da Morfologia',r))
    pg.evaluate("()=>{setModo('bio');}")
    ok(pg.evaluate("()=>getComputedStyle($('mvA')).display")!='none',('volta à biometria',))
    pg.evaluate("()=>{$('sem').value=12;run();}")   # muda de contexto com a biometria na Morfologia
    ok(pg.evaluate("()=>[BIO_MORFO,$('bDBP').closest('.pane').id]")==[False,'p1'],('troca de trimestre devolve a biometria',))
    # ---------- 5. aviso do outro trimestre + faixa sem peso no 1º tri
    pg.evaluate("()=>{"+B%(32,2)+"$('mbv').value='4.2';$('auip').value='1.05';run();$('sem').value=12;$('dias').value=3;run();}")
    r=pg.evaluate("()=>({v:$('outroTri').style.display, t:$('outroTri').textContent, pfe:$('estPfe').textContent, ctx:CTX, ld:$('ldT').textContent})")
    ok(r['v']=='' and '2º/3º trimestre' in r['t'] and 'biometria' in r['t'] and 'Doppler' in r['t'] and 'líquido' in r['t'] and r['pfe']=='' and r['ctx']=='B',('outro trimestre: aviso; faixa sem peso',r))
    ok('PFE' not in r['ld'] and 'Líquido' not in r['ld'],('dado do outro trimestre fora do laudo',r['ld'][:200]))
    pg.locator('#outroTri .apaga').click(); pg.wait_for_timeout(80)
    r=pg.evaluate("()=>({v:$('outroTri').style.display, b:$('bDBP').value+$('mbv').value+$('auip').value, ig:getGA()!==null})")
    ok(r=={'v':'none','b':'','ig':True},('apagar os dados do outro trimestre',r))
    pg.evaluate("()=>{$('bRst').click();$('sem').value=12;$('dias').value=3;IGSRC='mao';run();$('rCCN').value='6.10';$('rTN').value='0.15';run();$('sem').value=30;$('dias').value=0;run();}")
    r=pg.evaluate("()=>({v:$('outroTri').style.display, t:$('outroTri').textContent})")
    ok(r['v']=='' and '1º trimestre' in r['t'] and 'CCN' in r['t'] and 'TN' in r['t'],('dados do 1º tri no 2º/3º',r))
    pg.evaluate("()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';run();}")
    ok(pg.evaluate("()=>$('outroTri').style.display")=='none',('sem dado de outro trimestre, sem aviso',))
    # ---------- 6. campo preenchido nunca some; janelas de IG
    pg.evaluate("()=>{$('bRst').click();$('sem').value=22;$('dias').value=0;IGSRC='mao';run();$('ePrg').value='0.70';run();}")
    r=pg.evaluate("()=>({cls:$('ePrgRes').className, ld:/Prega nucal/.test($('ldT').textContent), vis:$('prgWrap').style.visibility})")
    ok('bad' in r['cls'] and r['ld'] and r['vis']=='visible',('prega 22 sem',r))
    pg.evaluate("()=>{$('sem').value=26;run();}")
    r=pg.evaluate("()=>({v:$('ePrg').value, cls:$('ePrgRes').className, t:$('ePrgRes').textContent, ld:/Prega nucal/.test($('ldT').textContent), vis:$('prgWrap').style.visibility, st:ST.estr.prg})")
    ok(r['v']=='0.70' and 'nt' in r['cls'] and 'não entra no laudo' in r['t'] and not r['ld'] and r['vis']=='visible' and r['st'] is None,('prega fora da janela: fica, fora do laudo',r))
    pg.evaluate("()=>{$('sem').value=22;run();}")
    ok(pg.evaluate("()=>/Prega nucal/.test($('ldT').textContent)"),('volta à janela: volta ao laudo',))
    pg.evaluate("()=>{$('sem').value=26;run();}"); pg.evaluate(TAB,'p6'); pg.evaluate("()=>{$('estrBox').open=true;}")
    pg.locator('#ePrgRes .apaga').click(); pg.wait_for_timeout(80)
    ok(pg.evaluate("()=>[$('ePrg').value,$('prgWrap').style.visibility]")==['','hidden'],('apagar a prega; vazia some fora da janela',))
    for (s,vis) in ((19,'none'),(20,''),(24,''),(25,'none'),(30,'none')):
        pg.evaluate("(s)=>{$('bRst').click();$('sem').value=s;$('dias').value=(s===24?6:0);IGSRC='mao';run();}",s)
        ok(pg.evaluate("()=>$('onDuo').style.display")==vis,('osso nasal vazio, janela 20+0–24+6',s,vis))
    pg.evaluate("()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';run();$('eON').value='0.80';run();}")
    ok(pg.evaluate("()=>$('onDuo').style.display")=='' and 'janela' in pg.evaluate("()=>$('eONRes').textContent"),('osso nasal preenchido fora da janela fica',))
    for (s,vis) in ((9,'none'),(11,''),(13,'')):
        pg.evaluate("(s)=>{$('bRst').click();$('sem').value=s;$('dias').value=(s===13?6:0);IGSRC='mao';run();}",s)
        ok(pg.evaluate("()=>[CTX,$('tnCard').style.display]")==['B',vis],('TN vazia, janela 11+0–13+6',s,vis))
    pg.evaluate("()=>{$('bRst').click();$('sem').value=9;$('dias').value=0;IGSRC='mao';run();$('rTN').value='0.12';run();}")
    ok(pg.evaluate("()=>$('tnCard').style.display")=='',('TN preenchida fora da janela fica',))
    # ---------- 7. gemelar
    pg.evaluate("()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';run();}"); pg.evaluate(TAB,'p0')
    pg.locator('#gemelar').check(); pg.wait_for_timeout(80)
    r=pg.evaluate("()=>({cb:$('corionBox').style.display, fs:$('fetoSel').style.display, chips:$('estPfe').querySelectorAll('.chipF').length, gr:$('gemRes').className})")
    ok(r['cb']=='' and r['fs']=='' and r['chips']==2 and 'on' in r['gr'],('gemelar na Datação',r))
    for w in (320,375,390,430):
        pg.set_viewport_size({'width':w,'height':760}); pg.evaluate("()=>run()")
        r=pg.evaluate("()=>[Math.round($('estBar').getBoundingClientRect().height), getComputedStyle($('estIG').querySelector('.estX')).display]")
        ok(r[0]<=44 and r[1]=='none',('gemelar: faixa numa linha (sem origem/trimestre)',w,r))
    pg.set_viewport_size({'width':390,'height':844})
    pg.evaluate(TAB,'p6'); ok(pg.evaluate("()=>$('fTagMed').closest('#praxeCard')!==null"),('etiqueta do feto na Morfologia',))
    pg.evaluate(TAB,'p1'); ok(pg.evaluate("()=>$('fTagMed').closest('.pane').id")=='p1',('etiqueta volta',))
    pg.evaluate("()=>{$('bRst').click();}")
    ok(pg.evaluate("()=>[$('corionBox').style.display,$('gemelar').checked]")==['none',False],('Limpar desfaz o gemelar',))
    # ---------- 8. faixa: origem e trimestre
    for (src,txt) in (('dum','DUM'),('usant','US anterior'),('bio','biometria'),('ccn','CCN'),('mao','informada')):
        pg.evaluate("(s)=>{$('bRst').click();$('sem').value=25;$('dias').value=4;IGSRC=s;run();}",src)
        ok(pg.evaluate("()=>$('estIG').textContent")=='IG 25s 4d · %s · 2º/3º tri'%txt,('faixa',src,pg.evaluate("()=>$('estIG').textContent")))
    # R15.1: o quadro da IG rola com o título; faixa (com a IG) e abas ficam
    pg.evaluate("()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';run();}"); pg.evaluate(TAB,'p1'); pg.evaluate("()=>window.scrollTo(0,1200)"); pg.wait_for_timeout(200)
    r=pg.evaluate("()=>({sem:Math.round($('sem').getBoundingClientRect().bottom), topo:Math.round($('topo').getBoundingClientRect().top), est:$('estIG').textContent})")
    ok(r['sem']<=0 and r['topo']==0 and r['est']=='IG 30s 0d · informada · 2º/3º tri',('ao rolar: IG na faixa presa',r))
    pg.set_viewport_size({'width':1024,'height':850})
    ok(pg.evaluate("()=>APP_VERSAO") not in ('R15.0',),('versão anterior à R15.1',))
    grupo('34 Reorganização: abas em cima, IG no cabeçalho, título deduzido, biometria na Morfologia (R15.0–R15.1)',C[0],F)

# ------------------------------------------------------------------ 35 R15.2 gemelar digitando + apagar volta
def g_r152(pg):
    """Auditoria de 15/10/2026: (1) no gemelar, com o outro feto preenchido, digitar decimal tecla a tecla perdia o
    separador (4,2 → 42) em 29 de 33 campos — agora nenhum perde, e a conclusão do outro feto é refeita ao sair do
    campo (igual à calculada do zero); (2) tecla apagar com o campo vazio volta ao campo anterior da sequência do
    avanço automático, cursor no fim; tecla segurada não atravessa; campo com texto não salta; (3) texto do título."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.set_viewport_size({'width':390,'height':844})
    def foco(): return pg.evaluate("()=>document.activeElement&&document.activeElement.id")
    TAB="(t)=>{document.querySelector('.tab[data-p=\"'+t+'\"]').click();}"
    GEM="""()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';$('gemelar').checked=true;$('corion').value='dc';run();
      $('bDBP').value='7.60';$('bCC').value='27.50';$('bCA').value='25.40';$('bFL').value='5.70';$('mbv').value='4.0';$('auip').value='1.00';run();
      trocaFeto('B');$('bDBP').value='7.40';$('bCC').value='27.00';$('bCA').value='23.50';$('bFL').value='5.50';$('mbv').value='3.8';$('auip').value='1.05';run();
      trocaFeto('A');run();}"""
    INT=set(['sem','dias','dtHojeD','dtHojeM','dtHojeY','dtDataD','dtDataM','dtDataY','dtSem','dtDias','dtDumD','dtDumM','dtDumY','vD','vM','vY','vPeso','pDir','fcf1','fcf2','segDias','eEix'])
    # (1) todo campo numérico visível, decimal digitado tecla a tecla, nos dois fetos
    for feto in ('A','B'):
        for a in ('p1','p6','p2'):
            pg.evaluate(GEM); pg.evaluate("(f)=>{trocaFeto(f);}",feto); pg.evaluate(TAB,a); pg.wait_for_timeout(60)
            pg.evaluate("()=>{document.querySelectorAll('.pane.on details').forEach(function(d){d.open=true}); var l=$('lnkPsv'); if(l&&l.offsetParent) l.click();}")
            ids=pg.evaluate("()=>[].filter.call(document.querySelectorAll('.pane.on input.num'),function(e){return e.id&&e.offsetParent&&getComputedStyle(e).visibility!=='hidden'}).map(function(e){return e.id})")
            for i in ids:
                if i in INT: continue
                pg.evaluate("(i)=>{$(i).value='';$(i).dispatchEvent(new Event('input',{bubbles:true}));}",i)
                pg.locator('#'+i).click(); pg.keyboard.type('1.25',delay=10)
                v=pg.evaluate("(i)=>$(i).value",i)
                ok(v=='1.25',('gemelar: separador perdido',feto,a,i,v))
                pg.evaluate("(i)=>{$(i).value='';$(i).dispatchEvent(new Event('input',{bubbles:true}));}",i)
    # conclusão do outro feto: parada durante a digitação, refeita ao sair do campo — igual ao cálculo do zero
    pg.evaluate(GEM); pg.evaluate(TAB,'p1'); pg.locator('#bCA').fill(''); pg.locator('#bCA').click(); pg.keyboard.type('21.1',delay=15)
    durante=pg.evaluate("()=>[GEM_PEND, document.activeElement.id, $('bCA').value]")
    pg.keyboard.type('0',delay=15)
    pg.evaluate(TAB,'p3'); pg.wait_for_timeout(120)
    depois=pg.evaluate("()=>({pend:GEM_PEND, ld:$('ldT').textContent, conc:textoConclusao()})")
    ref=pg.evaluate("()=>{document.activeElement&&document.activeElement.blur(); GEM_ULT=null; run(); return {ld:$('ldT').textContent, conc:textoConclusao()};}")
    ok(durante==[True,'bCA','21.1'],('durante a digitação o outro feto espera (campo intacto)',durante))
    ok(depois['pend'] is False and depois['ld']==ref['ld'] and depois['conc']==ref['conc'],('ao sair do campo, o laudo é o do cálculo do zero',depois['pend']))
    ok('Feto B' in ref['ld'],('laudo gemelar',ref['ld'][:120]))
    # sem gemelar e com gemelar sem o outro feto: nada muda (cálculo normal a cada tecla)
    pg.evaluate("()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';run();}"); pg.evaluate(TAB,'p1')
    pg.locator('#bCA').click(); pg.keyboard.type('25.40',delay=10)
    ok(pg.evaluate("()=>[GEM_PEND,$('bCA').value]")==[False,'25.40'],('feto único',))
    # (2) apagar volta
    pg.evaluate("()=>{$('bRst').click();$('sem').value=30;$('dias').value=0;IGSRC='mao';run();}"); pg.evaluate(TAB,'p1')
    pg.locator('#bDBP').click(); pg.keyboard.type('8.10',delay=10)
    ok(foco()=='bCC',('avanço DBP → CC',foco()))
    pg.keyboard.press('Backspace'); pg.wait_for_timeout(40)
    ok(foco()=='bDBP' and pg.evaluate("()=>$('bDBP').value")=='8.10',('apagar no CC vazio volta ao DBP, sem apagar nada',foco()))
    pg.keyboard.press('Backspace'); pg.wait_for_timeout(40)
    ok(pg.evaluate("()=>$('bDBP').value")=='8.1' and foco()=='bDBP',('o toque seguinte apaga o último dígito do DBP',pg.evaluate("()=>$('bDBP').value")))
    pg.keyboard.press('Backspace'); pg.keyboard.press('Backspace'); pg.keyboard.press('Backspace'); pg.wait_for_timeout(40)
    ok(pg.evaluate("()=>$('bDBP').value")=='' and foco()=='bDBP',('DBP vazio é o primeiro: não volta mais',foco()))
    # campo com texto: apagar só apaga
    pg.locator('#bCC').click(); pg.keyboard.type('29.5',delay=10); pg.keyboard.press('Backspace'); pg.wait_for_timeout(40)
    _v=pg.evaluate("()=>$('bCC').value"); _wk=pg.context.browser.browser_type.name=='webkit'
    # WebKit lê "29." de um campo numérico como "" (o campo mostra "29."); o que importa aqui é o cursor não saltar
    ok(foco()=='bCC' and (_v.startswith('29') or (_wk and _v=='')),('campo com texto não salta',foco(),_v))
    # tecla segurada (repeat) não atravessa
    pg.evaluate("()=>{$('bCA').value='';$('bCC').value='';run();}"); pg.locator('#bCA').click()
    pg.evaluate("()=>{var e=$('bCA'); e.dispatchEvent(new KeyboardEvent('keydown',{key:'Backspace',repeat:true,bubbles:true,cancelable:true}));}")
    ok(foco()=='bCA',('tecla segurada não volta',foco()))
    # Medidas: CA → CC; fêmur → CA
    for de,para in (('bCA','bCC'),('bFL','bCA')):
        pg.locator('#'+de).click(); pg.evaluate("(i)=>{$(i).value='';}",de); pg.keyboard.press('Backspace'); pg.wait_for_timeout(30)
        ok(foco()==para,('Medidas: volta',de,para,foco()))
    # Morfologia: a ordem do exame
    pg.evaluate(TAB,'p6'); pg.wait_for_timeout(80)
    for de,para in (('bCC','bDBP'),('eCer','bCC'),('eDbo','eCer'),('bCA','eDbo'),('bFL','bCA'),('eUme','bFL'),('eRad','eUme'),('eUln','eRad'),('eTib','eUln'),('eFib','eTib')):
        pg.evaluate("(i)=>{$(i).value='';}",de); pg.locator('#'+de).click(); pg.keyboard.press('Backspace'); pg.wait_for_timeout(30)
        ok(foco()==para,('Morfologia: volta',de,para,foco()))
    # achados: prega nucal escondida fora da janela é pulada (IG 30: DIO volta ao átrio; IG 22: DIO volta à prega)
    pg.evaluate("()=>{$('estrBox').open=true;$('sSNC').open=true;$('sURI').open=true;}")
    for de,para in (('eAtr','eCis'),('eDio','eAtr'),('eBex','ePel')):
        pg.evaluate("(i)=>{$(i).value='';}",de); pg.locator('#'+de).click(); pg.keyboard.press('Backspace'); pg.wait_for_timeout(30)
        ok(foco()==para,('achados (30 sem): volta',de,para,foco()))
    pg.evaluate("()=>{$('sem').value=22;run();}"); pg.evaluate("()=>{$('eDio').value='';}"); pg.locator('#eDio').click(); pg.keyboard.press('Backspace'); pg.wait_for_timeout(30)
    ok(foco()=='ePrg',('achados (22 sem): DIO volta à prega',foco()))
    pg.evaluate(TAB,'p0'); pg.evaluate("()=>window.scrollTo(0,0)")
    for de,para in (('dtHojeM','dtHojeD'),('dtHojeY','dtHojeM')):
        pg.evaluate("(i)=>{$(i).value='';}",de); pg.locator('#'+de).click(); pg.keyboard.press('Backspace'); pg.wait_for_timeout(30)
        ok(foco()==para,('data do exame: volta',de,para,foco()))
    pg.evaluate("()=>{$('dias').value='';}"); pg.locator('#dias').click(); pg.keyboard.press('Backspace'); pg.wait_for_timeout(30)
    ok(foco()=='sem',('IG: dias → semanas',foco()))
    # FCF (Medidas) e umbilical (Doppler) não se ligam pelo apagar
    ok(pg.evaluate("()=>VOLTA.auip===undefined"),('sem volta entre abas',))
    # (3) texto do título
    pg.evaluate("()=>{$('bRst').click();$('sem').value=22;$('dias').value=0;IGSRC='mao';run();}")
    t=pg.evaluate("()=>$('titInfo').textContent")
    ok(t=='O app marcou Obstétrica: DBO e ossos além do fêmur não foram medidos. Um toque corrige.',('texto do título',t))
    pg.evaluate("()=>{$('eFib').value='3.4';run();}")
    t=pg.evaluate("()=>$('titInfo').textContent")
    ok(t=='O app marcou Morfológica porque DBO ou ossos além do fêmur foram medidos. Um toque corrige.',('texto do título',t))
    pg.set_viewport_size({'width':1024,'height':850})
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=2,('versão',_v))   # vale da R15.2 em diante
    grupo('35 Gemelar digitando decimal; apagar volta ao campo anterior (R15.2)',C[0],F)

# ================================================================== SENTINELAS (15/10/2026)
# Grupos 36–40: pegam CLASSES de erro, não um defeito específico. Nasceram da auditoria de 15/10/2026: o erro do
# gemelar (vírgula perdida) passou anos porque os testes preenchiam o campo de uma vez (fill). Regra: teste de
# interface que envolva digitação usa TECLA A TECLA (keyboard.type), nunca só fill().
import re as _re

def _eng(pg):
    try: return pg.context.browser.browser_type.name
    except Exception: return 'chromium'

def _gera(seed,N):
    """exames aleatórios reprodutíveis: 60% feto único 2º/3º tri, 20% gemelar, 20% 1º tri"""
    rnd=random.Random(seed)
    def U(a,b,c=2): return round(rnd.uniform(a,b),c)
    def bio(g):
        f=rnd.uniform(0.80,1.18)
        return dict(bDBP=round((0.30*g-0.9)*f,2), bCC=round((1.10*g-3.4)*f,2), bCA=round((1.05*g-3.6)*f,2), bFL=round((0.235*g-1.1)*f,2))
    out=[]
    for _ in range(N):
        t=rnd.random()
        if t<0.6:
            g=rnd.randint(15,40); c=dict(tipo='u',sem=g,dias=rnd.randint(0,6),**bio(g))
            if rnd.random()<.7: c.update(auip=U(0.5,2.0),acmip=U(0.8,2.6))
            if rnd.random()<.5: c.update(mbv=U(1,11,1))
            if rnd.random()<.3: c.update(utD=U(0.4,2.2),utE=U(0.4,2.2))
            if rnd.random()<.3: c.update(eUme=U(1,6.5),eDbo=U(2,6))
            if rnd.random()<.2: c.update(eAtr=U(0.4,1.6),eCer=U(1.2,5))
        elif t<0.8:
            g=rnd.randint(20,37); c=dict(tipo='g',sem=g,dias=rnd.randint(0,6),cor=rnd.choice(['dc','mc','']),A=bio(g),B=bio(g))
            if rnd.random()<.6: c['A'].update(auip=U(0.6,1.8)); c['B'].update(auip=U(0.6,1.8))
        else:
            g=rnd.randint(6,13); c=dict(tipo='t',sem=g,dias=rnd.randint(0,6),rCCN=U(0.3,8.4))
            if g>=11 and rnd.random()<.7: c.update(rTN=U(0.08,0.5))
        out.append(c)
    return out
_ARMA=r"""(c)=>{ $('bRst').click(); var set=function(k,v){var e=$(k); if(e&&v!==undefined) e.value=v;};
  $('sem').value=c.sem; $('dias').value=c.dias; IGSRC='mao'; setModo('bio');
  if(c.tipo==='g'){ $('gemelar').checked=true; $('corion').value=c.cor; run();
     Object.keys(c.A).forEach(function(k){set(k,c.A[k]);}); run(); trocaFeto('B'); Object.keys(c.B).forEach(function(k){set(k,c.B[k]);}); run(); trocaFeto('A'); }
  else { Object.keys(c).forEach(function(k){ if(['tipo','sem','dias','cor','A','B'].indexOf(k)<0) set(k,c[k]); }); }
  run(); }"""

# ------------------------------------------------------------------ 36 digitação real
def g_digita(pg):
    """Todo campo numérico visível, digitado TECLA A TECLA, em 5 contextos (feto único 2º/3º tri e 1º tri, feto A e
    feto B do gemelar com o outro preenchido, modo mm). No WebKit o teclado é pt-BR e digita com VÍRGULA (como o
    iPhone); no Chromium, com ponto (o Chromium descarta a vírgula em campo numérico). O valor tem de ficar inteiro."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    eng=_eng(pg); sep=',' if eng=='webkit' else '.'
    ctx=pg.context.browser.new_context(locale='pt-BR' if eng=='webkit' else 'en-US',viewport={'width':390,'height':844})
    q=ctx.new_page(); q.on('dialog',lambda d:d.accept()); er=[]; q.on('pageerror',lambda e:er.append(str(e)[:120]))
    q.goto(pg.url); q.wait_for_timeout(500)
    CTXS={
     'único 30s':"()=>{$('bRst').click();setUnidade('cm');$('sem').value=30;$('dias').value=0;IGSRC='mao';run();}",
     'único 12s':"()=>{$('bRst').click();setUnidade('cm');$('sem').value=12;$('dias').value=3;IGSRC='mao';run();}",
     'gemelar A':"""()=>{$('bRst').click();setUnidade('cm');$('sem').value=30;$('dias').value=0;IGSRC='mao';$('gemelar').checked=true;run();
        trocaFeto('B');$('bDBP').value='7.40';$('bCC').value='27.00';$('bCA').value='23.50';$('bFL').value='5.50';$('mbv').value='3.8';$('auip').value='1.05';$('eCer').value='3.6';run();trocaFeto('A');run();}""",
     'gemelar B':"""()=>{$('bRst').click();setUnidade('cm');$('sem').value=30;$('dias').value=0;IGSRC='mao';$('gemelar').checked=true;run();
        $('bDBP').value='7.60';$('bCC').value='27.50';$('bCA').value='25.40';$('bFL').value='5.70';$('mbv').value='4.0';$('auip').value='1.00';$('eCer').value='3.7';run();trocaFeto('B');run();}""",
     'modo mm 30s':"()=>{$('bRst').click();setUnidade('mm');$('sem').value=30;$('dias').value=0;IGSRC='mao';run();}"}
    def esperado(i):
        if i.endswith('Y'): return '2026'
        if i in ('vPeso','pDir'): return '1234'
        if i in ('fcf1','fcf2'): return '145'
        if i=='dtSem': return '20'
        if i=='dtDias': return '3'
        if i.startswith(('dt','v')) and i.endswith('D'): return '12'
        if i.startswith(('dt','v')) and i.endswith('M'): return '09'
        if i=='eEix': return '45'
        return None
    for cen,prep in CTXS.items():
        for a in (['p0','p4','p5'] if '12s' in cen else ['p0','p1','p6','p2']):
            q.evaluate(prep); q.locator('.tab[data-p="%s"]'%a).click(); q.wait_for_timeout(60)
            q.evaluate("()=>{document.querySelectorAll('.pane.on details').forEach(function(d){d.open=true}); ['lnkPsv','lnkFcf2','lnkFcf1'].forEach(function(i){var l=$(i); if(l&&l.offsetParent) l.click();}); ORIG_PEND='usant'; $('dtModo').value='us'; run(); var d=$('dtBox'); if(d){d.open=true;}}")
            ids=q.evaluate("()=>[].filter.call(document.querySelectorAll('.pane.on input.num'),function(e){return e.id&&e.offsetParent&&getComputedStyle(e).visibility!=='hidden'&&!e.disabled}).map(function(e){return e.id})")
            for i in ids:
                exp=esperado(i); txt=exp if exp else '1'+sep+'25'
                # R15.10: em mm a biometria/estruturas avançam com 1 casa — o valor realista é 12,5 mm (1,25 cm)
                if not exp and cen=='modo mm 30s' and q.evaluate("(i)=>!!UN_CAMPO[i]",i): exp='12.5'; txt='12'+sep+'5'
                q.evaluate("(i)=>{$(i).value='';$(i).dispatchEvent(new Event('input',{bubbles:true}));}",i)
                try:
                    q.locator('#'+i).click(timeout=2000); q.keyboard.type(txt,delay=8)
                except Exception as e:
                    ok(False,('campo não clicável',cen,a,i)); continue
                v=q.evaluate("(i)=>$(i).value",i)
                ok(v==(exp if exp else '1.25'),('digitação perdeu caractere',eng,cen,a,i,txt,v))
                q.evaluate("(i)=>{$(i).value='';$(i).dispatchEvent(new Event('input',{bubbles:true}));}",i)
    ok(C[0]>=195,('menos campos numéricos que os 204 da R15.2 — campo sumiu? se foi de propósito, ajuste aqui',C[0]))
    ok(not er,('erros de JS',er[:2]))
    ctx.close()
    grupo('36 Sentinela: digitação tecla a tecla em todo campo (%s)'%('vírgula pt-BR' if sep==',' else 'ponto'),C[0],F)

# ------------------------------------------------------------------ 37 texto proibido + coerência
def g_coerencia(pg):
    """150 exames aleatórios: nenhum NaN/undefined/null/[object/Infinity em tela, faixa ou laudo; laudo e conclusão
    sem espaço duplo, espaço antes de pontuação, ponto/vírgula dupla, parêntese vazio ou palavra repetida; PFE e
    percentil iguais no cartão, na faixa, no laudo e na conclusão; IG da faixa = IG do laudo; título × seletor do
    Laudo × praxe preenchida; umbilical do cartão = laudo; gemelar: chips da faixa = laudo = conclusão."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.set_viewport_size({'width':390,'height':844})
    LE=r"""()=>({ld:$('ldT').textContent, conc:$('ldConc').textContent, chk:[].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){return l.textContent}).join(' | '),
      est:$('estBar').innerText, estT:$('estBar').textContent, panes:[].map.call(document.querySelectorAll('.pane'),function(p){return p.textContent}).join(' '),
      pv:$('pV').textContent, au:($('auRes').textContent||''), ga:getGA()===null?null:sdT(getGA()),
      tit:(document.querySelector('#segTit .on')?document.querySelector('#segTit .on').dataset.t:null), indisp:LAUDO_INDISP})"""
    PROIB=_re.compile(r'NaN|undefined|\bnull\b|\[object|Infinity')
    FMT=[(_re.compile(r'[^\n ]  +[^\n ]'),'espaço duplo'),(_re.compile(r' [,.;:](?!\d)'),'espaço antes de pontuação'),(_re.compile(r'(?<!\.)\.\.(?!\.)'),'ponto duplo'),
         (_re.compile(r'\( |\s\)'),'espaço no parêntese'),(_re.compile(r'\(\)'),'parêntese vazio'),(_re.compile(r',,'),'vírgula dupla'),(_re.compile(r'\b([A-Za-zÀ-ú]{3,}) \1\b',_re.I),'palavra repetida')]
    def igext(ga):
        s,d=ga.split('s '); s=int(s); d=int(d.rstrip('d'))
        return '%d semana%s e %d dia%s'%(s,'' if s==1 else 's',d,'' if d==1 else 's')
    for i,c in enumerate(_gera(37,150)):
        pg.evaluate(_ARMA,c); r=pg.evaluate(LE)
        for nome in ('ld','conc','chk','estT','panes'):
            m=PROIB.search(r[nome]); ok(not m,('texto proibido',nome,i,r[nome][max(0,m.start()-50):m.end()+30] if m else ''))
        for rx,nm in FMT:
            for nome in ('ld','conc'):
                m=rx.search(r[nome]); ok(not m,(nm,nome,i,r[nome][max(0,m.start()-40):m.end()+20] if m else ''))
        if r['indisp']: continue
        ld=r['ld']
        if r['ga'] and c['tipo']!='t': ok(igext(r['ga']) in ld.split('\n')[0],('IG do laudo ≠ faixa',i,r['ga'],ld.split('\n')[0]))
        if r['ga']: ok(('IG '+r['ga']) in r['estT'],('IG da faixa',i,r['ga'],r['estT'][:60]))
        if c['tipo']!='t':
            mf=ld.startswith('Ultrassonografia morfológica')
            ok((r['tit']=='morfo')==mf,('título × seletor do Laudo',i,r['tit'],ld[:60]))
            ok(any(k in c for k in ('eDbo','eUme'))==mf,('título × praxe',i,ld[:60]))
        if c['tipo']=='u':
            m=_re.search(r'PFE: (\d+) g \(([^)]*)\)',ld)
            if m:
                g_,lab=m.group(1),m.group(2)
                ok(r['pv'].startswith(g_+' g'),('PFE cartão × laudo',i,r['pv'],g_))
                ok((g_+' g · '+lab) in r['estT'],('PFE faixa × laudo',i,r['estT'][:80],g_,lab))
                nums=_re.findall(r'percentil (\d+(?:,\d+)?|superior a 99|inferior a 1)',r['conc'])
                if nums and lab.startswith('p') and '<' not in lab and '>' not in lab and _re.search(r'(peso|PFE)',r['conc']):
                    ok(lab[1:] in nums,('percentil laudo × conclusão',i,lab,nums))
            ma=_re.search(r'Artéria umbilical: IP ([\d,]+) \(([^)]*)\)',ld)
            if ma: ok(r['au'].startswith(ma.group(2)) or ('não classificável' in ma.group(2) and 'Fora da faixa' in r['au']),('umbilical cartão × laudo',i,r['au'][:30],ma.group(2)))
        if c['tipo']=='g':
            for f in ('A','B'):
                m=_re.search(r'— Feto %s —\nPFE: (\d+) g \(([^)]*)\)'%f,ld)
                if m:
                    chip=_re.search(r'%s\s*(\d+) g'%f,r['est'].replace('\n',' '))
                    ok(bool(chip) and chip.group(1)==m.group(1),('gemelar: chip × laudo',i,f))
                    mc=_re.search(r'Feto %s: PFE (\d+) g'%f,r['conc'])
                    if mc: ok(mc.group(1)==m.group(1),('gemelar: conclusão × laudo',i,f))
    pg.set_viewport_size({'width':1024,'height':850})
    grupo('37 Sentinela: texto proibido e coerência cartão × faixa × laudo (150 exames)',C[0],F)

# ------------------------------------------------------------------ 38 ida e volta do estado
def g_idavolta(pg):
    """100 exames aleatórios (com cm/mm, título escolhido à mão, gemelar com o feto B na tela): salvar → Limpar →
    recuperar devolve laudo, conclusão, avisos, faixa, título e estado (ST) idênticos."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    SNAP=r"""()=>{var st={}; Object.keys(ST).forEach(function(k){ try{ st[k]=JSON.stringify(ST[k],function(kk,vv){return kk==='plac'?undefined:vv;}); }catch(_){ st[k]='?'; } });
      return {ld:$('ldT').textContent, conc:$('ldConc').textContent, chk:[].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){return l.textContent}).join('|'),
        st:st, est:$('estBar').textContent, tit:TITULO_MAN, ctx:CTX};}"""
    rnd=random.Random(38)
    for i,c in enumerate(_gera(38,100)):
        un=rnd.choice(['cm','cm','mm']); pg.evaluate("(u)=>{setUnidade(u);}",un); pg.evaluate(_ARMA,c)
        if c['tipo']!='t' and rnd.random()<.3: pg.evaluate("(t)=>{TITULO_MAN=t;run();}",rnd.choice(['obst','morfo']))
        if c['tipo']=='g' and rnd.random()<.5: pg.evaluate("()=>{trocaFeto('B');}")
        a=pg.evaluate(SNAP)
        pg.evaluate("()=>{var o=coletaEstado(); $('bRst').click(); if(o) aplicaEstado(o); run();}")
        z=pg.evaluate(SNAP)
        for k in ('ld','conc','chk','est','tit','ctx'): ok(a[k]==z[k],('ida e volta',i,c['tipo'],un,k,str(a[k])[:80],str(z[k])[:80]))
        ok(a['st']==z['st'],('ida e volta: estado',i,c['tipo'],un,[k for k in set(a['st'])|set(z['st']) if a['st'].get(k)!=z['st'].get(k)][:3]))
    pg.evaluate("()=>{setUnidade('cm');}")
    grupo('38 Sentinela: salvar → Limpar → recuperar = mesmo laudo (100 exames)',C[0],F)

# ------------------------------------------------------------------ 39 lógica clínica monotônica
def g_monot(pg):
    """Varre 18 campos em passos finos, em várias IGs: a gravidade do cartão (ok < limítrofe < alterado) só piora no
    sentido clínico certo — 'sobe' (valor maior nunca melhora), 'desce' (menor nunca melhora), 'vale' (os dois
    extremos pioram). Abaixo da faixa de plausibilidade o cartão mostra a trava de conferência, não classificação:
    o início da varredura de AU e ACM fica acima dela."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    CAMPOS=[('auip','auRes',(0.35,3.0,0.01),'sobe',(22,30,38),'A'),('acmip','acmRes',(0.55,3.5,0.01),'vale',(22,30,38),'A'),
     ('psv','psvRes',(10,100,0.5),'vale',(20,28,36),'A'),('dvip','dvipRes',(0.20,1.6,0.01),'sobe',(22,30),'A'),
     ('mbv','mbvRes',(0.3,14,0.05),'vale',(24,38),'A'),('ila','ilaRes',(1,40,0.1),'vale',(24,38),'A'),
     ('eAtr','eAtrRes',(0.3,2.2,0.01),'sobe',(20,34),'A'),('eCis','eCisRes',(0.1,1.6,0.01),'vale',(20,26),'A'),
     ('ePrg','ePrgRes',(0.2,1.0,0.01),'sobe',(18,22),'A'),('eColo','eColoRes',(0.5,5.5,0.01),'desce',(18,23),'A'),
     ('bCA','bCARes',(8,40,0.05),'vale',(22,36),'A'),('eCer','eCerRes',(1.0,6.0,0.02),'vale',(20,34),'A'),
     ('eDio','eDioRes',(0.6,2.6,0.01),'vale',(22,30),'A'),('eDbo','eDboRes',(2,7,0.02),'vale',(22,30),'A'),
     ('ePel','ePelRes',(0.1,2.0,0.01),'sobe',(20,30),'A'),('ePla','ePlaRes',(1,7,0.02),'vale',(24,32),'A'),
     ('fcf2','fcf2Res',(80,200,1),'vale',(24,32),'A'),('rTN','rTNRes',(0.05,0.8,0.005),'sobe',(12,13),'B')]
    SEV={'ok':0,'wr':1,'bad':2}
    for campo,res,(lo,hi,st),forma,igs,ctx in CAMPOS:
        for ig in igs:
            vals=[round(lo+k*st,4) for k in range(int(round((hi-lo)/st))+1)]
            r=pg.evaluate("""([campo,res,ig,vals,ctx])=>{ $('bRst').click(); $('sem').value=ig; $('dias').value=(ctx==='B'?2:0); IGSRC='mao';
                 if(ctx==='B'){ $('rCCN').value='6.20'; } else { setModo('bio'); }
                 if(campo==='psv'){ $('lnkPsv').click(); } if(campo==='fcf2'){ var l=$('lnkFcf2'); if(l.offsetParent) l.click(); }
                 run(); var out=[];
                 vals.forEach(function(v){ $(campo).value=String(v); run(); var e=$(res); var c=e?e.className:''; var m=c.match(/\\b(ok|wr|bad|nt)\\b/);
                   out.push([v, m?m[1]:'']); });
                 return out;}""",[campo,res,ig,vals,ctx])
            seq=[(v,SEV[c]) for v,c in r if c in SEV]
            ok(len(seq)>0,(campo,ig,'nenhum valor classificado'))
            if not seq: continue
            s=[x[1] for x in seq]; ruim=None
            if forma=='sobe': ruim=next(((seq[k-1],seq[k]) for k in range(1,len(s)) if s[k]<s[k-1]),None)
            elif forma=='desce': ruim=next(((seq[k-1],seq[k]) for k in range(1,len(s)) if s[k]>s[k-1]),None)
            else:
                m=min(s); i0=s.index(m); i1=len(s)-1-s[::-1].index(m)
                ruim=next((('lado baixo',seq[k-1],seq[k]) for k in range(1,i0+1) if s[k]>s[k-1]),None) or \
                     next((('lado alto',seq[k-1],seq[k]) for k in range(i1+1,len(s)) if s[k]<s[k-1]),None) or \
                     (('piora no meio',) if any(x!=m for x in s[i0:i1+1]) else None)
            ok(ruim is None,('monotonicidade',campo,'IG',ig,forma,ruim))
    grupo('39 Sentinela: gravidade só piora no sentido clínico certo (18 campos)',C[0],F)

# ------------------------------------------------------------------ 40 toques aleatórios com invariantes
def g_toques(pg):
    """220 toques aleatórios (botões, abas, painéis, quadradinhos, listas, campos) em largura sorteada, com trocas de
    IG no meio. A cada 7: biometria na Morfologia ⇔ aba Morfologia aberta; sem elemento duplicado; laudo sem "Erro de
    cálculo"; abas coerentes com o trimestre; sem rolagem lateral; sem texto proibido; IG da faixa = IG digitada."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    rnd=random.Random(40 if _eng(pg)=='chromium' else 41)
    pg.set_viewport_size({'width':rnd.choice([320,375,390,430]),'height':800})
    INV=r"""()=>{var on=document.querySelector('.tab.on'); var p=on?on.dataset.p:null; var g=getGA();
      var t=[].map.call(document.querySelectorAll('.pane'),function(x){return x.textContent}).join(' ')+$('estBar').textContent; var m=t.match(/NaN|undefined|\[object|Infinity/);
      return {p:p, bm:!!BIO_MORFO, pane:$('bDBP').closest('.pane').id, n:document.querySelectorAll('#bDBP').length+document.querySelectorAll('#pCalc').length,
        err:/Erro de cálculo/.test($('ldT').textContent), ctx:CTX, sw:document.documentElement.scrollWidth, w:innerWidth,
        vis:[].filter.call(document.querySelectorAll('.tab'),function(t){return !t.hidden}).map(function(t){return t.dataset.p}).join(','),
        proib:m?t.slice(Math.max(0,m.index-50),m.index+20):null,
        ig:(g===null ? $('estIG').textContent==='IG não definida' : $('estIG').textContent.indexOf('IG '+sdT(g))===0)};}"""
    ALVOS="""()=>{var r=[]; document.querySelectorAll('button, summary, .tab, label.chk-l, select, input.num, .chipF, .viaUtBtn, .viaViabBtn').forEach(function(e,i){
       if(!e.offsetParent && getComputedStyle(e).position!=='fixed') return; var c=e.getBoundingClientRect(); if(c.width<2||c.height<2) return;
       if(e.id==='bCpy'||e.id==='bCpyC') return; e.setAttribute('data-mk',i); r.push({i:i, tag:e.tagName}); }); return r;}"""
    for k in range(220):
        al=pg.evaluate(ALVOS)
        if al:
            a=rnd.choice(al); sel='[data-mk="%d"]'%a['i']
            try:
                if a['tag']=='SELECT':
                    opts=pg.evaluate("(s)=>[].map.call(document.querySelector(s).options,function(o){return o.value})",sel)
                    pg.locator(sel).select_option(rnd.choice(opts),timeout=600)
                elif a['tag']=='INPUT':
                    pg.locator(sel).click(timeout=600)
                    pg.keyboard.type(rnd.choice(['8.1','29.5','26.40','6','0.95','1.9','12','4.2','0.3','45','2.10','5.6','30']),delay=5)
                    pg.keyboard.press(rnd.choice(['Tab','Enter','Backspace']))
                else: pg.locator(sel).click(timeout=600)
            except Exception: pass
        if k%60==59: pg.evaluate("(s)=>{$('sem').value=s;$('dias').value=0;$('sem').dispatchEvent(new Event('input',{bubbles:true}));}",rnd.choice([9,12,14,22,28,33,38,'']))
        if k%7==0 or k==219:
            pg.evaluate("()=>{[].forEach.call(document.querySelectorAll('.teo'),function(o){var x=o.querySelector('.teo-x'); if(getComputedStyle(o).display!=='none'&&x) x.click();}); if(typeof fechaAjuda==='function') fechaAjuda();}")
            r=pg.evaluate(INV)
            ok(r['bm']==(r['p']=='p6') and r['pane']==('p6' if r['p']=='p6' else 'p1'),('biometria fora do lugar',k,r))
            ok(r['n']==2,('elemento duplicado',k,r['n']))
            ok(not r['err'],('erro de cálculo no laudo',k))
            ok(r['vis']==('p0,p1,p6,p2,p3' if r['ctx']=='A' else 'p0,p4,p5,p3'),('abas incoerentes',k,r['vis'],r['ctx']))
            ok(r['sw']<=r['w'],('rolagem lateral',k,r['sw'],r['w']))
            ok(not r['proib'],('texto proibido',k,r['proib']))
            ok(r['ig'],('IG da faixa',k))
    pg.set_viewport_size({'width':1024,'height':850})
    grupo('40 Sentinela: 220 toques aleatórios com invariantes',C[0],F)

# ------------------------------------------------------------------ 41 R15.3 PIG/RCF: textos
_RCF_ARMA=r"""(c)=>{ $('bRst').click(); setUnidade('cm'); var g=c.sem+c.dias/7;
  $('sem').value=c.sem; $('dias').value=c.dias; IGSRC='mao'; setModo('bio');
  $('dtHojeD').value='11';$('dtHojeM').value='10';$('dtHojeY').value='2026';
  ['dtHojeD','dtHojeM','dtHojeY'].forEach(function(i){$(i).dispatchEvent(new Event('input',{bubbles:true}));});
  var p=interp(T_CA,g), p10=interpP10ca(g), p90=interpP90ca(g);
  var caMm={ '3':p[0]*0.955, '10':(p[0]+p10)/2, 'n':p[1], '90':(p90+p[2])/2, '97':p[2]*1.045 }[c.ca];
  var ca=Math.round(caMm/10*100)/100, hc=Math.round(p[1]/10*1.06*100)/100, dbp=Math.round(hc/3.62*100)/100;
  var fl=null, W=null;
  if(c.q!==null){ W=medP(g)*Math.exp(c.zq*HADLOCK_SD_LN);
    var lo=1.0, hi=8.5; if(hadlock4(dbp,hc,ca,lo)>W || hadlock4(dbp,hc,ca,hi)<W){
      var fl0=Math.round((0.235*g-1.1)*100)/100, l2=7, h2=38;
      for(var k=0;k<60;k++){ var m=(l2+h2)/2; if(hadlock4(dbp,m,ca,fl0)<W) l2=m; else h2=m; }
      hc=Math.round(l2*100)/100; fl=fl0;
    } else { for(var k=0;k<60;k++){ var m=(lo+hi)/2; if(hadlock4(dbp,hc,ca,m)<W) lo=m; else hi=m; } fl=Math.round(lo*100)/100; }
  }
  $('bDBP').value=dbp; $('bCC').value=hc; $('bCA').value=ca; if(fl!==null) $('bFL').value=fl;
  var gd=c.sem*7+c.dias;
  if(c.au){ var med=ciobanuMuUA(gd), p95=med*Math.pow(10,Z_P95*ciobanuSdUA(gd)); $('auip').value=(c.au==='n'?med:Math.ceil(p95*100)/100+0.03).toFixed(2); }
  if(c.acm){ var lm=ciobanuMuMCA(gd), sdm=ciobanuSdMCA(gd); $('acmip').value=(c.acm==='n'?Math.pow(10,lm):Math.pow(10,lm+Z_P5*sdm)*0.9).toFixed(2); }
  $('diast').value=c.di;
  if(c.ut && g>=15){ var u=interp(T_UT,g); var v=(c.ut==='n'?u[1]:u[2]*1.12).toFixed(2); $('utD').value=v; $('utE').value=v; VIA_UT='ta'; VIA_UT_PADRAO=false; try{renderViaUt();}catch(_){} }
  $('dv').value=c.dv; $('anom').checked=!!c.anom; $('mbv').value=c.oligo?'1.5':'4.5';
  if(c.vel && W){ var dd=(c.vel==='d50c'?14:28), gp=g-dd/7;
     var wp=Math.round(medP(gp)*Math.exp(c.zp*HADLOCK_SD_LN)); var d=new Date(2026,9,11-dd);
     $('vPeso').value=String(wp); $('vD').value=String(d.getDate()); $('vM').value=String(d.getMonth()+1); $('vY').value=String(d.getFullYear());
     ['vPeso','vD','vM','vY'].forEach(function(i){$(i).dispatchEvent(new Event('input',{bubbles:true}));}); }
  run();
  return {pfe:ST.pfe?{q:ST.pfe.q}:null, caF:ST.ca?{flag:ST.ca.flag,a90:ST.ca.acima90}:null,
    au:ST.au?{flag:ST.au.flag}:null, cpr:ST.cpr?{b5:!!ST.cpr.baixoP5}:null, ut:ST.ut?{flag:ST.ut.flag}:null,
    vel:ST.vel?{delphi:!!ST.vel.delphi}:null, cls:ST.sint?ST.sint.cls:null,
    t:$('sintRes').innerText, conc:$('ldConc').textContent };}"""
def _invn(p):
    a=[-3.969683028665376e+01,2.209460984245205e+02,-2.759285104469687e+02,1.383577518672690e+02,-3.066479806614716e+01,2.506628277459239e+00]
    b=[-5.447609879822406e+01,1.615858368580409e+02,-1.556989798598866e+02,6.680131188771972e+01,-1.328068155288572e+01]
    c=[-7.784894002430293e-03,-3.223964580411365e-01,-2.400758277161838e+00,-2.549732539343734e+00,4.374664141464968e+00,2.938163982698783e+00]
    d=[7.784695709041462e-03,3.224671290700398e-01,2.445134137142996e+00,3.754408661907416e+00]
    if p<0.02425:
        q=math.sqrt(-2*math.log(p)); return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p>1-0.02425:
        q=math.sqrt(-2*math.log(1-p)); return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q=p-0.5; r=q*q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q/(((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)
def _rcfCaso(pg,**c):
    base=dict(sem=30,dias=0,q=None,ca='n',au=None,acm=None,di='na',ut=None,dv='na',anom=False,vel=None,oligo=False); base.update(c)
    base['zq']=_invn(base['q']/100) if base['q'] else 0
    if base['vel']: base['zp']=_invn(min(98.5,base['q']+(20 if base['vel']=='d20' else 56))/100)
    return pg.evaluate(_RCF_ARMA,base)

def g_r153(pg):
    """Correções da auditoria de PIG/RCF (15/10/2026): o cartão cita os achados graves que não fecharam o critério;
    antes de 20 semanas não pede o IP da umbilical já digitado; a conclusão põe os achados antes da recomendação, diz a
    forma (precoce/tardia), não repete a diástole e não aninha parênteses; texto da queda = '50 percentis ou mais'."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=3,('versão',_v))   # vale da R15.3 em diante
    r=_rcfCaso(pg,sem=29,q=2.0,ca='3',au='h',acm='l',di='rev',dv='aus')
    ok(r['cls']=='rcf' and 'Achados associados' in r['t'] and 'diástole reversa na umbilical' in r['t'] and 'IP-AU acima do p95' in r['t'],('cartão cita REDF/AU',r['t'][:300]))
    ok('restrição de crescimento precoce (antes de 32 semanas)' in r['conc'],('forma precoce na conclusão',r['conc'][:200]))
    r=_rcfCaso(pg,sem=23,q=1.2,ca='3',au='h',ut='h')
    ok('IP das uterinas acima do p95' in r['t'] and 'IP-AU acima do p95' in r['t'],('cartão cita uterinas/AU',r['t'][:300]))
    r=_rcfCaso(pg,sem=34,q=6,ca='10',au='n',acm='l',di='pres')
    ok(r['cls']=='rcf' and 'da forma tardia' in r['conc'],('forma tardia',r['conc'][:200]))   # R15.4: texto com ressalva (P05)
    ok('))' not in r['conc'] and '((' not in r['conc'],('parêntese aninhado',r['conc'][:250]))
    r=_rcfCaso(pg,sem=36,q=20,au='h',acm='n',di='pres',vel='d50')
    ok(r['cls']=='rcf' and '50 percentis ou mais' in r['t'] and '>50' not in r['t'] and '>50' not in r['conc'],('texto da queda',r['t'][:200]))
    for di in ('pres','na'):
        r=_rcfCaso(pg,sem=19,q=6,ca='10',au='n',di=di)
        ok(r['cls']==('parcial' if di=='pres' else 'indef') and 'Falta: IP' not in r['t'] and 'Antes de 20 semanas' in r['t'],('<20 sem cartão',di,r['cls'],r['t'][:200]))
        ok('incluindo índice de pulsatilidade' not in r['conc'] and 'a partir de 20 semanas' in r['conc'],('<20 sem conclusão',di,r['conc'][:300]))
        ok(('fluxo diastólico da artéria umbilical' in r['conc'])==(di=='na'),('<20 sem: pede o fluxo diastólico só se faltar',di,r['conc'][:300]))
    r=_rcfCaso(pg,sem=17,q=6,ca='10')
    ok(r['cls']=='indef' and 'Falta: artéria umbilical (IP' not in r['t'],('<20 sem indef',r['t'][:200]))
    r=_rcfCaso(pg,sem=34,q=6,ca='10',di='zero')
    i1=r['conc'].find('associado a'); i2=r['conc'].find('Recomenda-se completar')
    ok(r['cls']=='parcial' and 0<i1<i2,('achados antes da recomendação',r['conc'][:300]))
    r=pg.evaluate("""()=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=34; $('dias').value=0; IGSRC='mao'; setModo('bio');
        $('auip').value='2.10'; $('diast').value='zero'; run(); return {cls:ST.sint.cls, conc:$('ldConc').textContent}; }""")
    ok(r['cls']=='aedf-tardio' and r['conc'].count('fluxo diastólico')==1,('diástole repetida',r['conc'][:300]))
    r=pg.evaluate("""()=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=30; $('dias').value=0; IGSRC='mao'; setModo('bio');
        $('bCA').value='23.6'; $('dv').value='aus'; run(); return {cls:ST.sint.cls, conc:$('ldConc').textContent}; }""")
    ok(r['cls']=='ca-sem-criterio' and '(CA no percentil' in r['conc'] and '((' not in r['conc'] and r['conc'].find('associado a')<r['conc'].find('Recomenda-se'),('CA sem critério',r['conc'][:300]))
    r=_rcfCaso(pg,sem=33,ca='3',acm='l',au='n')   # sem PFE: CA < p3 fecha; CPR baixa vai para "achados associados"
    ok(r['cls']=='rcf' and 'CPR abaixo do p5' in r['t'],('sem PFE: CPR no cartão',r['t'][:250]))
    grupo('41 PIG/RCF: achados graves no cartão, umbilical < 20 sem, forma e frases da conclusão (R15.3)',C[0],F)

# ------------------------------------------------------------------ 42 "?" de explicação
_AJUDA_CORTES=[  # (chave do "?", texto que o "?" afirma, [(campo, valor em cm, IG, estado esperado)])
 ('eAtr','abaixo de 10 mm (1,0 cm)',[('eAtr','0.99',22,('ok',)),('eAtr','1.00',22,('alt',)),('eAtr','1.50',22,('alt',)),('eAtr','1.51',22,('grave',))]),
 ('eCis','2 a 10 mm (0,2 a 1,0 cm)',[('eCis','0.19',22,('baixo',)),('eCis','0.20',22,('ok',)),('eCis','1.00',22,('ok',)),('eCis','1.01',22,('alto',))]),
 ('ePrg','abaixo de 6 mm (0,60 cm)',[('ePrg','0.59',20,('ok',)),('ePrg','0.60',20,('alt',)),('ePrg','0.70',25,(None,))]),
 ('eON','a partir de 4,5 mm (0,45 cm)',[('eON','0.44',22,('alt',)),('eON','0.45',22,('ok',))]),
 ('ePel','abaixo de 4 mm',[('ePel','0.39',22,('normal',)),('ePel','0.40',22,('a1',)),('ePel','0.70',22,('a23',)),('ePel','0.69',30,('normal',)),('ePel','0.70',30,('a1',)),('ePel','1.00',30,('a23',))]),
 ('eBex','normal até IG em semanas + 2 mm',[('eBex','2.20',20,('ok',)),('eBex','2.21',20,('aum',))]),
 ('eBex','megacistia maior que IG em semanas + 12 mm',[('eBex','3.20',20,('aum',)),('eBex','3.21',20,('mega',))]),
 ('eEix','45° ± 20° (25 a 65°)',[('eEix','24',22,('alt',)),('eEix','25',22,('ok',)),('eEix','65',22,('ok',)),('eEix','66',22,('alt',))]),
 ('eColo','25 mm ou menos',[('eColo','2.50',20,('curto',)),('eColo','2.51',20,('lim',)),('eColo','3.00',20,('lim',)),('eColo','3.01',20,('ok',)),('eColo','2.00',30,('red',))]),
 ('plOI','a 20 mm ou menos',[('plOI','2.00',30,('pp',)),('plOI','2.01',30,('longe',)),('plOI','1.50',20,('susp',)),('plOI','1.50',14,('precoce',))]),
]
def g_ajuda(pg):
    """'?' de explicação (achados morfológicos, placenta e colo): cada um abre o painel com título e 4 blocos, fecha
    no X, no toque fora, no Esc e no voltar; abrir e fechar não muda laudo nem estado; sem rolagem lateral em 320 px;
    e os cortes que o '?' afirma são os mesmos que o motor aplica (valor dos dois lados do corte)."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    pg.set_viewport_size({'width':320,'height':700})
    pg.evaluate("()=>{ $('bRst').click(); $('sem').value=22; $('dias').value=0; IGSRC='mao'; setModo('bio'); $('bDBP').value='5.4'; $('bCC').value='20.2'; $('bCA').value='17.6'; $('bFL').value='3.9'; $('eAtr').value='0.62'; run(); }")
    chaves=pg.evaluate("()=>Object.keys(AJUDA)")
    ok(len(chaves)==19,('número de explicações',len(chaves)))
    btn=pg.evaluate("()=>[].map.call(document.querySelectorAll('.qh'),function(b){return b.dataset.h})")
    ok(set(btn)==set(chaves),('botões × explicações',sorted(set(btn)^set(chaves))))
    antes=pg.evaluate("()=>JSON.stringify({ld:$('ldT').textContent,c:$('ldConc').textContent,st:Object.keys(ST).map(function(k){try{return JSON.stringify(ST[k])}catch(_){return '?'}})})")
    for k in chaves:
        aba=pg.evaluate("(k)=>document.querySelector('.qh[data-h=\"'+k+'\"]').closest('.pane').id",k)
        pg.locator('.tab[data-p="%s"]'%aba).click()
        pg.evaluate("(k)=>{var b=document.querySelector('.qh[data-h=\"'+k+'\"]'); for(var e=b;e;e=e.parentElement){ if(e.tagName==='DETAILS') e.open=true; } }",k)
        pg.locator('.qh[data-h="%s"]'%k).first.click()
        r=pg.evaluate("()=>({on:$('hSheet').classList.contains('on'), t:$('hTit').textContent, n:document.querySelectorAll('#hBd .hBl').length, txt:$('hBd').textContent, sw:document.documentElement.scrollWidth, w:innerWidth, sh:$('hSheet').getBoundingClientRect().height, ih:innerHeight})")
        ok(r['on'] and r['t'] and r['n']==4,('painel não abriu',k,r))
        ok(not _re.search(r'NaN|undefined|\bnull\b',r['txt']),('texto proibido no painel',k))
        ok(r['sw']<=r['w'] and r['sh']<=r['ih']*0.81,('painel largo/alto demais',k,r['sw'],r['sh']))
        modo=['x','fora','esc','voltar'][chaves.index(k)%4]
        if modo=='x': pg.locator('#hX').click()
        elif modo=='fora': pg.mouse.click(160,30)
        elif modo=='esc': pg.keyboard.press('Escape')
        else: pg.go_back(); pg.wait_for_timeout(120)
        ok(not pg.evaluate("()=>$('hSheet').classList.contains('on')"),('painel não fechou',k,modo))
        ok(pg.evaluate("()=>location.href.indexOf('127.0.0.1')>=0 && !!$('hSheet')"),('voltar saiu do app',k))
    depois=pg.evaluate("()=>JSON.stringify({ld:$('ldT').textContent,c:$('ldConc').textContent,st:Object.keys(ST).map(function(k){try{return JSON.stringify(ST[k])}catch(_){return '?'}})})")
    ok(antes==depois,('abrir/fechar mudou laudo ou estado',))
    # corte afirmado no "?" = corte do motor
    for k,txt,casos in _AJUDA_CORTES:
        corpo=pg.evaluate("(k)=>AJUDA[k].c.replace(/<[^>]+>/g,'')",k)
        ok(txt in corpo,('o "?" não afirma o corte',k,txt,corpo[:120]))
        for campo,val,ig,(esp,) in casos:
            st=pg.evaluate("""([campo,val,ig])=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=ig; $('dias').value=0; IGSRC='mao'; setModo('bio');
                if(campo==='eCT'){} $(campo).value=val; run(); var E=ST.estr||{};
                return {eAtr:E.atr,eCis:E.cis,ePrg:E.prg,eON:E.on,ePel:E.pel,eBex:E.bex,eEix:E.eix,eColo:E.colo,plOI:(E.plac&&E.plac.cls)}[campo]; }""",[campo,val,ig])
            ok(st==esp,('corte do motor ≠ "?"',k,campo,val,ig,st,esp))
    pg.set_viewport_size({'width':1024,'height':850})
    grupo('42 "?" de explicação: abre, fecha, não mexe no laudo e o corte dito = corte do motor (R15.3)',C[0],F)

# ------------------------------------------------------------------ 43 sentinela: RCF × oráculo Delphi
def g_rcf_oraculo(pg):
    """Sentinela (sem versão fixada): 160 exames de feto único montados pelos campos (PFE, CA, AU, ACM, diástole,
    uterinas, ducto, anomalia, queda entre exames). A classificação tem de bater com o consenso Delphi (Gordijn 2016 /
    ISUOG 2020, Tabela 2), escrito aqui de forma independente: RCF precoce < 32 sem = PFE/CA < p3, diástole
    ausente/reversa, ou < p10 com AU ou uterinas > p95; tardia = < p3 ou 2 de 3 (< p10, queda ≥ 50 percentis,
    AU > p95 ou CPR < p5). Também: PFE/CA em lados opostos bloqueia; a conclusão diz RCF só quando há critério."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    rnd=random.Random(43)
    for i in range(160):
        sem=rnd.choice(list(range(20,40))+[31,32,31,32]); dias=rnd.randint(0,6)
        q=rnd.choice([None,1.2,2.0,2.7,4,6,8.5,9.5,12,25,50,92,96])
        ca=rnd.choice(['3','10','n','90']) if q is None or rnd.random()<.15 else ('3' if q<3 and rnd.random()<.5 else ('10' if q<10 else rnd.choice(['n','n','90'])))
        c=dict(sem=sem,dias=dias,q=q,ca=ca,au=rnd.choice([None,'n','h']),acm=rnd.choice([None,'n','l']),di=rnd.choice(['na','pres','pres','zero','rev']),
               ut=rnd.choice([None,'n','h']),dv=rnd.choice(['na','norm','aus']),anom=rnd.random()<.1,vel=(rnd.choice([None,'d50','d50c']) if q and q<=40 else None))
        if not c['au']: c['acm']=None
        r=_rcfCaso(pg,**c); g=sem+dias/7; pre=g<32
        qq=r['pfe']['q'] if r['pfe'] else None; cf=r['caF']
        pp=qq is not None and qq<10; pg_=qq is not None and qq>90
        cp=bool(cf and cf['flag'] in ('baixo3','baixo10')); cg=bool(cf and cf['a90'])
        t3=(qq is not None and qq<3) or bool(cf and cf['flag']=='baixo3'); t10=pp or cp
        au=bool(r['au'] and r['au']['flag']=='alto'); ut=bool(r['ut'] and r['ut']['flag']=='alto'); cpr=bool(r['cpr'] and r['cpr']['b5'])
        qd=bool(r['vel'] and r['vel']['delphi']); aedf=c['di'] in ('zero','rev')
        formal = (t3 or aedf or (t10 and (au or ut))) if pre else (t3 or sum([t10,qd,au or cpr])>=2)
        if qq is not None and (pp or cp) and (pg_ or cg):
            ok(r['cls']=='bloqueado-remedir',('conflito não bloqueou',i,r['cls'])); continue
        if formal and not ((pg_ or cg) and c['anom'] and pg_):
            ok(r['cls']==('rcf-anom' if c['anom'] else 'rcf'),('RCF Delphi',i,sem,dias,c,r['cls']))
            if r['cls']=='rcf' and qq is not None: ok(('precoce' if pre else 'tardia') in r['conc'],('forma na conclusão',i,r['conc'][:120]))
        else:
            ok(r['cls'] not in ('rcf','rcf-anom'),('RCF sem critério',i,sem,dias,c,r['cls']))
            ok('feto com restrição de crescimento' not in r['conc'],('conclusão diz RCF sem critério',i))
    grupo('43 Sentinela: classificação PIG/RCF × consenso Delphi (160 exames)',C[0],F)

# ------------------------------------------------------------------ 44 R15.4: lote 1 da auditoria externa
def g_r154(pg):
    """Auditoria clínica externa (15/10/2026), lote 1: N14 perda com batimentos presentes e CCN vazio; N21 FCF sem CCN;
    N20 IP do ducto no 1º tri; P05 forma tardia com ressalva; N05 cartão AIG sem CA; N06/N07/N08/N09/N10 textos."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=4,('versão',_v))
    def tri(js): return pg.evaluate("""()=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=12; $('dias').value=0; IGSRC='mao'; run(); setViabMode('embryo'); VIA_VIAB='tv'; """+js+""" run();
        return {ld:$('ldT').textContent, card:$('viabRes').innerText}; }""")
    r=tri("$('semBcf').value='pres'; var l=$('lnkFcf1'); if(l&&l.offsetParent) l.click(); $('fcf1').value='155'; $('rON').value='pres';")
    ok('155 bpm' in r['ld'] and 'não medido' in r['ld'],('N21 FCF sem CCN',r['ld'][:200]))
    r=tri("$('semBcf').value='pres'; $('rCCN').value='6.0'; $('rDVIP').value='2.00';")
    ok('ducto venoso de 2,00' in r['ld'] and 'acima do p95' in r['ld'].split('CONCLUSÃO')[-1],('N20 IP só',r['ld'][:300]))
    r=tri("$('semBcf').value='pres'; $('rCCN').value='6.0'; $('rDVIP').value='2.00'; $('rTN').value='0.15'; $('rON').value='pres'; $('rDV').value='pos'; $('rTR').value='50'; $('rTRdur').value='menor';")
    ok('avaliados sem alterações' not in r['ld'] and 'acima do p95 da referência' in r['ld'],('N20 conclusão',r['ld'][-300:]))
    r=pg.evaluate("""()=>{ $('bRst').click(); $('sem').value=29; $('dias').value=0; IGSRC='mao'; run(); setModo('dir'); $('pDir').value='1379'; run(); return $('pRes').innerText; }""")
    ok('· AIG' not in r and 'CA não avaliada' in r,('N05 sem CA',r[:120]))
    r=pg.evaluate("""()=>{ $('bRst').click(); $('sem').value=29; $('dias').value=0; IGSRC='mao'; setModo('bio'); $('bDBP').value='7.35'; $('bCC').value='27.0'; $('bCA').value='24.6'; $('bFL').value='5.5'; run(); return {c:$('pRes').innerText, ca:ST.ca&&ST.ca.flag, q:ST.pfe&&ST.pfe.q}; }""")
    ok((('AIG' in r['c'])==(r['ca']=='ok')) or not (10<=r['q']<=90),('N05 com CA',r))
    r=pg.evaluate("""()=>{ $('bRst').click(); $('sem').value=22; $('dias').value=0; IGSRC='mao'; setModo('bio'); $('ePrg').value='0.60'; run(); return $('ldT').textContent; }""")
    ok('igual ou acima do limite de 0,60 cm' in r,('N07',))
    r=pg.evaluate("""()=>{ $('bRst').click(); $('sem').value=29; $('dias').value=0; IGSRC='mao'; run(); setModo('dir'); $('pDir').value='1078'; $('diast').value='rev'; run();
        return [].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){return l.textContent}).join('|'); }""")
    ok('sem Doppler' not in r and 'sem o IP da artéria umbilical' in r,('N08',r[:200]))
    ok('86%' not in pg.evaluate("()=>document.documentElement.innerHTML"),('N09 86%',))
    ok('duas artérias ausentes' not in pg.evaluate("()=>document.body.innerHTML"),('N06',))
    r=pg.evaluate("""()=>{ $('bRst').click(); $('sem').value=39; $('dias').value=0; IGSRC='mao'; setModo('bio'); $('eCer').value='5.0'; run(); return $('eCerRes').innerText; }""")
    ok('14–38' in r,('N10 cerebelo',r))
    r=_rcfCaso(pg,sem=34,q=6,ca='10',au='n',acm='l',di='pres')
    ok(r['cls']=='rcf' and 'da forma tardia, aplicados pela idade gestacional deste exame' in r['conc'] and 'antes de 32 semanas, a forma é precoce' in r['conc'],('P05 conclusão',r['conc'][:300]))
    ok('Forma pela IG deste exame' in r['t'],('P05 cartão',r['t'][:200]))
    grupo('44 Auditoria externa, lote 1: N05–N10, N20, N21, P05 (R15.4)',C[0],F)

# ------------------------------------------------------------------ 45 sentinela: viabilidade não afirma perda com batimentos
def g_viab_seg(pg):
    """Sentinela (N14): modo Embrião × atividade atual (presente / não avaliada / ausente) × CCN (vazio, 3 mm, 9 mm,
    16 mm) × via atual e anterior × exame anterior (saco com/sem vesícula, atividade anterior sim/não) × dias. Regras:
    atividade PRESENTE ou NÃO AVALIADA nunca produz perda gestacional no laudo; com atividade AUSENTE, CCN vazio, via
    transvaginal nos dois exames e prazo atingido (11/14 dias), o critério temporal fecha; "Só o saco" segue o prazo."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    for bcf in ('pres','','aus'):
        for ccn in ('','0.30','0.90','1.60'):
            for via in ('tv','ta'):
                for viaA in ('tv','ta'):
                    for tipo,dias in (('saccom',10),('saccom',11),('sacsem',13),('sacsem',14)):
                        for ant in ('nao','sim'):
                            r=pg.evaluate("""([bcf,ccn,via,viaA,tipo,dias,ant])=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=8; $('dias').value=0; IGSRC='mao'; run();
                                setViabMode('embryo'); VIA_VIAB=via; $('semBcf').value=bcf; $('rCCN').value=ccn;
                                $('segTipo').value=tipo; $('segDias').value=String(dias); $('segBcfAnt').value=ant; $('segViaAnt').value=viaA; run();
                                return {perda:/perda gestacional/i.test($('ldT').textContent), cls:ST.tri1?ST.tri1.cls:null}; }""",[bcf,ccn,via,viaA,tipo,dias,ant])
                            caso=(bcf,ccn,via,viaA,tipo,dias,ant)
                            if bcf in ('pres',''): ok(not r['perda'],('perda com atividade '+(bcf or 'não avaliada'),caso))
                            elif ccn=='' and via=='tv' and viaA=='tv' and dias>=(14 if tipo=='sacsem' else 11):
                                ok(r['perda'],('temporal não fechou com embrião sem atividade',caso))
                            elif ccn=='' and ant=='nao' and not (via=='tv' and viaA=='tv'):
                                ok(not r['perda'],('perda sem via transvaginal nos dois exames',caso))
    grupo('45 Sentinela: viabilidade nunca afirma perda com atividade cardíaca presente ou não avaliada (N14)',C[0],F)

# ------------------------------------------------------------------ 46 R15.5: lote 2 da auditoria externa
def g_r155(pg):
    """Lote 2: N01 marcador 'isolado' só sem anomalia estrutural/RCF; N02 TAPS pelo critério Delphi não é 'no limite';
    N03 estágio 3 de TAPS com ducto alterado no doador (qualquer feto, A ou B); N13 alerta gemelar sem os dois pesos."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=5,('versão',_v))
    base="""$('bRst').click(); $('sem').value=22; $('dias').value=0; IGSRC='mao'; setModo('bio'); $('ePrg').value='0.40'; $('eUme').value='3.50';
       $('mFoco').value='pres'; $('mInt').value='aus'; $('mCpc').value='aus'; $('mAu').value='aus'; $('ePel').value='0.30';
       ['eCal','ePar2','eBexUTD','eUreUTD','eOligoUrin'].forEach(function(i){ var e=$(i); if(e){ var o=[].map.call(e.options,function(x){return x.value}); e.value=o.indexOf('nao')>=0?'nao':(o.indexOf('norm')>=0?'norm':o[1]); } });"""
    def guia(extra): return pg.evaluate("()=>{"+base+extra+" run(); return ($('guiaBox').innerText||''); }")
    g0=guia("")
    ok('isolado entre os itens registrados' in g0 and 'não indica' in g0,('isolado limpo',g0[-300:]))
    g1=guia("$('eAtr').value='1.30';")
    ok('não é isolado' in g1 and 'ventriculomegalia' in g1 and 'não indica' not in g1,('isolado com VM',g1[-300:]))
    g2=guia("$('anom').checked=true;")
    ok('não é isolado' in g2,('isolado com anomalia marcada',g2[-200:]))
    def gem(js): return pg.evaluate("""()=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=28; $('dias').value=0; IGSRC='mao'; $('gemelar').checked=true; $('corion').value='mc'; run(); """+js+""" run();
        return {ld:$('ldT').textContent, sint:$('sintRes').innerText}; }""")
    psv="$('lnkPsv').click(); $('psv').value='%s'; %s run(); trocaFeto('B'); var l=$('lnkPsv'); if(l.offsetParent) l.click(); $('psv').value='%s'; %s run(); trocaFeto('A');"
    r=gem(psv%('65.7',"$('dvip').value='2.00';",'25.6',""))
    ok('estágio 3' in r['ld'] and 'TAPS' in r['sint'],('N03 IP do ducto do doador A',r['ld'][-400:]))
    r=gem(psv%('25.6',"",'65.7',"$('dv').value='aus';"))
    ok('estágio 3' in r['ld'],('N03 ducto do doador B (outro feto)',r['ld'][-400:]))
    r=gem(psv%('65.7',"",'25.6',""))
    ok('estágio 2' in r['ld'],('TAPS 2 sem ducto',r['ld'][-300:]))
    ok('TAPS' in r['sint'] and 'falta o peso' in r['sint'],('N13 sem pesos',r['sint'][:200]))
    r=gem(psv%('65.7',"$('pDir').value='';",'25.6',"setModo('dir'); $('pDir').value='1200';"))
    ok('TAPS' in r['sint'],('N13 só um peso',r['sint'][:200]))
    r=gem(psv%('80.4',"",'40.2',""))
    ok('no limite' not in r['ld'] and 'consenso Delphi' in r['ld'] and 'TAPS pelo consenso Delphi' in r['sint'],('N02',r['ld'][-300:],r['sint'][:120]))
    grupo('46 Auditoria externa, lote 2: marcador isolado, TAPS (Delphi, estágio 3 com ducto), alerta gemelar sem pesos (R15.5)',C[0],F)

# ------------------------------------------------------------------ 47 R15.6: lote 3 da auditoria externa
def g_r156(pg):
    """Lote 3: N04 UTD A1 pendente; N18 embrião até 10+6; N19 FCF 10+0–10+2 sem percentil; P02 colo 16+0–23+6;
    P03 prega 16+0–24+6; N15 casas decimais no corte; N16 cartão dimensional após critério temporal; N17 unidade; N12."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=6,('versão',_v))
    ld=pg.evaluate("()=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=22; $('dias').value=0; IGSRC='mao'; setModo('bio'); $('ePel').value='0.50'; run(); return $('ldT').textContent; }")
    ok('na faixa de UTD A1; classificação UTD completa pendente' in ld and 'classificada como UTD A1' not in ld,('N04',ld[-300:]))
    def tri(sem,dias,js): return pg.evaluate("""([s,d])=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=s; $('dias').value=d; IGSRC='mao'; run(); setViabMode('embryo'); VIA_VIAB='tv'; """+js+""" run();
        return {ld:$('ldT').textContent, v:$('viabRes').innerText, f:($('fcf1Res')||{}).innerText||''}; }""",[sem,dias])
    r=tri(10,6,"$('semBcf').value='pres'; $('rCCN').value='4.0';"); ok('Embrião com' in r['ld'],('N18 10+6',r['ld'][:120]))
    r=tri(11,0,"$('semBcf').value='pres'; $('rCCN').value='4.5';"); ok('Feto com' in r['ld'],('N18 11+0',r['ld'][:120]))
    r=tri(10,1,"$('semBcf').value='pres'; $('rCCN').value='3.4'; var l=$('lnkFcf1'); if(l&&l.offsetParent) l.click(); $('fcf1').value='155';")
    ok('Sem faixa publicada de 10+0 a 10+2' in r['f'] and 'Faixa nesta idade' not in r['f'],('N19 10+1',r['f'][:200]))
    r=tri(10,3,"$('semBcf').value='pres'; $('rCCN').value='3.8'; var l=$('lnkFcf1'); if(l&&l.offsetParent) l.click(); $('fcf1').value='155';")
    ok('Faixa nesta idade: 157 a 176 bpm' in r['f'],('N19 10+3 classifica',r['f'][:200]))
    r=tri(8,0,"$('semBcf').value='aus'; $('rCCN').value='0.699';"); ok('6,99 mm' in r['ld'],('N15 CCN 6,99',r['ld'][-200:]))
    r=tri(8,0,"$('semBcf').value='aus'; $('rCCN').value='0.70';"); ok('7,0 mm' in r['ld'],('N15 CCN 7,0',r['ld'][-200:]))
    r=tri(7,0,"setViabMode('sac_only'); $('dmsg').value='2.00'; $('segTipo').value='saccom'; $('segDias').value='11'; $('segBcfAnt').value='nao'; $('segViaAnt').value='tv';")
    ok('Pela comparação com o exame anterior' in r['v'] and 'perda gestacional' in r['ld'].lower(),('N16',r['v'][:150]))
    r=tri(8,0,"$('semBcf').value='aus'; $('rCCN').value='0.90'; $('segTipo').value='saccom'; $('segDias').value='11'; $('segBcfAnt').value='nao'; $('segViaAnt').value='tv';")
    ok('CCN de 9,0 mm' in r['ld'] and 'comparação' not in r['v'],('R15.7: perda pela medida mantida',r['ld'][-200:],r['v'][:120]))
    r=tri(8,0,"$('semBcf').value='aus'; $('segTipo').value='saccom'; $('segDias').value='3'; $('segBcfAnt').value='sim'; $('segViaAnt').value='tv';")
    ok('Pela comparação' in r['v'] and 'Meça' not in r['v'],('R15.7: cessação sem CCN',r['v'][:150]))
    r=pg.evaluate("""()=>{ $('bRst').click(); setUnidade('mm'); $('sem').value=8; $('dias').value=0; IGSRC='mao'; run(); setViabMode('embryo'); $('rCCN').value='1'; run(); var t=$('viabRes').innerText; setUnidade('cm'); return t; }""")
    ok('milímetros' in r,('N17',r[:150]))
    def est(campo,val,s,d): return pg.evaluate("""([c,v,s,d])=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=s; $('dias').value=d; IGSRC='mao'; setModo('bio'); $(c).value=v; run(); var E=ST.estr||{}; return c==='eColo'?E.colo:E.prg; }""",[campo,val,s,d])
    for s,d,esp in ((15,6,'red'),(16,0,'curto'),(23,6,'curto'),(24,0,'red')): ok(est('eColo','2.00',s,d)==esp,('P02 colo',s,d,esp))
    for s,d,esp in ((15,6,None),(16,0,'alt'),(24,6,'alt'),(25,0,None)): ok(est('ePrg','0.70',s,d)==esp,('P03 prega',s,d,esp))
    r=pg.evaluate("""()=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=30; $('dias').value=0; IGSRC='mao'; run(); setModo('dir'); $('pDir').value='1200';
        $('dtHojeD').value='11';$('dtHojeM').value='10';$('dtHojeY').value='2026'; $('vPeso').value='800'; $('vD').value='20'; $('vM').value='9'; $('vY').value='2026';
        ['dtHojeD','dtHojeM','dtHojeY','vPeso','vD','vM','vY'].forEach(function(i){$(i).dispatchEvent(new Event('input',{bubbles:true}));}); run(); return $('vRes').innerText; }""")
    ok('a CA não é comparada' in pg.evaluate("()=>[...document.querySelectorAll('.hint')].map(x=>x.textContent).join(' ')"),('N12',r[:200]))
    grupo('47 Auditoria externa, lote 3: UTD A1 pendente, embrião/feto, FCF 10+0–10+2, janelas, casas no corte (R15.6)',C[0],F)

# ------------------------------------------------------------------ 48 R15.8: Nova paciente + faixa normal no campo
def g_r158(pg):
    """Nova paciente em 1 toque (sem confirm), Desfazer 6 s devolve o exame idêntico e some ao digitar; aviso de salto
    de IG (> 4 semanas com medidas; não pisca ao digitar; não dispara ao datar pela biometria); faixa normal sob o
    campo vazio: cada corte mostrado, digitado no campo de verdade, cai do lado certo no motor (cm e mm, 14 a 40 sem);
    Doppler/CA = mesmo número de "Valores da IG"; nada disso entra no laudo; manifesto ligado."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=8,('versão',_v))
    ok(pg.evaluate("()=>{var l=document.querySelector('link[rel=manifest]'); return !!l && l.getAttribute('href')==='manifest.json';}"),'manifesto ligado')
    dlg=[]; pg.on('dialog',lambda d: dlg.append(d.message))
    # --- Nova paciente + Desfazer: 12 exames sorteados, laudo/estado idênticos após desfazer
    r=pg.evaluate("""()=>{var F=[],n=0; function ck(c,m){n++; if(!c) F.push(m);}
      var s=8080; function rnd(){s=(s*16807)%2147483647; return s/2147483647;}
      for(var i=0;i<12;i++){
        $('bRst').click(); setUnidade(rnd()<0.5?'cm':'mm'); escondeDesfazer();
        var g=20+Math.floor(rnd()*19); $('sem').value=g; $('dias').value=Math.floor(rnd()*7); IGSRC='mao'; setModo('bio');
        var mm=(UNIDADE==='mm')?10:1;
        $('bDBP').value=((g*0.25)*mm).toFixed(mm>1?1:2); $('bCC').value=((g*0.9)*mm).toFixed(mm>1?1:2);
        $('bCA').value=((g*0.85)*mm).toFixed(mm>1?1:2); $('bFL').value=((g*0.19)*mm).toFixed(mm>1?1:2);
        $('auip').value=(0.7+rnd()*0.8).toFixed(2); $('acmip').value=(1.1+rnd()*1.0).toFixed(2); $('mbv').value=((2+rnd()*6)*mm).toFixed(1);
        if(rnd()<0.5) $('eAtr').value=((0.5+rnd()*0.8)*mm).toFixed(mm>1?1:2);
        run(); var ld=$('ldT').textContent, est=JSON.stringify(ST.pfe||null)+JSON.stringify(ST.au||null), u=UNIDADE;
        $('bRst').click();
        ck($('sem').value===''&&$('auip').value===''&&$('bCA').value==='',['limpou',i]);
        ck($('undoBar').className.indexOf(' on')>0,['barra Desfazer',i]);
        $('undoBt').click();
        ck($('ldT').textContent===ld,['laudo idêntico após desfazer',i]); ck(JSON.stringify(ST.pfe||null)+JSON.stringify(ST.au||null)===est,['estado idêntico',i]);
        ck($('undoBar').className.indexOf(' on')<0,['barra some após desfazer',i]);
      }
      // digitar descarta a cópia (nunca sobrescreve a nova paciente)
      $('sem').value=30;$('dias').value=0;IGSRC='mao';$('auip').value='1.00';run(); $('bRst').click();
      $('sem').value='2'; $('sem').dispatchEvent(new Event('input',{bubbles:true}));
      ck($('undoBar').className.indexOf(' on')<0 && UNDO_SNAP===null,'digitar descarta o desfazer');
      // a barra só vive com a tela vazia: dados de volta (mesmo sem evento de digitação) a fecham
      $('sem').value=30;$('dias').value=0;IGSRC='mao';$('auip').value='1.00';run(); $('bRst').click(); ck(UNDO_SNAP!==null,'barra após limpar');
      $('sem').value=31; run(); ck($('undoBar').className.indexOf(' on')<0 && UNDO_SNAP===null,'dados de volta fecham o desfazer');
      // exame vazio: sem barra, só aviso
      $('bRst').click(); escondeDesfazer(); $('bRst').click();
      ck($('undoBar').className.indexOf(' on')<0 && $('toast').textContent.indexOf('próxima paciente')>=0,'vazio: sem desfazer');
      return {n:n,F:F};}""")
    C[0]+=r['n']; F.extend(r['F'])
    ok(not dlg,('nenhum confirm()',dlg[:2]))
    # --- expira em 6 s
    pg.evaluate("()=>{ $('bRst').click(); $('sem').value=30;$('dias').value=0;IGSRC='mao';$('auip').value='1.00';run(); $('bRst').click(); }")
    pg.wait_for_timeout(6300); ok(pg.evaluate("()=>$('undoBar').className.indexOf(' on')<0 && UNDO_SNAP===null"),'desfazer expira em 6 s')
    # --- salto de IG
    def ig(js,esp=1500):
        pg.evaluate("()=>{"+js+"}"); pg.wait_for_timeout(esp); return pg.evaluate("()=>!$('igSalto').hidden")
    pg.evaluate("()=>{ $('bRst').click(); escondeDesfazer(); }")
    ok(not ig("$('sem').value=28;$('dias').value=0;IGSRC='mao';run(); $('auip').value='1.00'; $('auip').dispatchEvent(new Event('input',{bubbles:true})); run();",300),'sem salto: sem aviso')
    ok(not ig("$('sem').value=3; run();",300),'digitando "3": não pisca antes de 1,2 s')
    ok(not ig("$('sem').value=32; run();"),'4 semanas exatas: sem aviso')
    ok(ig("$('sem').value=32;$('dias').value=1; run();"),'4+1 semanas: aviso')
    ok(not ig("$('igSaltoMesma').click();",100),'Mesma paciente: some')
    r=pg.evaluate("()=>{ IG_REF=null; $('sem').value=30;$('dias').value=0;IGSRC='mao'; run(); $('sem').value=36; run(); return true; }"); pg.wait_for_timeout(1500)
    r=pg.evaluate("()=>{ var vis=!$('igSalto').hidden; $('igSaltoNova').click(); return {vis:vis, sem:$('sem').value, dias:$('dias').value, au:$('auip').value, src:IGSRC}; }")
    ok(r['vis'] and r['sem']=='36' and r['au']=='' and r['src']=='mao',('Nova paciente do aviso mantém a IG digitada',r))
    ok(not ig("$('bRst').click(); escondeDesfazer(); $('sem').value=30;$('dias').value=0;IGSRC='mao';run(); $('auip').value='1.00'; $('auip').dispatchEvent(new Event('input',{bubbles:true})); run(); IGSRC='bio'; $('sem').value=24; run();"),'datar pela biometria não é salto')
    ok(not ig("$('bRst').click(); escondeDesfazer();",100),'Nova paciente zera o aviso')
    # --- faixa normal: corte mostrado = corte do motor (cm e mm; 14 a 40 semanas)
    r=pg.evaluate("""()=>{var F=[],n=0; function ck(c,m){n++; if(!c) F.push(m);}
      function txt(id){ var e=$(id+'Ig')||$(id+'Fx'); return e?e.textContent:''; }
      function nums(t){ return (t.match(/\\d+(?:,\\d+)?/g)||[]).map(function(x){return x.replace(',','.');}); }
      function kOf(str){ return UNIDADE==='mm'?Math.round(parseFloat(str)*10):Math.round(parseFloat(str)*100); }
      function fs(k){ return UNIDADE==='mm'?(k/10).toFixed(1):(k/100).toFixed(2); }
      function prep(td,u){ $('bRst').click(); escondeDesfazer(); setUnidade(u); $('sem').value=Math.floor(td/7); $('dias').value=td%7; IGSRC='mao'; setModo('bio'); run(); }
      function flag(id,k){ $(id).value=fs(k); run(); var E=ST.estr||{}, r;
        if(id==='eCer') r=E.cer; else if(id==='eDbo') r=E.dbo; else if(id==='eDio') r=E.dio;
        else if(/^e(Ume|Rad|Uln|Tib|Fib)$/.test(id)) r=(ST.ossosQ[id]||{}).flag;
        else if(id==='eAtr') r=E.atr; else if(id==='eCis') r=E.cis; else if(id==='ePrg') r=E.prg; else if(id==='eON') r=E.on;
        else if(id==='ePel') r=E.pel; else if(id==='eColo') r=E.colo; else if(id==='bCA') r=ST.ca?(ST.ca.flag+(ST.ca.acima90?'+90':'')):null;
        $(id).value=''; return r; }
      var vazios=0;
      ['cm','mm'].forEach(function(u){
        for(var g=98; g<=280; g+=10){
          prep(g,u);
          FX_IDS.forEach(function(id){ var t=txt(id); vazios++; ck(t.length>0,['faixa vazia',id,g,u]); ck($('ldT').textContent.indexOf(t)<0||t.length<4,['faixa no laudo',id]); });
          // tabelas (busca discreta): menor e maior normal, e o vizinho de fora
          ['eCer','eDbo','eDio'].forEach(function(id){ var t=txt(id); if(t.indexOf('sem referência')>=0) return;
            var x=nums(t).slice(-2); var lo=kOf(x[0]), hi=kOf(x[1]);
            ck(flag(id,lo)==='ok' && flag(id,hi)==='ok',['dentro',id,g,u,t]); ck(flag(id,lo-1)==='baixo' && flag(id,hi+1)==='alto',['fora',id,g,u,t]); });
          ['eUme','eRad','eUln','eTib','eFib'].forEach(function(id){ var t=txt(id); if(t.indexOf('sem referência')>=0) return;
            var k=kOf(nums(t)[0]); ck(flag(id,k)!=='baixo' && flag(id,k-1)==='baixo',['osso curto',id,g,u,t]); });
          (function(){ var t=txt('bCA'); if(t.indexOf('sem referência')>=0) return; var x=nums(t).slice(-2), lo=kOf(x[0]), hi=kOf(x[1]);
            ck(flag('bCA',lo)==='ok' && flag('bCA',hi)==='ok' && flag('bCA',lo-1)==='baixo10' && flag('bCA',hi+1)==='ok+90',['CA p10–p90',g,u,t]); })();
          // cortes fixos e janelas
          var k100=kOf(u==='mm'?'10':'1'); ck(flag('eAtr',k100-1)==='ok' && flag('eAtr',k100)==='alt',['átrio',g,u]);
          ck(flag('eCis',kOf(u==='mm'?'2':'0.2'))==='ok' && (u==='mm' || flag('eCis',kOf('0.19'))==='baixo') && flag('eCis',kOf(u==='mm'?'10.1':'1.01'))==='alto',['cisterna',g,u]);
          var tp=txt('ePrg'); if(tp.indexOf('normal')===0){ var kp=kOf(nums(tp)[0]); ck(flag('ePrg',kp-1)==='ok' && flag('ePrg',kp)==='alt',['prega',g,u]); } else ck(flag('ePrg',kOf(u==='mm'?'8':'0.8'))==null,['prega fora da janela',g,u]);
          var to=txt('eON'); if(to.indexOf('normal')===0){ var ko=kOf(nums(to)[0]); ck(flag('eON',ko)==='ok' && flag('eON',ko-1)==='alt',['osso nasal',g,u]); } else ck(flag('eON',kOf(u==='mm'?'3':'0.3'))==null,['ON fora da janela',g,u]);
          var tl=txt('ePel'); if(tl.indexOf('normal')===0){ var kl=kOf(nums(tl)[0]); ck(flag('ePel',kl-1)==='normal' && flag('ePel',kl)!=='normal',['pelve',g,u,tl]); }
          var tc=txt('eColo'), xc=nums(tc);
          if(tc.indexOf('adequado')>=0){ ck(flag('eColo',kOf(xc[0]))==='curto' && flag('eColo',kOf(xc[0])+1)==='lim' && flag('eColo',kOf(xc[1]))==='lim' && flag('eColo',kOf(xc[1])+1)==='ok',['colo janela',g,u,tc]); }
          else { ck(flag('eColo',kOf(xc[0]))==='red' && flag('eColo',kOf(xc[0])+1)==='ok',['colo fora',g,u,tc]); }
          // Doppler e CA: o mesmo número da folha "Valores da IG"
          var L=vigLimites(getGA());
          if(L.au) ck(txt('auip').indexOf(fxN(L.au.p95/100,2))>=0,['AU = Valores da IG',g]);
          if(L.acm) ck(txt('acmip').indexOf(fxN(L.acm.p5/100,2))>=0,['ACM = Valores da IG',g]);
          if(L.dv) ck(txt('dvip').indexOf(fxN(L.dv.p95/100,2))>=0,['DV = Valores da IG',g]);
          if(L.ut) ck(txt('utD').indexOf(fxN(L.ut.p95/200,3))>=0,['UT = Valores da IG',g]);
        }
      });
      // com valor: a linha volta a ser do resultado; sem IG: pede a IG; líquido nos cortes de laClsMbv/laClsIla
      prep(210,'cm'); $('auip').value='1.00'; $('eCer').value='3.80'; run();
      ck($('auipFx').textContent==='' && txt('eCer').indexOf('p5–p95')<0,'com valor some a faixa');
      $('bRst').click(); escondeDesfazer(); run(); ck(txt('eCer').indexOf('defina a IG')===0 && txt('eAtr').indexOf('normal')===0,'sem IG');
      ck(laClsMbv(2)==='normal'&&laClsMbv(1.9)==='oligo'&&laClsMbv(8)==='poli'&&laClsIla(5)==='normal'&&laClsIla(24)==='poli','líquido = cortes do motor');
      return {n:n,F:F,v:vazios};}""")
    C[0]+=r['n']; F.extend(r['F'][:30])
    grupo('48 Nova paciente (1 toque + Desfazer), aviso de salto de IG, faixa normal no campo = corte do motor (R15.8)',C[0],F)

# ------------------------------------------------------------------ 49 R15.9: tamanho do feto junto do peso + quadro "IG pela biometria"
def g_r159(pg):
    """Tamanho do feto aparece logo abaixo do peso, só com o peso calculado (biometria completa) e fêmur 3–9 cm; some sem
    peso, em peso informado direto e em Nova paciente; nunca no laudo. O quadro "IG pela biometria" não mostra mais
    "CC e fêmur necessários" (some), mas volta com o botão "Datar pela biometria" quando CC e fêmur existem; sem IG e
    com biometria completa o botão continua oferecido."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=9,('versão',_v))
    r=pg.evaluate("""()=>{var F=[],n=0; function ck(c,m){n++; if(!c) F.push(m);}
      var s=1590; function rnd(){s=(s*16807)%2147483647; return s/2147483647;}
      function st(){ return {box:$('igRes').className, bt:$('igRes').textContent, comp:!$('pTam').hidden, pfe:!!ST.pfe, btn:$('bBioApply').style.display}; }
      // ordem no DOM: tamanho do feto depois do cartão de peso e antes do quadro da IG
      ck($('pCalc').contains($('pTam')) && ($('pCalc').compareDocumentPosition($('igRes'))&4)>0,'tamanho dentro do quadro do peso (R15.10), antes do quadro da IG');
      for(var i=0;i<60;i++){
        $('bRst').click(); escondeDesfazer(); setUnidade('cm'); setModo('bio');
        var ig=(rnd()<0.5), g=20+Math.floor(rnd()*19);
        if(ig){ $('sem').value=g; $('dias').value=Math.floor(rnd()*7); IGSRC='mao'; }
        var dbp=(g*0.25).toFixed(2), cc=(g*0.9).toFixed(2), ca=(g*0.85).toFixed(2), fl=(g*0.19).toFixed(2);
        // 1) nada: sem quadro, sem tamanho
        run(); var a=st(); ck(a.box.indexOf(' on')<0 && !a.comp,['vazio',i,a]);
        // 2) só fêmur: sem tamanho e, sem IG, sem o aviso "necessários"
        $('bFL').value=fl; run(); a=st(); ck(!a.comp && a.bt.indexOf('necessários')<0 && a.bt.indexOf('Falta')<0,['só fêmur',i,a]);
        // 3) CC + fêmur sem IG: quadro com botão Datar
        $('bCC').value=cc; run(); a=st();
        if(!ig){ ck(a.btn==='' && a.bt.indexOf('IG pela biometria')>=0,['CC+fêmur sem IG: botão Datar',i,a]); }
        // 4) biometria completa
        $('bDBP').value=dbp; $('bCA').value=ca; run(); a=st();
        ck(a.comp===a.pfe,['tamanho acompanha o peso',i,a]);
        if(ig){ ck(a.pfe && a.comp,['IG + biometria completa: peso e tamanho',i,a]); ck(ST.comp>20 && ST.comp<70,['comprimento plausível',i,ST.comp]); }
        ck($('ldT').textContent.toLowerCase().indexOf('tamanho do beb')<0 && $('ldT').textContent.indexOf('Vintzileos')<0,['laudo limpo',i]);
        // 5) apaga a CA: peso some e o tamanho acompanha
        $('bCA').value=''; $('bDBP').value=''; run(); a=st(); ck(a.comp===a.pfe,['sem CA/DBP: tamanho acompanha o peso',i,a]);
      }
      // peso informado direto: sem tamanho
      $('bRst').click(); escondeDesfazer(); $('sem').value=32;$('dias').value=0;IGSRC='mao'; setModo('dir'); $('pDir').value='1800'; run();
      ck(!st().comp,'peso direto: sem tamanho'); setModo('bio');
      // Nova paciente apaga a linha
      $('sem').value=32;$('dias').value=0;IGSRC='mao';$('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='26.40';$('bFL').value='6.10';run(); ck(st().comp,'completa: tamanho aparece');
      $('bRst').click(); ck(!st().comp && st().box.indexOf(' on')<0,'Nova paciente zera tamanho e quadro');
      return {n:n,F:F};}""")
    C[0]+=r['n']; F.extend(r['F'][:20])
    grupo('49 Tamanho do feto junto do peso (só com biometria completa); quadro "IG pela biometria" sem aviso de falta (R15.9)',C[0],F)

# ------------------------------------------------------------------ 50 R15.10: sem gravação; IG → DBP; mm com 1 casa; campo no meio
def g_r1510(pg):
    """Exame não é mais gravado (nem a barra "Exame não finalizado"; exame salvo por versão anterior é apagado ao abrir);
    IG digitada pelo teclado leva o cursor ao primeiro campo vazio da biometria (troca para Medidas; não no 1º tri, não com
    peso informado, não com biometria completa); em mm a biometria avança com 1 casa decimal (inteiro não pula; cm segue 2
    casas); o campo que recebe o cursor fica no meio da parte visível (entre o cabeçalho fixo e a borda de baixo)."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=10,('versão',_v))
    def novo():
        pg.evaluate("()=>{$('bRst').click(); escondeDesfazer(); setUnidade('cm'); setModo('bio'); window.scrollTo(0,0); var t=document.querySelector('.tab[data-p=\"p0\"]'); if(t) t.click(); if(document.activeElement) document.activeElement.blur();}")
        pg.wait_for_timeout(120)
    def ativo(): return pg.evaluate("()=>[document.activeElement&&document.activeElement.id, (document.querySelector('.tab.on')||{}).dataset.p]")
    # 1) sem gravação
    novo(); pg.click('#sem'); pg.keyboard.type('30'); pg.keyboard.type('1'); pg.keyboard.type('7.90'); pg.wait_for_timeout(1000)
    ok(pg.evaluate("()=>{try{return localStorage.getItem(PKEY)}catch(e){return 'erro'}}") is None,'exame gravado no aparelho')
    pg.evaluate("()=>{var o=coletaEstado(); o.t=Date.now(); localStorage.setItem(PKEY,JSON.stringify(o));}")
    pg.reload(); pg.wait_for_timeout(500)
    r=pg.evaluate("()=>[$('recBar').style.display, localStorage.getItem(PKEY), $('bDBP').value, $('sem').value]")
    ok(r[0]=='none' and r[1] is None and r[2]=='' and r[3]=='',('barra/recuperação após recarregar',r))
    # 2) IG → primeiro campo vazio da biometria
    novo(); pg.click('#sem'); pg.keyboard.type('32'); a=ativo(); ok(a[0]=='dias',('semanas → dias',a))
    pg.keyboard.type('2'); a=ativo(); ok(a==['bDBP','p1'],('IG → DBP em Medidas',a))
    pg.keyboard.type('8.10'); a=ativo(); ok(a[0]=='bCC',('DBP 2 casas → CC (cm)',a))
    for t_ in ('p2','p6','p3'):   # IG de outra aba também leva à biometria
        novo(); pg.evaluate("()=>document.querySelector('.tab[data-p=\"%s\"]').click()"%t_); pg.click('#sem'); pg.keyboard.type('28'); pg.keyboard.type('0')
        a=ativo(); ok(a[0]=='bDBP' and a[1]==('p6' if t_=='p6' else 'p1'),('IG digitada na aba (na Morfologia a biometria está lá)',t_,a))
    novo(); pg.evaluate("()=>{$('bDBP').value='8.10';$('bCC').value='29.50';run();}"); pg.click('#sem'); pg.keyboard.type('32'); pg.keyboard.type('3')
    a=ativo(); ok(a[0]=='bCA',('vai ao primeiro VAZIO',a))
    novo(); pg.evaluate("()=>{$('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='26.40';$('bFL').value='6.10';run();}")
    pg.click('#sem'); pg.keyboard.press('Control+A'); pg.keyboard.type('32'); pg.keyboard.type('4'); a=ativo(); ok(a==['dias','p0'],('biometria completa: não mexe',a))
    novo(); pg.click('#sem'); pg.keyboard.type('12'); pg.keyboard.type('3'); a=ativo(); ok(a[0]=='dias',('1º tri: não pula',a))
    novo(); pg.evaluate("()=>setModo('dir')"); pg.click('#sem'); pg.keyboard.type('32'); pg.keyboard.type('2'); a=ativo(); ok(a[0]=='dias',('peso informado: não pula',a)); pg.evaluate("()=>setModo('bio')")
    novo(); pg.click('#sem'); pg.keyboard.type('32'); pg.keyboard.type('9'); a=ativo(); ok(a[0]=='dias',('dias inválido: não pula',a))
    r=pg.evaluate("()=>{$('bRst').click(); $('sem').value=32; $('dias').value=2; $('dias').dispatchEvent(new Event('input',{bubbles:true})); return document.activeElement&&document.activeElement.id;}")
    ok(r!='bDBP',('evento sintético não pode mover o cursor',r))
    # 3) mm: 1 casa avança, inteiro não; cm segue 2 casas
    for campo,prox,mm,cm1,cm2 in (('bDBP','bCC','81.5','8.1','8.10'),('bCC','bCA','295.4','29.5','29.50'),('bCA','bFL','264.0','26.4','26.40')):
        novo(); pg.evaluate("()=>{$('sem').value=32;$('dias').value=2;IGSRC='mao';run();document.querySelector('.tab[data-p=\"p1\"]').click();}")
        pg.evaluate("()=>setUnidade('mm')"); pg.click('#'+campo); pg.keyboard.type(mm.split('.')[0]); a=ativo(); ok(a[0]==campo,('mm inteiro não pula',campo,a))
        pg.keyboard.type('.'+mm.split('.')[1]); a=ativo(); ok(a[0]==prox,('mm 1 casa → próximo',campo,a))
        pg.evaluate("()=>{setUnidade('cm'); $('%s').value='';}"%campo); pg.click('#'+campo); pg.keyboard.type(cm1); a=ativo(); ok(a[0]==campo,('cm 1 casa não pula',campo,a))
        pg.keyboard.type(cm2[-1]); a=ativo(); ok(a[0]==prox,('cm 2 casas → próximo',campo,a))
    novo()
    # 4) campo no meio da parte visível (tela baixa = teclado aberto)
    vp=pg.viewport_size; pg.set_viewport_size({'width':390,'height':470})
    alvos=[('p1','bFL'),('p1','bCA'),('p6','eFib'),('p6','eCer'),('p2','auip'),('p2','utE'),('p2','acmip')]
    for t_,campo in alvos:
        for modo in ('focaJa','foco','toque'):
            pg.evaluate("()=>{$('bRst').click(); escondeDesfazer(); $('sem').value=32;$('dias').value=2;IGSRC='mao';run(); document.querySelector('.tab[data-p=\"%s\"]').click();}"%t_)
            pg.wait_for_timeout(500)
            pg.evaluate("()=>{if(document.activeElement) document.activeElement.blur(); window.scrollTo(0,%s);}"%('document.body.scrollHeight' if modo!='toque' else '0'))
            pg.wait_for_timeout(250)
            if modo=='focaJa': pg.evaluate("()=>focaJa('%s')"%campo)
            elif modo=='foco': pg.evaluate("()=>$('%s').focus()"%campo)
            else: pg.click('#'+campo)
            pg.wait_for_timeout(900)
            r=pg.evaluate("""()=>{var e=$('%s'), H=innerHeight, c=document.querySelector('.topo').getBoundingClientRect().bottom, b=H;
              var tb=document.querySelector('.tabs'); if(tb&&getComputedStyle(tb).position==='fixed'){var rt=tb.getBoundingClientRect(); if(rt.height>0&&rt.top>c+80) b=Math.min(b,rt.top);}
              var r=e.getBoundingClientRect(), m=r.top+r.height/2, A=b-c, maxY=document.documentElement.scrollHeight-H;
              return {m:Math.round(m-c), lo:Math.round(A*0.20)-6, hi:Math.round(A*0.65)+6, y:Math.round(scrollY), maxY:maxY, vis:(r.top>=c-1&&r.bottom<=b+1), at:document.activeElement===e};}"""%campo)
            no_limite = r['y']<=1 or r['y']>=r['maxY']-1   # rolagem no limite da página: não há como centrar mais
            # R15.14: o campo fica na FAIXA do meio (20%–65% da área visível); dentro dela a tela não se mexe
            ok(r['at'] and r['vis'] and (r['lo']<=r['m']<=r['hi'] or no_limite),('campo fora da faixa do meio',t_,campo,modo,r))
    pg.set_viewport_size(vp); novo()
    # 5) teclado do iPhone simulado (visualViewport 330 px menor): o campo fica no meio da parte ACIMA do teclado
    pk=pg.context.browser.new_page(viewport={'width':390,'height':844})
    pk.add_init_script("""window.__KB=330; Object.defineProperty(window,'visualViewport',{configurable:true,get:function(){
      return {get height(){return innerHeight-window.__KB;}, offsetTop:0, get width(){return innerWidth;}, addEventListener:function(){}, removeEventListener:function(){}};}});""")
    pk.goto(pg.url); pk.wait_for_timeout(500)
    for t_,campo in alvos:
        for modo in ('focaJa','toque'):
            pk.evaluate("()=>{if(document.activeElement) document.activeElement.blur(); $('bRst').click(); escondeDesfazer(); $('sem').value=32;$('dias').value=2;IGSRC='mao';run(); document.querySelector('.tab[data-p=\"%s\"]').click();}"%t_)
            pk.wait_for_timeout(500); pk.evaluate("()=>window.scrollTo(0,0)"); pk.wait_for_timeout(200)
            if modo=='focaJa': pk.evaluate("()=>focaJa('%s')"%campo)
            else: pk.click('#'+campo)
            pk.wait_for_timeout(900)
            r=pk.evaluate("""()=>{var e=$('%s'), b=innerHeight-window.__KB, c=document.querySelector('.topo').getBoundingClientRect().bottom;
              var r=e.getBoundingClientRect(), m=r.top+r.height/2, A=b-c, maxY=document.documentElement.scrollHeight-innerHeight;
              return {m:Math.round(m-c), lo:Math.round(A*0.20)-6, hi:Math.round(A*0.65)+6, y:Math.round(scrollY), maxY:maxY, vis:(r.top>=c-1&&r.bottom<=b+1)};}"""%campo)
            no_limite = r['y']<=1 or r['y']>=r['maxY']-1
            ok(r['vis'] and (r['lo']<=r['m']<=r['hi'] or no_limite),('teclado: campo fora da faixa do meio da parte visível',t_,campo,modo,r))
    pk.close()
    # 6) visual escolhido: tamanho dentro do quadro do peso; cabeçalho enxuto (≤ 205 px no topo, era 225) com toque ≥ 44 px no tema
    novo(); r=pg.evaluate("""()=>{$('sem').value=32;$('dias').value=2;IGSRC='mao';$('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='26.40';$('bFL').value='6.10';run();
      document.querySelector('.tab[data-p="p1"]').click(); window.scrollTo(0,0);
      var c=$('pCalc').getBoundingClientRect(), t=$('pTam').getBoundingClientRect(), v=$('pV').getBoundingClientRect(), ic=$('bTema'), ia=getComputedStyle(ic,'::after');
      return {topo:Math.round($('topo').getBoundingClientRect().bottom), tam:!$('pTam').hidden, dentro:(t.top>=v.bottom-1&&t.bottom<=c.bottom+1&&t.left>=c.left&&t.right<=c.right),
        txt:$('pTam').textContent, sub:getComputedStyle(document.querySelector('.hd-r h1 i')).display, toque:ic.getBoundingClientRect().height+2*Math.abs(parseFloat(ia.top)||0)};}""")
    ok(r['tam'] and r['dentro'] and '≈ 42 cm' in r['txt'] and 'só para a paciente' in r['txt'] and 'Vintzileos' not in r['txt'],('tamanho no quadro do peso',r))
    ok(r['topo']<=205 and r['sub']=='none',('cabeçalho enxuto',r))
    ok(r['toque']>=44,('área de toque do botão do tema',r))
    grupo('50 Sem gravação do exame; IG → DBP; mm avança com 1 casa; campo com cursor no meio da tela (R15.10)',C[0],F)

def _ga_ccn_hadlock1992(cm):
    """oráculo independente do motor: Hadlock 1992 (Radiology 182:501-505), IG em semanas, CCN em cm"""
    return math.exp(1.684969+0.315646*cm-0.049306*cm**2+0.004057*cm**3-0.000120456*cm**4)

def g_r1512(pg):
    """Redatação no 1º trimestre pela FEBRASGO (Protocolo nº 63, 2021): com 5 dias OU MAIS de diferença entre a IG do
    exame e o CCN, o Confira avisa (limiar inclusivo, igual antes e depois de 9+0). Até a R15.11 era a ACOG: > 5 dias antes de
    9+0 e > 7 dias de 9+0 a 13+6. A partir de 14+0 continua a ACOG (estrito). IG vinda de ultrassom anterior: o aviso não manda
    redatar (FEBRASGO nº 43, 2025: vale o exame mais precoce). Oráculo: Hadlock 1992 em Python e a regra escrita à parte."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=12,('versão',_v))
    CHK="()=>[].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){return l.textContent}).join(' | ')"
    # CCN escolhidos com fração de dia entre 0,15 e 0,35: a diferença arredondada é exatamente k
    for cm in (1.25, 4.5, 6.95):
        gd=_ga_ccn_hadlock1992(cm)*7; base=math.floor(gd)
        for k in (3,4,5,6,7,8,-4,-5,-6,-8):
            igd=base-k; s,d=divmod(igd,7)
            if igd>=98: continue   # 14+0 em diante não é 1º trimestre
            dif=round(gd-igd)   # oráculo: dias de diferença CCN − IG do exame
            for src in ('dum','mao','usant'):
                pg.evaluate("""(a)=>{$('bRst').click();$('sem').value=a[0];$('dias').value=a[1];IGSRC=a[2];run();
                  $('rCCN').value=a[3];$('semBcf').value='pres';run();}""",[s,d,src,'%.2f'%cm])
                chk=pg.evaluate(CHK)
                avisa=abs(dif)>=5    # FEBRASGO nº 63: 5 dias ou mais
                if src=='usant':
                    ok(('exame anterior' in chk and 'não a recalcula' in chk)==avisa and 'redata-se pelo CCN' not in chk,
                       ('exame anterior',cm,k,dif,chk[:260]))
                else:
                    tem='redata-se pelo CCN' in chk
                    ok(tem==avisa,('limiar FEBRASGO',src,cm,'%d+%d'%(s,d),dif,chk[:260]))
                    if tem: ok('FEBRASGO (Protocolo nº 63, 2021)' in chk and 'com 5 dias ou mais' in chk and '%d dias'%abs(dif) in chk,
                               ('texto do aviso',cm,k,chk[:260]))
    # a partir de 14+0: ACOG, estrito; no 1º trimestre: inclusivo
    r=pg.evaluate("""()=>{var a=limiarRedata(13+6/7), b=limiarRedata(14), c=limiarRedata(8.5);
      return [a.d,!!a.ge,b.d,!!b.ge,c.d,!!c.ge,passaRedata(5,a),passaRedata(4,a),passaRedata(-5,c),passaRedata(7,b),passaRedata(8,b),
              limiarRedata(17).d,limiarRedata(24).d,limiarRedata(30).d,a.marg,c.marg,b.marg];}""")
    ok(r==[5,True,7,False,5,True,True,False,True,False,True,10,14,21,'±5–7 dias','±5 dias','±7–10 dias'],('limiares por faixa',r))
    # referências do app e aviso da DUM citam a regra nova
    r=pg.evaluate("""()=>{$('bRst').click(); $('dtModo').value='dum'; try{dtCalc();}catch(_){}
      return {ref:$('refOv').innerHTML, av:($('dtAviso')||{}).innerHTML||''};}""")
    ok('Protocolo de Obstetrícia nº 63 (2021)' in r['ref'] and 'mantém a DUM com diferença menor que 5 dias' in r['ref'] and
       'Committee Opinion 700' in r['ref'] and 'exame mais precoce' in r['ref'],('tela de referências',r['ref'][:200]))
    ok('FEBRASGO (Protocolo nº 63, 2021)' in r['av'] and 'tolerância da faixa' not in r['av'],('aviso da DUM',r['av'][:200]))
    grupo('51 Redatação no 1º trimestre pela FEBRASGO nº 63 (5 dias ou mais); IG de exame anterior não é redatada (R15.12)',C[0],F)

def g_r1513(pg):
    """Megabexiga no 1º trimestre pela FEBRASGO (Protocolo nº 63, 2021): diâmetro longitudinal ACIMA de 6 mm (até a R15.12,
    ≥ 7 mm de Liao). Grupos de Liao mantidos: 7–15 mm 'mega', > 15 mm 'grave'; 6–7 mm 'mega' sem frequência de risco própria.
    2º/3º trimestres sem mudança. Perda pela via transabdominal (Doubilet 2013, nota da Tabela 1: CCN ≥ 15 mm) sem mudança.
    "?" com as fontes conferidas (FEBRASGO 2025) e tela de referências."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=13,('versão',_v))
    def bex(cm,sem):
        return pg.evaluate("""([cm,sem])=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=sem; $('dias').value=0; IGSRC='mao';
          $('eBex').value=cm; run(); return {e:(ST.estr||{}).bex, t:$('eBexRes').textContent, par:$('bexExtra').style.display}; }""",[cm,sem])
    for cm,esp in (('0.59','ok'),('0.60','ok'),('0.61','mega'),('0.65','mega'),('0.69','mega'),('0.70','mega'),('1.50','mega'),('1.51','grave')):
        r=bex(cm,12); ok(r['e']==esp,('megabexiga 1º tri',cm,r['e'],esp))
        ok((r['par']=='none')==(esp=='ok'),('campo da parede só com megabexiga',cm,r['par']))
    r=bex('0.65',12); ok('Normal até 0,6 cm' in r['t'] and 'obstrução urinária baixa' in r['t'] and '1 em 4' not in r['t'],('texto 6–7 mm',r['t'][:200]))
    r=bex('0.80',12); ok('De 0,7 a 1,5 cm: defeito cromossômico em cerca de 1 em 4' in r['t'],('texto 7–15 mm mantido',r['t'][:200]))
    r=bex('0.50',12); ok('normal: até 0,6 cm no 1º trimestre' in r['t'],('texto normal',r['t'][:200]))
    for cm,esp in (('2.20','ok'),('2.21','aum'),('3.20','aum'),('3.21','mega')):   # 2º trimestre: megacistia > IG + 12 mm, sem mudança; R15.27: normal só até IG + 2 (Maizels 2004)
        r=bex(cm,20); ok(r['e']==esp,('faixas da bexiga no 2º tri',cm,r['e']))
    # perda gestacional: via transabdominal com CCN ≥ 15 mm (Doubilet 2013) e transvaginal ≥ 7 mm — sem mudança
    for via,cm,esp in (('ta','1.50','perda'),('ta','1.49','suspeito'),('tv','0.70','perda'),('tv','0.69','suspeito')):
        c=pg.evaluate("""([via,cm])=>{ $('bRst').click(); setUnidade('cm'); $('sem').value=9; $('dias').value=0; IGSRC='mao'; run();
          $('rCCN').value=cm; $('semBcf').value='aus'; VIA_VIAB=via; try{renderViaViab();}catch(_){} run(); return ST.tri1&&ST.tri1.cls; }""",[via,cm])
        ok(c==esp,('perda gestacional por via',via,cm,c,esp))
    # "?" e referências
    aj=pg.evaluate("()=>{var o={}; ['eBex','eCis','ePrg','eON','eEix','eCT'].forEach(function(k){o[k]=AJUDA[k].c.replace(/<[^>]+>/g,'');}); return o;}")
    ok('acima de 6 mm' in aj['eBex'] and 'nº 63' in aj['eBex'],('"?" da bexiga',aj['eBex'][:160]))
    for k in ('eCis','ePrg','eON','eEix'):
        ok('FEBRASGO' in aj[k] and 'ainda não registrada' not in aj[k] and 'pendente' not in aj[k],('"?" com fonte conferida',k,aj[k][:160]))
    ok('ainda não registrada' in aj['eCT'],('CT/CA segue sem fonte registrada (não decidido)',aj['eCT'][:120]))
    ref=pg.evaluate("()=>$('refOv').innerHTML")
    ok('Protocolo de Obstetrícia nº 63, 2021): diâmetro longitudinal acima de 6 mm' in ref and 'CCN ≥ 15 mm' in ref and 'Femina</i> 2025;53(1):47-52' in ref,
       ('tela de referências',))
    grupo('52 Megabexiga no 1º trimestre acima de 6 mm (FEBRASGO nº 63); perda por via abdominal mantida (Doubilet 2013) (R15.13)',C[0],F)

# ------------------------------------------------------------------ 53 R15.14: tela não pula ao digitar; Desfazer e Próximo não tampam
def g_r1514(pg):
    """Vídeo do iPhone (23/12): a cada troca de campo a tela pulava 3–4 vezes; "Exame apagado / Desfazer" tampava o campo;
    "Próximo pendente" ficava atrás da barra do teclado. Agora: no máximo UM movimento por campo, nenhum se o campo já está
    na faixa do meio (dia → mês → ano parados), conta feita na parte que de fato aparece (teclado e parte visível deslocada,
    como no iPhone); os pulos automáticos focam sem rolar; Desfazer some quando um campo recebe o cursor (e segue funcionando
    se nenhum campo for tocado); Próximo pendente some com o teclado na tela ou digitando em tela de toque."""
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=14,('versão',_v))
    INSTR="""()=>{ if(window.__mov) return; window.__mov=[]; window.__foc=[];
      addEventListener('scroll',function(){ var n=window.__mov, y=Math.round(scrollY); if(!n.length||n[n.length-1].y!==y) n.push({t:performance.now(),y:y}); },{passive:true});
      window.__focAll=[]; var f=HTMLElement.prototype.focus; HTMLElement.prototype.focus=function(o){ var x={id:this.id, ps:!!(o&&o.preventScroll)}; window.__foc.push(x); window.__focAll.push(x); return f.apply(this,arguments); }; }"""
    def movimentos(p):
        # agrupa eventos de rolagem em movimentos (pausa > 300 ms separa um movimento do outro; em máquina lenta, como a do
        # teste automático do GitHub, a rolagem suave de UM movimento pode ter pausas de 120–250 ms entre quadros)
        ev=p.evaluate("()=>window.__mov.slice()"); n=0; ult=None
        for e in ev:
            if ult is None or e['t']-ult>300: n+=1
            ult=e['t']
        return n
    def reversoes(p):
        # a tela "vai e volta" (o sintoma do vídeo): troca de sentido da rolagem, ignorando ajustes de até 3 px
        ys=[e['y'] for e in p.evaluate("()=>window.__mov.slice()")]; n=0; sinal=0; ult=None
        for y in ys:
            if ult is not None and abs(y-ult)>3:
                s_=1 if y>ult else -1
                if sinal and s_!=sinal: n+=1
                sinal=s_
            if ult is None or abs(y-ult)>3: ult=y
        return n
    def linha(p): return ' '.join(str(e['y']) for e in p.evaluate("()=>window.__mov.slice()"))[:300]
    def abre(p, kb=0, oy=0):
        if kb:
            p.add_init_script("""window.__KB=%d; window.__OY=%d; Object.defineProperty(window,'visualViewport',{configurable:true,get:function(){
              return {get height(){return innerHeight-window.__KB;}, get offsetTop(){return window.__OY;}, get width(){return innerWidth;}, addEventListener:function(){}, removeEventListener:function(){}};}});"""%(kb,oy))
        p.goto(pg.url); p.wait_for_timeout(500); p.evaluate(INSTR)
    def prep(p, aba='p0'):
        p.evaluate("()=>{if(document.activeElement) document.activeElement.blur(); $('bRst').click(); escondeDesfazer(); setUnidade('cm'); setModo('bio'); document.querySelector('.tab[data-p=\"%s\"]').click(); window.scrollTo(0,0);}"%aba)
        p.wait_for_timeout(450); p.evaluate("()=>{window.__mov.length=0; window.__foc.length=0; CENTRA_N=0;}")
    for kb,oy,rot in ((0,0,'sem teclado'),(330,0,'teclado'),(330,150,'teclado + parte visível deslocada (iPhone)')):
        p=pg.context.browser.new_page(viewport={'width':390,'height':844}); abre(p,kb,oy)
        # 1) mesma linha: data do exame anterior dia → mês → ano — a tela não se mexe
        prep(p); p.click('#origUs'); p.wait_for_timeout(1000)
        p.evaluate("()=>{window.__mov.length=0; CENTRA_N=0;}")
        y0=p.evaluate("()=>Math.round(scrollY)")
        p.keyboard.type('25'); p.wait_for_timeout(900); a1=p.evaluate("()=>document.activeElement.id")
        p.keyboard.type('06'); p.wait_for_timeout(900); a2=p.evaluate("()=>document.activeElement.id")
        y1=p.evaluate("()=>Math.round(scrollY)")
        ok(a1=='dtDataM' and a2=='dtDataY',(rot,'avanço da data',a1,a2))
        ok(y1==y0 and movimentos(p)==0,(rot,'dia → mês → ano mexeu a tela',y0,y1,movimentos(p),linha(p)))
        # 2) troca de linha / de campo longe: no máximo UM movimento, e o campo termina na faixa do meio da parte visível
        # Medidas e estruturas da Morfologia: pulo automático; Doppler: sem pulo automático (de propósito) → Enter do teclado
        for aba,seq in (('p1',[('bDBP','8.10'),('bCC','29.50'),('bCA','26.40'),('bFL',None)]),
                        ('p6',[('eUme','5.50'),('eRad','4.80'),('eUln','5.20'),('eTib','5.10'),('eFib',None)]),
                        ('p2',[('auip','1.00'),('ENTER','1.80'),('ENTER','0.80'),('ENTER',None)])):
            prep(p,aba); p.evaluate("()=>{$('sem').value=32;$('dias').value=2;IGSRC='mao';run();}"); p.wait_for_timeout(300)
            p.click('#'+seq[0][0]); p.wait_for_timeout(1000)
            for k in range(len(seq)-1):
                campo,val=seq[k]; prox=seq[k+1][0]
                if campo=='ENTER': campo=p.evaluate("()=>document.activeElement.id")
                p.evaluate("()=>{window.__mov.length=0; CENTRA_N=0;}")
                p.keyboard.type(val)
                if prox=='ENTER':
                    # o valor digitado muda os cartões de resultado; a âncora mantém o campo parado (não é pulo): mede só o Enter
                    p.wait_for_timeout(400); p.evaluate("()=>{window.__mov.length=0; CENTRA_N=0;}"); p.keyboard.press('Enter')
                p.wait_for_timeout(1100)
                if prox=='ENTER':
                    prox=p.evaluate("()=>document.activeElement.id")
                    ok(prox and prox!=campo,(rot,aba,'Enter não avançou',campo,prox))
                r=p.evaluate("""(id)=>{var e=$(id), a=areaVisivel(), r=e.getBoundingClientRect(), m=r.top+r.height/2, A=a.baixo-a.cima, maxY=document.documentElement.scrollHeight-innerHeight;
                  return {at:document.activeElement===e, n:CENTRA_N, m:Math.round(m-a.cima), lo:Math.round(A*0.20)-6, hi:Math.round(A*0.65)+6, vis:(r.top>=a.cima-1&&r.bottom<=a.baixo+1), y:Math.round(scrollY), maxY:maxY};}""",prox)
                lim = r['y']<=1 or r['y']>=r['maxY']-1
                ok(r['at'],(rot,aba,'avanço',campo,'→',prox,r))
                # o app faz no máximo UM movimento (CENTRA_N) e a tela nunca vai e volta (sintoma do vídeo de 23/12)
                ok(r['n']<=1 and reversoes(p)==0,(rot,aba,'mais de um movimento do app ou tela indo e voltando',campo,'→',prox,r['n'],reversoes(p),linha(p)))
                ok(r['vis'] and (r['lo']<=r['m']<=r['hi'] or lim),(rot,aba,'campo fora da faixa do meio',prox,r))
        # 3) pulos automáticos focam sem a rolagem própria do navegador
        f=p.evaluate("()=>window.__focAll.filter(function(x){return /^(dtDataM|dtDataY|bCC|bCA|bFL|eRad|eUln|eTib|eFib)$/.test(x.id);})")
        ok(f and all(x['ps'] for x in f),(rot,'foco automático sem preventScroll',f[:6]))
        p.close()
    # 2b) rolagem ATRASADA do próprio iPhone (chega ~300 ms depois do toque, como no vídeo): o app faz no máximo 1 movimento
    #     depois dela — sem a briga de 3–4 pulos (90 ms + 520 ms + redimensionar da R15.11–R15.13)
    p=pg.context.browser.new_page(viewport={'width':390,'height':844}); abre(p,330,0)
    p.evaluate("""()=>{ document.addEventListener('focusin',function(ev){ if(window.__semNativo) return; var t=ev.target; setTimeout(function(){ window.scrollBy(0,70); },window.__NAT||300); },true); }""")
    for aba,campo in (('p1','bFL'),('p1','bCA'),('p6','eFib'),('p6','eCer'),('p2','utE'),('p2','acmip')):
        prep(p,aba); p.evaluate("()=>{$('sem').value=32;$('dias').value=2;IGSRC='mao';run();}"); p.wait_for_timeout(300)
        # toque num campo que está na tela mas atrás do teclado (85% da janela; teclado cobre de 61% para baixo)
        p.evaluate("(id)=>{var r=$(id).getBoundingClientRect(); window.scrollBy(0, r.top+r.height/2+scrollY - innerHeight*0.85 - scrollY);}",campo); p.wait_for_timeout(300)
        p.evaluate("()=>{window.__mov.length=0; window.CENTRA_N=0;}")
        p.evaluate("(id)=>{ try{ $(id).focus({preventScroll:true}); }catch(_){ $(id).focus(); } }",campo); p.wait_for_timeout(1500)
        n=movimentos(p)
        r=p.evaluate("""(id)=>{var e=$(id), b=innerHeight-window.__KB, c=Math.max(0,document.querySelector('.topo').getBoundingClientRect().bottom), r=e.getBoundingClientRect(), m=r.top+r.height/2, A=b-c, maxY=document.documentElement.scrollHeight-innerHeight;
          return {m:Math.round(m-c), lo:Math.round(A*0.20)-6, hi:Math.round(A*CENTRA_FX[1])+6, y:Math.round(scrollY), maxY:maxY};}""",campo)
        lim = r['y']<=1 or r['y']>=r['maxY']-1
        ok(n<=2 and reversoes(p)<=1,('rolagem atrasada do iPhone: tela pulou',aba,campo,n,'movimentos (máx. 2: o do iPhone + o do app)',reversoes(p),linha(p)))
        ok(r['lo']<=r['m']<=r['hi'] or lim,('rolagem atrasada do iPhone: campo fora da faixa do meio',aba,campo,r))
    p.close()
    # Enter também foca sem rolar
    p=pg.context.browser.new_page(viewport={'width':390,'height':844}); abre(p); prep(p,'p1')
    p.click('#bDBP'); p.keyboard.type('8.1'); p.evaluate("()=>{window.__foc.length=0;}"); p.keyboard.press('Enter'); p.wait_for_timeout(300)
    f=p.evaluate("()=>window.__foc.slice()"); ok(f and f[0]['ps'] and f[0]['id']!='bDBP',('Enter: foco sem rolar',f))
    p.close()
    # 4) Desfazer: some quando um campo recebe o cursor; segue funcionando se nenhum campo for tocado
    p=pg.context.browser.new_page(viewport={'width':390,'height':844}); abre(p)
    def comDados():
        p.evaluate("()=>{if(document.activeElement) document.activeElement.blur(); $('sem').value=30;$('dias').value=1;IGSRC='mao';$('bDBP').value='7.90';run();}")
    comDados(); p.click('#bRst'); p.wait_for_timeout(200)
    r=p.evaluate("()=>[$('undoBar').className, !!UNDO_SNAP]"); ok(r==['undoBar on',True],('Desfazer aparece',r))
    p.click('#origUs'); p.wait_for_timeout(300)
    r=p.evaluate("()=>[$('undoBar').className, !!UNDO_SNAP, document.activeElement.id]"); ok(r[0]=='undoBar' and not r[1],('Desfazer não some quando o campo recebe o cursor',r))
    comDados(); p.click('#bRst'); p.wait_for_timeout(200); p.click('#sem'); p.wait_for_timeout(200)
    r=p.evaluate("()=>[$('undoBar').className, !!UNDO_SNAP]"); ok(r[0]=='undoBar' and not r[1],('toque no campo: Desfazer some',r))
    comDados(); p.click('#bRst'); p.wait_for_timeout(300); p.click('#undoBt'); p.wait_for_timeout(200)
    r=p.evaluate("()=>[$('sem').value,$('bDBP').value]"); ok(r==['30','7.90'],('Desfazer sem tocar em campo ainda devolve o exame',r))
    p.close()
    # 5) Próximo pendente: some com o teclado na tela e digitando em tela de toque; volta ao fechar; mouse sem teclado: igual a antes
    def prox_vis(p): return p.evaluate("()=>{var b=$('bProx'); return !b.hidden && getComputedStyle(b).display!=='none';}")
    for kb,toque,rot in ((0,False,'mouse'),(330,False,'teclado na tela'),(0,True,'tela de toque')):
        ctx=pg.context.browser.new_context(viewport={'width':390,'height':844}, has_touch=toque, is_mobile=toque)
        p=ctx.new_page(); abre(p,kb,0)
        p.evaluate("()=>{$('sem').value=32;$('dias').value=2;IGSRC='mao';$('bDBP').value='8.10';run(); document.querySelector('.tab[data-p=\"p1\"]').click();}"); p.wait_for_timeout(400)
        antes=prox_vis(p)
        p.evaluate("()=>{ if(window.visualViewport&&window.__KB) document.body.classList.toggle('tecl',true); $('bCC').focus(); }"); p.wait_for_timeout(300)
        dig=prox_vis(p)
        p.evaluate("()=>{ document.activeElement.blur(); document.body.classList.remove('tecl'); }"); p.wait_for_timeout(300)
        depois=prox_vis(p)
        ok(antes and depois,(rot,'Próximo pendente sumiu sem teclado',antes,depois))
        ok(dig == (rot=='mouse'),(rot,'Próximo pendente com teclado/digitando',dig))
        ctx.close()
    grupo('53 Tela não pula ao digitar; Desfazer e Próximo pendente não tampam o campo (R15.14)',C[0],F)

# ------------------------------------------------------------------ 54 R15.15: visual + conferência clínica independente + velocidade
def g_r1515(pg):
    """(1) Ícone do tema desenhado (lua na tela clara, sol na escura; sem o ◐); (2) contraste ≥ 4,5:1 nas linhas de detalhe
    dos cartões, nas faixas sob os campos e no cinza pequeno, nos dois temas; (3) CONFERÊNCIA CLÍNICA INDEPENDENTE: peso pela
    equação de Hadlock 1985 (4 parâmetros, a do Rumack) e percentil pela equação de Hadlock 1991 (média em ln, DP 0,12),
    recalculados em Python sem o código do app, em 400 biometrias de 20 a 40 semanas, mais a classificação PIG/AIG/GIG com
    cortes estritos; (4) velocidade: cada tecla na biometria custa menos de 25 ms (mediana) e 60 ms (p90) neste computador."""
    import math, random
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=15,('versão',_v))
    # 1) ícone do tema
    p=pg.context.browser.new_page(viewport={'width':390,'height':844}); p.goto(pg.url); p.wait_for_timeout(400)
    def ico():
        return p.evaluate("""()=>{var b=$('bTema'), l=b.querySelector('svg.lua'), s=b.querySelector('svg.sol');
          return {txt:b.textContent.trim(), lua:!!l&&getComputedStyle(l).display!=='none', sol:!!s&&getComputedStyle(s).display!=='none', h:Math.round(b.getBoundingClientRect().height),
                  w:l?Math.round(l.getBoundingClientRect().width):0};}""")
    for esquema in ('light','dark'):
        p.emulate_media(color_scheme=esquema); p.evaluate("()=>document.documentElement.removeAttribute('data-tema')"); p.wait_for_timeout(100)
        r=ico(); esc=(esquema=='dark')
        ok(r['txt']=='' and r['lua']==(not esc) and r['sol']==esc and r['h']==30,('ícone do tema, sistema',esquema,r))
        p.click('#bTema'); p.wait_for_timeout(100); r2=ico()
        ok(r2['lua']==esc and r2['sol']==(not esc),('ícone depois do toque',esquema,r2))
        p.click('#bTema'); p.wait_for_timeout(100)
    p.emulate_media(color_scheme='light'); p.evaluate("()=>document.documentElement.removeAttribute('data-tema')")
    # 2) contraste real (cor final sobre o fundo final, com transparência) nos dois temas
    CR="""(sel)=>{ function rgb(c){var m=c.match(/[\\d.]+/g).map(Number); return m;}
      function L(c){ var a=c.slice(0,3).map(function(x){x/=255; return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4);}); return 0.2126*a[0]+0.7152*a[1]+0.0722*a[2]; }
      function fundo(e){ while(e){ var b=rgb(getComputedStyle(e).backgroundColor); if(b.length<4||b[3]>0.5) return b; e=e.parentElement; } return [255,255,255]; }
      var out=[]; document.querySelectorAll(sel).forEach(function(e){ if(e.offsetParent===null||!e.textContent.trim()) return;
        var cs=getComputedStyle(e), c=rgb(cs.color), bg=fundo(e), op=1, x=e; while(x){ op*=parseFloat(getComputedStyle(x).opacity); x=x.parentElement; }
        var a=(c.length>3?c[3]:1)*op, f=[0,1,2].map(function(i){return a*c[i]+(1-a)*bg[i];});
        var l1=L(f), l2=L(bg); out.push({id:(e.parentElement&&e.parentElement.id)||e.className, cr:Math.round(((Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05))*100)/100}); });
      return out; }"""
    for tema in ('claro','escuro'):
        p.evaluate("(t)=>{document.documentElement.setAttribute('data-tema',t); $('bRst').click(); escondeDesfazer(); $('sem').value=32;$('dias').value=2;IGSRC='mao';$('bDBP').value='8.10';$('bCC').value='29.50';$('bCA').value='26.40';$('bFL').value='6.10';run(); document.querySelector('.tab[data-p=\"p1\"]').click();}",tema)
        p.wait_for_timeout(300)
        for sel in ('.res.on .d','.res.on .s','.igp','.calc .tam small','.sub','.hint'):
            for r in p.evaluate(CR,sel):
                ok(r['cr']>=4.5,('contraste',tema,sel,r))
        # faixa normal sob campo vazio (texto .igp.fx)
        p.evaluate("()=>{$('bRst').click(); escondeDesfazer(); $('sem').value=32;$('dias').value=2;IGSRC='mao';run();}"); p.wait_for_timeout(200)
        for r in p.evaluate(CR,'.igp.fx'): ok(r['cr']>=4.5,('contraste faixa sob o campo',tema,r))
    p.close()
    # 3) conferência clínica independente (Hadlock 1985 + Hadlock 1991), sem o código do app
    def efw(dbp,cc,ca,fl): return 10**(1.3596-0.00386*ca*fl+0.0064*cc+0.00061*dbp*ca+0.0424*ca+0.174*fl)
    def pct(w,g): z=(math.log(w)-(0.578+0.332*g-0.00354*g*g))/0.12; return 50*(1+math.erf(z/math.sqrt(2)))
    rnd=random.Random(1515); casos=[]
    for i in range(400):
        sem=rnd.randint(20,39); d=rnd.randint(0,6); g=sem+d/7
        mu=math.exp(0.578+0.332*g-0.00354*g*g); alvo=mu*math.exp(rnd.gauss(0,0.16))
        # biometria coerente que produza ~alvo: escala as 4 medidas de um feto mediano
        dbp=0.25*g-0.05; cc=0.95*g-1.2; ca=0.95*g-2.6; fl=0.215*g-0.75
        k=(alvo/efw(dbp,cc,ca,fl))**(1/3.2); ca*=k; cc*=k**0.6; fl*=k**0.7; dbp*=k**0.5
        casos.append((sem,d,round(dbp,2),round(cc,2),round(ca,2),round(fl,2)))
    res=pg.evaluate("""(cs)=>{ var out=[]; for(var i=0;i<cs.length;i++){ var c=cs[i];
        $('bRst').click(); escondeDesfazer(); setUnidade('cm'); setModo('bio'); CURVA='hadlock';
        $('sem').value=c[0];$('dias').value=c[1];IGSRC='mao'; $('bDBP').value=c[2].toFixed(2);$('bCC').value=c[3].toFixed(2);$('bCA').value=c[4].toFixed(2);$('bFL').value=c[5].toFixed(2); run();
        out.push(ST.pfe?{w:ST.pfe.w, q:ST.pfe.q, t:$('pRes').textContent}:null); }
      $('bRst').click(); escondeDesfazer(); return out; }""",casos)
    nclass=0
    for c,r in zip(casos,res):
        sem,d,dbp,cc,ca,fl=c; g=sem+d/7; w=efw(dbp,cc,ca,fl); q=pct(w,g)
        if r is None:
            ok(dbp>=10.0 or fl>=8.0,('sem peso calculado (medidas plausíveis)',c)); continue   # DBP/F fora da faixa plausível: o app recusa, certo
        ok(abs(r['w']-w)<=0.6 or abs(r['w']-round(w))<=0.6,('peso ≠ Hadlock 1985',c,r['w'],round(w,1)))
        qa=r['q'] if isinstance(r['q'],(int,float)) else None
        if qa is not None: ok(abs(qa-min(99.4,max(0.4,pct(r['w'],g))))<=0.06,('percentil ≠ Hadlock 1991 (exibição limitada a 0,4–99,4)',c,qa,round(pct(r['w'],g),3)))
        qq=pct(r['w'],g); t=r['t'].lower().replace('pig','PIG').replace('gig','GIG').replace('aig','AIG').replace('pfe entre','PFE entre')
        # o texto do cartão também pesa a CA (FEBRASGO: PIG se PFE OU CA < p10); aqui se confere só o lado do PFE
        if qq<9.5:   ok('PIG' in t or 'abaixo do p10' in t or 'abaixo do p3' in t,('classificação: esperado PIG',c,round(qq,2),t[:80])); nclass+=1
        elif qq>90.5: ok('peso normal' not in t and ('GIG' in t or 'acima do p90' in t or 'acima do p97' in t),('classificação: esperado GIG',c,round(qq,2),t[:80])); nclass+=1
        elif 10.5<qq<89.5: ok('AIG' in t or 'PFE entre p10 e p90' in t or 'peso normal, mas ca ' in t,('classificação: esperado AIG',c,round(qq,2),t[:80])); nclass+=1
    ok(nclass>=300,('poucos casos classificados',nclass))
    # 4) velocidade
    r=pg.evaluate("""()=>{ $('bRst').click(); escondeDesfazer(); $('sem').value=32;$('dias').value=2;IGSRC='mao';
      var ids=['bDBP','bCC','bCA','bFL'], v=['8.10','29.50','26.40','6.10']; for(var i=0;i<4;i++) $(ids[i]).value=v[i]; run();
      var t=[]; for(var k=0;k<40;k++){ var e=$('bCA'); e.value=(26.0+k*0.02).toFixed(2); var a=performance.now(); e.dispatchEvent(new Event('input',{bubbles:true})); t.push(performance.now()-a); }
      t.sort(function(a,b){return a-b}); $('bRst').click(); escondeDesfazer(); return [t[20],t[36]]; }""")
    ok(r[0]<25 and r[1]<60,('tecla lenta (ms: mediana, p90)',[round(x,1) for x in r]))
    grupo('54 Ícone do tema e contraste; conferência clínica independente (Hadlock 1985/1991); velocidade (R15.15)',C[0],F)

# ------------------------------------------------------------------ 55 R15.16: pós-datismo, limite seguro (opção B do médico)
def g_r1516(pg):
    """Depois do fim da tabela (CA INTERGROWTH-21st: 40+0; peso Hadlock 1991/INTERGROWTH: 41+0), a medida é comparada com
    o p3/p10 da última semana: abaixo ⇒ "<p3/<p10 (40+0|41+0)", PIG / restrição pela síntese, laudo "inferior a X em relação a
    …"; acima ⇒ sem percentil (não exclui PIG; nunca AIG/GIG; nunca número de percentil inventado). Conferência clínica
    independente do peso (Hadlock 1985 + 1991 em Python) e da premissa: os cortes de Hadlock 1991 sobem depois de 41 semanas."""
    import math, random, re
    F=[]; C=[0]
    def ok(c,m):
        C[0]+=1
        if not c: F.append(m)
    _v=pg.evaluate("()=>APP_VERSAO"); ok(_v.startswith('R15.') and int(_v.split('.')[1])>=16,('versão',_v))
    def efw(dbp,cc,ca,fl): return 10**(1.3596-0.00386*ca*fl+0.0064*cc+0.00061*dbp*ca+0.0424*ca+0.174*fl)
    def mu(g): return 0.578+0.332*g-0.00354*g*g
    def pct(w,g): z=(math.log(w)-mu(g))/0.12; return 50*(1+math.erf(z/math.sqrt(2)))
    # premissa clínica: p3 e p10 de Hadlock 1991 continuam subindo até 43 semanas (derivada da média em ln > 0)
    for g in (41.0,41.5,42.0,42.86,43.0): ok(0.332-0.00708*g>0,('premissa: p10 de Hadlock não sobe em',g))
    # cortes oficiais de CA em 40+0 (validados linha a linha nos grupos da CA)
    cort=pg.evaluate("()=>{var p=interp(T_CA,40); return {p3:p[0], p10:interpP10ca(40)};}")
    rnd=random.Random(1516); casos=[]
    for i in range(240):
        sem=rnd.choice([40,41,41,42,42]); d=rnd.randint(0,6)
        if sem==40 and d==0: d=1
        g=sem+d/7
        alvo=math.exp(mu(min(g,41.0)))*math.exp(rnd.gauss(-0.12,0.16))
        dbp=0.25*g-0.05; cc=0.95*g-1.2; ca=0.95*g-2.6; fl=0.215*g-0.75
        k=(alvo/efw(dbp,cc,ca,fl))**(1/3.2); ca*=k; cc*=k**0.6; fl*=k**0.7; dbp*=k**0.5
        casos.append((sem,d,round(min(dbp,9.9),2),round(cc,2),round(ca,2),round(min(fl,7.9),2), rnd.random()<0.15))
    res=pg.evaluate("""(cs)=>{ var out=[]; for(var i=0;i<cs.length;i++){ var c=cs[i];
        $('bRst').click(); escondeDesfazer(); setUnidade('cm'); setModo('bio'); CURVA=c[6]?'ig21':'hadlock';
        $('sem').value=c[0];$('dias').value=c[1];IGSRC='mao'; $('bDBP').value=c[2].toFixed(2);$('bCC').value=c[3].toFixed(2);$('bCA').value=c[4].toFixed(2);$('bFL').value=c[5].toFixed(2); run();
        var ld=($('ldT')?$('ldT').textContent:'');
        out.push({w:ST.pfe?ST.pfe.w:null, q:ST.pfe?ST.pfe.q:null, lim:ST.pfe?ST.pfe.lim||null:null, pres:$('pRes').textContent, pv:$('pV').textContent,
          caflag:ST.ca?ST.ca.flag:null, calim:ST.ca?ST.ca.lim||null:null, caTxt:($('bCARes')?$('bCARes').textContent:''), ld:ld}); }
      CURVA='hadlock'; $('bRst').click(); escondeDesfazer(); return out; }""",casos)
    n_lim=n_sem=n_ca=0
    for c,r in zip(casos,res):
        sem,d,dbp,cc,ca,fl,ig21=c; g=sem+d/7
        # --- CA depois de 40+0
        cav=ca*10
        if cav<cort['p3']: ok(r['caflag']=='baixo3' and r['calim']==40 and '<\u202fp3 (40+0)' in r['caTxt'],('CA < p3 de 40+0',c,r['caflag'],r['caTxt'])); n_ca+=1
        elif cav<cort['p10']: ok(r['caflag']=='baixo10' and r['calim']==40 and '<\u202fp10 (40+0)' in r['caTxt'],('CA < p10 de 40+0',c,r['caflag'],r['caTxt'])); n_ca+=1
        else: ok(r['caflag'] is None and 'sem percentil' in r['caTxt'],('CA ≥ p10 de 40+0: sem percentil',c,r['caflag'],r['caTxt']))
        # --- peso (medida recusada pela plausibilidade do app: caso do gerador, fora do teste)
        if 'confirme' in r['pres'] or 'Fora da faixa usual' in r['pres']: continue
        w=efw(dbp,cc,ca,fl)
        if g<=41.0 or ig21:
            # até 41+0 (Hadlock) o percentil continua vindo da equação estendida; INTERGROWTH: conferido abaixo só pela estrutura
            if not ig21: ok(r['lim'] is None and r['q'] is not None,('até 41+0 o percentil é numérico',c,r['lim']))
            if not (ig21 and g>41.0): continue
        q41=pct(w,41.0) if not ig21 else None
        if not ig21:
            if q41<10:
                cc_=3 if q41<3 else 10; n_lim+=1
                ok(r['lim']==41 and ('<\u202fp%d (41+0)'%cc_) in r['pres'],('peso < p%d de 41+0'%cc_,c,round(q41,2),r['pres'][:90]))
                ok(('inferior a %d em relação a 41+0 semanas'%cc_) in r['ld'] or 'restrição' in r['ld'].lower(),('laudo sem o limite',c,r['ld'][:160]))
            else:
                n_sem+=1
                ok(r['w'] is None and 'Sem percentil depois de 41+0' in r['pres'] and 'não exclui PIG' in r['pres'],('peso ≥ p10 de 41+0: sem percentil',c,round(q41,2),r['pres'][:90]))
                ok('Adequado para a idade' not in r['pres'] and 'Grande para a idade' not in r['pres'] and '· AIG' not in r['pres'] and '· GIG' not in r['pres'],('AIG/GIG afirmado depois de 41+0',c,r['pres'][:90]))
        else:
            ok((r['lim']==41 and '(41+0)' in r['pres']) or 'Sem percentil depois de 41+0' in r['pres'],('INTERGROWTH depois de 41+0',c,r['pres'][:90]))
        # nunca um percentil numérico depois de 41+0
        ok(not re.search(r'PFE no percentil \d',r['ld']),('laudo com percentil numérico depois de 41+0',c,r['ld'][:200]))
    ok(n_lim>=20 and n_sem>=20 and n_ca>=20,('poucos casos de cada tipo',n_lim,n_sem,n_ca))
    grupo('55 Pós-datismo: limite seguro depois do fim da tabela (opção B; CA 40+0, peso 41+0) (R15.16)',C[0],F)

# ================================================================== PORTÃO DE PUBLICAÇÃO: comparar com a versão no ar
def _gera_cmp(seed,N):
    """exames para o diferencial: feto único com todos os blocos do laudo (biometria, líquido, Doppler fetal e
    materno, incisura, via, PSV, neuro, praxe, colo, 1º tri, ducto, velocidade de crescimento) + 20% gemelar"""
    rnd=random.Random(seed); out=[]
    def U(a,b,c=2): return round(rnd.uniform(a,b),c)
    gem=[x for x in _gera(seed+1,8*N+20) if x['tipo']=='g']
    for _ in range(N):
        if rnd.random()<0.2:
            out.append(gem.pop()); continue
        c={'tipo':'u','sem':rnd.randint(11,41),'dias':rnd.randint(0,6)}; g=c['sem']
        if g>=14:
            c.update(bDBP=U(2,10.5),bCC=U(8,37),bCA=U(7,42),bFL=U(1,8.2))
            if rnd.random()<.3: c.update(bDBP='')
        if rnd.random()<.8: c['mbv']=U(0.5,12,1)
        if rnd.random()<.4: c['ila']=U(2,30,1)
        if g>=14 and rnd.random()<.85: c.update(auip=U(0.4,2.2),acmip=U(0.7,2.8))
        c['diast']=rnd.choice(['na','pres','pres','pres','zero','rev'])
        if rnd.random()<.7: c.update(utD=U(0.3,2.6),utE=U(0.3,2.6))
        c['incD']=rnd.choice(['na','pres']); c['incE']=rnd.choice(['na','pres']); c['via']=rnd.choice(['ta','ta','tv',None])
        if rnd.random()<.3: c['psv']=U(15,95,1)
        if rnd.random()<.3: c.update(eCer=U(1,6),eAtr=U(0.3,1.5))
        if g>=14 and rnd.random()<.3: c['eUme']=U(1,7)
        if rnd.random()<.25: c['eColo']=U(0.8,5)
        if g<14 or rnd.random()<.15: c.update(rCCN=U(3,8.5),rTN=U(0.08,0.6))
        if rnd.random()<.2: c['dvip']=U(0.3,1.6)
        if g>=24 and rnd.random()<.5: c.update(vPeso=rnd.randint(300,3800),vDiasAtras=rnd.choice([14,20,21,28,35]))
        out.append(c)
    return out
_JS_CMP=r"""(c)=>{ $('bRst').click(); var set=function(i,v){var e=$(i); if(e&&v!==undefined&&v!==null) e.value=v;};
  $('sem').value=c.sem; $('dias').value=c.dias; IGSRC='mao'; try{setModo('bio');}catch(_){}
  if(c.tipo==='g'){ $('gemelar').checked=true; $('corion').value=c.cor; run();
     Object.keys(c.A).forEach(function(k){set(k,c.A[k]);}); run(); trocaFeto('B'); Object.keys(c.B).forEach(function(k){set(k,c.B[k]);}); run(); trocaFeto('A'); }
  else {
    if(c.psv!==undefined){ $('lnkPsv').click(); }
    ['bDBP','bCC','bCA','bFL','mbv','ila','auip','acmip','diast','utD','utE','incD','incE','psv','eCer','eAtr','eUme','eColo','rCCN','rTN','dvip'].forEach(function(k){set(k,c[k]);});
    VIA_UT=c.via; if(c.via) VIA_UT_PADRAO=false; try{renderViaUt();}catch(_){}
    try{pintaInc();}catch(_){}
    if(c.vPeso){ $('dtHojeD').value='11';$('dtHojeM').value='10';$('dtHojeY').value='2026'; var d=new Date(2026,9,11-c.vDiasAtras);
      $('vPeso').value=String(c.vPeso);$('vD').value=String(d.getDate());$('vM').value=String(d.getMonth()+1);$('vY').value=String(d.getFullYear());
      ['dtHojeD','vPeso','vD','vM','vY'].forEach(function(i){$(i).dispatchEvent(new Event('input',{bubbles:true}));}); }
  }
  run();
  var st={}; try{ Object.keys(ST).forEach(function(k){ try{ st[k]=JSON.stringify(ST[k],function(kk,vv){return kk==='plac'?undefined:vv;}); }catch(_){ st[k]='?'; } }); }catch(_){}
  var chk=[].map.call(document.querySelectorAll('#chk .chk-ln'),function(l){
     var d=l.querySelector('.pqD'); if(!d) return l.textContent;
     var r=''; for(var n=l.firstChild;n&&!(n.classList&&n.classList.contains('pqT'));n=n.nextSibling) r+=n.textContent; return r+' ¶ '+d.textContent;}).join(' | ');
  return {ld:$('ldT').textContent, conc:$('ldConc').textContent, chk:chk, st:st, est:$('estBar')?$('estBar').innerText:''};}"""
def _regraOnda(f):
    t=open(f,encoding='utf-8').read(); return 'sempre' if 'function ondaAviso' in t else 'trava' if 'function ondaPend' in t else ''
_SUG37=((' Sugere-se ecocardiografia fetal em curto prazo, se a bradicardia persistir.',''),(' Sugere-se ecocardiografia fetal em curto prazo, se a taquicardia persistir.',''),
  (' Sugere-se avaliação obstétrica e ecocardiografia fetal em curto prazo, se a bradicardia persistir.',''),(' Sugere-se avaliação obstétrica e ecocardiografia fetal em curto prazo, se a taquicardia persistir.',''),
  (' Sugere-se pesquisa de vasa prévia por via transvaginal com Doppler colorido.',''),(' Sugere-se avaliação em medicina fetal, com discussão de estudo genético fetal.',''),('; sugere-se complementação por via transvaginal e avaliação obstétrica.','.'),('; sugere-se avaliação obstétrica.','.'),
  ('; sugere-se complementação por via transvaginal e encaminhamento precoce a serviço de referência em gestação de alto risco.','.'),
  ('; sugere-se encaminhamento precoce a serviço de referência em gestação de alto risco.','.'),(' e encaminhamento precoce a serviço de referência em gestação de alto risco.','.'),
  (' Sugere-se avaliação obstétrica e investigação da causa.',''),('. Sugere-se avaliação obstétrica.','.'))
def _so_sug37(velho,novo):   # o novo é o velho mais UMA ou mais sugestões declaradas?
    f=[novo]
    for _ in range(3):
        g=[x.replace(a,b,1) for x in f for a,b in _SUG37 if a in x]
        if velho in g: return True
        f=g
    return False
_DESL39=r"""()=>{ ccAval=function(){ ST.cc=null; }; sugEspec=function(){ return []; }; RE_TEMSUG=/$^/; curvaUt=function(){ return CURVA_UT; }; tri1Solto=function(){ return []; }; utSolta=function(){ return ''; }; ipSolto=function(){ return null; }; regPerda=function(){ return ''; };
  const f=fcfLeitura; fcfLeitura=function(g,v){ return g>=14&&g<18&&(v<=110||v>=180)?f(g,150):f(g,v); }; }"""
def compara(alvo,ref,webkit,N):
    """Diferencial de publicação: os mesmos N exames aleatórios na versão NO AR (ref) e na NOVA (alvo); compara laudo,
    conclusão, avisos do Confira, faixa do topo e estado interno (ST). Diferença não é necessariamente erro — mas
    TODA diferença precisa ser uma mudança DECLARADA da versão nova. As diferenças saem agrupadas por item."""
    casos=_gera_cmp(2026,N); R=[]; ER=[]
    for arq in (ref,alvo):
        srv,url=servir(arq); out=[]; er=[]
        with sync_playwright() as p:
            b=(p.webkit if webkit else p.chromium).launch(); pg=b.new_page(viewport={'width':390,'height':844})
            pg.on('dialog',lambda d:d.accept()); pg.on('pageerror',lambda e:er.append(str(e)[:120]))
            pg.goto(url); pg.wait_for_timeout(600)
            if _regraOnda(ref)!=_regraOnda(alvo):   # R15.36
                pg.evaluate("()=>{ if(typeof ondaA==='function') ondaA=function(){return false;}; if(typeof ondaPend==='function') ondaPend=function(){return false;}; }"); print('  (comparação com a regra da onda a desligada nas duas: ela mudou entre as versões)')
            if arq==alvo and 'function sugEspec' in open(alvo,encoding='utf-8').read() and 'function sugEspec' not in open(ref,encoding='utf-8').read():   # R15.39
                pg.evaluate(_DESL39); print('  (comparação com as novidades da R15.39 desligadas na versão nova: circunferência cefálica, sugestão específica, curva das uterinas pela via e valores sem classificação)')
            for c in casos: out.append(pg.evaluate(_JS_CMP,c))
            b.close()
        srv.shutdown(); R.append(out); ER.append(er)
    nv=lambda t:' '.join(str(t).replace('›','').split())
    G={}; decl=set(); declara=any(k_ in open(alvo,encoding='utf-8').read() and k_ not in open(ref,encoding='utf-8').read() for k_ in ('function plSug','function fcfSug'))
    n41='function semAutor' in open(alvo,encoding='utf-8').read() and 'function semAutor' not in open(ref,encoding='utf-8').read(); t41=0
    n39='function sugEspec' in open(alvo,encoding='utf-8').read() and 'function sugEspec' not in open(ref,encoding='utf-8').read(); tn=0
    n43='function umaVez' in open(alvo,encoding='utf-8').read() and 'function umaVez' not in open(ref,encoding='utf-8').read(); t43=0
    for i,(a,z) in enumerate(zip(*R)):
        if n39 and 'igual ou acima de 3,5 mm' in a['ld']:   # TN de 3,5 mm ou mais: a sugestão mudou (declarada)
            tn+=1; a=dict(a,**{k_:a[k_].replace('Sugere-se aconselhamento e correlação clínica.','Sugere-se avaliação em medicina fetal, com ecocardiografia fetal e discussão de estudo genético fetal.') for k_ in ('ld','conc')})
        if n41 and a['ld']!=z['ld']:
            i_=a['ld'].find('CONCLUSÃO'); b_=a['ld'][:max(i_,0)]+_sa41(a['ld'][max(i_,0):]); t41+=b_!=a['ld']; a=dict(a,ld=b_,conc=_sa41(a['conc']))
        if n43 and (a['ld']!=z['ld'] or a['conc']!=z['conc']):
            i_=a['ld'].find('CONCLUSÃO'); b_=a['ld'][:max(i_,0)]+_uma43(a['ld'][max(i_,0):]); t43+=b_!=a['ld']; a=dict(a,ld=b_,conc=_uma43(a['conc']))
            if re.sub(r'\.\s*Sugere','. Sugere',nv(a['conc']))==re.sub(r'\.\s*Sugere','. Sugere',nv(z['conc'])): a=dict(a,conc=z['conc'])   # o cartão perde a quebra de linha no textContent; o texto do laudo (ld) é comparado inteiro
        if a['ld']!=z['ld'] and a['ld'].split('\n',1)[1:]==z['ld'].split('\n',1)[1:]:   # só a 1ª linha (título e IG)
            G.setdefault('laudo: só o título (1ª linha)',[]).append((i,casos[i]['tipo'],a['ld'].split('\n')[0][:90],z['ld'].split('\n')[0][:90])); a=dict(a,ld=z['ld'])
        for k,nome in (('ld','laudo (além do título)'),('conc','conclusão'),('chk','avisos do Confira'),('est','faixa do topo')):
            if nv(a[k])!=nv(z[k]) and declara and k in ('ld','conc') and _so_sug37(nv(a[k]),nv(z[k])): decl.add(i); continue
            if nv(a[k])!=nv(z[k]):
                la,lz=nv(a[k]),nv(z[k]); j=next((x for x in range(min(len(la),len(lz))) if la[x]!=lz[x]),min(len(la),len(lz)))
                G.setdefault(nome,[]).append((i,casos[i]['tipo'],la[max(0,j-40):j+70],lz[max(0,j-40):j+70]))
        for k in sorted(set(a['st'])|set(z['st'])):
            if n39 and k in ('cc','trInc') and k not in a['st']: continue   # estado novo da R15.39
            if a['st'].get(k)!=z['st'].get(k): G.setdefault('estado ST.'+k,[]).append((i,casos[i]['tipo']))
    if t43: print('  (sugestão repetida que saiu da conclusão, declarada na R15.43, em %d exames)'%t43)
    if t41: print('  (autor e ano fora da conclusão, em %d exames)'%t41)
    if tn: print('  (sugestão nova na translucência nucal de 3,5 mm ou mais, em %d exames)'%tn)
    if ER[1]: G['erros de JavaScript na versão nova']=[tuple(ER[1][:3])]
    nd=sum(len(v) for v in G.values())
    print('\nComparação com a versão no ar (%s) [%s]: %d exames (%d gemelares) → %s'%(os.path.basename(ref),'WebKit' if webkit else 'Chromium',N,
          sum(1 for c in casos if c['tipo']=='g'),'IGUAIS' if not nd else '%d diferença(s)'%nd)+(' (fora a sugestão nova declarada, em %d exames)'%len(decl) if decl else ''))
    for nome,v in G.items():
        print('  ≠ %-36s %d exame(s)'%(nome,len(v)))
        for x in v[:2]: print('       ex.:',json.dumps(x,ensure_ascii=False)[:260])
    if nd: print('  Cada item acima precisa ser uma mudança DECLARADA da versão nova (CONTEXTO.md). Se não for, é regressão: não publique.')
    return nd


# ------------------------------------------------------------------ R15.17 — grupo 56: laudo em Word (emergência)
import base64 as _b64, io as _io, zipfile as _zip, xml.etree.ElementTree as ET
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
SIG_SHA='8f9e036b82e446123ac06fa1379b107488feaf1d5271693cb855318fbcb401da'
A_DOP='Dopplerfluxometria das circulações uteroplacentária e fetoplacentária dentro dos limites da normalidade.'
GER=r"""async (a)=>{ var tipo=a[0],f=a[1],extra=a[2];
  if(extra){ Object.keys(extra).forEach(function(k){ var e=$(k); if(!e) return; if(e.type==='checkbox') e.checked=!!extra[k]; else e.value=extra[k]; e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true})); }); run(); }
  WX.abre(); if(WX.tipo()!==tipo){ WX.troca(tipo); }
  $('wxNome').value='Paciente Teste Zé'; $('wxIdade').value='30';
  Object.keys(f).forEach(function(k){ var v=f[k]; if(Array.isArray(v)&&v.length===2&&typeof v[1]==='string'&&v[0]==='alt') WX.set(k,'alt',v[1]); else WX.set(k,v); });
  var st=WX.estado(), prev=$('wxPrev').innerText;
  var t0=performance.now(); WX.ultimo=null; var b=WX.gera(); var ms=performance.now()-t0; var novo=b?WX.D:null, cru=b?WX.monta(tipo):null; if(b) b=WX.docx(cru,{nome:'Paciente Teste Zé',idade:'30',data:'01/01/2027'});
  var A=(function(){ var t=$('ldT').textContent,L=t.split('\n'),i=L.findIndex(function(x){return /^CONCLUSÃO/.test(x.trim());});
     return {corpo:L.slice(1,i<0?L.length:i).map(function(x){return x.trim();}).filter(Boolean), conc:i<0?'':L.slice(i).join(' ').replace(/^CONCLUSÃO:?\s*/,'').trim()}; })();
  var g=getGA(), h=$('dtHoje').value, dpp=(g!==null&&h)?addDias(h,280-Math.round(g*7)):null;
  var r={ok:!!b, indisp:LAUDO_INDISP, msg:$('wxMsg').textContent, ms:ms, A:A, ig:g===null?null:igExt(sd(g)), dpp:dpp, st:st, prev:prev, g:g,
     pfe:ST.pfe?{w:Math.round(ST.pfe.w), n:rotPfe().n}:null, tri1:ST.tri1?{cls:ST.tri1.cls,txt:ST.tri1.txt}:null,
     estr:(typeof laudoEstruturas==='function')?laudoEstruturas().length:0, conc:cru?cru.conc:null, novo:novo, cru:cru,
     lf:(WX.lf?WX.lf():[]), anom:!!($('anom')&&$('anom').checked), auu:($('mAu')&&$('mAu').value==='pres')};
  if(b){ var u=new Uint8Array(await b.arrayBuffer()), s=''; for(var i=0;i<u.length;i++) s+=String.fromCharCode(u[i]); r.raw=btoa(s); } else r.raw=null;
  $('wxX').click(); r.mem=[WX.ultimo,WX.D,WX.nome].filter(function(x){return x!==null;}).length;
  r.ls=Object.keys(localStorage).map(function(k){return k+'='+localStorage.getItem(k).slice(0,200);}).join('|');
  r.campos=$('wxNome').value+$('wxIdade').value+$('wxCampos').innerHTML; return r; }"""
BYTES="async()=>{ if(!WX.ultimo) return null; var u=new Uint8Array(await WX.ultimo.arrayBuffer()), s=''; for(var i=0;i<u.length;i++) s+=String.fromCharCode(u[i]); return btoa(s); }"
F=[]; N=0
def ok(c,m):
    global N
    N+=1
    if not c: F.append(m)
def doc_txt(raw):
    z=_zip.ZipFile(_io.BytesIO(raw)); assert z.testzip() is None
    nomes=set(z.namelist())
    for p in ('[Content_Types].xml','_rels/.rels','word/document.xml','word/styles.xml','word/_rels/document.xml.rels','docProps/core.xml'): assert p in nomes,p
    for n in nomes:
        if n.endswith('.xml') or n.endswith('.rels'): ET.fromstring(z.read(n))
    root=ET.fromstring(z.read('word/document.xml'))
    ps=[''.join(t.text or '' for t in p.iter(W+'t')) for p in root.iter(W+'p')]
    img=z.read('word/media/assinatura.png') if 'word/media/assinatura.png' in nomes else None
    return ps,img
# ---------- R15.32: o desenho novo não pode perder nada do texto validado ----------
_NUM=r'\d+(?:[.,]\d+)*'
def trechos(N):
    """os trechos editáveis do laudo novo, na ordem da tela"""
    o=[N['titulo']]+[x[1] for x in N['id']]
    for c in N['corpo']:
        if isinstance(c,str): o.append(c)
        elif 'p' in c: o.append(c['p'])
        elif 'lin' in c: o+=[x for x in c['lin'][1:] if x]
    return o+N['conc']+([N['sug']] if N['sug'] else [])+([N['nota']] if N['nota'] else [])
def tudo(N): return '\n'.join(trechos(N)+[x[0] for x in N['id']]+[c['lin'][0] for c in N['corpo'] if isinstance(c,dict) and 'lin' in c]+[c['r'] for c in N['corpo'] if isinstance(c,dict) and 'r' in c]+[c['h'] for c in N['corpo'] if isinstance(c,dict) and 'h' in c])
# palavra do texto validado → como o laudo novo diz a mesma coisa (o que sai de propósito, porque o cabeçalho, a seção, a tabela ou a frase curta já dizem)
_EQUIV={'localização':r'placenta (anterior|posterior|fúndica|lateral|______)','sugere':'','recomenda':'','gestação':r'idade gestacional|intrauterina|gestação','conforme':'','estabelecida':'','fetais':'','fetal':'','curva':'hadlock|intergrowth','volume':'líquido','segundo':'critérios',
 'associado':'','associada':'','inferior':'abaixo|entre os percentis','superior':'acima','cardíacas':'câmaras','observam':'sem alterações','adequadamente':'estruturas avaliadas','visualizadas':'estruturas avaliadas','aplicados':'forma tardia','confirmada':'confirmar','faixa':'normal','dentro':'normal',
 'entre':'percentil|circunferência','velocimetria':'pico sistólico','sugestiva':'sugestivo','acima':'elevad|superior|circunferência|acima','abaixo':'reduzid|circunferência|abaixo','pequeno':'circunferência abdominal','grande':'circunferência abdominal','aumento':'resistência (placentária )?aumentada|elevado','médio':'média',
 'necessária':'avaliação complementar','normais':'normal','dopplervelocimétrico':'doppler','dopplervelocimétricos':'doppler','dopplervelocimétrica':'doppler','alterado':'doppler|líquido','estudo':'doppler|líquido','compartimento':'artérias uterinas','elevada':'aumentada','materno':'artérias uterinas','incompleta':'incompleto|incompleta|não calculado','aplicação':'critérios',
 'vasodilatação':'redistribuição hemodinâmica','realizado':'cálculo de risco','tabela':'hadlock|intergrowth','dessa':'20 semanas','achados':'','classificação':'classificação|circunferência','tamanho':'tamanho|circunferência','limítrofe':'limítrofe|pico sistólico','limítrofes':'limítrofe','atenção':'limítrofe|pico sistólico|atenção','descrito':'limítrofe|pico sistólico','descritos':'limítrofe',
 'parâmetro':'limítrofe|pico sistólico|parâmetro','parâmetros':'limítrofe|parâmetro','correspondente':'','estimado':'','estimada':'','cerebral':'cerebral','biometria':'biometria','semanas':'','datação':'idade gestacional','data':'','avaliação':'','evidente':'','referência':'líquido amniótico normal','aprpd':'diâmetro anteroposterior','urinária':r'dilatação do trato urinário \(utd a','recobrindo':'recobre '}
def _funde38(x,t):
    """R15.38: fusões declaradas de conduta repetida; só vale se a outra metade estiver no laudo"""
    sg=t.lower()
    if 'ecocardiografia fetal em curto prazo' in sg or 'descolamento' in sg and 'imediata' in sg: x=re.sub(r' Sugere-se (avaliação obstétrica e )?ecocardiografia fetal em curto prazo, se a (?:bradi|taqui)cardia persistir\.','',x)
    if 'avaliação obstétrica imediata' in sg: x=x.replace(' Sugere-se pesquisa de vasa prévia por via transvaginal com Doppler colorido.','')
    if '7 a 10 dias' in sg: x=x.replace(' Sugere-se controle ultrassonográfico em 2 a 4 semanas.','')
    if 'avaliação da cicatriz uterina por via transvaginal' in sg: x=x.replace(' Sugere-se controle ultrassonográfico por via transvaginal e, se houver cesárea anterior, avaliação da cicatriz uterina.','')
    return x
def _funde39(x,t,N):
    """R15.39: fusões declaradas; só valem se a outra metade estiver no laudo"""
    sg=N.get('sug') or ''
    if (sg or 'avaliação obstétrica imediata' in t) and 'correlação clínica e seguimento' not in sg: x=x.replace(' Sugere-se correlação clínica e seguimento conforme protocolo assistencial.','')
    if 'avaliação obstétrica imediata' in t: x=re.sub(r' Sugere-se avaliação obstétrica(?: em curto prazo)?(?:, com [^.]*)?\.','',x)
    if 'medicina fetal' in sg and 'ecocardiografia fetal' in sg: x=re.sub(r' Sugere-se avaliação em medicina fetal, com ecocardiografia fetal, se a (?:bradi|taqui)cardia persistir\.','',x)
    if re.search(r'medicina fetal em curto prazo, com [^;]*ecocardiografia fetal',sg): x=re.sub(r' Sugere-se (?:avaliação obstétrica e )?ecocardiografia fetal em curto prazo, se a (?:bradi|taqui)cardia persistir\.','',x)
    if 'cálculo do risco de pré-eclâmpsia em software validado' in sg: x=x.replace(' Considerar cálculo formal de risco em protocolo/software validado, quando aplicável.','')
    return re.sub(r'\(não classificável para a idade gestacional\)','',x) if 'sem referência nesta idade' in t else x
def _sa(x):
    """R15.41: o que semAutor() tira da conclusão (autor, ano e nome da curva). A fonte é conferida nas referências (grupo 82)"""
    x=re.sub(r' \((?:referência )?(?:Ciobanu 2019/FMF|Khalil et al\. 2019|Pruksanusak 2014|Sukonpan 2008)\)','',x); x=re.sub(r'fim da tabela de [^);]+','fim da tabela',x)
    return re.sub(r'; (?:Hadlock 1991|(?:o )?INTERGROWTH-21st) não tem percentil','; a curva de peso não tem percentil',x).replace(' do padrão INTERGROWTH-21st para peso',' da curva de peso').replace(' de peso por Hadlock 1991',' de peso')
def perdeu(cru,N):
    """todo número e toda palavra (5 letras ou mais) do texto validado tem de estar no laudo novo; exceções só as declaradas acima e os cortes de percentil, que a tabela e a frase já traduzem"""
    t=tudo(N); low=t.lower(); nn=set(re.findall(_NUM,t)); M=[]
    for x in [c if isinstance(c,str) else ' '.join(c['tab']) for c in cru['corpo']]+[_sa(c) for c in cru['conc']]:
        x=_funde39(_funde38(x,t),t,N)   # R15.38 e R15.39
        if 'avaliação obstétrica imediata' in t: x=re.sub(r'; sugere-se (?:complementação por via transvaginal e )?avaliação obstétrica(?=\.)','',x)
        if 'Óbito fetal' in t and x.startswith('Circunferência abdominal: '): continue   # no óbito não se lê percentil (R15.30); essa linha escapava quando faltava medida para o peso
        for n in set(re.findall(_NUM,x)):
            if n not in nn and not (n in ('3','5','10','90','95') and re.search(r'\bp'+n+r'\b|percentil '+n+r'\b',x)): M.append(('número',n,x[:140]))
        for w in set(re.findall(r'[a-zà-ú]{5,}',x.lower())):
            if w not in low and not (w in _EQUIV and re.search(_EQUIV[w],low)): M.append(('palavra',w,x[:140]))
    return M
def checa(nome,r,raw,tipo,f,sig=True):
    ps,img=doc_txt(raw); T='\n'.join(ps); ok(r['ok'],(nome,'não gerou',r['msg']))
    conc=[p for p in ps if re.match(r'^\d+\.',p)]; C='\n'.join(conc); st=r['st']
    ok('Paciente Teste Zé' in ps[:4] and '30 anos' in ps[:6],(nome,'cabeçalho',ps[:6]))
    ok(img is not None and hashlib.sha256(img).hexdigest()==SIG_SHA,(nome,'assinatura embutida ausente/alterada'))
    ok(not r['campos'].strip(),(nome,'formulário não limpou ao fechar'))
    ok(r['mem']==0,(nome,'laudo ficou na memória da página depois de fechar'))
    ok('Teste Zé' not in r['ls'] and 'Paciente' not in r['ls'] and 'assinatura' not in r['ls'],(nome,'algo gravado no aparelho',r['ls'][:80]))
    ok([re.sub(r'^\d+\.','',x) for x in conc]==r['conc'],(nome,'Word ≠ prévia/monta'))
    for i_,c_ in enumerate(r['novo']['conc']+([r['novo']['sug']] if r['novo']['sug'] else [])): ok(c_[:60] in r['prev'],(nome,'prévia não mostra o item',c_[:60]))
    ok(not perdeu(r['cru'],r['novo']),(nome,'desenho novo perdeu',perdeu(r['cru'],r['novo'])[:2]))
    perda=bool(r['tri1'] and r['tri1']['cls'] in ('perda','suspeito'))
    if r['ig'] and not perda: ok(r['ig'] in C,(nome,'IG na conclusão',r['ig']))
    if perda: ok('Data provável do parto' not in C and 'vitalidade embrionária presente' not in C,(nome,'perda com DPP/vitalidade'))
    if r['dpp'] and not perda: d=r['dpp'].split('-'); ok('Data provável do parto: %s/%s/%s.'%(d[2],d[1],d[0]) in C,(nome,'DPP',r['dpp']))
    # texto livre de alteração vai ao corpo e à conclusão
    for k,v in f.items():
        if k not in st: continue
        if isinstance(v,list) and len(v)==2 and v[0]=='alt' and v[1]:
            frag=re.sub(r'\s+',' ',re.sub(r'[\x00-\x1f]',' ',v[1])).strip()[:25].lower(); ok(frag in T.split('CONCLUSÃO')[0].lower(),(nome,'alteração fora do corpo',k)); ok(frag.lower() in C.lower(),(nome,'alteração fora da conclusão',k))
    if tipo in('obs','m2'):
        if r['pfe']: ok('Peso fetal estimado: %s g, percentil %s'%(format(r['pfe']['w'],',').replace(',','.'),r['pfe']['n']) in C,(nome,'PFE ≠ tela',r['pfe']))
        for l in r['A']['corpo']:
            if not l.startswith('PFE') and not l.startswith('FCF:'): ok(l in ps or any(l.rstrip('.') in p or l[0].lower()+l[1:].rstrip('.') in p for p in ps),(nome,'linha do app faltando no Word',l[:80]))   # R15.19: no morfológico o achado vai dentro do sistema
        ac=r['A']['conc']
        if ac:
            for fr in [x.strip() for x in re.split(r'(?<=\.)\s+',ac) if x.strip()]:
                if fr.startswith('Parâmetros Doppler fetais avaliados sem alterações'): ok(fr in C or A_DOP in C,(nome,'Doppler normal sumiu')); continue
                if r['pfe']: fr=fr.replace(' (percentil %s)'%r['pfe']['n'],'')
                ok(fr[1:] in _sa(C),(nome,'frase da conclusão do app faltando',fr[:90]))
        if A_DOP in C:
            ut=[l for l in r['A']['corpo'] if l.startswith('Artérias uterinas')]
            ok(ut and not re.search('acima|abaixo|aument',ut[0],re.I) and any(l.startswith('Artéria umbilical') for l in r['A']['corpo']) and 'Parâmetros Doppler fetais avaliados sem alterações' in ac,(nome,'frase A sem sustentação'))
        if tipo=='obs': ok(('Não se observam alterações evidentes' in T)==(len(r['lf'])==0 and not r['anom']),(nome,'estruturas incoerente com o app',r['lf'][:2],r['anom']))
        if tipo=='m2':
            estrut=[x for x in r['lf'] if not x.startswith('Marcadores observados')]
            iso=[x for x in estrut if re.match(r'(Cerebelo com diâmetro transverso de .+, acima|Diâmetro biocular|Relação circunferência torácica/abdominal no limite)',x)]; estrut=[x for x in estrut if x not in iso and not re.match(r'(Pelve renal .+(abaixo da faixa de dilatação do trato urinário| cm)|Ureter medindo .+ cm)\.$',x)]
            ok(estrut or r['anom'] or all(any(k in C for k in (('cerebelo com diâmetro transverso acima',) if x[0]=='C' else ('diâmetro biocular a',) if x[0]=='D' else ('circunferências torácica e abdominal no limite',))) for x in iso),(nome,'medida isolada fora da conclusão',iso))
            ok(bool(re.search(r'Ausência de (outras )?alterações morfológicas',C))==(not estrut and not r['anom']),(nome,'ausência morfológica incoerente',estrut[:2],r['anom']))
            if re.search(r'Ausência de (outras )?alterações morfológicas',C):   # R15.25: "outras" se e só se a conclusão do app já cita achado morfológico
                ok(('Ausência de outras alterações morfológicas' in C)==bool(re.search(r'achados? morfológicos?',ac or '',re.I)),(nome,'"outras" incoerente com a conclusão do app',(ac or '')[-120:]))
        ok(('localização ______' in T)==(not st.get('plLoc')),(nome,'placenta sem localização',st.get('plLoc')))
        ok(('umbilical única' in C.lower())==bool(r['auu']) and (('dois vasos' in T)==bool(r['auu'])),(nome,'AUU ≠ marcador do app'))
        if r['g'] is not None: ok(('Líquido amniótico em volume normal à avaliação subjetiva' in T)==(not any(l.startswith('Líquido amniótico') for l in r['A']['corpo'])),(nome,'líquido ≠ app'))
        if r['g'] is not None and r['g']>=36 and st.get('apr') in ('pélvica','córmica'): ok('apresentação '+st['apr'] in C,(nome,'pélvica a termo fora da conclusão'))
        ok(T.count('frequência de')<=1,(nome,'FC duplicada'))
    if tipo=='ini':
        evo=r['tri1'] and r['tri1']['cls']=='evolucao'
        ok(('vitalidade embrionária presente' in C)==bool(evo and not perda),(nome,'vitalidade incoerente',r['tri1']))
        if r['tri1'] and not evo and r['tri1']['txt']: ok(r['tri1']['txt'][1:40] in C,(nome,'texto do app (1º tri) ausente'))
    return ps

def g_r1517(pg):
    """Grupo 56 (R15.17): Word de emergência — abre (ZIP + XML); valores = tela; modelo deduzido da IG + título do laudo (sem
    pergunta); tudo começa normal; o que o app achou prevalece; laudo bloqueado pelo app bloqueia o Word; texto livre (limpo de
    caracteres de controle) vai ao corpo e à conclusão; perda no 1º tri sem DPP/vitalidade; frase A do Doppler só sustentada
    (nunca com incisura); campos que o app já tem não são perguntados; assinatura íntegra (SHA); nada gravado no aparelho nem
    na memória depois de fechar; fechar sem gerar desfaz; data local; contraste ≥ 4,5:1; < 150 ms."""
    global F,N
    F=[]; N=0; err=[]
    pg.on('pageerror',lambda e:err.append(str(e)[:160]))
    pg.evaluate("()=>{ navigator.canShare=function(){return false;}; HTMLAnchorElement.prototype.click=function(){}; }")
    def caso(nome,c,tipo,f,extra=None,sig=True):
        pg.evaluate(_JS_CMP,c); r=pg.evaluate(GER,[tipo,f,extra]); raw=r['raw']
        if raw is None: return r,None
        return r,checa(nome,r,base64.b64decode(raw),tipo,f,sig)
    U=lambda **k: dict({'tipo':'u','diast':'na','incD':'na','incE':'na','via':None},**k)
    FULL={'fc':'140','plLoc':['anterior']}
    # --- casos clínicos dirigidos ---
    r,ps=caso('AU diástole zero',U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=24.0,bFL=5.5,mbv=3.0,auip=1.9,acmip=1.2,diast='zero'),'obs',FULL)
    ok(A_DOP not in '\n'.join(ps),('AU zero','frase A indevida'))
    r,ps=caso('uterinas altas',U(sem=26,dias=0,bDBP=6.5,bCC=24.0,bCA=21.5,bFL=4.8,mbv=4.0,auip=1.1,acmip=1.9,diast='pres',utD=2.4,utE=2.2,via='ta'),'obs',FULL)
    ok(A_DOP not in '\n'.join(ps),('uterinas altas','frase A indevida'))
    r,ps=caso('Doppler normal completo',U(sem=32,dias=3,bDBP=8.2,bCC=29.8,bCA=28.0,bFL=6.2,mbv=5.0,auip=0.95,acmip=1.9,diast='pres',utD=0.8,utE=0.7,via='ta'),'obs',FULL)
    ok(A_DOP in '\n'.join(ps),('Doppler normal','frase A ausente'))
    r,ps=caso('só AU+ACM (sem uterinas)',U(sem=32,dias=3,bDBP=8.2,bCC=29.8,bCA=28.0,bFL=6.2,mbv=5.0,auip=0.95,acmip=1.9,diast='pres'),'obs',FULL)
    ok(A_DOP not in '\n'.join(ps),('sem uterinas','frase A sem uterinas'))
    r,ps=caso('pós-termo PIG',U(sem=41,dias=3,bDBP=9.0,bCC=32.0,bCA=29.5,bFL=7.0,mbv=3.0),'obs',FULL)
    ok(any('inferior a' in x and '41+0' in x for x in ps),('pós-termo PIG','limite 41+0 ausente',[x for x in ps if 'Peso' in x]))
    r,ps=caso('pós-termo acima',U(sem=41,dias=3,bDBP=9.6,bCC=34.5,bCA=37.0,bFL=7.6,mbv=3.0),'obs',FULL)
    ok(not any('percentil' in x and 'Peso fetal' in x and 'inferior' not in x and 'não tem percentil' not in x for x in ps),('pós-termo acima','percentil inventado',[x for x in ps if 'Peso' in x]))
    r,ps=caso('placenta prévia TV',U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),'obs',FULL,{'plOI':'1.0','plVia':'tv'})
    T='\n'.join(ps); ok('dista' not in T and 'prévia' in T.lower(),('prévia','placenta prévia do app ausente ou distância duplicada'))
    r,ps=caso('tudo normal sem tocar',U(sem=28,dias=0,bDBP=7.2,bCC=26.0,bCA=23.5,bFL=5.3,mbv=5.0),'obs',{})
    T='\n'.join(ps); ok('presentes e rítmicos' in T and 'Não se observam alterações evidentes' in T and 'três vasos' in T and 'localização ______' in T,('tudo normal','padrão normal/placenta'))
    r,ps=caso('FC do app (fcf2) sem duplicar',U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),'obs',{'plLoc':['posterior']},{'fcf2':'95'})
    T='\n'.join(ps); ok('frequência de 95 bpm' in T and 'FCF: 95' not in T,('fcf2','FC'))
    r,ps=caso('alterações livres + achados do app',U(sem=37,dias=2,bDBP=9.0,bCC=32.5,bCA=32.0,bFL=7.0,mbv=1.5),'obs',{'apr':'pélvica','dorso':'à esquerda','plLoc':['posterior','fúndica'],'plAsp':['alt','lagos venosos placentários'],'rit':['alt','extrassístoles isoladas']},{'mAu':'pres','ePel':'1.2'})
    C='\n'.join(ps); ok('apresentação pélvica' in C and 'artéria umbilical única' in C.lower() and 'posterior e fúndica' in C and 'dorso à esquerda' in C and 'Estruturas fetais avaliadas, com os achados descritos a seguir.' in C and 'Líquido amniótico em volume normal' not in C,('alterações','itens categóricos / achados do app',[x for x in ps if 'Estrut' in x or 'Líquido' in x]))
    r,ps=caso('morfo 2 com ventriculomegalia',U(sem=22,dias=0,bDBP=5.3,bCC=19.8,bCA=17.3,bFL=3.8,mbv=4.5,eAtr=1.3),'m2',FULL)
    ok('Ausência de alterações morfológicas' not in '\n'.join(ps),('VM','ausência com achado do app'))
    r,ps=caso('morfo 2 face não caracterizada',U(sem=22,dias=0,bDBP=5.3,bCC=19.8,bCA=17.3,bFL=3.8,mbv=4.5),'m2',dict(FULL,nc2=['sFace']))
    ok(any('Ausência de alterações morfológicas' in x and 'face não caracterizad' in x for x in ps),('m2 nc','ressalva da face'))
    r,ps=caso('inicial perda',U(sem=8,dias=0,rCCN=0.8),'ini',{'bcfE':'aus'})
    r,ps=caso('inicial evolução + descolamento',U(sem=8,dias=1,rCCN=1.6),'ini',{'fc':'165','trof':'posterior','cl':'direito','desc':['alt','área de descolamento ovular subcoriônica medindo 2,1 x 0,8 cm']})
    ok(any('vitalidade embrionária presente' in x for x in ps) and any('descolamento ovular' in x for x in ps if x[:2]=='2.'),('inicial','evolução/descolamento'))
    pg.evaluate(_JS_CMP,U(sem=8,dias=1,rCCN=1.6)); tv=pg.evaluate("()=>{ VIA_VIAB='ta'; try{renderViaViab();}catch(_){ } run(); WX.abre(); var t=WX.monta().titulo; $('wxX').click(); VIA_VIAB=null; run(); return t; }")
    ok(tv.endswith('(VIA ABDOMINAL)'),('via do app','título ignora a via abdominal do app',tv))
    r,ps=caso('inicial líquido livre',U(sem=7,dias=0,rCCN=0.9),'ini',{'ll':'mod'})
    ok(any('moderada a grande' in x for x in ps if re.match(r'^\d\.',x)),('inicial','líquido livre na conclusão'))
    r,ps=caso('morfo1 sem BCF',U(sem=12,dias=4,rCCN=6.0,rTN=0.15),'m1',{'bcfE':'aus'})
    ok(not any('Ausência de alterações morfológicas' in x or 'Data provável' in x for x in ps),('morfo1 sem BCF','rotina com perda',[x for x in ps if x[:2] in('1.','2.','3.')]))
    r,ps=caso('morfo 1 normal',U(sem=12,dias=4,rCCN=6.0,rTN=0.15),'m1',{})
    ok(any('Ausência de alterações morfológicas' in x for x in ps),('morfo1','ausência ausente'))
    r,ps=caso('morfo 1 com estrutura não caracterizada',U(sem=12,dias=4,rCCN=6.0,rTN=0.15),'m1',{'nc1':['sFace']})
    ok(any('Ausência de alterações morfológicas' in x and 'face não caracterizad' in x for x in ps) and any(x=='Face: não caracterizada nas condições do exame.' for x in ps),('morfo1','não caracterizado',[x for x in ps if x[:2] in('1.','2.','3.','4.')]))
    r,ps=caso('morfo 1 com anomalia marcada no app',U(sem=12,dias=4,rCCN=6.0,rTN=0.15),'m1',{},{'anom':True})
    ok(not any('Ausência de alterações morfológicas' in x for x in ps) and any('Anomalia congênita marcada no exame: ______.' in x for x in ps),('morfo1','anomalia marcada',[x for x in ps if x[:2] in('1.','2.','3.','4.')]))
    r,ps=caso('incisura bilateral com IP normal',U(sem=24,dias=0,bDBP=6.0,bCC=22.0,bCA=19.5,bFL=4.4,mbv=4.5,auip=1.1,acmip=1.8,diast='pres',utD=1.0,utE=1.1,via='ta',incD='pres',incE='pres'),'obs',FULL)
    ok(A_DOP not in '\n'.join(ps) and any('incisura' in x for x in ps),('incisura','frase A com incisura'))
    r,ps=caso('caracteres de controle',U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),'obs',dict(FULL,plAsp=['alt','foco\u000becogênico\u0001 intracardíaco <E> & "x"']))
    ok(any('foco ecogênico' in x.lower() and 'intracardíaco <E> & "x"' in x for x in ps),('controle','texto livre perdido/escapado errado'))
    # modelo deduzido (sem pergunta): IG + título do laudo do app
    pg.evaluate(_JS_CMP if False else _JS_CMP,U(sem=8,dias=1,rCCN=1.6)); ok(pg.evaluate("()=>{WX.abre(); var t=WX.tipo(); $('wxX').click(); return t;}")=='ini',('modelo','8 sem ≠ inicial'))
    pg.evaluate(_JS_CMP,U(sem=12,dias=4,rCCN=6.0,rTN=0.15)); ok(pg.evaluate("()=>{WX.abre(); var t=WX.tipo(); $('wxX').click(); return t;}")=='m1',('modelo','TN ≠ morfo 1º'))
    t=pg.evaluate("()=>{WX.abre(); WX.titulo('obst'); var t=WX.tipo(), s=document.querySelector('#segTit button.on').getAttribute('data-t'); WX.titulo('morfo'); var t2=WX.tipo(); $('wxX').click(); return [t,s,t2];}")
    ok(t==['ini','obst','m1'],('modelo','troca pelo título no 1º tri',t))
    pg.evaluate(_JS_CMP,U(sem=22,dias=0,bDBP=5.3,bCC=19.8,bCA=17.3,bFL=3.8,mbv=4.5))
    t=pg.evaluate("()=>{WX.abre(); var a=WX.tipo(); WX.set('apr','pélvica'); WX.set('plAsp','alt','achado X'); WX.titulo('morfo'); var b=WX.tipo(), s=document.querySelector('#segTit button.on').getAttribute('data-t'), st=WX.estado(); $('wxX').click(); return [a,b,s,st.apr];}")
    ok(t==['obs','m2','morfo','pélvica'],('modelo','troca obst→morfo no 2º tri / carregar marcações',t))
    # coerência situação ⇄ apresentação pelo toque
    t=pg.evaluate("()=>{WX.abre(); document.querySelector('.wxC[data-k=\"sit\"][data-v=\"transversa\"]').click(); var a=WX.estado().apr; document.querySelector('.wxC[data-k=\"apr\"][data-v=\"cefálica\"]').click(); var s=WX.estado().sit; $('wxX').click(); return [a,s];}")
    ok(t==['córmica','longitudinal'],('coerência','transversa/córmica',t))
    # campos que o app já tem não são perguntados
    pg.evaluate(_JS_CMP,U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0))
    t=pg.evaluate("()=>{ $('fcf2').value='140'; $('plOI').value='3.5'; run(); WX.abre(); var h=$('wxCampos').innerHTML; var r=[!!document.querySelector('#wxCampos input.wxN[data-k=\"fc\"]'), h.indexOf('140 bpm (do app)')>=0, h.indexOf('3,50 cm (do app')>=0, !!$('wxTipo')]; $('wxX').click(); $('fcf2').value=''; $('plOI').value=''; run(); return r;}")
    ok(t==[False,True,True,False],('redundância','FC/borda/modelo ainda perguntados',t))
    r,ps=caso('laudo bloqueado pelo app (DBP impossível)',U(sem=30,dias=0,bDBP=15.0,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),'obs',FULL)
    ok(ps is None and 'bloqueou' in r['msg'],('bloqueio','Word gerado com laudo indisponível',r['msg']))
    pg.evaluate(_JS_CMP,U(sem=22,dias=0,bDBP=5.3,bCC=19.8,bCA=17.3,bFL=3.8))
    t=pg.evaluate("()=>{ var a=TITULO_MAN; WX.abre(); WX.titulo('morfo'); $('wxX').click(); return [a,TITULO_MAN]; }")
    ok(t[0]==t[1],('fechar sem gerar','título do laudo não voltou',t))
    # contraste (≥ 4,5:1) das opções marcadas, alteração e "marque", nos dois temas
    for tema in ('claro','escuro'):
        cs=pg.evaluate("""(tema)=>{ document.documentElement.setAttribute('data-tema',tema); WX.abre(); WX.set('rit','alt','x');
          function rgb(s){ var m=s.match(/\\d+(\\.\\d+)?/g).map(Number); return m.slice(0,3); }
          function L(c){ c=c.map(function(v){v/=255; return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);}); return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]; }
          function cr(a,b){ var x=L(rgb(a)),y=L(rgb(b)); return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05); }
          var on=document.querySelector('.wxC.on:not(.x)'), al=document.querySelector('.wxC.x.on'), em=document.querySelector('.wxR em'), bg=getComputedStyle($('wxBd')).backgroundColor, bgO=getComputedStyle(document.querySelector('.wxF')).backgroundColor;
          var fundo=getComputedStyle(document.getElementById('wxOv')).backgroundColor;
          var r=[cr(getComputedStyle(on).color,getComputedStyle(on).backgroundColor), cr(getComputedStyle(al).color,getComputedStyle(al).backgroundColor), em?cr(getComputedStyle(em).color,fundo):9];
          $('wxX').click(); document.documentElement.removeAttribute('data-tema'); return r; }""",tema)
        ok(all(x>=4.5 for x in cs),('contraste',tema,[round(x,2) for x in cs]))
    # espelho: abrir e fechar sem gerar não muda o exame do app
    pg.evaluate(_JS_CMP,U(sem=8,dias=1,rCCN=1.6))
    est=pg.evaluate("()=>{ var a=$('semBcf').value; WX.abre(); var b=$('semBcf').value; $('wxX').click(); return [a,b,$('semBcf').value,$('ldT').textContent.length]; }")
    ok(est[0]=='' and est[1]=='pres' and est[2]=='',('espelho','não restaurou ao fechar',est))
    r,ps=caso('gemelar bloqueado',U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7),'obs',FULL,{'gemelar':True})
    ok(ps is None and 'Gemelar' in r['msg'],('gemelar','não bloqueou'))
    pg.evaluate("()=>{ $('gemelar').checked=false; run(); }")
    # --- aleatórios ---
    # data local quando a data do exame está vazia (23:30 em Maceió = dia seguinte em UTC)
    ctx=pg.context.browser.new_context(timezone_id='America/Maceio'); pz=ctx.new_page(); pz.clock.install(time='2026-12-24T02:30:00Z'); pz.goto(pg.url); pz.wait_for_timeout(600)
    pz.evaluate("()=>{ navigator.canShare=function(){return false;}; HTMLAnchorElement.prototype.click=function(){}; }")
    pz.evaluate(_JS_CMP,U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0))
    pz.evaluate("()=>{ $('dtHoje').value=''; WX.abre(); WX.gera(); }"); raw=pz.evaluate(BYTES); ps_,_=doc_txt(base64.b64decode(raw))
    ok('23/12/2026' in ps_[:8],('data local',ps_[:8])); ctx.close()
    BLOQ=[]; rnd=random.Random(17); casos=[c for c in _gera_cmp(1717,400) if c['tipo']=='u' and c['sem']>=14][:150]; tempos=[]
    OPS={'sit':['longitudinal','longitudinal','transversa'],'apr':['cefálica','cefálica','pélvica'],'fc':['','138'],'mov':['pres','nobs'],'dorso':['','','à direita','posterior'],
         'plLoc':[[],['anterior'],['posterior','lateral direita']],'plGrau':['I','III'],'sexo':['','feminino'],'plAsp':['ok',['alt','calcificações difusas']],
         'nc2':[[],[],['sFace'],['sCol','sMem']],'rit':['ok','ok',['alt','extrassístoles']]}
    for i,c in enumerate(casos):
        tipo='m2' if 18<=c['sem']<=30 and rnd.random()<.5 else 'obs'
        f={k:rnd.choice(v) for k,v in OPS.items()}
        ex={'mAu':rnd.choice(['','','aus','pres']),'anom':rnd.random()<.12}
        r,ps=caso('aleatório %d (%ss)'%(i,c['sem']),c,tipo,f,ex,sig=rnd.random()<.8); tempos.append(r['ms'])
        if ps is None: BLOQ.append(i); ok(r['indisp'] and 'bloqueou' in r['msg'],('aleatório %d'%i,'não gerou sem motivo',r['msg']))
    tempos.sort(); print('aleatórios bloqueados pelo próprio app (valor impossível):',len(BLOQ),'de',len(casos))
    print('tempo para gerar o Word: mediana %.1f ms · p90 %.1f ms · máx %.1f ms'%(tempos[len(tempos)//2],tempos[int(len(tempos)*.9)],tempos[-1]))
    ok(tempos[int(len(tempos)*.9)]<150,('tempo',tempos[-5:]))
    ok(not err,('erros JS',err[:3]))
    grupo('56 Laudo em Word (emergência): modelo pela IG, tudo normal até marcar, achados do app prevalecem, nada salvo',N,F)


# ------------------------------------------------------------------ R15.18 — grupo 57: contraste dos botões + FC do Word pela IG
_JS_CONTRASTE_BOTOES = r"""(tema)=>{
  if(tema) document.documentElement.setAttribute('data-tema',tema); else document.documentElement.removeAttribute('data-tema');
  function rgb(s){ return (s.match(/[\d.]+/g)||[]).map(Number); }
  function L(c){ c=c.slice(0,3).map(function(v){v/=255; return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);}); return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]; }
  function cr(a,b){ var x=L(a),y=L(b); return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05); }
  var amostras=[['<button class="cpy">x</button>','.cpy'],['<button class="cpy fail">x</button>','.cpy.fail'],
    ['<div class="undoBar"><button>x</button></div>','.undoBar button'],['<div class="tab"><b style="display:block">5</b></div>','.tab b'],
    ['<button class="prox">x</button>','.prox'],['<button class="rec-ok">x</button>','.rec-ok'],['<div class="tipoEx"><button class="on">x</button></div>','.tipoEx button.on'],
    ['<button class="apply">x</button>','.apply'],['<span class="teo-n">1</span>','.teo-n'],['<div id="wxCampos"><button class="wxC on">x</button></div>','.wxC.on'],
    ['<div id="wxCampos"><button class="wxC x on">x</button></div>','.wxC.x.on'],['<div id="estPfe"><span class="chipF on fA">x</span></div>','#estPfe .chipF.on.fA']];
  var host=document.createElement('div'); host.style.cssText='position:fixed;left:-9999px;top:0'; document.body.appendChild(host);
  var out=amostras.map(function(a){ host.innerHTML=a[0]; var e=host.querySelector(a[1].replace(/^#[\w-]+ /,'').replace(/^\.\w+ /,'')) || host.querySelector('*:last-child');
    var s=getComputedStyle(e), fg=rgb(s.color), bg=rgb(s.backgroundColor); return [a[1], bg.length>3&&bg[3]<0.95?99:Math.round(cr(fg,bg)*100)/100]; });
  host.remove(); document.documentElement.removeAttribute('data-tema'); return out; }"""

def g_r1518(pg):
    """Grupo 57 (R15.18): (A) todo botão/opção com fundo de destaque tem contraste ≥ 4,5:1 nos dois temas (claro com o teal
    escurecido #2b7393; escuro com texto escuro sobre o destaque) e nenhum texto de botão visível fica abaixo disso;
    (B) dica "Salvar em Arquivos"; (D) FC do Word interpretada pela IG com a mesma leitura do app — tabela dirigida
    (Doubilet, Silva & Bailão, Pettersen & Faria, FIGO 110–160, faixas sem referência) e concordância com o flag do app
    em exames aleatórios do 1º ao 3º trimestre."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    # (A) amostras de cada estilo de botão, nos dois temas
    for tema in ('claro','escuro'):
        for sel,c in pg.evaluate(_JS_CONTRASTE_BOTOES,tema):
            ok(c>=4.5,('contraste',tema,sel,c))
    # (A) varredura do que está visível: nenhum texto de botão abaixo de 4,5:1
    VARRE=r"""(tema)=>{ if(tema) document.documentElement.setAttribute('data-tema',tema); else document.documentElement.removeAttribute('data-tema');
      function rgb(s){ return (s.match(/[\d.]+/g)||[]).map(Number); }
      function L(c){ c=c.slice(0,3).map(function(v){v/=255; return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);}); return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]; }
      function bgOf(e){ while(e){ var c=rgb(getComputedStyle(e).backgroundColor); if(c.length>=3&&(c.length<4||c[3]>0.95)) return c; if(c.length>3&&c[3]>0.5) return null; e=e.parentElement; } return [255,255,255]; }
      var out=[]; document.querySelectorAll('button, .cpy, .wxC, .tab b, a').forEach(function(e){
        var r=e.getBoundingClientRect(), s=getComputedStyle(e); if(!(r.width>0&&r.height>0)||s.visibility==='hidden'||parseFloat(s.opacity)<0.6||e.disabled) return;
        if(!e.textContent.trim()) return; var bg=bgOf(e); if(!bg) return; var fg=rgb(s.color), x=L(fg), y=L(bg), c=(Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);
        var fs=parseFloat(s.fontSize), fw=parseInt(s.fontWeight)||400, lim=(fs>=24||(fs>=18.66&&fw>=700))?3:4.5;
        if(c<lim) out.push((e.id||e.className||e.tagName)+' '+e.textContent.trim().slice(0,20)+' '+(Math.round(c*100)/100)); });
      document.documentElement.removeAttribute('data-tema'); return out; }"""
    pg.evaluate(_JS_CMP,{'tipo':'u','sem':32,'dias':3,'bDBP':8.2,'bCC':29.8,'bCA':28.0,'bFL':6.2,'mbv':5.0,'auip':0.95,'acmip':1.9,'diast':'pres','utD':0.8,'utE':0.7,'incD':'na','incE':'na','via':'ta'})
    for tema in ('claro','escuro'):
        ruins=[]
        for aba in ('p1','p2','p3','p4'):
            pg.evaluate("(t)=>{ var b=document.querySelector('.tab[data-p=\"'+t+'\"]'); if(b) b.click(); }",aba); pg.wait_for_timeout(120)
            ruins+=pg.evaluate(VARRE,tema)
        pg.evaluate("()=>WX.abre()"); pg.wait_for_timeout(120); ruins+=pg.evaluate(VARRE,tema)
        pg.evaluate("()=>{WX.confere(); $('lvProx').hidden=false; const e=document.querySelector('#lvPg .lvL.s-k .lvE'); e.textContent+=' x'; e.dispatchEvent(new Event('input',{bubbles:true})); $('lvProx').hidden=false;}"); ruins+=pg.evaluate(VARRE,tema); pg.evaluate("()=>{$('lvX').click();$('wxX').click();$('wxX').click();}")
        ok(not ruins,('botões abaixo de 4,5:1',tema,sorted(set(ruins))[:6]))
    # (B) dica Salvar em Arquivos
    t=pg.evaluate("()=>{ WX.abre(); var d=document.querySelector('.lvRot'); var v=d&&d.textContent; $('wxX').click(); return v||''; }")
    ok('Salvar em Arquivos' in t,('dica Salvar em Arquivos',t))
    # (D) tabela dirigida: corpo e conclusão
    U=lambda **k: dict({'tipo':'u','diast':'na','incD':'na','incE':'na','via':None},**k)
    TAB=[(U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),'obs',95,'abaixo de 110 bpm','Bradicardia fetal: frequência cardíaca de 95 bpm'),
         (U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),'obs',140,'dentro do esperado para a idade gestacional',None),
         (U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),'obs',175,'acima de 160 bpm','Taquicardia fetal: frequência cardíaca de 175 bpm'),
         (U(sem=16,dias=0,bDBP=3.5,bCC=12.5,bCA=10.5,bFL=2.1,mbv=4.0),'obs',150,'frequência de 150 bpm.',None),
         (U(sem=12,dias=4,rCCN=6.0,rTN=0.15),'m1',120,'abaixo da faixa de referência para a idade gestacional (p5 a p95: 152 a 171 bpm)','Frequência cardíaca fetal de 120 bpm, abaixo'),
         (U(sem=12,dias=4,rCCN=6.0,rTN=0.15),'m1',160,'dentro do esperado para a idade gestacional',None),
         (U(sem=8,dias=1,rCCN=1.6),'ini',120,'abaixo da faixa de referência para a idade gestacional (148 a 176 bpm)','Frequência cardíaca embrionária de 120 bpm, abaixo'),
         (U(sem=8,dias=1,rCCN=1.6),'ini',165,'dentro do esperado para a idade gestacional',None),
         (U(sem=6,dias=1,rCCN=0.4),'ini',85,'(limite de 100 bpm)','abaixo de 90 bpm, faixa associada a pior prognóstico'),
         (U(sem=6,dias=5,rCCN=0.7),'ini',115,'(limite de 120 bpm)','Sugere-se controle ultrassonográfico em 7 a 10 dias'),
         (U(sem=6,dias=5,rCCN=0.7),'ini',160,'sem significado prognóstico',None)]
    for c,tipo,fc,corpo,conc in TAB:
        pg.evaluate(_JS_CMP,c)
        r=pg.evaluate("(a)=>{ WX.abre(); if(WX.tipo()!==a[0]) WX.troca(a[0]); WX.set('fc',String(a[1])); var D=WX.monta(), p=$('wxPrev').innerText; $('wxX').click(); return {c:D.corpo.filter(function(x){return typeof x==='string';}).join('\\n'), k:D.conc.join('\\n'), p:p}; }",[tipo,fc])
        ok(corpo in r['c'],('FC corpo',tipo,fc,corpo,r['c'][:300]))
        if conc: ok(conc in r['k'],('FC conclusão',tipo,fc,conc))
        else: ok('requência cardíaca' not in r['k'] and 'cardia fetal' not in r['k'],('FC normal virou item',tipo,fc))
        if fc==150: ok('sem referência validada' in r['p'],('FC sem referência sem aviso na prévia',))
    # (D) concordância com o flag do próprio app (fcf1/fcf2), aleatórios do 6º à 41ª semana
    import random as _r
    rnd=_r.Random(1518)
    for i in range(160):
        sem=rnd.randint(6,41); dias=rnd.randint(0,6); fc=rnd.randint(70,210)
        if sem<14:
            ccn={6:0.5,7:1.0,8:1.6,9:2.4,10:3.3,11:4.4,12:5.7,13:7.1}[sem]
            c=U(sem=sem,dias=dias,rCCN=ccn); tipo='ini' if sem<11 else 'm1'
        else:
            c=U(sem=sem,dias=dias); tipo='obs'
        pg.evaluate(_JS_CMP,c)
        r=pg.evaluate("""(a)=>{ WX.abre(); if(WX.tipo()!==a[0]) WX.troca(a[0]); WX.set('fc',String(a[1])); var D=WX.monta();
           var f=(a[0]==='obs')?(ST.fcf2&&ST.fcf2.flag):(ST.fcf1&&ST.fcf1.flag); var L=WX.fc(); $('wxX').click();
           return {flag:f||null, item:!!(L&&L.conc), sem:!!(L&&L.semRef), g:getGA()}; }""",[tipo,fc])
        alt=r['flag'] in ('bradi','taqui','baixo','alto','grave','lim')   # R15.22: 'lim' (fora de 120–160 entre 18 e 27+6) também vira item da conclusão do Word
        ok(alt==r['item'],('FC Word ≠ app',sem,dias,fc,r))
    grupo('57 Contraste dos botões (2 temas) + FC do Word interpretada pela IG (= leitura do app) + dica Salvar em Arquivos',N[0],F)


# ------------------------------------------------------------------ R15.19 — grupo 58: Word sem pergunta redundante + selo nas pontas + "0," + contraste
def g_r1519(pg):
    """Grupo 58 (R15.19): (a) Word: modelo só informativo (sem botões) e "com Doppler" quando há Doppler; dorso opcional na
    frase do feto; estruturas, líquido e cordão vêm do app (achado vai para o sistema certo; anomalia marcada sem descrição
    vira ______; colo curto e espessura placentária não impedem a "ausência de alterações morfológicas"); docx com
    word/settings.xml em modo Word 2013+ (abre editável no Word do iPhone). (b) Selo do percentil nas pontas da barra fica
    dentro da própria coluna (umbilical alta + cerebral média baixa não se encostam). (c) "0" e "0," com o cursor no campo
    não acendem "valor inválido"; ao sair com zero, o aviso aparece. (d) Contraste ≥ 4,5:1 do título "Origem da IG" no
    cabeçalho e da versão no rodapé, nos dois temas."""
    import base64 as _b, io as _i, zipfile as _z, re as _re, random as _r
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    U=lambda **k: dict({'tipo':'u','diast':'na','incD':'na','incE':'na','via':None},**k)
    pg.evaluate("()=>{ navigator.canShare=function(){return false;}; HTMLAnchorElement.prototype.click=function(){}; }")
    GERA=r"""async (a)=>{ var f=a[0], ex=a[1]||{}, tit=a[2];
      Object.keys(ex).forEach(function(k){ var e=$(k); if(!e) return; if(e.type==='checkbox') e.checked=!!ex[k]; else e.value=ex[k]; }); run();
      if(tit) document.querySelector('#segTit button[data-t="'+tit+'"]').click();
      WX.abre(); Object.keys(f).forEach(function(k){ WX.set(k,f[k]); });
      var mod=$('wxMod').innerHTML, botoes=$('wxMod').querySelectorAll('button').length;
      WX.gera(); var D=WX.monta(), u=new Uint8Array(await WX.ultimo.arrayBuffer()), s=''; for(var i=0;i<u.length;i++) s+=String.fromCharCode(u[i]);
      $('wxX').click(); return {mod:mod, botoes:botoes, corpo:D.corpo.filter(function(x){return typeof x==='string';}), conc:D.conc, raw:btoa(s)}; }"""
    def gera(c,f,ex=None,tit=None):
        pg.evaluate(_JS_CMP,c); return pg.evaluate(GERA,[f,ex or {},tit])
    # (a) modelo + Doppler + dorso + settings.xml
    r=gera(U(sem=35,dias=2,bDBP=8.7,bCC=32.0,bCA=31.0,bFL=6.7,auip=1.0,acmip=1.9,diast='pres'),{'plLoc':['anterior'],'apr':'pélvica','dorso':'à esquerda'})
    ok(r['botoes']==0 and 'com Doppler' in r['mod'],('modelo','não é só informativo / sem "com Doppler"',r['mod'][:120]))
    ok('Feto único, em situação longitudinal, apresentação pélvica e dorso à esquerda.' in r['corpo'],('dorso',r['corpo'][:1]))
    z=_z.ZipFile(_i.BytesIO(_b.b64decode(r['raw']))); st=z.read('word/settings.xml').decode() if 'word/settings.xml' in z.namelist() else ''
    ok('compatibilityMode' in st and 'w:val="15"' in st,('settings.xml','sem modo Word 2013+'))
    ok('settings.xml' in z.read('word/_rels/document.xml.rels').decode() and 'wordprocessingml.settings+xml' in z.read('[Content_Types].xml').decode(),('settings.xml','sem relação/tipo'))
    r=gera(U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),{'plLoc':['anterior']})
    ok('Feto único, em situação longitudinal e apresentação cefálica.' in r['corpo'],('sem dorso',r['corpo'][:1]))
    ok(any(x.startswith('Estruturas fetais avaliadas: calota') for x in r['corpo']) and 'Cordão umbilical com três vasos.' in r['corpo'],('obs normal',))
    ok(not any('normal à avaliação subjetiva' in x for x in r['corpo']) and any(x.startswith('Líquido amniótico: MBV') for x in r['corpo']),('líquido medido no app',))
    r=gera(U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7),{'plLoc':['anterior']})
    ok('Líquido amniótico em volume normal à avaliação subjetiva.' in r['corpo'],('líquido sem medida',))
    # achados do app nas estruturas (obstétrico)
    r=gera(U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),{'plLoc':['anterior']},{'ePel':'1.2'})
    ok('Estruturas fetais avaliadas, com os achados descritos a seguir.' in r['corpo'] and not any('Não se observam alterações evidentes' in x for x in r['corpo']),('obs achado do app',r['corpo'][6:9]))
    r=gera(U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),{'plLoc':['anterior']},{'anom':True})
    ok(any('anomalia congênita marcada no exame — ______' in x for x in r['corpo']) and any('Anomalia congênita marcada no exame: ______.' in x for x in r['conc']),('anomalia marcada',))
    r=gera(U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,mbv=5.0),{'plLoc':['anterior']},{'mAu':'pres'})
    ok('Cordão umbilical com dois vasos (artéria umbilical única).' in r['corpo'] and any('umbilical única' in x.lower() for x in r['conc']),('AUU do app',))
    # morfológico: achado vai para o sistema; colo curto não impede a ausência
    r=gera(U(sem=22,dias=0,bDBP=5.3,bCC=19.8,bCA=17.3,bFL=3.8,mbv=4.5,eAtr=1.3,eCer=2.2),{'plLoc':['posterior']},None,'morfo')
    snc=[x for x in r['corpo'] if x.startswith('Crânio e sistema nervoso central:')]
    ok(snc and 'ventriculomegalia' in snc[0] and 'átrio ventricular' not in snc[0] and 'diâmetro transverso do cerebelo 2,2 cm' in snc[0],('morfo SNC',snc[:1]))
    ok(not any('Ausência de alterações morfológicas' in x for x in r['conc']),('morfo VM sem ausência',))
    r=gera(U(sem=22,dias=0,bDBP=5.3,bCC=19.8,bCA=17.3,bFL=3.8,mbv=4.5,eColo=2.0),{'plLoc':['posterior']},None,'morfo')
    ok(any('Ausência de alterações morfológicas' in x for x in r['conc']) and any('colo curto' in x for x in r['corpo']),('colo curto não é morfologia fetal',r['conc']))
    r=gera(U(sem=22,dias=0,bDBP=5.3,bCC=19.8,bCA=17.3,bFL=3.8,mbv=4.5),{'plLoc':['posterior'],'nc2':['sCol','sMem']},None,'morfo')
    ok(any('Ausência de alterações morfológicas' in x and 'coluna e membros não caracterizados' in x for x in r['conc']),('nc2',r['conc']))
    # nenhuma pergunta redundante na tela
    for c,tit in ((U(sem=30,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7),None),(U(sem=22,dias=0,bDBP=5.3,bCC=19.8,bCA=17.3,bFL=3.8),'morfo'),(U(sem=12,dias=4,rCCN=6.0,rTN=0.15),None)):
        pg.evaluate(_JS_CMP,c)
        if tit: pg.evaluate("()=>document.querySelector('#segTit button[data-t=\"morfo\"]').click()")
        ks=pg.evaluate("()=>{ WX.abre(); var k=Array.from(document.querySelectorAll('#wxCampos .wxC')).map(function(b){return b.getAttribute('data-k');}); $('wxX').click(); return k.filter(function(x,i,a){return a.indexOf(x)===i;}); }")
        ok(not (set(ks)&{'estr','cord','la','la1','sSNC','sFace','sCol','sTor','sAbd','sMem','sAbd1','sColMem'}),('redundância',sorted(ks)))
    # (b) selo nas pontas: 120 combinações AU × ACM, nos limites e no meio
    rnd=_r.Random(1519)
    for i in range(120):
        sem=rnd.randint(24,39); au=round(rnd.uniform(0.4,2.2),2); acm=round(rnd.uniform(0.6,3.0),2)
        pg.evaluate(_JS_CMP,U(sem=sem,dias=0,bDBP=7.6,bCC=27.5,bCA=26.0,bFL=5.7,auip=au,acmip=acm))
        pg.evaluate("()=>{ document.querySelector('.tab[data-p=\"p2\"]').click(); }")
        r=pg.evaluate("""()=>{ function bx(id){ var m=$(id); if(!m||!m.offsetParent) return null; var b=m.querySelector('b').getBoundingClientRect(); return [b.left,b.right]; }
           var a=bx('auMk'), c=bx('acmMk'), ca=$('auip').getBoundingClientRect(), cc=$('acmip').getBoundingClientRect(); return {a:a,c:c,ca:[ca.left,ca.right],cc:[cc.left,cc.right]}; }""")
        if r['a'] and r['c']:
            ok(r['a'][1] <= r['c'][0]-4,('selos encostando',sem,au,acm,r))
            ok(r['a'][0] >= r['ca'][0]-8 and r['a'][1] <= r['ca'][1]+8 and r['c'][0] >= r['cc'][0]-8 and r['c'][1] <= r['cc'][1]+8,('selo fora da coluna',sem,au,acm,r))
    # (c) "0" e "0," durante a digitação
    pg.evaluate(_JS_CMP,U(sem=32,dias=3,bDBP=8.2,bCC=29.8,bCA=28.0,bFL=6.2))
    pg.evaluate("()=>{ document.querySelector('.tab[data-p=\"p2\"]').click(); }")
    for campo in ('acmip','auip','utD'):
        pg.click('#'+campo); pg.fill('#'+campo,''); pg.keyboard.type('0'); pg.wait_for_timeout(60)
        a=pg.evaluate("(c)=>[LAUDO_INDISP, document.body.innerText.indexOf('Valor inválido')>=0]",campo)
        ok(a==[False,False],('"0" com o cursor acendeu inválido',campo,a))
        pg.keyboard.type('.6'); pg.wait_for_timeout(60)
        ok(pg.evaluate("(c)=>val(c)",campo)==0.6,('0.6 não entrou',campo))
        pg.fill('#'+campo,'0'); pg.evaluate("(c)=>{ $(c).focus(); $(c).blur(); }",campo); pg.wait_for_timeout(80)
        ok(pg.evaluate("()=>LAUDO_INDISP"),('zero ao sair do campo não acendeu o aviso',campo))
        pg.fill('#'+campo,''); pg.evaluate("()=>run()")
    # (d) contraste do título do cabeçalho e da versão
    for tema in ('claro','escuro'):
        cs=pg.evaluate("""(tema)=>{ document.documentElement.setAttribute('data-tema',tema);
          function rgb(s){ return (s.match(/[\\d.]+/g)||[]).map(Number); }
          function L(c){ c=c.slice(0,3).map(function(v){v/=255; return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);}); return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]; }
          function bg(e){ while(e){ var c=rgb(getComputedStyle(e).backgroundColor); if(c.length>=3&&(c.length<4||c[3]>0.95)) return c; e=e.parentElement; } return [255,255,255]; }
          function cr(e){ var s=getComputedStyle(e), a=L(rgb(s.color)), b=L(bg(e)); return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05)*(parseFloat(s.opacity)<1?0:1); }
          var r=[cr(document.querySelector('.origembox .sctit')), cr($('verFt'))]; document.documentElement.removeAttribute('data-tema'); return r; }""",tema)
        ok(all(x>=4.5 for x in cs),('contraste cabeçalho/rodapé',tema,[round(x,2) for x in cs]))
    grupo('58 Word sem perguntas redundantes (modelo, estruturas, líquido, cordão do app) + dorso + .docx editável no iPhone + selo nas pontas + "0," + contraste',N[0],F)


# ------------------------------------------------------------------ R15.20 — grupo 59: achados do colo (app e Word)
def g_r1520(pg):
    """Grupo 59 (R15.20): achados do colo marcados pelo médico — afunilamento (Y/V/U), sludge, eco glandular ausente,
    variação durante a observação, colo aberto e membranas protrusas. Laudo: frase do colo com os achados e, com colo
    ≤ 3,0 cm, o que é normal ("Orifício interno fechado, sem afunilamento ou sludge"). Conclusão: o colo alterado entra
    SEMPRE e uma vez só (antes só com peso adequado); colo aberto / membranas protrusas = primeira linha da conclusão no app
    e primeiro item no Word (FEBRASGO nº 43: encaminhamento imediato à emergência). Nunca escreve insuficiência
    istmocervical. Limpeza da nova paciente; forma do funil só com o funil marcado; "sinal do lama" corrigido."""
    import itertools as _it, random as _r
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    U=lambda **k: dict({'tipo':'u','diast':'na','incD':'na','incE':'na','via':None},**k)
    pg.evaluate("()=>{ navigator.canShare=function(){return false;}; HTMLAnchorElement.prototype.click=function(){}; }")
    MARCA="""(ch)=>{ ['cFun','cSlu','cGla','cDin','cAb','cProt'].forEach(function(i){$(i).checked=!!ch[i];}); $('cFunF').value=ch.F||''; run();
      var t=$('ldT').textContent, L=t.split('\\n'), i=-1; for(var k=0;k<L.length;k++){ if(/^CONCLUSÃO/.test(L[k])){ i=k; break; } }
      return {L:L, i:i, conc:i<0?'':L.slice(i).join(' '), card:(function(){var e=$('ldConc').querySelector('.ldConc-t'); return e?e.innerHTML.split('<br>')[0]:'';})(), res:$('eColoRes').innerText, resOn:$('eColoRes').className,
              guia:($('guiaBox')||{innerText:''}).innerText, fF:$('cFunF').style.display, rs:$('resCol').textContent}; }"""
    def caso(c,ch):
        pg.evaluate(_JS_CMP,c); return pg.evaluate(MARCA,ch)
    def colo(r): return [l for l in r['L'][:r['i'] if r['i']>=0 else len(r['L'])] if l.startswith('Colo uterino') or l.startswith('Membranas')]
    AIG20=dict(sem=20,dias=0,bDBP=4.7,bCC=17.5,bCA=15.0,bFL=3.3)
    # frases do corpo
    TAB=[({'eColo':2.0},{},'Colo uterino medindo 2,00 cm — colo curto. Orifício interno fechado, sem afunilamento ou sludge.','colo curto'),
         ({'eColo':2.0},{'cFun':1,'F':'U','cSlu':1,'cDin':1},'Colo uterino medindo 2,00 cm — colo curto. Afunilamento cervical em U e sludge (material ecogênico) junto ao orifício interno. Variação do comprimento durante a observação; registrada a menor medida.','colo curto com afunilamento em U e sludge'),
         ({'eColo':2.0},{'cSlu':1},'Colo uterino medindo 2,00 cm — colo curto. Sludge (material ecogênico) junto ao orifício interno. Orifício interno fechado, sem afunilamento.','colo curto com sludge'),
         ({'eColo':2.0},{'cFun':1,'F':'V'},'Colo uterino medindo 2,00 cm — colo curto. Afunilamento cervical em V. Sem sludge.','colo curto com afunilamento em V'),
         ({'eColo':2.8},{},'Colo uterino medindo 2,80 cm — limítrofe. Orifício interno fechado, sem afunilamento ou sludge.',None),
         ({'eColo':2.8},{'cFun':1},'Colo uterino medindo 2,80 cm — limítrofe. Afunilamento cervical. Sem sludge.','colo uterino com afunilamento'),
         ({'eColo':3.5},{},None,None),
         ({'eColo':3.5},{'cSlu':1,'cGla':1},'Colo uterino medindo 3,50 cm. Sludge (material ecogênico) junto ao orifício interno e eco glandular endocervical não identificado.','colo uterino com sludge e eco glandular endocervical ausente'),
         ({},{'cSlu':1},'Colo uterino com sludge (material ecogênico) junto ao orifício interno.','colo uterino com sludge'),
         ({},{'cDin':1},'Colo uterino com variação do comprimento durante a observação.',None)]
    for ex,ch,frase,termo in TAB:
        r=caso(U(**dict(AIG20,**ex)),ch); cl=colo(r)
        ok(cl==([frase] if frase else []),('frase do colo',ex,ch,cl))
        if termo: ok(r['conc'].lower().count(termo.lower())==1,('termo na conclusão',ex,ch,termo,r['conc'][-200:]))
        else: ok('colo' not in r['conc'].lower(),('colo sem achado na conclusão',ex,ch,r['conc'][-200:]))
        ok(r['fF']==('' if ch.get('cFun') else 'none'),('forma do funil visível só com funil',ch,r['fF']))
    # urgente: primeira linha da conclusão no app, no cartão e no Word; aviso no cartão do colo e no Confira
    GW="""async ()=>{ WX.abre(); WX.set('plLoc',['anterior']); WX.gera(); var D=WX.monta(); $('wxX').click(); return D.conc; }"""
    URG={(1,0):'Colo uterino aberto em toda a extensão — achado que requer avaliação obstétrica imediata.',
         (0,1):'Membranas protrusas pelo orifício externo do colo uterino — achado que requer avaliação obstétrica imediata.',
         (1,1):'Colo uterino aberto em toda a extensão, com membranas protrusas pelo orifício externo — achado que requer avaliação obstétrica imediata.'}
    for (ab,pr),txt in URG.items():
        for ex in ({},{'eColo':1.0},{'eColo':3.5}):
            for bio in (AIG20,dict(sem=22,dias=0,bDBP=4.6,bCC=17.0,bCA=14.5,bFL=3.2),{'sem':21,'dias':0}):
                r=caso(U(**dict(bio,**ex)),{'cAb':ab,'cProt':pr})
                ok(r['i']>=0 and r['L'][r['i']]=='CONCLUSÃO: '+txt,('urgente primeira linha',ab,pr,ex,bio,r['L'][r['i']:r['i']+2]))
                ok(r['conc'].count('avaliação obstétrica imediata')==1,('urgente uma vez',ab,pr,ex))
                ok(r['card']==txt,('cartão da conclusão',ab,pr,r['card'][:160]))
                ok('Avaliação obstétrica imediata' in r['res'] and ' bad' in r['resOn'],('cartão do colo',ab,pr,r['res'][:80]))
                ok('avaliação obstétrica imediata' in r['guia'],('Confira',ab,pr))
                ok(all('CONCLUSÃO' not in l for l in r['L'][r['i']+1:]),('CONCLUSÃO repetida',r['L'][r['i']:]))
                w=pg.evaluate(GW)
                ok(w[0]==txt and sum(x.count('avaliação obstétrica imediata') for x in w)==1,('Word: urgente primeiro e uma vez',ab,pr,ex,w[:3]))
    # colo alterado SEMPRE na conclusão, uma vez, com qualquer classe do feto (antes só com peso adequado)
    rnd=_r.Random(1520)
    for k in range(90):
        sem=rnd.randint(16,34); cm=round(rnd.uniform(0.6,2.5),2)
        bio={}
        if rnd.random()<0.8:
            f=rnd.uniform(0.85,1.12); base=S_BIO(sem)
            bio={k2:round(v*f,1) for k2,v in base.items()}
        if rnd.random()<0.4: bio['auip']=round(rnd.uniform(0.7,2.2),2)
        ch={'cFun':rnd.random()<0.3,'cSlu':rnd.random()<0.3,'F':rnd.choice(['','Y','V','U'])}
        r=caso(U(sem=sem,dias=0,eColo=cm,**bio),ch)
        termo=('colo curto' if sem<24 else 'comprimento cervical reduzido')
        ok(r['conc'].lower().count(termo)==1,('colo na conclusão',sem,cm,bio,ch,r['conc'][-260:]))
        ok('insuficiência' not in r['conc'].lower() and 'incompetência' not in r['conc'].lower(),('IIC escrita',sem,cm))
    # nunca escreve IIC; nenhuma combinação quebra o laudo
    for bits in _it.product((0,1),repeat=6):
        ch=dict(zip(('cFun','cSlu','cGla','cDin','cAb','cProt'),bits)); ch['F']='U'
        for ex in ({},{'eColo':1.8},{'eColo':2.9},{'eColo':3.6}):
            r=caso(U(**dict(AIG20,**ex)),ch); t=' '.join(r['L']).lower()
            ok('insuficiência istmo' not in t and 'incompetência' not in t and 'undefined' not in t and 'null' not in t,('texto',ch,ex))
            ok(r['i']>=0,('sem conclusão',ch,ex))
    # nova paciente limpa tudo; "sinal do lama" corrigido
    caso(U(**dict(AIG20,eColo=2.0)),{'cFun':1,'F':'U','cSlu':1,'cGla':1,'cDin':1,'cAb':1,'cProt':1})
    z=pg.evaluate("""()=>{ novaPacienteLimpa(); run(); return [['cFun','cSlu','cGla','cDin','cAb','cProt'].some(function(i){return $(i).checked;}), $('cFunF').value, $('ldT').textContent.indexOf('Colo')];}""")
    ok(z==[False,'',-1],('nova paciente',z))
    ok(pg.evaluate("()=>document.documentElement.innerHTML.indexOf('sinal do lama')<0 && JSON.stringify(AJUDA).indexOf('sinal do lama')<0"),('sinal do lama',))
    # gemelar: urgente uma vez só
    pg.evaluate("""()=>{ $('bRst').click(); $('sem').value=22; $('dias').value=0; IGSRC='mao'; $('gemelar').checked=true; $('corion').value='dc'; run();
      ['bDBP','bCC','bCA','bFL'].forEach(function(k,i){$(k).value=[5.3,19.8,17.3,3.8][i];}); run(); trocaFeto('B');
      ['bDBP','bCC','bCA','bFL'].forEach(function(k,i){$(k).value=[5.2,19.5,17.0,3.7][i];}); run(); $('cProt').checked=true; run(); }""")
    t=pg.evaluate("()=>$('ldT').textContent")
    ok(t.count('avaliação obstétrica imediata')==1 and t.split('CONCLUSÃO: ')[1].startswith('Membranas protrusas'),('gemelar urgente',t[-300:]))
    pg.evaluate("()=>{ novaPacienteLimpa(); run(); }")
    grupo('59 Achados do colo (afunilamento, sludge, eco glandular, variação, colo aberto, membranas protrusas) no app e no Word; colo sempre na conclusão; urgente em primeiro',N[0],F)

def S_BIO(sem):
    """Biometria aproximada (cm) em torno da mediana, só para gerar fetos de classes variadas."""
    g=float(sem)
    return {'bDBP':round(2.7+(g-14)*0.27,1),'bCC':round(10.0+(g-14)*1.05,1),'bCA':round(8.5+(g-14)*1.0,1),'bFL':round(1.4+(g-14)*0.24,1)}


# ------------------------------------------------------------------ R15.21 — grupo 60: colo no gemelar uma vez só
def g_r1521(pg):
    """Grupo 60 (R15.21): no gemelar o colo é da gestação — a frase do colo sai UMA vez no corpo (fora dos blocos
    "— Feto A —"/"— Feto B —"), o "achado materno" não aparece nas linhas "Feto A:"/"Feto B:" da conclusão e o colo
    entra uma vez na conclusão; colo aberto / membranas protrusas continuam na primeira linha, uma vez. Vale com o
    feto A ou o B aberto na tela, em dicoriônica e monocoriônica."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    G="""(a)=>{ $('bRst').click(); $('sem').value=a.sem; $('dias').value=0; IGSRC='mao'; $('gemelar').checked=true; $('corion').value=a.cor; run();
      ['bDBP','bCC','bCA','bFL'].forEach(function(k,i){$(k).value=a.A[i];}); if(a.colo) $('eColo').value=a.colo; run(); trocaFeto('B');
      ['bDBP','bCC','bCA','bFL'].forEach(function(k,i){$(k).value=a.B[i];}); run();
      Object.keys(a.ch).forEach(function(k){$(k).checked=!!a.ch[k];}); run(); if(a.ver==='A') trocaFeto('A');
      var t=$('ldT').textContent; return t; }"""
    BIO={22:([5.3,19.8,17.3,3.8],[5.2,19.5,17.0,3.7],[4.4,16.4,13.9,3.0]),28:([7.2,26.0,23.5,5.3],[7.1,25.7,23.2,5.2],[6.2,22.6,19.6,4.4])}
    n=0
    for sem in (22,28):
        for cor in ('dc','mc'):
            for bB in (1,2):
                for colo,termo in (('2.0','colo curto' if sem==22 else 'comprimento cervical reduzido'),('2.8',None),('3.5',None),('',None)):
                    for ch in ({},{'cFun':1},{'cSlu':1},{'cProt':1}):
                        for ver in ('A','B'):
                            t=pg.evaluate(G,{'sem':sem,'cor':cor,'A':BIO[sem][0],'B':BIO[sem][bB],'colo':colo,'ch':ch,'ver':ver}); n+=1
                            L=t.split('\n'); i=next((k for k,l in enumerate(L) if l.startswith('CONCLUSÃO')),-1)
                            corpo=L[:i]; conc=L[i:] if i>=0 else []
                            cl=[l for l in corpo if l.startswith('Colo uterino') or l.startswith('Membranas')]
                            esp_linha = bool(ch) or (colo in ('2.0','2.8') and not (sem==28 and colo=='2.8'))
                            ok(len(cl)==(1 if esp_linha else 0),('linhas do colo no corpo',sem,cor,colo,ch,ver,cl))
                            if cl:
                                k=corpo.index(cl[0]); fb=max([x for x,l in enumerate(corpo) if l.startswith('— Feto')] or [-1])
                                ok(k>fb and not any(corpo[x].startswith('— Feto') for x in range(k,len(corpo))),('colo dentro do bloco de um feto',sem,colo,ch,ver))
                            ok(not any('achado materno' in l for l in conc if l.startswith('Feto A:') or l.startswith('Feto B:')),('achado materno na linha do feto',sem,cor,colo,ch,ver))
                            cj=' '.join(conc).lower()
                            tm=(termo or ('colo uterino com' if (ch.get('cFun') or ch.get('cSlu')) else None))
                            if termo and ch.get('cFun'): tm=termo+' com afunilamento'
                            if termo and ch.get('cSlu'): tm=termo+' com sludge'
                            if tm: ok(cj.count(tm)==1,('colo uma vez na conclusão',sem,cor,colo,ch,ver,tm,cj[-220:]))
                            ok(cj.count('(achado materno)')<=1,('achado materno repetido',sem,colo,ch,ver))
                            if ch.get('cProt'):
                                ok(conc and conc[0].startswith('CONCLUSÃO: Membranas protrusas') and cj.count('avaliação obstétrica imediata')==1,('urgente gemelar',sem,cor,colo,ver,conc[:2]))
    pg.evaluate("()=>{ $('bRst').click(); run(); }")
    grupo('60 Gemelar: colo uma vez no corpo e na conclusão, fora das linhas de cada feto (R15.21)',N[0],F)


# ------------------------------------------------------------------ R15.22 — grupo 61: FC fetal de 14 a 27+6 semanas
def g_r1522(pg):
    """Grupo 61 (R15.22): FC fetal — 14+0–17+6 sem classificação (nenhuma fonte cobre); 18+0–27+6 pela ISUOG 2023 (rastreio
    cardíaco) e FEBRASGO nº 43: 120–160 normal, ≤ 110 bradicardia se persistente, ≥ 180 taquicardia se persistente, entre =
    fora da faixa habitual (reavaliar); FIGO 2015 (110–160, CTG) só a partir de 28+0. Mesma leitura no cartão, no estado
    (ST.fcf2), no aviso do Doppler e no Word (corpo e conclusão)."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    U=lambda **k: dict({'tipo':'u','diast':'na','incD':'na','incE':'na','via':None},**k)
    L="(a)=>{ var R=fcfLeitura(a[0],a[1]); return {fis:R.fis?{flag:R.fis.flag,tit:R.fis.tit||null,basal:!!R.fis.basal,isuog:!!R.fis.isuog,txt:R.fis.txt}:null, desc:R.desc||null}; }"
    for g in (14.0,15.5,17+6/7):
        for v in (100,110,180,200): r=pg.evaluate(L,[g,v]); ok(r['fis'] and r['fis']['isuog'] and r['fis']['flag']==('baixo' if v<=110 else 'alto') and '14+0 e 17+6' in r['fis']['txt'],('14–17+6: limites da ISUOG',g,v,r))   # R15.39
        for v in (111,140,175,179):
            r=pg.evaluate(L,[g,v]); ok(r['fis'] is None and r['desc'] and '14+0 e 17+6' in r['desc'],('14–17+6 sem classificação',g,v,r))
    ESP={100:'baixo',110:'baixo',111:'lim',119:'lim',120:'ok',140:'ok',160:'ok',161:'lim',179:'lim',180:'alto',200:'alto'}
    for g in (18.0,20.0,22+3/7,25.0,27+6/7):
        for v,f in ESP.items():
            r=pg.evaluate(L,[g,v]); x=r['fis'] or {}
            ok(x.get('flag')==f and x.get('isuog') and not x.get('basal') and 'ISUOG 2023' in x.get('txt',''),('18–27+6',g,v,f,x))
    for g in (28.0,33.0,40.0):
        for v,f in ((109,'baixo'),(110,'ok'),(160,'ok'),(161,'alto'),(175,'alto')):
            r=pg.evaluate(L,[g,v]); x=r['fis'] or {}
            ok(x.get('flag')==f and x.get('basal') and 'FIGO 2015' in x.get('txt',''),('≥ 28 FIGO',g,v,f,x))
    # cartão, estado e aviso do Doppler
    TIT={105:('Bradicardia se persistente (≤ 110 bpm)','bradi'),115:('Abaixo da faixa habitual (120–160 bpm)','lim'),
         140:('Dentro da referência','ok'),170:('Acima da faixa habitual (120–160 bpm)','lim'),185:('Taquicardia se persistente (≥ 180 bpm)','taqui')}
    for v,(t,fl) in TIT.items():
        pg.evaluate(_JS_CMP,U(sem=24,dias=0,bDBP=6.0,bCC=22.4,bCA=19.6,bFL=4.3,auip=1.1))
        r=pg.evaluate("(v)=>{ var l=$('lnkFcf2'); if(l&&l.offsetParent) l.click(); $('fcf2').value=String(v); run(); return {res:$('fcf2Res').innerText, fl:ST.fcf2&&ST.fcf2.flag, av:$('chk').textContent.indexOf('fora do esperado para')>=0}; }",v)
        ok(t in r['res'] and r['fl']==fl,('cartão/estado FC 24 sem',v,t,fl,r['res'][:120],r['fl']))
        ok(r['av']==(fl in ('bradi','taqui')),('aviso do Doppler',v,fl,r['av']))
    # Word: corpo e conclusão
    WT=[(22,105,'frequência de 105 bpm, abaixo do esperado (110 bpm ou menos)','Bradicardia fetal: frequência cardíaca de 105 bpm (110 bpm ou menos); confirmar se persistente.'),
        (22,115,'frequência de 115 bpm, abaixo da faixa habitual de 120 a 160 bpm','Frequência cardíaca fetal de 115 bpm, abaixo da faixa habitual de 120 a 160 bpm; reavaliar.'),
        (22,140,'frequência de 140 bpm, dentro do esperado para a idade gestacional',None),
        (25,170,'frequência de 170 bpm, acima da faixa habitual de 120 a 160 bpm','Frequência cardíaca fetal de 170 bpm, acima da faixa habitual de 120 a 160 bpm; reavaliar.'),
        (25,185,'frequência de 185 bpm, acima do esperado (180 bpm ou mais)','Taquicardia fetal: frequência cardíaca de 185 bpm (180 bpm ou mais); confirmar se persistente.'),
        (30,170,'frequência de 170 bpm, acima de 160 bpm','Taquicardia fetal: frequência cardíaca de 170 bpm (acima de 160 bpm).'),
        (16,150,'frequência de 150 bpm.',None)]
    BIO={16:(3.5,12.5,10.5,2.1),22:(5.3,19.8,17.3,3.8),25:(6.3,23.4,20.6,4.6),30:(7.6,27.5,26.0,5.7)}
    for sem,fc,corpo,conc in WT:
        b=BIO[sem]; pg.evaluate(_JS_CMP,U(sem=sem,dias=0,bDBP=b[0],bCC=b[1],bCA=b[2],bFL=b[3],mbv=5.0))
        r=pg.evaluate("(fc)=>{ WX.abre(); WX.set('fc',String(fc)); var D=WX.monta(), p=$('wxPrev').innerText; $('wxX').click(); return {c:D.corpo.filter(function(x){return typeof x==='string';}).join('\\n'), k:D.conc.join('\\n'), p:p}; }",fc)
        ok(corpo in r['c'],('Word corpo',sem,fc,corpo,r['c'][:200]))
        if conc: ok(conc in r['k'],('Word conclusão',sem,fc,conc,r['k'][-300:]))
        else: ok('requência cardíaca' not in r['k'] and 'cardia fetal' not in r['k'],('FC normal virou item',sem,fc))
        if sem==16: ok('sem referência validada' in r['p'],('aviso da prévia 16 sem',))
    # tabela de referências da tela e textos antigos
    h=pg.evaluate("()=>document.documentElement.innerHTML")
    ok('FCF — 18+0 a 27+6 sem' in h and 'FCF — a partir de 28 sem' in h and 'FCF — 14–17+6 sem' in h and 'FCF — 14–19+6 sem' not in h and 'FCF — a partir de 20 sem' not in h,('tabela de referências',))
    ok('Entre 14 e 19+6 semanas' not in h,('texto antigo 14–19+6',))
    pg.evaluate("()=>{ $('bRst').click(); run(); }")
    grupo('61 FC fetal: 14+0–17+6 sem classificação; 18+0–27+6 ISUOG 2023/FEBRASGO nº 43 (120–160; ≤ 110 / ≥ 180 se persistente); FIGO a partir de 28 sem (R15.22)',N[0],F)


# ------------------------------------------------------------------ R15.23 — grupo 62: auditoria 1 (estruturais, megabexiga 1º tri, teto)
def g_r1523(pg):
    """Grupo 62 (R15.23): (1) achados estruturais fetais — ventriculomegalia, prega, osso nasal, cerebelo, UTD A2-3, tórax,
    osso longo, cisterna magna obliterada/aumentada, DIO < p10 / > p90, eixo desviado, megacistia, parede vesical — e 2+
    marcadores entram SEMPRE e uma vez na conclusão, com feto AIG, PIG, RCF, GIG, Doppler alterado, sem biometria e no
    gemelar; oligoâmnio com causa urinária vira "associado a", não "alteração placentária". (2) Megabexiga do 1º trimestre no
    corpo e na conclusão (rastreio e sem marcadores), no Word morfológico e no obstétrico inicial; nunca na perda. (3) Teto de
    digitação: colo > 8, placenta–OI > 10, átrio > 5, MBV > 25, ILA > 60 cm pedem confirmação ("Quis digitar …?"), bloqueiam o
    laudo até confirmar; zero continua válido; abaixo do teto, nada muda."""
    import math as _m
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    def H(g):   # biometria mediana aproximada (Hadlock 1984), cm
        return {'bDBP':-3.08+0.41*g-0.000061*g**3,'bCC':-11.48+1.56*g-0.0002548*g**3,'bCA':-13.3+1.61*g-0.00998*g*g,'bFL':-3.91+0.427*g-0.0034*g*g}
    def BIO(g,fCA=1.0,fFL=1.0):
        b=H(g); b['bCA']*=fCA; b['bFL']*=fFL; return {k:round(v,1) for k,v in b.items()}
    J=r"""(c)=>{ $('bRst').click(); try{ setUnidade(c.un||'cm'); }catch(_){}
      if(c.sem!==undefined){ $('sem').value=c.sem; $('dias').value=c.dias||0; IGSRC='mao'; } try{ setModo('bio'); }catch(_){}
      if(c.gem){ $('gemelar').checked=true; $('corion').value=c.gem; run(); }
      function put(k,v){ var e=$(k); if(!e) return; if(e.type==='checkbox') e.checked=!!v; else e.value=String(v); }
      Object.keys(c.f||{}).forEach(function(k){ put(k,c.f[k]); });
      if(c.B){ run(); trocaFeto('B'); Object.keys(c.B).forEach(function(k){ put(k,c.B[k]); }); run(); trocaFeto('A'); }
      if(c.js){ (new Function(c.js))(); }
      run();
      var t=$('ldT').textContent, L=t.split('\n'), i=L.findIndex(function(x){return /^CONCLUSÃO/.test(x);});
      var r={ld:t, conc:i<0?'':L.slice(i).join(' '), sint:($('sintRes')||{textContent:''}).textContent, indisp:LAUDO_INDISP,
             chk:$('chk').textContent};
      if(c.word){ navigator.canShare=function(){return false;}; WX.abre(); if(WX.tipo()!==c.word) WX.troca(c.word); WX.set('plLoc',['anterior']);
        var D=WX.monta(); r.wc=D.conc.join(' '); r.wb=D.corpo.filter(function(x){return typeof x==='string';}).join('\n'); $('wxX').click(); }
      return r; }"""
    R=lambda c: pg.evaluate(J,c)
    ACH=[({'eAtr':1.2},'ventriculomegalia'),({'ePrg':0.7},'prega nucal espessa'),({'eON':0.3},'osso nasal alterado'),({'ePel':1.0},'dilatação urinária A2-3'),
         ({'eCis':0.1},'cisterna magna obliterada'),({'eCis':1.3},'cisterna magna aumentada'),({'eDio':1.0},'distância interocular abaixo do p10'),
         ({'eEix':70},'eixo cardíaco desviado'),({'eBex':4.0},'megacistia'),({'eBex':4.0,'ePar':0.5},'parede vesical espessada')]
    CLS=[('AIG',BIO(22),{}),('PIG',BIO(22,0.86,0.93),{'auip':1.1,'diast':'pres'}),('RCF',BIO(22,0.80,0.90),{}),('GIG',BIO(22,1.2,1.08),{}),
         ('AU alta',BIO(22),{'auip':1.75,'diast':'pres','acmip':1.8}),('sem biometria',{},{})]
    for nomeC,b,ex in CLS:
        for fa,termo in ACH:
            f=dict(b); f.update(ex); f.update(fa); f['mbv']=4.5
            r=R({'sem':22,'f':f})
            ok(r['conc'].lower().count(termo.lower())==1,('estrutural na conclusão',nomeC,termo,r['conc'][-260:]))
        r=R({'sem':22,'f':dict(b,mbv=4.5,**ex)})
        ok('Achado morfológico' not in r['conc'] and 'Achados morfológicos' not in r['conc'] and 'achado morfológico' not in r['conc'],('sem achado não cria frase',nomeC,r['conc'][-200:]))
    # dois achados + marcadores fora do AIG
    r=R({'sem':24,'f':dict(BIO(24,0.80,0.90),eCis=0.1,eEix=70,mFoco='pres',mInt='pres',mbv=4)})
    ok(all(r['conc'].count(t)==1 for t in ('cisterna magna obliterada','eixo cardíaco desviado','2 marcadores de aneuploidia')),('vários achados',r['conc'][-300:]))
    # AIG: síntese e conclusão inline
    r=R({'sem':22,'f':dict(BIO(22),eCis=0.1,mbv=4.5)})
    ok('com achado morfológico: cisterna magna obliterada' in r['conc'] and 'achados morfológicos' in r['sint'].lower(),('AIG inline',r['conc'][-200:],r['sint'][:80]))
    # oligoâmnio com causa urinária x isolado
    r=R({'sem':22,'f':dict(BIO(22),eBex=4.0,mbv=1.0)})
    ok('associado a oligoâmnio' in r['conc'] and 'alteração placentária' not in r['conc'],('oligo urinário',r['conc'][-220:]))
    r=R({'sem':38,'f':dict(BIO(38),mbv=1.5)})
    ok('com oligoâmnio' in r['conc'] and 'alteração placentária' not in r['conc'],('oligo isolado (R15.25: sem presumir causa placentária)',r['conc'][-200:]))
    # gemelar: achado no feto certo, uma vez
    r=R({'sem':24,'gem':'dc','f':dict(BIO(24),mbv=5),'B':dict(BIO(24,0.86,0.93),mbv=4,eEix=70)})
    lb=[l for l in r['ld'].split('\n') if l.startswith('Feto B:')]; la=[l for l in r['ld'].split('\n') if l.startswith('Feto A:')]
    ok(lb and 'eixo cardíaco desviado' in lb[0] and la and 'eixo' not in la[0] and r['conc'].count('eixo cardíaco desviado')==1,('gemelar estrutural',la,lb))
    # (2) megabexiga do 1º trimestre
    for f,wtipo,termo in (({'rCCN':6.0,'eBex':0.9,'semBcf':'pres'},'m1','megabexiga.'),({'rCCN':6.0,'eBex':0.9,'semBcf':'pres'},'ini','megabexiga.'),
                          ({'rCCN':6.0,'rTN':0.18,'eBex':1.8,'semBcf':'pres'},'m1','megabexiga acima de 15 mm.'),({'rCCN':6.0,'rTN':0.36,'eBex':0.65,'semBcf':'pres'},'ini','megabexiga.')):
        r=R({'sem':12,'dias':4,'f':f,'word':wtipo})
        ok('Bexiga com diâmetro longitudinal de' in r['ld'] and termo in r['conc'],('megabexiga 1º tri laudo',f,r['ld'][-250:]))
        ok(termo in r['wc'] and 'Ausência de alterações morfológicas' not in r['wc'] and 'megabexiga' in r['wb'],('megabexiga 1º tri Word',wtipo,f,r['wc'][-250:]))
    r=R({'sem':12,'dias':4,'f':{'rCCN':6.0,'rTN':0.18,'eBex':0.5,'semBcf':'pres'}})
    ok('megabexiga' not in r['ld'],('bexiga normal 1º tri',))
    r=R({'sem':13,'dias':1,'f':{'rCCN':7.34,'semBcf':'aus','eBex':1.68},'js':"VIA_VIAB='tv'; renderViaViab();"})
    ok('megabexiga' not in r['ld'] and 'perda gestacional' in r['ld'],('perda sem megabexiga',r['ld'][-200:]))
    # (3) teto de digitação
    TETO=[('eColo',8,'Comprimento do colo'),('plOI',10,'Distância da borda placentária'),('eAtr',5,'Átrio ventricular'),('mbv',25,'Maior bolsão vertical'),('ila',60,'ILA')]
    for campo,teto,nome in TETO:
        for v,fora in ((teto,False),(teto+0.01,True),(teto*3,True),(round(teto*0.6,2),False)):
            r=R({'sem':30,'f':dict(BIO(30),**{campo:v})})
            ok(r['indisp']==fora and ((nome in r['chk'] and 'acima do esperado' in r['chk'])==fora),('teto',campo,v,r['indisp'],r['chk'][:160]))
            if fora and v/10<=teto: ok('Quis digitar' in r['chk'],('sugestão',campo,v))
        r=R({'sem':30,'f':dict(BIO(30),**{campo:teto*3}),'js':"run(); var b=document.querySelector('[data-plc=\"%s\"]'); if(b) b.click();"%campo})
        ok(not r['indisp'] and 'confirmado por você' in r['chk'],('teto confirmado',campo,r['chk'][:160]))
    for campo in ('eColo','plOI','mbv','ila'):
        r=R({'sem':30,'f':dict(BIO(30),**{campo:0})})
        ok(not r['indisp'],('zero válido',campo))
    r=R({'sem':22,'un':'mm','f':{'eColo':250}})
    ok(r['indisp'] and 'unidade' in r['chk'],('teto em mm',r['chk'][:200]))
    pg.evaluate("()=>{ $('bRst').click(); try{ setUnidade('cm'); }catch(_){} run(); }")
    grupo('62 Auditoria 1: achados estruturais sempre na conclusão; megabexiga do 1º trimestre; teto de digitação mm/cm (R15.23)',N[0],F)


# ------------------------------------------------------------------ R15.24 — grupo 63: auditoria 2 (FC, CA > 40, fêmur, marcadores)
def g_r1524(pg):
    """Grupo 63 (R15.24): (4) FC fora da faixa na conclusão do laudo do app, com o mesmo texto do Word (fcfTextos): 18–27+6
    ISUOG/FEBRASGO (≤ 110, ≥ 180, faixa habitual), ≥ 28 FIGO, 14–17+6 sem frase, FC normal sem frase, 1º trimestre (Doubilet,
    Silva & Bailão, Pettersen & Faria) com e sem marcadores, gemelar no feto certo; no Word a frase da FC sai uma vez. (5) Acima
    de 40 semanas, CA medida = "CA sem referência de percentil nesta idade gestacional"; modo peso direto continua "CA não
    avaliada". (6) Fêmur da biometria abaixo do p3 de Chitty & Altman 2002 (Tabela 4) = osso longo curto; fêmur normal não abre o
    cartão; fora de 14–40 sem e no modo direto não classifica. (7) Contagem de marcadores: osso nasal hipoplásico conta; UTD A2-3
    não conta; UTD A1 completa conta."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    def H(g):
        return {'bDBP':-3.08+0.41*g-0.000061*g**3,'bCC':-11.48+1.56*g-0.0002548*g**3,'bCA':-13.3+1.61*g-0.00998*g*g,'bFL':-3.91+0.427*g-0.0034*g*g}
    def BIO(g,fCA=1.0,fFL=1.0):
        b=H(g); b['bCA']*=fCA; b['bFL']*=fFL; return {k:round(v,1) for k,v in b.items()}
    J=r"""(c)=>{ $('bRst').click(); try{ setUnidade('cm'); }catch(_){}
      $('sem').value=c.sem; $('dias').value=c.dias||0; IGSRC='mao'; if(c.dir){ setModo('dir'); } else { try{ setModo('bio'); }catch(_){} }
      if(c.gem){ $('gemelar').checked=true; $('corion').value=c.gem; run(); }
      function put(k,v){ var e=$(k); if(!e) return; if(k==='fcf2'){ var l=$('lnkFcf2'); if(l&&l.offsetParent) l.click(); }
        if(k==='fcf1'){ var l1=$('lnkFcf1'); if(l1&&l1.offsetParent) l1.click(); } if(e.type==='checkbox') e.checked=!!v; else e.value=String(v); }
      Object.keys(c.f||{}).forEach(function(k){ put(k,c.f[k]); });
      if(c.B){ run(); trocaFeto('B'); Object.keys(c.B).forEach(function(k){ put(k,c.B[k]); }); run(); trocaFeto('A'); }
      if(c.js){ (new Function(c.js))(); }
      run();
      var t=$('ldT').textContent, L=t.split('\n'), i=L.findIndex(function(x){return /^CONCLUSÃO/.test(x);});
      var r={ld:t, conc:i<0?'':L.slice(i).join(' '), sint:($('sintRes')||{textContent:''}).textContent, guia:($('guiaBox')||{textContent:''}).textContent,
             oss:($('ossosRes')||{className:''}).className, ossQ:JSON.stringify(ST.ossos||null)};
      if(c.word){ navigator.canShare=function(){return false;}; WX.abre(); if(c.wt && WX.tipo()!==c.wt) WX.troca(c.wt); WX.set('plLoc',['anterior']);
        var D=WX.monta(); r.wc=D.conc; $('wxX').click(); }
      return r; }"""
    R=lambda c: pg.evaluate(J,c)
    TV="VIA_VIAB='tv'; renderViaViab();"
    # (4) FC
    FC=[(22,185,'Taquicardia fetal: frequência cardíaca de 185 bpm (180 bpm ou mais); confirmar se persistente.'),
        (22,105,'Bradicardia fetal: frequência cardíaca de 105 bpm (110 bpm ou menos); confirmar se persistente.'),
        (25,170,'Frequência cardíaca fetal de 170 bpm, acima da faixa habitual de 120 a 160 bpm; reavaliar.'),
        (22,115,'Frequência cardíaca fetal de 115 bpm, abaixo da faixa habitual de 120 a 160 bpm; reavaliar.'),
        (30,95,'Bradicardia fetal: frequência cardíaca de 95 bpm (abaixo de 110 bpm).'),
        (30,170,'Taquicardia fetal: frequência cardíaca de 170 bpm (acima de 160 bpm).'),
        (30,140,None),(22,140,None),(16,150,None),(16,200,'Taquicardia fetal: frequência cardíaca de 200 bpm (180 bpm ou mais); confirmar se persistente. Sugere-se avaliação em medicina fetal, com ecocardiografia fetal, se a taquicardia persistir.')]
    for sem,fc,txt in FC:
        r=R({'sem':sem,'f':dict(BIO(sem),fcf2=fc),'word':True})
        if txt:
            ok(r['conc'].count(txt)==1,('FC na conclusão do app',sem,fc,r['conc'][-260:]))
            ok(sum(x.count(txt) for x in r['wc'])==1,('FC uma vez no Word',sem,fc,r['wc']))
        else:
            ok('requência cardíaca' not in r['conc'] and 'cardia fetal' not in r['conc'],('FC sem frase',sem,fc,r['conc'][-200:]))
    r=R({'sem':30,'gem':'dc','f':dict(BIO(30),mbv=5),'B':dict(BIO(30),mbv=5,fcf2=185)})
    la=[l for l in r['ld'].split('\n') if l.startswith('Feto A:')]; lb=[l for l in r['ld'].split('\n') if l.startswith('Feto B:')]
    ok(lb and 'Taquicardia fetal' in lb[0] and la and 'Taquicardia' not in la[0],('FC gemelar no feto certo',la,lb))
    T1=[({'sem':6,'dias':3,'f':{'rCCN':0.4,'semBcf':'pres','fcf1':110},'js':TV},'frequência cardíaca embrionária de 110 bpm, abaixo do esperado para a idade gestacional (limite de 120 bpm). Sugere-se controle ultrassonográfico em 7 a 10 dias.'),
        ({'sem':8,'dias':1,'f':{'rCCN':1.6,'semBcf':'pres','fcf1':120}},'frequência cardíaca embrionária de 120 bpm, abaixo da faixa de referência para a idade gestacional (148 a 176 bpm).'),
        ({'sem':12,'dias':4,'f':{'rCCN':6.0,'rTN':0.18,'semBcf':'pres','fcf1':120}},'Frequência cardíaca fetal de 120 bpm, abaixo da faixa de referência para a idade gestacional (p5 a p95: 152 a 171 bpm); reavaliar.'),
        ({'sem':6,'dias':5,'f':{'rCCN':0.7,'semBcf':'pres','fcf1':160}},None),
        ({'sem':12,'dias':4,'f':{'rCCN':6.0,'rTN':0.18,'semBcf':'pres','fcf1':160}},None)]
    for c,txt in T1:
        r=R(c)
        if txt: ok(txt in r['conc'],('FC 1º tri na conclusão',c['f'],r['conc'][-260:]))
        else: ok('requência cardíaca' not in r['conc'],('FC 1º tri normal sem frase',c['f'],r['conc'][-200:]))
    r=R({'sem':6,'dias':3,'f':{'rCCN':0.4,'semBcf':'pres','fcf1':110},'js':TV,'word':True,'wt':'ini'})
    ok(sum(x.count('requência cardíaca embrionária de 110') for x in r['wc'])==1,('FC 1º tri uma vez no Word',r['wc']))
    # (5) CA > 40
    r=R({'sem':41,'f':dict(BIO(41),mbv=3)})
    ok('CA sem referência de percentil nesta idade gestacional' in r['ld'] and 'CA não avaliada' not in r['ld'] and 'Meça a CA' not in r['sint'] and 'vai até 40 semanas' in r['sint'],('CA > 40',r['ld'][-300:],r['sint'][:200]))
    r=R({'sem':41,'dir':True,'js':"$('pDir').value='3600'; run();"})
    ok('CA não avaliada' in r['ld'] and 'sem referência' not in r['ld'],('modo direto',r['ld'][-200:]))
    r=R({'sem':38,'f':dict(BIO(38),mbv=4)})
    ok('CA p' in r['ld'] and 'sem referência de percentil' not in r['ld'],('38 sem inalterado',r['ld'][:200]))
    # (6) fêmur
    tf=pg.evaluate("()=>[T_FEM[14],T_FEM[20],T_FEM[34],T_FEM[40]]")
    ok(tf==[[10.6,14.1,17.6],[27.9,32.1,36.3],[59.2,64.9,70.6],[67.2,73.6,79.9]],('tabela do fêmur',tf))
    for sem,fl,curto in ((24,3.70,True),(24,3.95,False),(33,5.60,True),(33,5.85,False),(20,2.70,True),(20,2.90,False),(13,0.5,False),(41,6.0,False)):
        b=BIO(sem); b['bFL']=fl
        r=R({'sem':sem,'f':dict(b,mbv=4.5)})
        tem='Osso longo abaixo do percentil 3: Fêmur' in r['ld']
        ok(tem==curto,('fêmur',sem,fl,curto,r['ossQ']))
        if not curto and sem in (24,33,20): ok(' on ' not in (' '+r['oss']+' ') or 'Fêmur' not in r['ossQ'],('fêmur normal sem cartão',sem,fl,r['oss']))
    r=R({'sem':24,'dir':True,'js':"$('bFL').value='3.0'; $('pDir').value='600'; run();"})
    ok('Fêmur' not in r['ld'],('fêmur no modo direto',))
    r=R({'sem':24,'f':dict(BIO(24),bFL=3.6,eUme=3.4,mbv=4.5)})
    ok('Osso longo abaixo do percentil 3: Fêmur, Úmero' in r['ld'] and r['conc'].count('osso longo abaixo do p3')==1,('fêmur + úmero',r['ld'][-300:]))
    # (7) marcadores
    r=R({'sem':22,'f':dict(BIO(22),eON=0.3,ePrg=0.7,mbv=4.5)})
    ok('2 marcadores de aneuploidia' in r['guia'] and 'osso nasal hipoplásico (LR 6,6)' in r['guia'],('ON conta',r['guia'][-300:]))
    r=R({'sem':22,'f':dict(BIO(22),ePel=0.8,mbv=4.5)})
    ok('marcador de aneuploidia' not in r['guia'] and 'marcadores de aneuploidia' not in r['guia'],('A2-3 não conta',r['guia'][-300:]))
    r=R({'sem':22,'f':dict(BIO(22),ePel=0.5,eCal='nao',ePar2='norm',eUreUTD='norm',eBexUTD='norm',eOligoUrin='nao',mbv=4.5)})
    ok('dilatação urinária (LR' in r['guia'],('A1 conta',r['guia'][-300:]))
    pg.evaluate("()=>{ $('bRst').click(); run(); }")
    grupo('63 Auditoria 2: FC fora da faixa na conclusão do app; CA acima de 40 sem; fêmur abaixo do p3; contagem de marcadores (R15.24)',N[0],F)


# ------------------------------------------------------------------ R15.25 — grupo 64: auditoria 3 (ajustes menores)
def g_r1525(pg):
    """Grupo 64 (R15.25): (8) PIG com as duas leituras na conclusão (suspeita de RCF pela FEBRASGO; sem critérios Delphi/ISUOG),
    também com achado placentário; (9) oligoâmnio isolado com peso adequado = "com oligoâmnio" (sem "alteração placentária"),
    síntese "Peso adequado, oligoâmnio"; com outro sinal placentário continua no grupo placentário; (10) artéria umbilical única
    isolada na conclusão do app (com 2+ marcadores fica na contagem); no Word, "Ausência de outras alterações morfológicas";
    (11) embrião × feto pelo CCN quando houver, no laudo e no Word obstétrico inicial; (12) UTD sem linhas repetidas de cálices e
    parênquima; (13) ajuda do Doppler com a faixa da FC por IG."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    def H(g):
        return {'bDBP':-3.08+0.41*g-0.000061*g**3,'bCC':-11.48+1.56*g-0.0002548*g**3,'bCA':-13.3+1.61*g-0.00998*g*g,'bFL':-3.91+0.427*g-0.0034*g*g}
    def BIO(g,fCA=1.0,fFL=1.0):
        b=H(g); b['bCA']*=fCA; b['bFL']*=fFL; return {k:round(v,1) for k,v in b.items()}
    J=r"""(c)=>{ $('bRst').click(); try{ setUnidade('cm'); }catch(_){}
      $('sem').value=c.sem; $('dias').value=c.dias||0; IGSRC=c.src||'mao'; try{ setModo('bio'); }catch(_){}
      function put(k,v){ var e=$(k); if(!e) return; if(k==='fcf1'){ var l1=$('lnkFcf1'); if(l1&&l1.offsetParent) l1.click(); } if(e.type==='checkbox') e.checked=!!v; else e.value=String(v); }
      Object.keys(c.f||{}).forEach(function(k){ put(k,c.f[k]); });
      if(c.tit){ var b=document.querySelector('#segTit button[data-t="'+c.tit+'"]'); if(b) b.click(); }
      run();
      var t=$('ldT').textContent, L=t.split('\n'), i=L.findIndex(function(x){return /^CONCLUSÃO/.test(x);});
      var r={ld:t, conc:i<0?'':L.slice(i).join(' '), sint:($('sintRes')||{textContent:''}).textContent};
      if(c.word){ navigator.canShare=function(){return false;}; WX.abre(); if(c.wt && WX.tipo()!==c.wt) WX.troca(c.wt); WX.set('plLoc',['anterior']);
        var D=WX.monta(); r.wc=D.conc; r.wb=D.corpo.filter(function(x){return typeof x==='string';}); $('wxX').click(); }
      return r; }"""
    R=lambda c: pg.evaluate(J,c)
    FEB='com suspeita de restrição de crescimento pela FEBRASGO (PFE e/ou CA abaixo do p10), sem critérios Delphi/ISUOG'
    # (8)
    r=R({'sem':34,'f':dict(BIO(34,0.90,0.97),mbv=4.5,auip=0.85,acmip=1.8,diast='pres')})
    ok(FEB+' no momento' in r['conc'] and 'sem critérios de restrição de crescimento no momento' not in r['conc'],('PIG duas leituras',r['conc'][:300]))
    r=R({'sem':36,'f':dict(BIO(36,0.90,0.97),mbv=1.5,auip=0.85,acmip=1.6,diast='pres')})
    ok(FEB+' entre os parâmetros avaliados' in r['conc'] and 'sem critérios formais' not in r['conc'],('PIG com achado placentário',r['conc'][:400]))
    # (9)
    r=R({'sem':38,'f':dict(BIO(38),mbv=1.5),'word':True})
    ok('com oligoâmnio' in r['conc'] and 'alteração placentária' not in r['conc'] and 'Peso adequado, oligoâmnio' in r['sint'],('oligo isolado',r['conc'][-200:],r['sint'][:80]))
    ok(any('com oligoâmnio' in x for x in r['wc']),('oligo isolado no Word',r['wc']))
    r=R({'sem':34,'f':dict(BIO(34),mbv=1.5,auip=1.4,acmip=1.9,diast='pres')})
    ok('alteração placentária' in r['conc'] and 'oligoâmnio' in r['conc'],('oligo com sinal placentário',r['conc'][-250:]))
    # (10)
    r=R({'sem':22,'f':dict(BIO(22),mAu='pres',mbv=4.5),'tit':'morfo','word':True,'wt':'m2'})
    ok(r['conc'].count('artéria umbilical única')==1,('AUU na conclusão',r['conc'][-200:]))
    ok(sum(x.lower().count('umbilical única') for x in r['wc'])==1 and any(x.startswith('Ausência de outras alterações morfológicas') for x in r['wc']),('AUU no Word',r['wc']))
    r=R({'sem':22,'f':dict(BIO(22),mAu='pres',mFoco='pres',mbv=4.5)})
    ok('2 marcadores de aneuploidia' in r['conc'] and 'artéria umbilical única' not in r['conc'],('AUU + foco',r['conc'][-200:]))
    r=R({'sem':19,'f':{'mAu':'pres','mbv':5.0}})
    ok('CONCLUSÃO: achado morfológico: artéria umbilical única.' in r['ld'],('AUU sem biometria',r['ld'][-200:]))
    r=R({'sem':22,'f':dict(BIO(22),mbv=4.5),'tit':'morfo','word':True,'wt':'m2'})
    ok(any(x.startswith('Ausência de alterações morfológicas') for x in r['wc']),('ausência sem "outras" quando não há achado',r['wc']))
    # (11)
    r=R({'sem':10,'dias':0,'src':'dum','f':{'rCCN':5.2,'semBcf':'pres'},'word':True,'wt':'ini'})
    ok('Feto com' in r['ld'] and 'Embrião' not in r['ld'],('feto pelo CCN',r['ld'][:200]))
    ok(any(x.startswith('Visualiza-se feto único') for x in r['wb']) and any('vitalidade fetal' in x for x in r['wc']),('Word inicial feto',r['wb'][:4],r['wc'][:1]))
    r=R({'sem':8,'dias':0,'f':{'rCCN':1.6,'semBcf':'pres'},'word':True,'wt':'ini'})
    ok('Embrião' in r['ld'] and any(x.startswith('Visualiza-se embrião único') for x in r['wb']) and any('vitalidade embrionária' in x for x in r['wc']),('embrião',r['ld'][:200]))
    # (12)
    r=R({'sem':22,'f':dict(BIO(22),eCal='per',ePar2='eco',mbv=4.5)})
    ok('cálices periféricos dilatados, parênquima renal hiperecogênico ou com cistos' in r['ld'] and 'Dilatação de cálices periféricos.' not in r['ld'] and 'Parênquima renal hiperecogênico ou com cistos.' not in r['ld'],('UTD sem repetição',r['ld']))
    r=R({'sem':22,'f':dict(BIO(22),ePar2='fino',ePel=0.8,mbv=4.5)})
    ok('parênquima renal afilado' in r['ld'] and 'Parênquima renal afilado.' not in r['ld'],('UTD afilado',r['ld']))
    # (13)
    t=pg.evaluate("()=>{var e=[].find.call(document.querySelectorAll('li'),function(l){return /FC fora da faixa|Fora da FC basal/.test(l.textContent);}); return e?e.textContent:'';}")
    ok('120–160 de 18 a 27+6 semanas; 110–160 a partir de 28' in t,('ajuda do Doppler',t))
    pg.evaluate("()=>{ $('bRst').click(); run(); }")
    grupo('64 Auditoria 3: PIG com as duas leituras; oligoâmnio isolado; AUU na conclusão; embrião/feto pelo CCN; UTD sem repetição; ajuda do Doppler (R15.25)',N[0],F)


SIM_IPHONE=r"""
(()=>{ const KH=584, W=window; W.__sem='C'; W.__kb=false; W.__nat=false; W.__log=[];
 const realY=()=>document.scrollingElement?document.scrollingElement.scrollTop:0;
 const L=()=>W.__kb&&W.__sem!=='C'?Math.max(0,realY()-(innerHeight-KH)):(W.__kb?0:realY());
 const oy=()=>W.__kb?realY()-L():0;
 const g=Element.prototype.getBoundingClientRect;
 Element.prototype.getBoundingClientRect=function(){ const r=g.call(this); const d=(W.__sem==='C')?0:oy(); return d?new DOMRect(r.x,r.y+d,r.width,r.height):r; };
 W.__rect=e=>g.call(e);
 const py=()=>W.__sem==='B'?L():realY();
 Object.defineProperty(W,'pageYOffset',{get:py,configurable:true}); Object.defineProperty(W,'scrollY',{get:py,configurable:true});
 const vv=new EventTarget(); Object.defineProperties(vv,{height:{get:()=>W.__kb?KH:innerHeight},width:{get:()=>innerWidth},offsetTop:{get:oy},pageTop:{get:realY},scale:{get:()=>1},offsetLeft:{get:()=>0}});
 Object.defineProperty(W,'visualViewport',{get:()=>vv,configurable:true});
 W.addEventListener('scroll',e=>{ if(W.__nat) e.stopImmediatePropagation(); },true);
 let tk=0; W.__reveal=(e)=>{ const id=++tk, y0=realY(), r=g.call(e), y1=Math.max(0,y0+r.top+r.height/2-KH*0.5), t0=performance.now(); W.__nat=true; let last=y0;
   const st=()=>{ if(id!==tk) return; const cur=realY(); if(Math.abs(cur-last)>2){ W.__nat=false; return; }   // outra rolagem assumiu
     const k=Math.min(1,(performance.now()-t0)/300), q=1-Math.pow(1-k,2.4); document.scrollingElement.scrollTop=y0+(y1-y0)*q; last=realY(); if(k<1) requestAnimationFrame(st); else setTimeout(()=>{W.__nat=false;},30); };
   requestAnimationFrame(st); };
 for(const k of ['scrollBy','scrollTo']){ const o=W[k].bind(W); W[k]=(...a)=>{ tk++; W.__nat=false; W.__log.push([k,JSON.stringify(a)]); return o(...a); }; }   // rolagem pedida pelo app interrompe a do iOS
 const f=HTMLElement.prototype.focus; HTMLElement.prototype.focus=function(o){ const was=document.activeElement===this; f.call(this,{preventScroll:true}); if(!was&&document.activeElement===this&&!(o&&o.preventScroll)&&/INPUT|SELECT|TEXTAREA/.test(this.tagName)) W.__reveal(this); };
 W.__tap=(e)=>{ f.call(e,{preventScroll:true}); W.__reveal(e); };
 const kbSet=v=>{ if(W.__kb===v) return; W.__kb=v; document.documentElement.classList.toggle('kbsim',v); setTimeout(()=>vv.dispatchEvent(new Event('resize')),v?250:0); };
 document.addEventListener('focusin',e=>{ if(e.target.matches&&e.target.matches('input:not([type=checkbox]),textarea,select')) kbSet(true); },true);
 document.addEventListener('focusout',()=>setTimeout(()=>{ const a=document.activeElement; if(!(a&&a.matches&&a.matches('input,textarea,select'))) kbSet(false); },60),true);
 document.addEventListener('DOMContentLoaded',()=>{ const s=document.createElement('style'); s.textContent='html.kbsim .topo{position:relative!important;top:0!important} html.kbsim body{padding-bottom:460px!important} body .hd{border-top:39px solid transparent}'; document.head.appendChild(s); });
})();
"""
def g_r1526(pg):
    """Grupo 65 (R15.26, sentinela): vídeo de 24/12/2026. (1) Com o teclado do iPhone simulado como medido no vídeo (parte visível de
    584 px; o iPhone rola sozinho sem avisar; retângulos já descontados), nenhum campo termina atrás do teclado, por toque nem por pulo
    automático, e arrastar com o dedo cancela; (2) a biometria válida oferece a IG junto dos campos e na faixa, sem datar sozinha, e o
    motivo aparece quando não data; (3) o Word diz ao abrir o que impede o arquivo, deixa definir a IG ali e não engole falha do
    compartilhar; (4) nenhum "?" abre explicação dentro de seção fechada."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    VIS="(id)=>{const r=__rect(id?$(id):document.activeElement); return [Math.round(r.top),Math.round(r.bottom),r.top>=0&&r.bottom<=584];}"
    c=pg.context.browser.new_context(viewport={'width':440,'height':956},has_touch=True,is_mobile=True,locale='pt-BR'); p=c.new_page(); er=[]
    p.on('pageerror',lambda e:er.append(str(e)[:120])); p.on('dialog',lambda d:d.accept()); p.add_init_script(SIM_IPHONE); p.goto(pg.url); p.wait_for_timeout(500)
    # 1) roteiro do vídeo: toque em cada medida
    p.evaluate("()=>{$('origBio').click();$('pickBio').click();}"); p.wait_for_timeout(1400); ok(p.evaluate(VIS,'bDBP')[2],('vídeo','bDBP escondido')); p.keyboard.type('2')
    for f,v in (('bCC','8'),('bCA','7'),('bFL','1')):
        p.evaluate("(f)=>__tap($(f))",f); p.wait_for_timeout(1300); r=p.evaluate(VIS,f); ok(r[2],('vídeo: campo atrás do teclado',f,r)); p.keyboard.type(v)
    p.wait_for_timeout(150); r=p.evaluate("()=>({ig:getGA(),s:$('igSug')?$('igSug').innerText:'',l:$('ldT').textContent})")
    ok(r['ig'] is None and '13s 0d' in r['s'] and 'CCN' in r['s'],('motivo < 14 sem ausente',r)); ok('Falta a idade gestacional' in r['l'],('laudo não diz o que falta',r['l'][:80]))
    # 2) digitação com pulo automático; tela parada; IG sugerida visível acima do teclado
    p.evaluate("()=>{document.activeElement.blur();$('bRst').click();}"); p.wait_for_timeout(400); p.evaluate("()=>{$('origBio').click();$('pickBio').click();}"); p.wait_for_timeout(1400)
    y0=p.evaluate("()=>document.scrollingElement.scrollTop")
    for v in ('5.40','20.00','17.50','3.90'):
        for ch in v: p.keyboard.type(ch); p.wait_for_timeout(60)
        p.wait_for_timeout(600); r=p.evaluate(VIS,None); ok(r[2],('pulo automático: campo escondido',v,r))
    ok(abs(p.evaluate("()=>document.scrollingElement.scrollTop")-y0)<=12,('pulo automático: a tela andou',)); r=p.evaluate("()=>({ig:getGA(),b:document.querySelector('#igSug [data-ig=usa]')?Math.round(__rect(document.querySelector('#igSug [data-ig=usa]')).bottom):null,t:$('estBar').innerText})")
    ok(r['ig'] is None,('datou sozinho pela biometria',r)); ok(r['b'] is not None and r['b']<=584,('IG sugerida fora da vista',r)); ok('IG não definida' in r['t'] and 'Usar 22s 4d' in r['t'],('faixa',r['t']))
    p.evaluate("()=>{const b=document.querySelector('#estUsa [data-ig=usa]'); b&&b.click();}"); r=p.evaluate("()=>[getGA()===null?null:sdT(getGA()),IGSRC,$('igSug')?$('igSug').hidden:null]"); ok(r==['22s 4d','bio',True],('usar IG',r))
    # 3) campos de todas as abas, por toque
    for ab in ('p1','p6','p2'):
        p.evaluate("(a)=>{document.activeElement.blur(); const t=document.querySelector('.tab[data-p=\"'+a+'\"]'); t&&t.click(); document.querySelectorAll('details').forEach(d=>d.open=true);}",ab); p.wait_for_timeout(500)
        ids=p.evaluate("()=>[].filter.call(document.querySelectorAll('input'),e=>e.offsetParent!==null&&e.id&&!e.disabled&&!/checkbox|radio/.test(e.type)&&!e.closest('.teo')).map(e=>e.id)")
        for i in ids[::3]:
            p.evaluate("(f)=>__tap($(f))",i); p.wait_for_timeout(1150); r=p.evaluate(VIS,i); ok(r[2],('campo atrás do teclado',ab,i,r))
    # 4) dedo arrasta: o app não puxa de volta
    p.evaluate("()=>{document.activeElement.blur();document.querySelector('.tab[data-p=\"p1\"]').click();}"); p.wait_for_timeout(500)
    p.evaluate("()=>{$('bDBP').focus({preventScroll:true}); setTimeout(()=>{document.dispatchEvent(new Event('touchmove'));__log.length=0;},100);}"); p.wait_for_timeout(1600); ok(p.evaluate("()=>__log.length")==0,('puxou a tela depois do dedo',)); c.close()
    # 5) Word: bloqueios à vista, conserto ali e falha do compartilhar
    q=pg.context.browser.new_page(viewport={'width':390,'height':844}); q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:120])); q.goto(pg.url); q.wait_for_timeout(400)
    q.evaluate("()=>{Object.defineProperty(navigator,'canShare',{value:()=>true,configurable:true}); window.__m='ok'; window.__n=0; Object.defineProperty(navigator,'share',{value:()=>{__n++; return __m==='ok'?Promise.resolve():Promise.reject(new DOMException('x',__m));},configurable:true}); window.__d=0; HTMLAnchorElement.prototype.click=function(){__d++;}; setModo('bio'); [['bDBP','5.4'],['bCC','20'],['bCA','17.5'],['bFL','3.9']].forEach(a=>$(a[0]).value=a[1]); run(); $('bWord').click(); $('wxNome').value='Teste';}")
    W="()=>({f:$('wxFalta')?$('wxFalta').innerText:'',b:$('wxGerar').textContent,m:$('wxMsg').textContent,e:$('wxMsg').classList.contains('err'),n:__n,d:__d,nome:$('wxNome').value})"
    r=q.evaluate(W); ok('Falta a idade gestacional' in r['f'] and r['b']!='Gerar laudo',('Word não avisa ao abrir',r)); q.evaluate("()=>$('wxGerar').click()"); r=q.evaluate(W); ok(r['e'] and r['n']==0,('Word: recusa sem alerta',r))
    q.evaluate("()=>{const b=$('wxUsaIG'); b&&b.click();}"); r=q.evaluate(W); ok(r['f']=='' and r['b']=='Gerar laudo' and r['nome']=='Teste',('Word: IG definida ali',r))
    for m,txt,d in (('ok','Word gerado',0),('AbortError','não foi salvo',0),('NotAllowedError','não abriu o compartilhar',1)):
        q.evaluate("(m)=>{__m=m;$('wxGerar').click();$('lvWord').click();$('lvWord').click();}",m); q.wait_for_timeout(120); r=q.evaluate(W); r['m']=q.evaluate("()=>$('lvMsg').textContent"); ok(txt in r['m'] and r['d'] in (d,2*d),('compartilhar',m,r)); q.evaluate("()=>{__d=0;$('lvX').click();}")   # R15.28: conferir → Word (sem a idade, pede o segundo toque)
    q.evaluate("()=>{$('wxX').click(); $('sem').value='';$('dias').value='';run(); $('bWord').click(); const s=$('wxSem'); if(s){s.value='22';$('wxDias').value='9';$('wxOkIG').click();}}"); r=q.evaluate(W); ok(r['e'] and q.evaluate("()=>getGA()===null"),('IG inválida aceita',r))
    q.evaluate("()=>{const s=$('wxSem'); if(s){s.value='22';$('wxDias').value='3';$('wxOkIG').click();} $('wxX').click(); $('gemelar').checked=true; run(); $('bWord').click();}"); r=q.evaluate(W); ok('Gemelar' in r['f'],('gemelar: aviso só depois',r)); q.evaluate("()=>{$('wxX').click();$('gemelar').checked=false;run();}")
    # 6) "?" em seção fechada
    r=q.evaluate("()=>{var o=[]; document.querySelectorAll('.tab').forEach(t=>{ if(t.offsetParent===null) return; t.click(); document.querySelectorAll('summary [data-dica]').forEach(b=>{ if(b.offsetParent===null) return; b.closest('details').open=false; b.click(); o.push([b.dataset.dica,$(b.dataset.dica).offsetParent!==null]); b.click(); }); }); return o;}")
    ok(len(r)>0 and all(x[1] for x in r),('ajuda invisível',r)); ok(not er,('erro de JavaScript',er[:3])); q.close()
    grupo('65 Vídeo de 24/12: campo nunca atrás do teclado; IG pela biometria com 1 toque; Word diz o que falta; "?" sempre visível (R15.26)',N[0],F)


def g_r1527(pg):
    """Grupo 66 (R15.27): bexiga no 2º/3º trimestre em 3 faixas (Maizels 2004; mesma régua de normal na SMFM 2021): normal até
    IG + 2 mm; aumentada até IG + 12, com pedido de confirmar o esvaziamento; megacistia acima. Oráculo próprio de 15 a 40
    semanas nas duas bordas. "Aspecto normal" encerra o achado da faixa do meio e só dela. Laudo, conclusão, Word, Confira,
    gemelar, unidade mm e causa urinária do oligoâmnio; 1º trimestre inalterado; textos de fonte."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    J=r"""(c)=>{ $('bRst').click(); try{ setUnidade(c.un||'cm'); }catch(_){}
      if(c.sem!==undefined){ $('sem').value=c.sem; $('dias').value=c.dias||0; IGSRC='mao'; } try{ setModo('bio'); }catch(_){}
      if(c.gem){ $('gemelar').checked=true; $('corion').value=c.gem; run(); }
      function put(k,v){ var e=$(k); if(!e) return; if(e.type==='checkbox') e.checked=!!v; else e.value=String(v); }
      Object.keys(c.f||{}).forEach(function(k){ put(k,c.f[k]); });
      if(c.B){ run(); trocaFeto('B'); Object.keys(c.B).forEach(function(k){ put(k,c.B[k]); }); run(); trocaFeto('A'); }
      if(c.js){ (new Function(c.js))(); }
      run();
      var t=$('ldT').textContent, L=t.split('\n'), i=L.findIndex(function(x){return /^CONCLUSÃO/.test(x);});
      var r={ld:t, conc:i<0?'':L.slice(i).join(' '), sint:($('sintRes')||{textContent:''}).textContent, indisp:LAUDO_INDISP,
             chk:$('chk').textContent};
      if(c.word){ navigator.canShare=function(){return false;}; WX.abre(); if(WX.tipo()!==c.word) WX.troca(c.word); WX.set('plLoc',['anterior']);
        var D=WX.monta(); r.wc=D.conc.join(' '); r.wb=D.corpo.filter(function(x){return typeof x==='string';}).join('\n'); $('wxX').click(); }
      return r; }"""
    R=lambda c: pg.evaluate(J,c)
    EST="()=>({b:(ST.estr||{}).bex||null,t:$('eBexRes').textContent,p:$('bexExtra').style.display!=='none',ig:$('eBexIg').textContent})"
    def BIO(g): return {k:round(v,1) for k,v in {'bDBP':-3.08+0.41*g-0.000061*g**3,'bCC':-11.48+1.56*g-0.0002548*g**3,'bCA':-13.3+1.61*g-0.00998*g*g,'bFL':-3.91+0.427*g-0.0034*g*g}.items()}
    # 1) bordas, em cm e em mm, com IG quebrada (arredonda para a semana mais próxima, como antes)
    for g in range(15,41):
        for dd in (0,3,4):
            G=g+(1 if dd>=4 else 0)
            for mm,e in ((G-5,'ok'),(G+2,'ok'),(G+2.1,'aum'),(G+7,'aum'),(G+12,'aum'),(G+12.1,'mega')):
                if dd and mm in (G-5,G+7): continue
                R({'sem':g,'dias':dd,'f':{'eBex':'%.2f'%(mm/10)}}); r=pg.evaluate(EST); ok(r['b']==e and r['p']==(e!='ok'),('borda',g,dd,mm,e,r['b'],r['p']))
    for mm,e in ((30,'ok'),(30.1,'aum'),(40,'aum'),(40.1,'mega')):
        R({'un':'mm','sem':28,'f':{'eBex':str(mm)}}); r=pg.evaluate(EST); ok(r['b']==e,('em mm',mm,e,r['b']))
    pg.evaluate("()=>setUnidade('cm')")
    # 2) 1º trimestre como antes
    for v,e in (('0.60','ok'),('0.61','mega'),('1.50','mega'),('1.51','grave')):
        R({'sem':12,'f':{'eBex':v}}); ok(pg.evaluate(EST)['b']==e,('1º tri mudou',v,e))
    # 3) laudo, conclusão, Word e Confira
    T='bexiga aumentada para a idade gestacional'
    for g,v in ((22,2.9),(28,3.8),(34,4.4)):
        b=dict(BIO(g),mbv=4.5,eBex=v); r=R({'sem':g,'f':b,'word':'m2'})
        ok(r['conc'].count(T)==1,('conclusão',g,r['conc'][-220:])); ok('Bexiga medindo' in r['ld'] and 'megacistia' not in r['ld'].lower(),('corpo',g)); ok('confirme se ela esvazia' in r['chk'],('Confira',g,r['chk'][:200]))
        ok(r['wc'].count(T)==1 and 'aumentada para a idade gestacional' in r['wb'] and 'Ausência de alterações' not in r['wc'],('Word',g,r['wc'][-250:]))
        ok('estômago, rins e bexiga identificados, sem alterações' not in r['wb'],('Word diz normal e alterado',g))
        r=R({'sem':g,'f':dict(b,eBexUTD='norm'),'word':'m2'}); ok(T not in r['conc'] and 'Bexiga medindo' not in r['ld'] and T not in r['wc'] and 'esvazia' not in r['chk'],('"Aspecto normal" não encerrou',g,r['conc'][-160:])); R({'sem':g,'f':dict(b,ePel=0.3,eCal='nao',ePar2='norm',eUreUTD='norm',eBexUTD='norm',eOligoUrin='nao')}); u=pg.evaluate("()=>ST.utd&&ST.utd.cls"); ok(u=='normal',('UTD com bexiga da faixa do meio marcada normal',g,u))
        R({'sem':g,'f':dict(b,eBex=(g+13)/10,ePel=0.3,eCal='nao',ePar2='norm',eUreUTD='norm',eBexUTD='norm',eOligoUrin='nao')}); u=pg.evaluate("()=>ST.utd&&ST.utd.cls"); ok(u=='indeterminado',('megacistia marcada normal devia seguir em conflito',g,u))
        r=R({'sem':g,'f':dict(b,eBexUTD='alt')}); ok(r['conc'].count(T)==1 and 'confirme se ela esvazia' not in r['chk'],('"Aspecto anormal"',g,r['conc'][-160:]))
        r=R({'sem':g,'f':dict(b,ePar=0.4)}); ok(T in r['conc'] and 'parede vesical espessada' in r['conc'],('parede na faixa do meio',g,r['conc'][-200:]))
        r=R({'sem':g,'f':dict(b,eBex=(g+2)/10)}); ok('exiga' not in r['conc'] and 'Bexiga medindo' not in r['ld'],('normal criou texto',g))
        r=R({'sem':g,'f':dict(b,eBex=(g+13)/10,eBexUTD='norm')}); ok('megacistia' in r['conc'],('"Aspecto normal" escondeu megacistia',g,r['conc'][-160:]))
    # 4) "Aspecto normal" não apaga a parede digitada; oligoâmnio com bexiga aumentada não vira causa placentária
    R({'sem':28,'f':{'eBex':3.8,'ePar':0.4,'eBexUTD':'norm'}}); ok(pg.evaluate("()=>[$('ePar').value,(ST.estr||{}).par]")==['0.4','alt'],('parede apagada',pg.evaluate("()=>$('ePar').value")))
    r=R({'sem':28,'f':dict(BIO(28),mbv=1.0,eBex=3.8)}); ok('placentária' not in r['conc'] and 'oligoâmnio' in r['conc'] and T in r['conc'],('oligo + bexiga',r['conc'][-240:]))
    # 5) gemelar: só no feto certo
    r=R({'sem':28,'gem':'di','f':dict(BIO(28),mbv=4.5),'B':dict(BIO(28),mbv=4.5,eBex=3.8)}); ok(r['ld'].count(T)>=1 and r['ld'].find('Feto B')<r['ld'].find('aumentada para a idade gestacional'),('gemelar',r['ld'][-420:]))
    # 6) fontes
    r=pg.evaluate("()=>({h:AJUDA.eBex.c.replace(/<[^>]+>/g,''),d:document.body.textContent.replace(/\\s+/g,' ')})")
    ok('Maizels 2004' in r['h'] and 'SMFM 2021' in r['h'] and 'ainda não registrada' not in r['h'],('ajuda sem fonte',r['h'][-200:]))
    ok('corionicidade entre 8 e 15' not in r['d'] and 'entre 11 e 14 semanas (FEBRASGO nº 86, 2026)' in r['d'],('janela da corionicidade',)); ok('172:1995-9' in r['d'],('referência',))
    pg.evaluate("()=>$('bRst').click()")
    grupo('66 Bexiga no 2º/3º tri em 3 faixas; fontes da parede e da corionicidade (R15.27)',N[0],F)

def pdf_txt(raw):
    """texto e estrutura do PDF do app só com a biblioteca padrão: confere xref, /Length, imagem da assinatura e margens; devolve
    [(página, x, y, tamanho, texto)] e o número de páginas"""
    import zlib
    assert raw[:8]==b'%PDF-1.4' and raw.rstrip().endswith(b'%%EOF')
    x0=int(re.search(rb'startxref\n(\d+)\n',raw).group(1)); assert raw[x0:x0+4]==b'xref'
    n=int(re.match(rb'xref\n0 (\d+)\n',raw[x0:]).group(1)); ent=re.findall(rb'(\d{10}) (\d{5}) ([nf]) \n',raw[x0:]); assert len(ent)==n
    for i,(o,_,t) in enumerate(ent):
        if t==b'n': assert raw[int(o):].startswith(b'%d 0 obj\n'%i),('xref',i)
    for m in re.finditer(rb'/Length (\d+)>>\nstream\n',raw): assert raw[m.end()+int(m.group(1)):].lstrip(b'\n').startswith(b'endstream'),'Length'
    m=re.search(rb'/Width (\d+)/Height (\d+)/.*?/Length (\d+)>>\nstream\n',raw); im=raw[m.end():m.end()+int(m.group(3))]; d=zlib.decompress(im); assert len(d)==(int(m.group(1))*3+1)*int(m.group(2)),'imagem'
    SY={179:'≥',163:'≤',45:'−',174:'→',172:'←',185:'≠',187:'≈',68:'Δ',97:'α',98:'β',103:'γ',214:'√',165:'∞'}
    out=[]; pags=[int(x) for x in re.findall(rb'/Contents (\d+) 0 R',raw)]
    for k,o in enumerate(pags):
        i=int(ent[o][0]); a=raw.index(b'stream\n',i)+7; s=raw[a:raw.index(b'endstream',a)].decode('ascii')
        for bt in re.findall(r'BT (.*?)ET\n',s):
            x,y=map(float,re.match(r'(-?[\d.]+) (-?[\d.]+) Td',bt).groups()); tx=''; tm=float(re.search(r'/F\d ([\d.]+) Tf',bt).group(1))
            for f,h in re.findall(r'/(F\d) [\d.]+ Tf .*?<([0-9a-f]*)> Tj',bt):
                b=bytes.fromhex(h); tx+=b.decode('cp1252') if f!='F3' else ''.join(SY[c] for c in b)
            out.append((k,x,y,tm,tx))
        assert ('/Im1 Do' in s)==(k==len(pags)-1) or len(pags)>1,'assinatura'
    assert raw.count(b'/Im1 Do')==1,'assinatura uma vez'
    return out,len(pags)

def g_r1528(pg):
    """Grupo 67 (R15.28): laudo completo na tela para conferir e editar, depois PDF ou Word. O texto da tela, o do Word e o do PDF são o
    mesmo; edição, linha nova, linha apagada, desfazer e edição preservada ao voltar; número mudado à mão avisa; pendências pedem
    segundo toque; falha do compartilhar; nada guardado; trava de digitação da FC (15 e 1500 bpm) no app e na folha."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:140])); q.goto(pg.url); q.wait_for_timeout(400)
    q.evaluate("""()=>{ window.__m='ok'; window.__f=[]; window.__o=[]; window.__d=[]; Object.defineProperty(navigator,'canShare',{value:()=>true,configurable:true});
      Object.defineProperty(navigator,'share',{value:(o)=>{__o.push(Object.keys(o).join()); if(__m!=='ok') return Promise.reject(new DOMException('x',__m)); __f.push(o.files[0]); return Promise.resolve();},configurable:true});
      HTMLAnchorElement.prototype.click=function(){__d.push(this.download);};
      window.__b=async(b)=>{const u=new Uint8Array(await b.arrayBuffer()); let s=''; for(let i=0;i<u.length;i++) s+=String.fromCharCode(u[i]); return btoa(s);};
      window.__ex=(sem,dias,src,f)=>{ $('bRst').click(); setModo('bio'); $('sem').value=sem; $('dias').value=dias; IGSRC=src; Object.keys(f||{}).forEach(k=>{$(k).value=f[k];}); run(); };
      window.__E=(i)=>document.querySelector('#lvPg .lvL[data-i="'+i+'"] .lvE'); window.__pos=(re)=>[].findIndex.call(document.querySelectorAll('#lvPg .lvL .lvE'),e=>new RegExp(re).test(e.textContent));
      window.__ed=(i,t)=>{const e=__E(i); e.textContent=t; e.dispatchEvent(new Event('input',{bubbles:true}));}; }""")
    BIO={'bDBP':'4.8','bCC':'17.9','bCA':'14.9','bFL':'3.3','mbv':'4.5'}
    def par(D,pac):   # o mesmo conteúdo em Word e PDF
        r=q.evaluate("async(a)=>[await __b(WX.docx(a[0],a[1])),await __b(WX.pdf(a[0],a[1]))]",[D,pac]); ps,_=doc_txt(_b64.b64decode(r[0])); P,n=pdf_txt(_b64.b64decode(r[1])); return ps,P,n
    J=lambda t: re.sub(r'\s+','',t)
    def confere(nome,D,pac):
        ps,P,n=par(D,pac); corpo=[x for x in P if x[2]>=30]; ok(J(''.join(x[4] for x in corpo))==J(''.join(ps)).replace('\u2011','-'),('PDF ≠ Word',nome,J(''.join(x[4] for x in corpo))[:120],J(''.join(ps))[:120]))
        ok(all(56<=x[1]<=539 and 21<=x[2]<=803 for x in P),('fora da margem',nome,[x for x in P if not(56<=x[1]<=539 and 21<=x[2]<=803)][:2])); return ps,P,n
    # 1) os quatro modelos: tela = Word = PDF, uma página
    for nome,a in (('ini',(8,1,'mao',{'rCCN':'1.6','semBcf':'pres','fcf1':'165'})),('m1',(12,3,'mao',{'rCCN':'6.1','rTN':'0.13','fcf1':'158'})),('obs',(30,2,'mao',{'bDBP':'7.6','bCC':'28','bCA':'26','bFL':'5.7','mbv':'4.5','fcf2':'140','auip':'1.0','acmip':'2.0','utD':'0.7','utE':'0.7'})),('m2',(22,0,'mao',dict(BIO,bDBP='5.4',bCC='20',bCA='17.5',bFL='3.9',eCer='2.3',eAtr='0.6'))),('bio',(20,4,'bio',BIO))):
        q.evaluate("(a)=>{__ex(...a); $('bWord').click(); $('wxNome').value='Ana Conceição'; $('wxIdade').value='31'; WX.confere();}",list(a))
        r=q.evaluate("()=>({on:$('lvOv').className,D:WX.final(),B:WX.arruma(),cru:WX.monta(),t:[].map.call(document.querySelectorAll('#lvPg .lvL'),d=>d.querySelector('.lvE').textContent),n:$('wxNome').value})")
        ok(r['on']=='teo on' and r['D']==r['B'],('sem editar, a tela é o laudo do app',nome)); exp=trechos(r['B']); ok(not perdeu(r['cru'],r['B']),('desenho perdeu texto',nome,perdeu(r['cru'],r['B'])[:2])); ok(r['t']==exp,('linhas na tela',nome,r['t'][:3]))
        ps,P,n=confere(nome,r['D'],{'nome':'Ana Conceição','idade':'31','data':'25/12/2026'}); ok(n==1,('páginas',nome,n)); ok('Ana Conceição' in ps[:4] and '31 anos' in ps[:6] and any(x[4]=='Paciente' for x in P) and any(x[4]=='Data do exame' for x in P),('cabeçalho',nome)); q.evaluate("()=>{$('lvX').click();$('wxX').click();}")
    # 2) edição: entra no arquivo, avisa número, desfaz, apaga, divide e acrescenta
    q.evaluate("(a)=>{__ex(...a); $('bWord').click(); $('wxNome').value='Ana'; $('wxIdade').value='31'; WX.set('plLoc',['anterior']); $('wxGerar').click();}",[20,4,'bio',BIO])
    ok(q.evaluate("()=>$('lvOv').className==='teo on' && __o.length===0"),('Gerar laudo abre a conferência, não o compartilhar',)); ok(q.evaluate("()=>$('lvAv').hidden"),('pendência sem haver',q.evaluate("()=>$('lvAv').textContent")))
    pf=q.evaluate("()=>__pos('^Peso adequado')"); t0=q.evaluate("(i)=>__E(i).textContent",pf); q.evaluate("(a)=>__ed(a[0],a[1])",[pf,t0.replace('percentil 27','percentil 55')]); r=q.evaluate("(i)=>({n:document.querySelector('#lvPg .lvL[data-i=\"'+i+'\"] .lvN').textContent,c:WX.final().conc.join('|'),ed:document.querySelector('#lvPg .lvL[data-i=\"'+i+'\"]').className})",pf)
    ok('27 → 55' in r['n'] and 'não se recalculam' in r['n'] and 'percentil 55' in r['c'] and ' ed' in r['ed'],('número mudado à mão',r)); q.evaluate("(i)=>document.querySelector('#lvPg .lvU').click()",pf); ok(q.evaluate("(i)=>__E(i).textContent",pf)==t0 and q.evaluate("()=>Object.keys(WX.lv().ed).length")==0,('desfazer',))
    ca=q.evaluate("()=>__pos('^14,9 cm')"); q.evaluate("(i)=>__ed(i,'15,2 cm')",ca); ok(q.evaluate("()=>WX.final().corpo.some(c=>c.lin&&c.lin[0]==='Circunferência abdominal'&&c.lin[1]==='15,2 cm'&&/semanas/.test(c.lin[2]))"),('medida editada',)); ok('14,9 → 15,2' in q.evaluate("(i)=>document.querySelector('#lvPg .lvN[data-n=\"'+i+'\"]').textContent",ca),('aviso na linha da tabela',)); q.evaluate("(i)=>__ed(i,'')",ca); ok(not q.evaluate("()=>WX.final().corpo.some(c=>c.lin&&/abdominal/.test(c.lin[0]))"),('medida apagada',)); q.evaluate("()=>document.querySelector('#lvPg .lvU').click()")
    co=q.evaluate("()=>__pos('Cordão umbilical')"); q.evaluate("(i)=>__ed(i,'Cordão com duas artérias.\\nInserção central.')",co); k0=q.evaluate("()=>WX.arruma().corpo.length"); ok(q.evaluate("()=>{const c=WX.final().corpo; return c.length===WX.arruma().corpo.length+1 && c.includes('Inserção central.')}"),('Enter vira parágrafo',k0))
    q.evaluate("()=>{document.querySelectorAll('#lvPg .lvMais')[1].click(); const L=document.querySelectorAll('#lvPg .lvL.s-k'), e=L[L.length-1].querySelector('.lvE'); e.textContent='Controle em 4 semanas ≥ 24 sem.'; e.dispatchEvent(new Event('input',{bubbles:true})); document.querySelector('#lvPg .lvMais').click(); const M=document.querySelector('#lvPg .lvMais').previousElementSibling.querySelector('.lvE'); M.textContent='Exame limitado pela posição fetal.'; M.dispatchEvent(new Event('input',{bubbles:true}));}")
    D=q.evaluate("()=>WX.final()"); ok(D['conc'][-1]=='Controle em 4 semanas ≥ 24 sem.' and D['corpo'][-2:]==[{'h':'Outros achados'},'Exame limitado pela posição fetal.'] and q.is_visible('#lvPg .lvHx'),('linha nova',D['conc'][-1],D['corpo'][-1])); confere('editado',D,{'nome':'Ana','idade':'31','data':'25/12/2026'})
    # 3) voltar, mudar uma marcação e gerar de novo: a edição fica; mudou a medida da linha editada: volta ao app e avisa
    q.evaluate("()=>{$('lvX').click(); WX.set('sexo','feminino'); $('wxGerar').click();}"); D=q.evaluate("()=>WX.final()"); ok('Inserção central.' in D['corpo'] and D['conc'][-1].startswith('Controle em 4') and any('Genitália externa feminina.' in x for x in D['corpo'] if isinstance(x,str)),('edição perdida ao voltar',)); ok('refeita' not in q.evaluate("()=>$('lvPg').textContent"),('aviso sem motivo',))
    q.evaluate("(t)=>{__ed(__pos('^Peso adequado'),t); $('lvX').click(); $('bCA').value='15.4'; run(); $('wxGerar').click();}",t0.replace('Peso adequado','PFE')); r=q.evaluate("()=>({t:$('lvPg').textContent,c:WX.final().conc})"); ok('foi refeita' in r['t'] and 'PFE' in r['t'] and any(x.startswith('Peso adequado') and '342' not in x for x in r['c']) and not any(x.startswith('PFE') for x in r['c']),('medida mudou e a edição velha ficou',r['c']))
    # 4) entrega: só o arquivo, sem título; nome certo; botões e mensagens
    q.evaluate("()=>{__f.length=0;__o.length=0;$('lvPdf').click();}"); q.wait_for_timeout(120); q.evaluate("()=>$('lvWord').click()"); q.wait_for_timeout(120); r=q.evaluate("()=>({o:__o,n:__f.map(f=>f.name+'|'+f.type),m:$('lvMsg').textContent,p:$('lvProx').hidden})")
    ok(r['o']==['files','files'] and r['n'][0].endswith('.pdf|application/pdf') and '.docx|application/vnd' in r['n'][1] and 'Laudo Ana ' in r['n'][0],('compartilhar',r)); ok('Word gerado' in r['m'] and not r['p'],('depois de salvar',r))
    raw=[_b64.b64decode(q.evaluate("(i)=>__b(__f[i])",i)) for i in (0,1)]; P,_=pdf_txt(raw[0]); ps,_=doc_txt(raw[1]); ok(J(''.join(x[4] for x in P))==J(''.join(ps)) and 'Inserçãocentral.' in J(''.join(ps)),('arquivo ≠ tela editada',))
    for m,txt,d in (('AbortError','não foi salvo',0),('NotAllowedError','não abriu o compartilhar',1)):
        for b,NM in (('lvPdf','PDF'),('lvWord','Word')):
            q.evaluate("(a)=>{__m=a[0];__d.length=0;$(a[1]).click();}",[m,b]); q.wait_for_timeout(120); r=q.evaluate("()=>[$('lvMsg').textContent,$('lvMsg').classList.contains('err'),__d.length]"); ok(txt in r[0] and NM in r[0] and r[1] and r[2]==d,('falha do compartilhar',m,b,r))
    q.evaluate("()=>{__m='ok';$('lvPdf').click();}"); q.wait_for_timeout(120); a=q.evaluate("()=>$('lvProx').hidden"); q.evaluate("()=>{const i=__pos('Batimentos'); __ed(i,__E(i).textContent+' Mais.');}"); ok(a is False and q.evaluate("()=>!$('lvProx').hidden && $('lvMsg').textContent===''"),('editou depois de salvar: a mensagem some e "Começar novo laudo" continua à vista',a))
    for sel,ig in (('.lvE.nome',1),('.lvTr .lvL .lvE',1),('.lvL.s-g .lvE',1),('.lvL.s-t .lvE',1),('.lvL.s-c:not(.um) .lvE',0),('.lvL.s-k .lvE',0)):
        q.locator('#lvPg '+sel).first.focus(); q.keyboard.press('Enter'); r=q.evaluate("(s)=>[document.querySelector('#lvPg '+s).innerText.indexOf('\\n')<0,!document.activeElement.isContentEditable]",sel); ok(r==([True,True] if ig else [False,False]),('Enter',sel,r))
    # 5) pendências pedem segundo toque; nome e idade na própria folha; fechar com edição pede confirmação; nada guardado
    q.evaluate("(a)=>{__m='ok';__f.length=0; $('lvX').click(); $('wxX').click(); $('wxX').click(); __ex(...a); $('bWord').click(); $('wxIdade').value='250'; $('wxGerar').click();}",[20,4,'bio',BIO]); r=q.evaluate("()=>[$('lvAv').textContent,WX.lv()]"); ok(all(x in r[0] for x in ('falta o nome','250 anos','______')),('pendências',r[0])); ok(not r[1]['ed'] and not r[1]['x']['k'],('edição da paciente anterior',r[1]))
    for b in ('lvPdf','lvWord'):
        q.evaluate("(b)=>{__f.length=0;$(b).click();}",b); q.wait_for_timeout(60); a=q.evaluate("()=>[__f.length,$('lvMsg').textContent]"); q.evaluate("(b)=>$(b).click()",b); q.wait_for_timeout(100); ok(a[0]==0 and 'Toque de novo' in a[1] and q.evaluate("()=>__f.length")==1,('segundo toque',b,a))
    q.evaluate("()=>{const e=document.querySelector('.lvE.nome'); e.textContent='Zulmira Xis'; e.dispatchEvent(new Event('input',{bubbles:true})); const i=document.querySelector('.lvE.idade'); i.textContent='27 a'; i.dispatchEvent(new Event('input',{bubbles:true}));}"); r=q.evaluate("()=>[$('wxNome').value,$('wxIdade').value,$('lvAv').textContent]"); ok(r[0]=='Zulmira Xis' and r[1]=='27' and 'nome' not in r[2] and 'anos' not in r[2],('nome e idade na folha',r))
    q.evaluate("()=>{const i=__pos('^Placenta'); __ed(i,__E(i).textContent.replace('______','anterior')+' ZULMIRA-SEGREDO');}"); ok(q.evaluate("()=>$('lvAv').hidden"),('lacuna completada',)); q.wait_for_timeout(700); ok(q.evaluate("()=>{const L=Object.keys(localStorage).filter(k=>/zulmira|segredo/i.test(k+localStorage.getItem(k))); return L.join()==='dop_laudos_v1' && !/zulmira|segredo/i.test(JSON.stringify(sessionStorage));}"),('dado da paciente fora de Laudos da semana',))
    q.evaluate("()=>{$('lvX').click();$('wxX').click();}"); a=q.evaluate("()=>[$('wxOv').className,$('wxX').textContent]"); q.evaluate("()=>$('wxX').click()"); r=q.evaluate("()=>[$('wxOv').className,WX.lv().ed,$('lvPg').innerHTML,$('wxNome').value,$('wxX').textContent]"); ok(a==['teo','Fechar'] and r==['teo',{},'','','Fechar'],('fechar',a,r))
    # 6) próxima paciente
    q.evaluate("(a)=>{__ex(...a); $('bWord').click(); $('wxNome').value='B'; $('wxIdade').value='30'; WX.set('plLoc',['anterior']); $('wxGerar').click(); $('lvPdf').click();}",[20,4,'bio',BIO]); q.wait_for_timeout(120); q.evaluate("()=>$('lvProx').click()"); r=q.evaluate("()=>[$('lvOv').className,$('wxOv').className,$('bDBP').value,$('sem').value,$('wxNome').value,WX.lv().n]"); ok(r==['teo','teo','','','',0],('próxima paciente',r))
    # 7) texto difícil e várias páginas: nada some, assinatura uma vez, folhas identificadas
    LG='Descrição longa com acentuação, “aspas”, travessão — e reticências… '*9
    for nm,D in (('símbolos',{'titulo':'TÍTULO','corpo':['PFE ≥ p10 e ≤ p90; Δ −2 → ok; 5 µm; 30° ± 2; Łódź ñ € ™',{'tab':['Rótulo muito comprido que não cabe na primeira coluna:','valor também comprido demais para a segunda coluna do laudo, com quebra']}],'conc':['X'*180,'≤ 3']}),('3 páginas',{'titulo':'TÍTULO LONGO '*9,'corpo':[LG]*17,'conc':[LG[:400]]*6})):
        r=q.evaluate("async(a)=>[await __b(WX.docx(a[0],a[1])),await __b(WX.pdf(a[0],a[1]))]",[D,{'nome':'Nome '*30,'idade':'30','data':'25/12/2026'}]); P,n=pdf_txt(_b64.b64decode(r[1])); ps,_=doc_txt(_b64.b64decode(r[0])); c=[x for x in P if x[2]>=30]
        ok(sorted(J(''.join(x[4] for x in c)))==sorted(J(''.join(ps)).replace('Łódź','?ódz')),('texto difícil',nm,J(''.join(x[4] for x in c))[-150:])); ok(all(56<=x[1]<=539 for x in P) and all(39<=x[2]<=803 for x in c),('margem',nm)); ok(n==1 if nm=='símbolos' else (n>=3 and all(any(x[0]==k and 'página %d de %d'%(k+1,n) in x[4] for x in P) for k in range(n))),('páginas',nm,n))
        if n>1: u=[x for x in c if x[0]==n-1]; ok(any('DR. DIOGO' in x[4] for x in u) and any(x[4][:2] in ('1.','2.','3.','4.','5.','6.') for x in u),('assinatura sozinha na última folha',[x[4][:30] for x in u]))
    # 8) trava de digitação da FC no app
    FC="()=>({s:ST.fcf2?ST.fcf2.v:null,ind:LAUDO_INDISP,chk:$('chk').textContent,ld:$('ldT').textContent})"
    for v,e in (('150','ok'),('40','ok'),('300','ok'),('39','out'),('15','out'),('301','out'),('1500','out'),('0','imp')):
        q.evaluate("(a)=>__ex(...a)",[20,4,'mao',dict(BIO,fcf2=v)]); r=q.evaluate(FC); ok((r['s']==int(v) and not r['ind']) if e=='ok' else (r['s'] is None and r['ind'] and v+' bpm' in r['chk']),('FC no app',v,r['s'],r['ind'],r['chk'][:120]))
        if v in ('15','1500'): ok('Quis digitar 150' in r['chk'],('sugestão da FC',v,r['chk'][:160]))
        if e=='out': q.evaluate("()=>document.querySelector('[data-plc=fcf2]').click()"); r=q.evaluate(FC); ok(r['s']==int(v) and not r['ind'] and 'confirmado por você' in r['chk'],('FC confirmada',v,r['s']))
    for v,e in (('165','ok'),('15','out')):
        q.evaluate("(a)=>__ex(...a)",[8,1,'mao',{'rCCN':'1.6','fcf1':v}]); r=q.evaluate("()=>[ST.fcf1?ST.fcf1.v:null,LAUDO_INDISP,$('chk').textContent]"); ok((r[0]==165 and not r[1]) if e=='ok' else (r[0] is None and r[1] and 'Quis digitar 150' in r[2]),('FC no 1º trimestre',v,r[0],r[1],r[2][:120]))
    q.evaluate("(a)=>{__ex(...a); $('fcf1').value='15'; run();}",[20,4,'mao',dict(BIO,fcf2='150')]); ok(not q.evaluate("()=>LAUDO_INDISP"),('FC escondida do outro trimestre bloqueou',))
    # digitando: "1" e "15" não acendem aviso; sair do campo com 15 acende
    q.evaluate("(a)=>{__ex(...a); document.querySelector('.tab[data-p=\"p1\"]').click(); $('fcf2Box').style.display='';}",[20,4,'mao',BIO]); q.focus('#fcf2'); vis=[]
    for ch in '15': q.keyboard.type(ch); vis.append(q.evaluate("()=>LAUDO_INDISP"))
    q.evaluate("()=>$('fcf2').blur()"); q.wait_for_timeout(60); ok(vis==[False,False] and q.evaluate("()=>LAUDO_INDISP"),('aviso piscando ao digitar a FC',vis)); q.evaluate("()=>{$('fcf2').value='';run();}"); q.focus('#fcf2'); q.keyboard.type('15'); ok(q.evaluate("()=>{document.querySelector('.tab[data-p=\"p3\"]').click(); return LAUDO_INDISP;}"),('tocar num botão com 15 no campo',))
    # 9) FC na folha: corrigir, outro valor, confirmar
    def folha(v): q.evaluate("(a)=>{__ex(...a[0]); $('bWord').click(); $('wxNome').value='T'; $('wxIdade').value='25'; const e=document.querySelector('.wxN[data-k=fc]'); e.value=a[1]; e.dispatchEvent(new Event('input',{bubbles:true})); $('wxGerar').click();}",[[20,4,'bio',BIO],v]); return q.evaluate("()=>({lv:$('lvOv').className,f:$('wxFalta').textContent,ok:!!$('wxFcOk'),g:WX.gera()})")
    for v,s in (('15','150'),('1500','150'),('14','140'),('999',''),('29','')):
        r=folha(v); ok(r['lv']=='teo' and v+' bpm' in r['f'] and r['ok']==bool(s) and r['g'] is None,('FC na folha não travou',v,r))
        if s: q.evaluate("()=>$('wxFcOk').click()"); r=q.evaluate("()=>[$('wxFalta').innerHTML,WX.fc().v,$('fcf2').value,$('wxNome').value]"); ok(r==['',int(s),s,'T'],('Corrigir para',v,r))
        else: q.evaluate("()=>{$('wxFcN').value='132';$('wxFcDef').click();}"); ok(q.evaluate("()=>WX.fc().v")==132,('outro valor',))
        q.evaluate("()=>{$('wxX').click();}")
    folha('15'); q.evaluate("()=>{$('wxFcConf').click();$('wxGerar').click();}"); ok(q.evaluate("()=>$('lvOv').className==='teo on' && /15 bpm/.test(WX.final().corpo.join())"),('FC confirmada na folha',)); q.evaluate("()=>{$('lvX').click();$('wxX').click();}")
    ok(not er,('erro de JavaScript',er[:2])); q.close()
    grupo('67 Laudo completo na tela, edição, PDF e Word; trava da FC (R15.28)',N[0],F)

def g_r1529(pg):
    """Grupo 68 (R15.29): com a IG estimada pela biometria do próprio exame e peso calculado, a ressalva do crescimento sai uma vez na
    conclusão (laudo, cartão, "Copiar conclusão" e laudo completo) e uma vez no corpo; nunca com IG de outra origem ou sem peso; no
    gemelar, igual com qualquer feto aberto, mesmo com biometria em um feto só."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    RS='Avaliação inicial do crescimento, a confirmar em exame subsequente: a idade gestacional foi estimada pela biometria deste exame.'; RB='Idade gestacional estimada pela biometria deste exame — a avaliação de crescimento é inicial'
    J=r"""(a)=>{ $('bRst').click(); setModo('bio'); const set=(o)=>Object.keys(o).forEach(k=>{const e=$(k); if(e.type==='checkbox') e.checked=!!o[k]; else e.value=o[k];}); if(a.gem){ $('gemelar').checked=true; $('corion').value=a.gem; }
      $('sem').value=a.sem; $('dias').value=a.dias; IGSRC=a.src; run(); set(a.A); run(); if(a.gem){ trocaFeto('B'); set(a.B); run(); if(a.ab==='A') trocaFeto('A'); }
      const t=$('ldT').textContent, i=t.indexOf('CONCLUSÃO'); return {src:IGSRC,corpo:i<0?t:t.slice(0,i),conc:i<0?'':t.slice(i),card:$('ldConc').textContent,cop:textoConclusao(),wo:a.gem?[]:['obs','m2'].map(x=>{const D=WX.monta(x); return [D.conc.join(' '),D.corpo.map(c=>typeof c==='string'?c:'').join(' ')];}),pfe:!!ST.pfe}; }"""
    def BIO(g,ca=1.0): 
        v={'bDBP':-3.08+0.41*g-0.000061*g**3,'bCC':-11.48+1.56*g-0.0002548*g**3,'bCA':(-13.3+1.61*g-0.00998*g*g)*ca,'bFL':-3.91+0.427*g-0.0034*g*g}; return {k:str(round(x,1)) for k,x in v.items()}
    CASOS=[('adequado',{}),('CA pequena',{'ca':0.86}),('CA grande',{'ca':1.14}),('Doppler alterado',{'x':{'auip':'2.2','acmip':'1.0','diast':'rev'}}),('colo curto',{'x':{'eColo':'1.4'}}),('oligoâmnio',{'x':{'mbv':'1.2'}}),('achado morfológico',{'x':{'eAtr':'1.3'}}),('FC baixa',{'x':{'fcf2':'100'}})]
    for g,d in ((16,0),(20,4),(28,3),(34,1),(39,6)):
        for nm,c in CASOS:
            f=dict(BIO(g,c.get('ca',1.0)),mbv='4.5',**{k:v for k,v in c.get('x',{}).items() if k!='mbv'}); f.update({k:v for k,v in c.get('x',{}).items() if k=='mbv'})
            for src,n in (('bio',1),('mao',0),('dum',0),('usant',0)):
                if src!='bio' and nm not in ('adequado','CA pequena'): continue
                r=pg.evaluate(J,{'sem':g,'dias':d,'src':src,'A':f}); ok(r['src']==src and r['pfe'],('caso não montou',g,nm,src))
                ok(r['conc'].count(RS)==n and r['card'].count(RS)==n and r['cop'].count(RS)==n,('conclusão',g,nm,src,r['conc'][-260:])); ok(r['corpo'].count(RB)==n and RS not in r['corpo'],('corpo',g,nm,src))
                ok(all(x[0].count(RS)==n and x[1].count(RB)==n for x in r['wo']),('laudo completo',g,nm,src,[x[0][-200:] for x in r['wo']]))
                if n: ok(r['conc'].index('CONCLUSÃO')==0 and not r['conc'].startswith('CONCLUSÃO: Avaliação inicial'),('ressalva não pode abrir a conclusão',g,nm,r['conc'][:90]))
    r=pg.evaluate(J,{'sem':20,'dias':4,'src':'bio','A':{'mbv':'4.5'}}); ok(RS not in r['conc'] and RB not in r['corpo'],('sem peso',r['conc']))
    V=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=30;$('dias').value=0;IGSRC=a[0];run(); [['bDBP','7.4'],['bCC','27.4'],['bCA','25.6'],['bFL','5.6'],['mbv','5'],['dtHojeD','25'],['dtHojeM','12'],['dtHojeY','2026'],['vPeso',a[1]],['vD','27'],['vM','11'],['vY','2026']].forEach(x=>{$(x[0]).value=x[1]; if(/^(v|dt)/.test(x[0])) $(x[0]).dispatchEvent(new Event('input',{bubbles:true}));}); run(); return $('ldT').textContent; }"""
    R2='Avaliação do crescimento a confirmar em exame subsequente: a idade gestacional foi estimada pela biometria deste exame.'
    t=pg.evaluate(V,['bio','1150']); ok('Comparação com exame anterior' in t and t.count(R2)==1 and RS not in t,('com exame anterior, "inicial" contradiz',t[-330:])); t=pg.evaluate(V,['usant','1150']); ok('Comparação com exame anterior' in t and R2 not in t and RS not in t,('exame anterior como origem da IG',t[-200:])); t=pg.evaluate(V,['bio','']); ok(t.count(RS)==1 and R2 not in t,('sem exame anterior',t[-200:]))
    B=dict(BIO(28),mbv='4.5')
    for gem in ('di','mcda'):
        for nm,A,BB in (('dois',B,B),('só A',B,{'mbv':'4'}),('só B',{'mbv':'4'},B)):
            R=[pg.evaluate(J,{'sem':28,'dias':3,'src':'bio','gem':gem,'A':A,'B':BB,'ab':ab}) for ab in 'AB']; ok(all(r['conc'].count(RS)==1 and r['corpo'].count(RB)==1 for r in R),('gemelar',gem,nm,[(r['corpo'].count(RB),r['conc'].count(RS)) for r in R])); ok(R[0]['conc']==R[1]['conc'] and R[0]['corpo']==R[1]['corpo'],('gemelar depende do feto aberto',gem,nm))
        r=pg.evaluate(J,{'sem':28,'dias':3,'src':'mao','gem':gem,'A':B,'B':B,'ab':'A'}); ok(RS not in r['conc'],('gemelar com IG de outra origem',gem))
    pg.evaluate("()=>$('bRst').click()"); grupo('68 Ressalva do crescimento na conclusão quando a IG vem da biometria (R15.29)',N[0],F)

def g_r1530(pg):
    """Grupo 69 (R15.30): perda gestacional. Oráculo próprio em Python para todas as combinações de CCN × via × batimento × colo, saco × via ×
    vesícula, cavidade sem saco, óbito fetal, descolamento, saco pequeno para o embrião e FC de 7+1 a 8+0; o app, o "Copiar" e o laudo completo
    têm de dizer a mesma coisa. Nunca se fala em perda com batimento presente ou não avaliado."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    J=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.sem===undefined?'':a.sem; $('dias').value=a.sem===undefined?'':(a.dias||0); IGSRC=a.sem===undefined?null:(a.src||'dum'); if(a.sem===undefined) escolheCtx('B'); run();
      if(a.modo) setViabMode(a.modo); if(a.via) document.querySelector('.viaViabBtn[data-viab="'+a.via+'"]').click(); if(a.rel) $('lnkSacoRel').click();
      Object.keys(a.f||{}).forEach(k=>{const e=$(k); if(e.type==='checkbox'){ if(e.checked!==!!a.f[k]) e.click(); } else { e.value=a.f[k]; e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true})); }}); run();
      if(a.tit){ const b=document.querySelector('#segTit button[data-t="'+a.tit+'"]'); b&&b.click(); }
      const o={cls:ST.tri1&&ST.tri1.cls,app:$('ldT').textContent,cop:textoConclusao(),card:$('viabRes').textContent,bad:$('viabRes').classList.contains('bad'),q:document.querySelectorAll('#viabRes [data-viaq]').length,chk:$('chk').textContent,sint:$('sintRes').textContent,strip:$('estPfe').textContent,rel:$('relRes').textContent,fc:$('fcf1Res').textContent,colo:$('coloVBox').style.display!=='none',usa:$('bCCNApply').style.display!=='none'};
      if(a.w!==0){ $('bWord').click(); $('wxNome').value='T'; $('wxIdade').value='30'; o.av=$('wxFalta').textContent; if(a.viaq) document.querySelector('#wxFalta [data-viaq="'+a.viaq+'"]').click(); WX.confere(); o.N=WX.final(); o.D=o.N?WX.monta():null; o.campos=WX.campos().filter(k=>document.querySelector('#wxCampos .wxF[data-k="'+k+'"]')); if(o.D) $('lvX').click(); $('wxX').click(); o.viaFim=VIA_VIAB; } return o; }"""
    def ev(**a):
        r=pg.evaluate(J,a)
        if r.get('D'): ok(not perdeu(r['D'],r['N']),('desenho novo perdeu',a,perdeu(r['D'],r['N'])[:2]))
        return r
    wtx=lambda r:' '.join(x if isinstance(x,str) else ' '.join(x['tab']) for x in r['D']['corpo']); wco=lambda r:' '.join(r['D']['conc'])
    PROIB=('perda gestacional','óbito','abortamento','anembrionada')
    # 1) embrião
    for ccn in ('0.30','0.69','0.70','1.00','1.49','1.50','2.50','4.00','4.09','4.20','6.00','8.40'):
        mm=round(float(ccn)*10,1)
        for via in (None,'tv','ta'):
            for bcf in ('aus','pres',''):
                for colo in (('','fec','abe') if bcf=='aus' else ('',)):
                    r=ev(sem=9,via=via,f={'rCCN':ccn,'semBcf':bcf,**({'vColo':colo} if colo else {})}); k=(ccn,via,bcf,colo)
                    if bcf!='aus':
                        ok(not any(w in r['app'].lower() for w in PROIB) and not r['bad'] and not any(w in (wtx(r)+wco(r)).lower() for w in PROIB),('falou em perda sem ausência de batimento',k,r['app'][-160:])); ok(not r['colo'],('colo só com perda possível',k)); continue
                    esp='rep' if mm<7 else 'fecha' if (mm>=15 or via=='tv') else 'via' if via is None else 'tvcompl'
                    tx=r['app']; nm='óbito fetal' if mm>=41 else 'óbito embrionário'; forma='abortamento inevitável (em curso)' if colo=='abe' else 'abortamento retido'
                    if esp=='fecha':
                        ok(r['cls']=='perda' and r['bad'] and 'achado diagnóstico de perda gestacional precoce ('+nm+')' in tx and 'compatível com '+forma in tx and r['card'].count(nm[1:])>=1,('fecha',k,tx[-220:]))
                        ok(('colo uterino aberto' in tx)==(colo=='abe') and ('colo uterino fechado' in tx)==(colo=='fec'),('colo no texto',k)); ok('7 a 10 dias' not in tx,('perda fechada não pede repetição',k))
                    else:
                        ok(r['cls']=='suspeito' and not r['bad'] and 'achado diagnóstico' not in tx and 'óbito' not in tx and 'retido' not in tx,('não fecha',esp,k,tx[-220:]))
                        if colo: ok('Colo uterino '+('aberto' if colo=='abe' else 'fechado')+'.' in tx,('colo marcado some do laudo',k,tx))
                    if esp=='rep': ok('Sugere-se nova ultrassonografia em 7 a 10 dias'+(', por via transvaginal' if via=='ta' else '')+'.' in tx and 'Repetir em 7 a 10 dias' in r['card'] and r['q']==0,('repetir',k,tx[-160:]))
                    if esp=='tvcompl': ok('Sugere-se complementação por via transvaginal' in tx,('abdominal 7–14,9',k,tx[-160:]))
                    if esp=='via':
                        ok(r['q']==2 and 'via do exame' in r['chk'] and r['D'] is None and 'Qual foi a via do exame' in r['av'],('pergunta da via',k,r['av'][:80]))
                    else: ok(r['q']==0 and 'Falta a via' not in r['chk'] and r['D'] is not None,('via pedida sem precisar',k,r['av'][:80]))
                    if r['D']:
                        c=wco(r); alvo=[l for l in tx.split('\n') if 'CCN de' in l][0]; ok(c.startswith(alvo) and 'Data provável' not in c,('laudo completo ≠ app',k,c[:200])); b=wtx(r)
                        ok('Batimentos cardíacos '+('fetais' if mm>=41 else 'embrionários')+' presentes' not in b and 'Movimentos' not in b and 'movimentos observados' not in b and 'fc' not in r['campos'],('laudo de óbito com vida',k,b[:300]))
                    ok(not r['usa'] and 'redata-se' not in r['chk'],('sem batimento não redata',k))
    for q,via,esp in (('tv','tv','óbito embrionário'),('ta','ta','complementação por via transvaginal')):
        r=ev(sem=9,viaq=q,f={'rCCN':'0.9','semBcf':'aus'}); ok(r['D'] is not None and esp in wco(r) and ('ENDOVAGINAL' in r['D']['titulo'])==(q=='tv') and r['viaFim'] is None,('via pela folha',q,r['D'] and wco(r)))
    r=pg.evaluate(r"""()=>{ $('bRst').click(); $('sem').value=9;$('dias').value=0;IGSRC='dum';run(); $('rCCN').value='0.9';$('semBcf').value='aus';run(); document.querySelector('#viabRes [data-viaq=tv]').click(); const a=[VIA_VIAB,ST.tri1.cls,document.querySelector('.viaViabBtn[data-viab=tv]').className];
       VIA_VIAB=null; renderViaViab(); run(); $('bWord').click(); document.querySelector('#wxFalta [data-viaq=ta]').click(); const m=VIA_VIAB; $('wxX').click(); return a.concat([m,VIA_VIAB,ST.tri1.precisaVia||false]); }""")
    ok(r[0]=='tv' and r[1]=='perda' and 'on' in r[2] and r[3]=='ta' and r[4] is None and r[5] is True,('via tocada no resultado; e desfeita ao fechar a folha sem gerar',r))
    # 2) só o saco
    for d in ('0.50','1.00','1.59','1.60','2.00','2.49','2.50','3.50'):
        mm=round(float(d)*10,1)
        for via in (None,'tv','ta'):
            for vv in ('','ok','nv'):
                for sem in (7,None):
                    a=dict(modo='sac_only',via=via,f={'dmsg':d,'vVV':vv});
                    if sem: a['sem']=sem
                    r=ev(**a); k=(d,via,vv,sem); tx=r['app']; prazo={'':'em 11 a 14 dias','ok':'após 11 dias','nv':'após 14 dias'}[vv]
                    esp='ini' if mm<16 else 'via' if via is None else 'tvcompl' if via=='ta' else 'anemb' if mm>=25 else 'susp'
                    ok(('anembrionada' in tx)==(esp=='anemb') and ('achado diagnóstico' in tx)==(esp=='anemb') and r['bad']==(esp=='anemb'),('saco',esp,k,tx[-200:]))
                    if esp=='ini': ok('compatível com gestação inicial' in tx and 'Sugere-se nova ultrassonografia '+prazo+'.' in tx,('prazo do saco',k,tx[-160:]))
                    if esp=='susp': ok('Sugere-se nova ultrassonografia em 7 a 10 dias.' in tx,('saco 16–24',k,tx[-160:]))
                    if esp=='tvcompl': ok('complementação por via transvaginal' in tx,('saco abdominal',k,tx[-160:]))
                    ok((r['D'] is None)==(esp=='via'),('laudo do saco',esp,k,r['av'][:90]))
                    if r['D']:
                        b=wtx(r); ok('Embrião não identificado.' in b and 'CCN' not in b and 'Batimentos' not in b and 'cavidade amnióticas' not in b and 'Data provável' not in wco(r) and '______' not in wco(r),('corpo do saco',k,b[:260]))
                        ok({'':'Vesícula vitelina ______.','ok':'Vesícula vitelina com aspecto habitual.','nv':'Vesícula vitelina não visualizada.'}[vv] in b,('vesícula no laudo',k,b[:300]))
    # 3) sem saco
    for cav in ('het','vaz'):
        for prev in ('','sim','nao'):
            for colo in ('','fec','abe'):
                for sem in (8,None):
                    a=dict(modo='none',f={'vCav':cav,'vPrev':prev,'vColo':colo,**({'vEsp':'1.5','vFlu':'nao'} if cav=='het' else {})})
                    if sem: a['sem']=sem
                    r=ev(**a); k=(cav,prev,colo,sem); tx=r['app']
                    if cav=='het': ok('sugestivo de abortamento incompleto' in tx and 'espessura de 15,0 mm' in tx and 'sem fluxo ao Doppler' in tx and ('ectópica' in tx)==(prev!='sim') and 'completo.' not in tx.replace('incompleto.',''),('heterogêneo',k,tx[-260:]))
                    elif prev=='sim': ok('compatível com abortamento completo' in tx and 'ectópica' not in tx,('completo',k,tx[-200:]))
                    else: ok('gestação de localização desconhecida' in tx and 'ectópica' in tx and 'compatível com abortamento' not in tx and not r['bad'],('útero vazio sem documentação',k,tx[-260:]))
                    ok((('colo uterino' in tx.lower()) if colo else ('colo uterino' not in tx.lower())),('colo sem saco',k,tx[-200:]))
                    ok(r['D'] is not None and 'Saco gestacional não identificado.' in wtx(r) and 'gravídico' not in wtx(r) and 'Trofoblasto' not in wtx(r) and 'Vesícula' not in wtx(r) and 'Data provável' not in wco(r) and len(r['D']['conc'])==1,('laudo sem saco',k,r['D'] and wtx(r)[:300]))
    r=ev(sem=8,modo='none',f={}); ok(r['D'] is None and 'cavidade' in r['av'],('sem saco sem marcar a cavidade',r['av'])); r=ev(sem=8,modo='none',f={'vCav':'vaz','segTipo':'sacsem','segDias':'20','segViaAnt':'tv','segBcfAnt':'nao'},via='tv'); ok('critério temporal' not in r['app'],('prazo do exame anterior não se aplica sem saco',r['app'][-200:]))
    # 4) exame anterior: mesma forma e, com 15 mm ou mais, qualquer via
    B=dict(segTipo='sacsem',segDias='6',segViaAnt='tv',segBcfAnt='sim',semBcf='aus')
    r=ev(sem=9,via='tv',f=dict(B,rCCN='0.5',vColo='abe')); ok('previamente documentada' in r['app'] and '(óbito embrionário), com colo uterino aberto, compatível com abortamento inevitável' in r['app'],('exame anterior TV',r['app'][-260:]))
    r=ev(sem=9,f=dict(B,rCCN='1.8')); ok('previamente documentada' in r['app'] and 'abortamento retido' in r['app'] and 'Por via' not in r['app'] and r['bad'],('exame anterior, 18 mm, sem via',r['app'][-260:]))
    r=ev(sem=9,f=dict(B,rCCN='0.5')); ok(r['cls']=='suspeito',('exame anterior, 5 mm, sem via',r['cls']))
    r=ev(sem=7,modo='sac_only',via='tv',f=dict(segTipo='sacsem',segDias='14',segViaAnt='tv',segBcfAnt='nao',dmsg='1.2')); ok('critério temporal para perda gestacional precoce, compatível com abortamento retido' in r['app'],('prazo de 14 dias',r['app'][-200:]))
    # 5) saco pequeno para o embrião e FC de 7+1 a 8+0
    for sac,ccn,peq in (('1.7','1.3',1),('1.79','1.3',1),('1.80','1.3',0),('2.6','1.3',0)):
        for via in (None,'tv','ta'):
            r=ev(sem=7,dias=4,src='ccn',rel=1,via=via,f={'rCCN':ccn,'semBcf':'pres','dmsg':sac}); q='Saco gestacional pequeno em relação ao embrião'; ok((q in r['app'])==bool(peq) and (q[1:] in r['cop'])==bool(peq) and ('perda' in r['cop'])==bool(peq) and (sum(q in x for x in r['D']['conc'])==peq) and 'Data provável' in wco(r),('saco pequeno',sac,via,r['cop'][:200]))
            if peq: ok('sem critério diagnóstico. Sugere-se nova ultrassonografia em 7 a 10 dias'+(', por via transvaginal' if via=='ta' else '')+'.' in r['cop'] and not r['bad'],('saco pequeno pede repetição',sac,via,r['cop']))
    for s_,d_,v,grave in ((7,0,'109',None),(7,1,'109',1),(7,1,'110',0),(8,0,'109',1),(8,1,'109',0),(7,4,'80',1)):
        r=ev(sem=s_,dias=d_,src='mao',f={'rCCN':'1.3','semBcf':'pres','fcf1':v}); t='abaixo de 110 bpm, faixa associada a pior prognóstico nesta idade gestacional'
        if grave is not None: ok((t in r['cop'])==bool(grave) and ('Abaixo de 110 bpm: pior prognóstico nesta idade' in r['fc'])==bool(grave) and (t in wco(r))==bool(grave),('FC 7+1 a 8+0',s_,d_,v,r['cop'][:200]))
        ok('achado diagnóstico' not in r['app'] and r['cls']=='evolucao',('FC lenta não fecha perda',s_,d_,v))
    # 6) descolamento
    D='Área de descolamento ovular (hematoma subcoriônico)'
    for tit in (None,'morfo'):
        r=ev(sem=12,dias=2,src='ccn',tit=tit,f={'rCCN':'6.0','semBcf':'pres','rTN':'0.15','vDesc':'pres','vDa':'0.8','vDb':'2.1','vDloc':'posterior','vDpro':'p'}); e=D+' medindo 2,1 x 0,8 cm, de localização posterior, com tamanho estimado em menos de 10% do saco gestacional.'
        ok(r['app'].count(e[1:])==2 and e in r['cop'] and r['D']['corpo'].count(e)==1 and r['D']['conc'].count(e+' Sugere-se controle ultrassonográfico em 2 a 4 semanas.')==1 and 'sem área de descolamento' not in wtx(r),('descolamento medido',tit,r['cop'][-260:],wco(r)[:200]))
    r=ev(sem=8,src='ccn',f={'rCCN':'1.7','semBcf':'pres','vDesc':'aus'}); ok('Sem área de descolamento identificável.' in r['app'] and 'descolamento' not in r['cop'] and wtx(r).count('área de descolamento')==1,('descolamento ausente',wtx(r)))
    r=ev(sem=8,src='ccn',f={'rCCN':'1.7','semBcf':'pres'}); ok('descolamento' not in r['app'] and 'sem área de descolamento identificável' in wtx(r),('descolamento não informado',r['app']))
    r=ev(sem=9,via='tv',f={'rCCN':'0.9','semBcf':'aus','vDesc':'pres','vDloc':'oi'}); ok(D+', junto ao orifício interno do colo.' in r['app'] and r['D']['conc'][1]==D+', junto ao orifício interno do colo.',('descolamento com perda',r['D']['conc']))
    ok(pg.evaluate("()=>{ $('bUnMm')&&0; $('bRst').click(); return ['vDesc','vDloc','vDpro','vCav','vFlu','vPrev','vColo','vVV','vDa','vDb','vEsp'].every(i=>$(i).value==='') && !$('obito').checked && VIAB_MODE==='embryo'; }"),('Nova paciente limpa os campos novos',))
    # 7) óbito fetal
    BIO={'bDBP':'5.9','bCC':'22','bCA':'19','bFL':'4.3','mbv':'5'}
    for sem,x in ((16,{}),(19,{}),(20,{}),(24,{'auip':'1.9','diast':'rev','acmip':'1.0','utD':'1.8','utE':'1.7'}),(24,{'eAtr':'1.3','plOI':'0'}),(37,{'cAb':True})):
        for tit in (None,'morfo'):
            r=ev(sem=sem,dias=3,tit=tit,f=dict(BIO,obito=True,**x)); k=(sem,tuple(x),tit); tx=r['app']; c=r['cop']
            ok('óbito fetal (sem atividade cardíaca detectável)' in c.lower() and ('abortamento retido' in c)==(sem<20) and 'Biometria correspondente a' in c,('óbito fetal',k,c[:200]))
            ok(not re.search(r'percentil|< ?p\d|\bp\d+\b|Doppler|Artéria|restrição|crescimento|cerebroplacent',tx),('óbito com leitura de feto vivo',k,tx[-420:])); ok('Óbito fetal' in r['sint'] and 'óbito fetal' in r['strip'],('cartões do óbito',k,r['sint'][:80],r['strip']))
            b=wtx(r)+' '+wco(r); ok(r['D']['titulo']=='ULTRASSONOGRAFIA OBSTÉTRICA' and 'Não se identificam batimentos cardíacos nem movimentos fetais.' in b and not re.search(r'percentil|DOPPLER|Batimentos cardíacos fetais presentes|Movimentos fetais presentes|Data provável|sem alterações|Não se observam alterações',b) and not {'fc','rit','mov'}&set(r['campos']),('laudo completo do óbito',k,b[:500]))
            ok(('Doppler fetal' in r['chk'])==('auip' in x) or 'Doppler fetal ficam fora' in r['chk'],('contradição com Doppler',k,r['chk'][:200]))
            if 'plOI' in x: ok('lacenta prévia' in c and 'ventriculomegalia' in c,('achados mantidos no óbito',c))
            if 'cAb' in x: ok(r['D']['conc'][0].startswith('Colo uterino aberto'),('colo aberto primeiro',r['D']['conc'][:2]))
    r=pg.evaluate(r"""()=>{ $('bRst').click(); setModo('bio'); $('sem').value=24;$('dias').value=0;IGSRC='dum';run(); $('lnkFcf2').click(); $('obito').click(); const a=obitoFet(); $('fcf2').value='140'; $('fcf2').dispatchEvent(new Event('input',{bubbles:true})); const b=[obitoFet(),$('obito').checked]; $('obito').click(); const c=[obitoFet(),$('fcf2').value]; $('gemelar').click(); const d=[obitoFet(),/gemelar/.test($('chk').textContent)]; $('bRst').click(); return [a,b,c,d,$('obito').checked,document.body.classList.contains('obito')]; }""")
    ok(r==[True,[False,False],[True,''],[False,True],False,False],('FC e óbito se excluem; gemelar avisa; Nova paciente limpa',r))
    # 8) chave em mm: o mesmo texto; 9) nenhuma função do app declarada duas vezes (na montagem da R15.30 um nome repetido apagou as frases do colo)
    e=ev(sem=8,src='ccn',f={'rCCN':'1.7','semBcf':'pres','vDesc':'pres','vDa':'2.1','vDb':'0.8'},w=0)['app']; pg.evaluate("()=>setUnidade('mm')"); m=ev(sem=8,src='ccn',f={'rCCN':'17','semBcf':'pres','vDesc':'pres','vDa':'21','vDb':'8'},w=0)['app']; m2=ev(sem=8,modo='none',f={'vCav':'het','vEsp':'15'},w=0)['app']; pg.evaluate("()=>setUnidade('cm')"); ok(e==m and '2,1 x 0,8 cm' in e and 'espessura de 15,0 mm' in m2,('chave em mm',e[-140:],m[-140:],m2[-200:]))
    for x in ('0','-1'):
        r=ev(sem=8,src='ccn',f={'rCCN':'1.7','semBcf':'pres','vDesc':'pres','vDa':x,'vDb':'0.8'},w=0); ok('medindo 0,8 cm' in r['app'] and 'Descolamento' in r['chk'],('medida impossível do descolamento',x,r['app'][-120:],r['chk'][:80]))
    r=pg.evaluate(r"""()=>{ const o=[]; [...document.scripts].forEach(s=>{ const c={}; (s.textContent.match(/^function \w+(?=\()/gm)||[]).forEach(f=>{c[f]=(c[f]||0)+1; if(c[f]===2) o.push(f);}); }); return o; }"""); ok(r==[],('função declarada duas vezes',r))
    pg.evaluate("()=>$('bRst').click()"); grupo('69 Perda gestacional, óbito, sem saco, descolamento e saco × embrião (R15.30)',N[0],F)

def g_r1530b(pg0):
    """Grupo 70 (R15.30): Laudos da semana. O texto conferido fica 7 dias neste aparelho: grava sozinho, reabre igual, edita, gera arquivo com a data
    original, some no prazo, apaga com dois toques; armazenamento corrompido ou cheio não derruba o app; abrir um laudo não mexe na calculadora."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300)
    q.evaluate(r"""()=>{ window.__le=()=>JSON.parse(localStorage.getItem('dop_laudos_v1')||'[]'); window.__abre=(sem,f,nome,idade)=>{ $('bRst').click(); setModo('bio'); $('sem').value=sem; $('dias').value=0; IGSRC='mao'; run(); Object.keys(f).forEach(k=>$(k).value=f[k]); run(); $('bWord').click(); $('wxNome').value=nome; $('wxIdade').value=idade; WX.set&&WX.campos().indexOf('plLoc')>=0&&WX.set('plLoc',['anterior']); $('wxGerar').click(); };
       window.__edita=(i,t)=>{ const e=document.querySelectorAll('#lvPg .lvL.s-c .lvE')[i-1]; e.focus(); e.textContent=t; e.dispatchEvent(new Event('input',{bubbles:true})); }; }""")
    BIO={'bDBP':'5.9','bCC':'22','bCA':'19','bFL':'4.3','mbv':'5'}; ab=lambda sem,f,n,i: q.evaluate("(a)=>__abre(...a)",[sem,f,n,i]); le=lambda: q.evaluate("()=>__le()")
    ok(q.evaluate("()=>localStorage.length")==0 and q.evaluate("()=>$('lsN').hidden"),('começa vazio',))
    q.evaluate("()=>$('bLaudos').click()"); ok('Nenhum laudo guardado' in q.inner_text('#lsLista') and not q.is_visible('#lsTudo') and not q.is_visible('#lsTopo'),('lista vazia',)); q.evaluate("()=>$('lsX').click()")
    # 1) grava ao gerar, igual à tela
    ab(24,BIO,'Maria da Silva','28'); a=le(); fin=q.evaluate("()=>WX.final()")
    p1=lambda x: [c for c in x['N']['corpo'] if isinstance(c,str)]
    ok(len(a)==1 and a[0]['N']==fin and a[0]['D']==q.evaluate("()=>WX.plano(WX.final())") and a[0]['pac']['nome']=='Maria da Silva' and a[0]['pac']['idade']=='28' and re.match(r'\d\d/\d\d/\d{4}$',a[0]['pac']['data']) and a[0]['ent'] is None and 'Laudos da semana' in q.inner_text('#lvDica'),('gravou ao gerar',a and a[0]['pac']))
    id0,t0=a[0]['id'],a[0]['t']; q.evaluate("()=>__edita(1,'Texto que eu mesmo escrevi.')"); ok('escrevi' not in json.dumps(le()),('grava com pausa, não a cada tecla',)); q.wait_for_timeout(750); a=le(); ok(p1(a[0])[0]=='Texto que eu mesmo escrevi.' and 'Texto que eu mesmo escrevi.' in a[0]['D']['corpo'] and a[0]['t']==t0 and a[0]['m']>=t0,('edição guardada sozinha',a[0]['D']['corpo'][:4]))
    q.evaluate("()=>{__edita(1,'Outra versão.'); $('lvX').click();}"); ok(p1(le()[0])[0]=='Outra versão.',('Voltar guarda na hora',)); q.evaluate("()=>$('wxGerar').click()"); ok(len(le())==1 and le()[0]['id']==id0,('gerar de novo na mesma folha não duplica',len(le())))
    q.evaluate("()=>{__edita(1,'Antes de sair do app.'); window.dispatchEvent(new Event('pagehide'));}"); ok(p1(le()[0])[0]=='Antes de sair do app.',('sair do app guarda na hora',))
    q.evaluate("()=>$('lvPdf').click()"); q.wait_for_timeout(250); q.evaluate("()=>{ if(!/gerado/.test($('lvMsg').textContent)) $('lvPdf').click(); }"); q.wait_for_timeout(250); a=le(); ok(a[0]['ent']=='pdf' and a[0]['em']>=a[0]['m'] and 'Laudos da semana por 7 dias' in q.inner_text('#lvMsg'),('PDF marcado no laudo',a[0]['ent'],q.inner_text('#lvMsg')))
    # fechar: a edição está guardada, não pergunta "Perder a edição?"
    q.evaluate("()=>{__edita(1,'Editado depois do PDF.'); $('lvX').click(); $('wxX').click();}"); ok(q.evaluate("()=>$('wxOv').className")=='teo' and p1(le()[0])[0]=='Editado depois do PDF.',('fechar com edição guardada',q.evaluate("()=>$('wxX').textContent")))
    q.wait_for_timeout(4200)   # o link do arquivo baixado sai da página depois de 4 s
    ok(q.evaluate("()=>document.documentElement.innerHTML.indexOf('Maria da Silva')<0 && $('wxNome').value===''"),('nome não fica na página com tudo fechado',))
    ab(24,BIO,'Maria da Silva','28'); ok(len(le())==2,('abrir a folha de novo cria outro laudo, não apaga o editado',len(le()))); q.evaluate("()=>{$('lvX').click();$('wxX').click();}")
    ab(8,{'rCCN':'1.7','semBcf':'pres','fcf1':'168'},'<b>Ana</b> <img src=x onerror=window.__x=1>','31'); q.evaluate("()=>{$('lvX').click();$('wxX').click();$('bRst').click();}"); ok(len(le())==3 and q.inner_text('#lsN')=='3',('Nova paciente mantém os laudos; contador',q.inner_text('#lsN')))
    # 2) lista
    q.evaluate("()=>$('bLaudos').click()"); t=q.inner_text('#lsLista'); ok(t.count('Maria da Silva')==2 and '<b>Ana</b>' in t and q.evaluate("()=>!window.__x && !document.querySelector('#lsLista img')") and '28 anos' in t and 'Hoje' in t and 'some em 7 dias' in t and 'Editado depois do último PDF' in t and 'Ainda sem PDF ou Word' in t and 'Obstétrica inicial' in t,('lista',t[:400]))
    q.evaluate("()=>$('lsIni').click()"); t=q.inner_text('#lsLista'); ok('Maria' not in t and 'M. S.' in t and '28 anos' not in t and q.inner_text('#lsIni')=='Mostrar nomes',('só iniciais',t[:200])); q.evaluate("()=>{$('lsX').click();$('bLaudos').click();}"); ok('M. S.' in q.inner_text('#lsLista'),('iniciais lembradas',)); q.evaluate("()=>$('lsIni').click()"); ok('Maria da Silva' in q.inner_text('#lsLista'),('volta ao nome',))
    ok(q.evaluate("()=>[['Maria da Silva','M. S.'],['  joão  DOS santos e Souza ','J. S. S.'],['',''],['Élida','É.']].every(x=>WX.ls.ini(x[0])===x[1])"),('iniciais',))
    # 3) reabre igual, sem mexer na calculadora
    q.evaluate("()=>{ $('lsX').click(); $('sem').value=30; $('dias').value=2; IGSRC='mao'; run(); $('bDBP').value='7.5'; run(); $('dtHoje').value='2030-01-01'; }"); antes=q.evaluate("()=>JSON.stringify([$('ldT').textContent,$('sem').value,$('bDBP').value,CTX,IGSRC])")
    rec=[x for x in le() if x['id']==id0][0]; q.evaluate("(id)=>{ $('bLaudos').click(); document.querySelector('.lsIt[data-id=\"'+id+'\"] .lsAb').click(); }",id0)
    ok(q.evaluate("()=>WX.final()")==rec['N'] and q.inner_text('#lvTit')=='Laudo guardado' and q.evaluate("()=>document.querySelector('#lvPg .lvP .nome').textContent")=='Maria da Silva' and rec['pac']['data'] in q.inner_text('#lvPg') and '2030' not in q.inner_text('#lvPg'),('reabre igual e com a data original',q.inner_text('#lvPg')[:120]))
    d1=q.evaluate("()=>{const b=WX.docx(WX.final(),{nome:'Maria da Silva',idade:'28',data:'x'}); return b.size;}"); ok(d1>5000,('Word do guardado',d1))
    q.evaluate("()=>{ __edita(2,'Linha nova no guardado 99,9 cm.'); $('lvWord').click(); }"); q.wait_for_timeout(250); q.evaluate("()=>{ if(!/gerado/.test($('lvMsg').textContent)) $('lvWord').click(); }"); q.wait_for_timeout(250)
    x=[y for y in le() if y['id']==id0][0]; ok(x['t']==t0 and any(isinstance(c,dict) and c.get('lin',['',''])[1]=='Linha nova no guardado 99,9 cm.' for c in x['N']['corpo']) and x['ent']=='docx' and x['pac']==rec['pac'] and not q.is_visible('#lvProx') and len(le())==3,('edita e gera do guardado',x['ent'],x['pac'],len(le())))
    q.evaluate("()=>$('lvX').click()"); ok(q.evaluate("()=>$('lsOv').className==='teo on' && $('lvOv').className==='teo' && $('wxNome').value==='' && $('wxIdade').value===''"),('Voltar cai na lista',)); q.evaluate("()=>$('lsX').click()"); ok(q.evaluate("()=>JSON.stringify([$('ldT').textContent,$('sem').value,$('bDBP').value,CTX,IGSRC])")==antes,('a calculadora mudou ao abrir um guardado',))
    ok(q.evaluate("()=>{ $('bWord').click(); const r=WX.ls.id()===null && $('wxNome').value===''; $('wxX').click(); return r; }"),('folha nova não herda o guardado',))
    # 4) prazo
    H=3600000; q.evaluate("(H)=>{ const a=__le(), n=Date.now(); a[0].t=n-7*24*H+60000; a[1].t=n-7*24*H-1000; a[2].t=n-6*24*H; localStorage.setItem('dop_laudos_v1',JSON.stringify(a)); }",H); ids=[x['id'] for x in le()]; q.reload(); q.wait_for_timeout(300)
    b=[x['id'] for x in json.loads(q.evaluate("()=>localStorage.getItem('dop_laudos_v1')||'[]'"))]; ok(b==[ids[0],ids[2]] and q.inner_text('#lsN')=='2',('some com 7 dias ao abrir o app; os outros ficam depois de recarregar',b,ids))
    q.evaluate("()=>$('bLaudos').click()"); ok('some hoje ou amanhã' in q.inner_text('#lsLista'),('prazo na lista',q.inner_text('#lsLista')[:200])); q.evaluate("(H)=>{ const a=JSON.parse(localStorage.getItem('dop_laudos_v1')); a[0].t-=H; localStorage.setItem('dop_laudos_v1',JSON.stringify(a)); $('lsX').click(); $('bLaudos').click(); }",H); ok(q.locator('.lsIt').count()==1,('some ao abrir a lista',))
    # 5) apagar: um toque não apaga
    q.click('.lsDel'); ok(q.locator('.lsIt').count()==1 and q.inner_text('.lsDel')=='Apagar mesmo?',('um toque só avisa',)); q.click('.lsDel'); ok(q.locator('.lsIt').count()==0 and q.evaluate("()=>localStorage.getItem('dop_laudos_v1')")is None and q.evaluate("()=>$('lsN').hidden"),('dois toques apagam',))
    q.evaluate(r"""()=>{ const n=Date.now(); localStorage.setItem('dop_laudos_v1',JSON.stringify(Array.from({length:40},(_,i)=>({id:'k'+i,t:n-i*36e5,m:n-i*36e5,tipo:'Obstétrica 2º/3º trimestre',ent:null,em:0,D:{titulo:'T',corpo:['c',{tab:['CC:','20 cm']}],conc:['k']},pac:{nome:'Paciente '+i,idade:'30',data:'25/12/2026'}})))); $('lsX').click(); $('bLaudos').click(); }""")
    ok(q.locator('.lsIt').count()==40 and q.is_visible('#lsBusca'),('40 laudos',q.locator('.lsIt').count())); q.fill('#lsBusca','ente 3'); ok(q.locator('.lsIt').count()==11,('busca',q.locator('.lsIt').count())); q.fill('#lsBusca','zzz'); ok('Nenhum nome' in q.inner_text('#lsLista'),('busca sem resultado',)); q.fill('#lsBusca','')
    q.click('#lsTudo'); ok(q.locator('.lsIt').count()==40,('Apagar tudo com um toque',)); q.wait_for_timeout(3700); ok(q.inner_text('#lsTudo')=='Apagar tudo',('desarma sozinho',)); q.click('#lsTudo'); q.click('#lsTudo'); ok(q.locator('.lsIt').count()==0,('Apagar tudo',)); q.evaluate("()=>$('lsX').click()")
    # 6) corrompido ou cheio
    for lixo in ('{','null','5','[1,null,{"id":"a"}]','[{"id":"a","t":1e15,"D":{"titulo":"x","corpo":[3],"conc":[]},"pac":{}}]','[{"id":"a","t":"x"}]'):
        q.evaluate("(x)=>{ localStorage.setItem('dop_laudos_v1',x); $('bLaudos').click(); }",lixo); ok('Nenhum laudo' in q.inner_text('#lsLista'),('armazenamento corrompido',lixo)); q.evaluate("()=>$('lsX').click()")
    q.evaluate(r"""()=>{ localStorage.clear(); window.__le=()=>JSON.parse(localStorage.getItem('dop_laudos_v1')||'[]'); window.__set=Storage.prototype.setItem; Storage.prototype.setItem=function(){ throw new DOMException('cheio','QuotaExceededError'); };
       $('bRst').click(); setModo('bio'); $('sem').value=24; $('dias').value=0; IGSRC='mao'; run(); $('mbv').value='5'; run(); $('bWord').click(); $('wxNome').value='Joana'; $('wxIdade').value='30'; $('wxGerar').click(); const e=document.querySelectorAll('#lvPg .lvL.s-c .lvE')[0]; e.textContent='Editei'; e.dispatchEvent(new Event('input',{bubbles:true})); }"""); q.wait_for_timeout(650)
    ok('Não consegui guardar' in q.inner_text('#lvDica') and q.evaluate("()=>$('lvOv').className")=='teo on',('memória cheia avisa',q.inner_text('#lvDica'))); q.evaluate("()=>{$('lvX').click();$('wxX').click();}"); ok(q.inner_text('#wxX')=='Perder a edição?' and q.evaluate("()=>$('wxOv').className")=='teo on',('sem guardar, fechar pergunta',q.inner_text('#wxX'))); q.evaluate("()=>{$('wxX').click(); Storage.prototype.setItem=window.__set;}"); ok(q.evaluate("()=>$('wxOv').className")=='teo',('segundo toque fecha',))
    # 7) botões do topo com 44 px
    ok(q.evaluate(r"""()=>['wxOv','lvOv','lsOv','refOv'].every(i=>{ const o=$(i), c=o.className; o.className='teo on'; const r=o.querySelector('.teo-x').getBoundingClientRect(); o.className=c; return r.height>=44 && r.width>=80 && r.right<=440; })"""),('Voltar/Fechar com área de toque',))
    ok(q.evaluate("()=>Object.keys(localStorage).every(k=>/^dop_laudos_/.test(k)) && sessionStorage.length===0"),('outra chave no aparelho',q.evaluate("()=>Object.keys(localStorage)"))); ok(not er,('erro de JavaScript',er[:3])); q.close()
    grupo('70 Laudos da semana: guarda, reabre, prazo, apagar, falhas (R15.30)',N[0],F)

def g_r1531(pg):
    """Grupo 71 (R15.31): descolamento sugere controle em 2 a 4 semanas, uma única vez e só na conclusão; nunca junto de outro prazo (perda, suspeita,
    saco sem embrião, FC lenta, saco pequeno). App, "Copiar", cartão e laudo completo dizem o mesmo, com o descolamento medido no app ou escrito na folha."""
    F=[]; N=[0]; S='Sugere-se controle ultrassonográfico em 2 a 4 semanas.'
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    J=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.sem; $('dias').value=a.dias||0; IGSRC=a.src||'ccn'; run(); if(a.modo) setViabMode(a.modo); if(a.via) document.querySelector('.viaViabBtn[data-viab="'+a.via+'"]').click(); if(a.rel) $('lnkSacoRel').click();
      Object.keys(a.f).forEach(k=>{const e=$(k); e.value=a.f[k]; e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true}));}); run(); if(a.tit) document.querySelector('#segTit button[data-t="'+a.tit+'"]').click();
      const t=$('ldT').textContent, i=t.indexOf('CONCLUSÃO'), o={app:t,corpo:i<0?t:t.slice(0,i),cop:textoConclusao(),card:$('descRes').textContent}; $('bWord').click(); $('wxNome').value='T'; $('wxIdade').value='30'; if(a.w!==undefined) WX.set('desc','alt',a.w); WX.confere(); o.N=WX.final(); o.D=o.N?WX.monta():null; if(o.D) $('lvX').click(); $('wxX').click(); return o; }"""
    def ev(**a):
        r=pg.evaluate(J,a)
        if r.get('D'): ok(not perdeu(r['D'],r['N']) and ((S[13:-1] in r['N']['sug'])==(S in ' '.join(r['D']['conc']))) and S not in ' '.join(r['N']['conc']),('desenho novo: sugestão',a,r['N']['sug'],perdeu(r['D'],r['N'])[:2]))
        return r
    D={'vDesc':'pres','vDa':'2.1','vDb':'0.8'}; V={'rCCN':'1.7','semBcf':'pres'}
    def bate(nm,r,sim):
        T=(r['app'],r['cop'],' '.join(r['D']['conc'])); cp=' '.join(x if isinstance(x,str) else ' '.join(x['tab']) for x in r['D']['corpo'])
        ok(all(x.count(S)==(1 if sim else 0) for x in T) and S not in r['corpo'] and S not in cp,('sugestão do descolamento',nm,sim,[x.count(S) for x in T],T[2][:400]))
        ok(('com controle em 2 a 4 semanas' in r['card'])==(sim and 'vDesc' in nm),('cartão',nm,r['card'][:120])) if 'vDesc' in nm else None
        ok(sum(bool(re.search(p,T[2])) for p in ('em 2 a 4 semanas','em 7 a 10 dias','11 a 14 dias|após 1[14] dias'))<=1,('dois prazos no mesmo laudo',nm,T[2][:400]))
    for tit in (None,'morfo'):
        for via in (None,'tv','ta'): bate('vDesc vivo %s %s'%(tit,via),ev(sem=8 if not tit else 12,tit=tit,via=via,f=dict(V,**D,**({'rCCN':'6.0','rTN':'0.15'} if tit else {}))),True)
    r=ev(sem=8,f=dict(V,vDesc='pres')); bate('vDesc sem medida',r,True); r=ev(sem=8,f=dict(V,**dict(D,vDpro='g',vDloc='oi'),fcf1='168')); bate('vDesc grande',r,True)
    ok('Área de descolamento ovular (hematoma subcoriônico) medindo 2,1 x 0,8 cm, junto ao orifício interno do colo, com tamanho estimado em mais de 50% do saco gestacional. '+S in r['D']['conc'],('frase inteira em um item só',r['D']['conc']))
    bate('vDesc batimento não avaliado',ev(sem=8,f=dict(D,rCCN='1.7')),True); bate('vDesc ausente',ev(sem=8,f=dict(V,vDesc='aus')),False); bate('sem descolamento',ev(sem=8,f=V),False)
    for nm,a in (('vDesc perda TV',dict(sem=9,via='tv',f={'rCCN':'0.9','semBcf':'aus'})),('vDesc perda 18 mm',dict(sem=9,f={'rCCN':'1.8','semBcf':'aus'})),('vDesc CCN 5 sem batimento',dict(sem=9,f={'rCCN':'0.5','semBcf':'aus'})),('vDesc CCN 9 abdominal',dict(sem=9,via='ta',f={'rCCN':'0.9','semBcf':'aus'})),
                 ('vDesc saco 10',dict(sem=6,modo='sac_only',f={'dmsg':'1.0','vVV':'ok'})),('vDesc saco 20 TV',dict(sem=7,modo='sac_only',via='tv',f={'dmsg':'2.0','vVV':'nv'})),('vDesc saco 27 TV',dict(sem=8,modo='sac_only',via='tv',f={'dmsg':'2.7','vVV':'nv'})),
                 ('vDesc FC 100',dict(sem=7,dias=4,src='mao',f={'rCCN':'1.3','semBcf':'pres','fcf1':'100'})),('vDesc saco pequeno',dict(sem=7,dias=4,rel=1,f={'rCCN':'1.3','semBcf':'pres','dmsg':'1.6'})),('vDesc óbito fetal 12 sem',dict(sem=12,tit='morfo',f={'rCCN':'5.5','semBcf':'aus','rTN':'0.15'}))):
        a['f']=dict(a['f'],**D); r=ev(**a); bate(nm,r,False); ok('descolamento ovular (hematoma subcoriônico) medindo 2,1 x 0,8 cm' in r['app'],('descolamento some',nm,r['app'][-200:]))
    # escrito na folha do laudo completo
    for tx,sim in (('hematoma de 2 cm na borda do saco',True),('',True),('hematoma de 2 cm; controle em 1 semana',False),('Hematoma. Repetir em 15 dias',False)):
        r=ev(sem=8,f=V,w=tx); c=' '.join(r['D']['conc']); ok(c.count(S)==(1 if sim else 0) and not any(S in x for x in r['D']['corpo'] if isinstance(x,str)),('descolamento escrito na folha',tx,c[:300]))
    r=ev(sem=9,via='tv',f={'rCCN':'0.9','semBcf':'aus'},w='hematoma de 2 cm'); ok(S not in ' '.join(r['D']['conc']),('folha com perda',r['D']['conc']))
    pg.evaluate("()=>$('bRst').click()"); grupo('71 Descolamento sugere controle em 2 a 4 semanas (R15.31)',N[0],F)

_JL=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.sem;$('dias').value=a.dias||0;IGSRC=a.src||'usant';run(); if(a.modo&&CTX==='B') setViabMode(a.modo); if(a.via&&CTX==='B') document.querySelector('.viaViabBtn[data-viab="'+a.via+'"]').click();
  Object.keys(a.f).forEach(k=>{const e=$(k); if(!e) return; if(e.type==='checkbox') e.checked=true; else e.value=a.f[k];}); if(a.ut) document.querySelector('.viaUtBtn[data-via="'+a.ut+'"]').click(); if(a.dir) setModo('dir'); run(); if(a.tit){const b=document.querySelector('#segTit button[data-t="'+a.tit+'"]'); b&&b.click();}
  $('bWord').click(); $('wxNome').value='Ana Conceição'; $('wxIdade').value='31'; Object.keys(a.w||{}).forEach(k=>{ if(WX.campos().indexOf(k)>=0){ const v=a.w[k]; if(v&&v.alt) WX.set(k,'alt',v.alt); else WX.set(k,v); } }); $('wxGerar').click(); if(!WX.lv().n){ $('wxX').click(); return null; }
  const N=WX.final(), pac={nome:'Ana Conceição',idade:'31',data:'25/12/2026'}, o={N:N,cru:WX.monta(),tipo:WX.tipo(),pg:WX.paginas(N,pac),prev:$('wxPrev').innerText,app:$('ldConc').textContent,ob:obitoFet(),anom:$('anom').checked,
    q:ST.pfe?ST.pfe.q:null,ca:ST.ca?{p:!!(ST.ca.flag==='baixo3'||ST.ca.flag==='baixo10'),g:!!ST.ca.acima90}:null,au:ST.au&&ST.au.flag,acm:ST.acm&&ST.acm.flag,dvip:ST.dvip&&ST.dvip.flag,ut:ST.ut&&ST.ut.flag,cpr:ST.cpr&&ST.cpr.flag,di:diastValor(),dv:$('dv').value,lf:WX.lf().length,urg:coloUrg(),
    t:[].map.call(document.querySelectorAll('#lvPg .lvL .lvE'),e=>e.textContent), h:[].filter.call(document.querySelectorAll('#lvPg .lvL,#lvPg .lvH:not([hidden]),#lvPg .lvTh,#lvPg .lvTr,#lvPg .lvCx'),e=>e.offsetHeight<8).length, sec:[].map.call(document.querySelectorAll('#lvPg .lvH:not([hidden])'),e=>e.textContent), larg:$('lvBd').scrollWidth-$('lvBd').clientWidth};
  $('lvX').click(); $('wxX').click(); if($('wxOv').className!=='teo') $('wxX').click(); return o; }"""
_JB="async(a)=>{ const f=async b=>{const u=new Uint8Array(await b.arrayBuffer()); let s=''; for(let i=0;i<u.length;i++) s+=String.fromCharCode(u[i]); return btoa(s);}; return [await f(WX.docx(a[0],a[1])),await f(WX.pdf(a[0],a[1]))]; }"
def _aleat(rnd,i):
    """exame aleatório com os campos que mudam o laudo (oráculo não depende do app)"""
    U=lambda a,b,c=1:('%.'+str(c)+'f')%rnd.uniform(a,b); g=rnd.choice([rnd.randint(6,13),rnd.randint(14,41),rnd.randint(18,38),rnd.randint(20,34)]); s=g/40.; f={}; d=rnd.choice([.12,.3,.55]); X=lambda p: rnd.random()<p
    if g<14:
        f.update(rCCN=U(.4,1.2 if g<8 else 8.2,1)); 
        for k,v in (('semBcf',['pres','aus','']),('rON',['pres','aus']),('rDV',['pos','aus','rev']),('vDesc',['pres','aus']),('vColo',['fec','abe']),('vDloc',['posterior','oi']),('vDpro',['p','g'])):
            if X(d): f[k]=rnd.choice(v)
        for k,a,b,c in (('rTN',.08,.4,2),('fcf1',95,185,0),('rDVIP',.6,1.6,2),('rTR',20,80,0),('vDa',.5,3,1),('rUtD',.8,3,2),('rUtE',.8,3,2),('eBex',.3,2,1)):
            if X(d): f[k]=U(a,b,c)
    else:
        for k,a,b in (('bDBP',9.6*s-.5,9.6*s+.4),('bCC',34*s-3,34*s+2),('bCA',34*s-5,34*s+3),('bFL',7.4*s-.8,7.4*s+.3)):
            if X(.93): f[k]=U(a,b)
        for k,a,b,c in (('mbv',1,10,1),('ila',3,28,1),('auip',.6,2.1,2),('acmip',.9,2.8,2),('psv',20,90,1),('utD',.4,2.3,2),('utE',.4,2.3,2),('dvip',.3,1.4,2),('fcf2',95,185,0),('eAtr',.5,1.6,1),('eCer',1.5,5,1),('eCis',.2,1.2,1),('ePrg',.2,.8,1),('eColo',.9,4.5,1),('ePel',.2,1.6,1),('eDbo',5.8*s-.5,5.8*s+.5,1),('eUme',6.6*s-.8,6.6*s+.3,1),('ePla',1.5,5.5,1),('vPeso',300,2500,0)):
            if X(d*(1 if k in('mbv','auip','acmip','fcf2') else .6)): f[k]=U(a,b,c)
        for k,v in (('diast',['pres','zero','rev','int']),('dv',['norm','aus','rev']),('plOI',['-1','0','1.5','3']),('mFoco',['pres','aus']),('mAu',['pres','aus']),('mInt',['pres'])):
            if X(d*.6): f[k]=rnd.choice(v)
        for k in ('anom','obito','cAb','cProt','cFun','cSlu','plAcr','plCes','plVel'):
            if X(d*.14): f[k]=1
        if f.get('obito'): f.pop('fcf2',None)   # na tela um exclui o outro
    a=dict(sem=g,dias=rnd.randint(0,6),src=rnd.choice(['dum','usant','ccn','bio','mao']),tit=rnd.choice([None,None,'morfo','obst']),modo=rnd.choice(['embryo']*5+['sac_only','none']),via=rnd.choice([None,'tv','ta']),ut=rnd.choice([None,'tv']) if g<14 else None,f=f,w={'plLoc':rnd.choice([['anterior'],['posterior','fúndica'],[]]),'apr':rnd.choice(['cefálica','cefálica','pélvica'])})
    if a['modo']=='sac_only': f.update(dmsg=U(.5,3.2,1),vVV=rnd.choice(['ok','nv','']))
    if a['modo']=='none': f.update(vCav=rnd.choice(['het','vaz']))
    if X(.15): a['w']['rit']={'alt':'extrassístoles isoladas'}
    if X(.15): a['w']['anx']={'alt':'cisto simples de 3 cm à direita. Sugere-se controle em 6 meses.'}
    if X(.12): a['w']['nc2']=['sFace','sMem']; a['w']['nc1']=['sFace']
    if X(.2): a['w']['sexo']=rnd.choice(['feminino','masculino'])
    return a

def g_r1532(pg):
    """Grupo 72 (R15.32): laudo estruturado. (a) uma situação por classe, com a conclusão e a sugestão esperadas por extenso; (b) 260 exames
    aleatórios: nenhum número e nenhuma palavra do texto validado se perde; achado antes do que é normal; colo aberto sempre primeiro; linha em negrito
    só no que está alterado; óbito sem percentil; (c) tela, Word e PDF com o mesmo texto na mesma ordem; (d) caixa da conclusão inteira atrás do seu texto."""
    import collections, math; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    B=dict(bDBP='7.6',bCC='27.8',bCA='26.0',bFL='5.7',mbv='4.5',fcf2='140'); P=dict(plLoc=['anterior']); D0=dict(auip='1.0',acmip='2.0',diast='pres'); G='correlação clínica e seguimento conforme protocolo assistencial.'
    P34=dict(bDBP='8.3',bCC='30.4',bCA='28.4',bFL='6.2',mbv='4'); VIT='Gestação única, com vitalidade fetal presente.'; W30='1.514 g, no percentil 30.'; AD='Peso adequado para a idade gestacional: '; ALTA='Achado de alta gravidade hemodinâmica: recomenda-se avaliação obstétrica especializada.'; LN='Líquido amniótico normal.'
    CL=[('rotina',dict(sem=30,dias=2,f=B),[VIT,AD+W30,LN],''),
     ('rotina com Doppler',dict(sem=30,dias=2,f=dict(B,**D0)),[VIT,AD+W30,'Parâmetros Doppler fetais avaliados sem alterações.',LN],''),
     ('rotina com uterinas',dict(sem=30,dias=2,f=dict(B,**D0,utD='0.7',utE='0.7')),[VIT,AD+W30,A_DOP,LN],''),
     ('RCF tardia da amostra aprovada',dict(sem=32,dias=2,f=dict(bDBP='8.0',bCC='29.2',bCA='25.6',bFL='5.9',mbv='3.1',fcf2='144',auip='1.45',acmip='1.35',utD='1.10',utE='1.15',diast='pres')),['Restrição de crescimento fetal, forma tardia: peso estimado de 1.586 g, no percentil 2.','Doppler com resistência placentária aumentada e redistribuição hemodinâmica: relação cerebroplacentária de 0,93, abaixo do percentil 5.','Resistência aumentada nas artérias uterinas, no percentil 98.'],'avaliação obstétrica, com controle por Doppler.'),
     ('risco placentário',dict(sem=30,dias=2,f=dict(B,auip='1.5',acmip='1.35',diast='pres',utD='1.4',utE='1.4')),['Achados sugestivos de alteração placentária: resistência placentária aumentada, vasodilatação cerebral, relação cerebroplacentária abaixo do percentil 5 (0,90) e resistência aumentada nas artérias uterinas (acima do percentil 99).',AD+W30],'avaliação obstétrica, com controle por Doppler.'),
     ('oligoâmnio e anemia',dict(sem=30,dias=2,f=dict(B,auip='1.5',acmip='1.9',psv='70',mbv='1.5')),['Doppler com resistência placentária aumentada e redistribuição hemodinâmica: relação cerebroplacentária de 1,27, abaixo do percentil 5.','Pico sistólico da artéria cerebral média de 1,73 MoM, sugestivo de anemia fetal moderada a grave.','Oligoâmnio, maior bolsão de 1,5 cm.',AD+W30],'avaliação em medicina fetal em curto prazo; avaliação obstétrica, com controle por Doppler e pesquisa de perda de líquido amniótico.'),
     ('RCF fechada pela diástole, com peso normal',dict(sem=30,dias=2,f=dict(B,auip='2.0',acmip='1.3',diast='zero')),['Restrição de crescimento fetal, forma precoce, por diástole ausente na artéria umbilical: peso estimado de '+W30,'Doppler com ausência de fluxo diastólico na artéria umbilical, resistência placentária aumentada e redistribuição hemodinâmica: relação cerebroplacentária de 0,65, abaixo do percentil 5.',ALTA],G),
     ('onda a reversa e anemia',dict(sem=30,dias=2,f=dict(B,auip='1.0',acmip='1.9',diast='pres',psv='70',dvip='1.1',dv='rev')),['Alteração dopplervelocimétrica de gravidade: comprometimento hemodinâmico venoso.','Pico sistólico da artéria cerebral média de 1,73 MoM, sugestivo de anemia fetal moderada a grave.',ALTA,AD+W30],'avaliação em medicina fetal em curto prazo.'),
     ('anemia isolada',dict(sem=30,dias=2,f=dict(B,psv='70')),['Pico sistólico da artéria cerebral média de 1,73 MoM, sugestivo de anemia fetal moderada a grave.',AD+W30],'avaliação em medicina fetal em curto prazo.'),
     ('umbilical limítrofe',dict(sem=30,dias=2,f=dict(B,auip='1.24',acmip='2.0')),['Doppler limítrofe: IP da artéria umbilical no percentil 91.',AD+W30],G),
     ('morfológico com achados e colo curto',dict(sem=22,src='ccn',tit='morfo',f=dict(bDBP='5.3',bCC='19.8',bCA='17.3',bFL='3.8',eAtr='1.2',eCer='1.7',eColo='2.0')),['Achados morfológicos: ventriculomegalia leve (1,2 cm) e cerebelo pequeno (1,7 cm).','Colo curto, 2,0 cm (achado materno).',AD+'482 g, no percentil 53.'],'avaliação em medicina fetal, com neurossonografia fetal; avaliação obstétrica, com medidas de prevenção do parto prematuro.'),
     ('PIG',dict(sem=34,dias=1,f=dict(P34,**D0)),['Feto pequeno para a idade gestacional: peso estimado de 2.001 g, no percentil 6. Suspeita de restrição de crescimento pela FEBRASGO, sem critérios Delphi/ISUOG no momento.','Parâmetros Doppler fetais avaliados sem alterações.'],'controle do crescimento fetal e do Doppler em 2 a 3 semanas.'),
     ('PIG com uterinas alteradas',dict(sem=34,dias=1,f=dict(P34,auip='0.9',acmip='1.9',diast='pres',utD='1.4',utE='1.4')),['Feto pequeno para a idade gestacional: peso estimado de 2.001 g, no percentil 6. Suspeita de restrição de crescimento pela FEBRASGO, sem critérios Delphi/ISUOG entre os parâmetros avaliados.','Achados sugestivos de alteração placentária: resistência aumentada nas artérias uterinas (acima do percentil 99).'],'avaliação obstétrica, com controle por Doppler.'),
     ('peso baixo sem Doppler',dict(sem=34,dias=1,f=P34),['Feto com peso abaixo do percentil 10: 2.001 g, no percentil 6.','Doppler fetal não avaliado.'],'avaliação complementar para melhor classificação do crescimento fetal, incluindo Doppler da artéria umbilical e trajetória de crescimento quando disponível.'),
     ('peso baixo, Doppler incompleto',dict(sem=34,dias=1,f=dict(P34,acmip='1.9')),['Feto com peso abaixo do percentil 10: 2.001 g, no percentil 6. Doppler incompleto para os critérios formais de restrição de crescimento.','Parâmetros Doppler fetais avaliados sem alterações.'],'completar a avaliação da artéria umbilical, incluindo índice de pulsatilidade e fluxo diastólico.'),
     ('RCF precoce pela CA',dict(sem=28,f=dict(bDBP='7.2',bCC='26.5',bCA='20.6',bFL='5.4',mbv='4')),['Restrição de crescimento fetal, forma precoce: peso estimado de 1.008 g, no percentil 6, e circunferência abdominal abaixo do percentil 1.','Doppler fetal não avaliado.'],'avaliação obstétrica, com Doppler obstétrico.'),
     ('GIG',dict(sem=36,dias=2,f=dict(bDBP='9.4',bCC='33.5',bCA='35.9',bFL='7.2',ila='26')),['Feto grande para a idade gestacional: peso estimado de 3.606 g, acima do percentil 97, e circunferência abdominal acima do percentil 99.','Polidrâmnio leve, ILA de 26,0 cm.'],'investigação das causas maternas e fetais do polidrâmnio.'),
     ('GIG só pela CA',dict(sem=36,dias=2,f=dict(bDBP='8.6',bCC='31.5',bCA='34.8',bFL='6.4')),['Feto grande para a idade gestacional: circunferência abdominal no percentil 96,9, com peso estimado de 2.973 g, no percentil 61.','Doppler fetal não avaliado.'],G),
     ('diástole zero depois de 32 semanas, sem biometria',dict(sem=35,f=dict(auip='2.0',diast='zero')),['Ausência de fluxo diastólico final na artéria umbilical, achado de gravidade hemodinâmica. A partir de 32 semanas não constitui critério isolado de restrição de crescimento pela definição Delphi.','Doppler com resistência placentária aumentada.',ALTA],'avaliação do peso fetal estimado e correlação clínica.'),
     ('depois de 41 semanas, baixo',dict(sem=41,dias=3,f=dict(bDBP='9.0',bCC='32',bCA='29.5',bFL='7.0',mbv='3')),['Restrição de crescimento fetal, forma tardia: peso estimado de 2.501 g, abaixo do percentil 3 de 41+0 semanas.','Doppler fetal não avaliado.'],'avaliação obstétrica, com Doppler obstétrico.'),
     ('peso informado',dict(sem=30,dir=1,f=dict(pDir='1450')),[VIT,'Peso estimado de 1.450 g, no percentil 27, entre os percentis 10 e 90. Classificação de tamanho incompleta: circunferência abdominal não avaliada.','Doppler fetal não avaliado.',LN],G),
     ('só líquido, métodos discordantes',dict(sem=30,dias=2,f=dict(mbv='1.5',ila='9')),['Líquido amniótico: maior bolsão em faixa de oligoâmnio, discordante do ILA.'],G),
     ('bradicardia',dict(sem=30,f=dict(B,fcf2='95')),['Bradicardia fetal: frequência cardíaca de 95 bpm (abaixo de 110 bpm).',AD+'1.514 g, no percentil 40.'],'avaliação obstétrica e ecocardiografia fetal em curto prazo, se a bradicardia persistir.'),
     ('colo aberto',dict(sem=22,src='ccn',f=dict(bDBP='5.3',bCC='19.8',bCA='17.3',bFL='3.8',cAb='1',cProt='1')),['Colo uterino aberto em toda a extensão, com membranas protrusas pelo orifício externo — achado que requer avaliação obstétrica imediata.',AD+'482 g, no percentil 53.'],''),
     ('óbito fetal',dict(sem=27,f=dict(bDBP='6.0',bCC='22.0',bCA='19.0',bFL='4.3',obito='1')),['Óbito fetal (sem atividade cardíaca detectável).','Biometria correspondente a 24 semanas e 2 dias.'],'avaliação obstétrica e investigação da causa.'),
     ('embrião com FC lenta',dict(sem=7,dias=4,src='mao',via='tv',f=dict(rCCN='1.3',semBcf='pres',fcf1='100')),['Gestação intrauterina única de 7 semanas e 4 dias, com vitalidade embrionária presente.','Frequência cardíaca embrionária de 100 bpm, abaixo de 110 bpm, faixa associada a pior prognóstico nesta idade gestacional, porém não diagnóstica de perda gestacional.'],'controle ultrassonográfico em 7 a 10 dias.'),
     ('anembrionada',dict(sem=8,src='dum',modo='sac_only',via='tv',f=dict(dmsg='2.8',vVV='nv')),['Por via transvaginal, saco gestacional com diâmetro médio de 2,80 cm, sem vesícula vitelina nem embrião identificáveis — achado diagnóstico de perda gestacional precoce (gestação anembrionada), compatível com abortamento retido.'],'avaliação obstétrica.'),
     ('saco inicial',dict(sem=6,src='dum',modo='sac_only',via='tv',f=dict(dmsg='1.0',vVV='ok')),['Saco gestacional com diâmetro médio de 1,00 cm, com vesícula vitelina e sem embrião identificável, compatível com gestação inicial.'],'nova ultrassonografia após 11 dias.'),
     ('útero vazio',dict(sem=8,src='dum',modo='none',f=dict(vCav='vaz')),['Cavidade uterina vazia, sem saco gestacional identificável. Com beta-hCG positivo, caracteriza gestação de localização desconhecida: considerar gestação inicial ainda não visível, gestação ectópica ou abortamento completo.'],'correlacionar com beta-hCG seriado e controle ultrassonográfico.'),
     ('TN aumentada',dict(sem=12,dias=4,src='ccn',tit='morfo',f=dict(rCCN='6.2',rTN='0.36',rON='aus',semBcf='pres')),['Marcadores ultrassonográficos alterados: translucência nucal aumentada (3,6 mm) e osso nasal ausente/hipoplásico.',VIT,'Ausência de alterações morfológicas evidentes nas estruturas adequadamente avaliadas, nas condições do exame.'],'cálculo de risco em software específico; avaliação em medicina fetal, com ecocardiografia fetal e discussão de estudo genético fetal.')]
    pac={'nome':'Ana Conceição','idade':'31','data':'25/12/2026'}; J=lambda t: re.sub(r'\s+','',t)
    def papel(nm,r):   # tela = Word = PDF; caixa da conclusão
        D=r['N']; b=pg.evaluate(_JB,[D,pac]); ps,_=doc_txt(_b64.b64decode(b[0])); raw=_b64.b64decode(b[1]); Pd,n=pdf_txt(raw); c=[x for x in Pd if x[2]>=30]
        ok(J(''.join(x[4] for x in c))==J(''.join(ps)).replace('\u2011','-'),('PDF ≠ Word',nm)); esp=[D['titulo'],'Paciente','Ana Conceição','Idade','31 anos','Data do exame','25/12/2026']
        for x in D['id']: esp+=x
        for x in D['corpo']:
            if isinstance(x,str): esp.append(x)
            elif 'h' in x: esp.append(x['h'])
            elif 'p' in x: esp.append(x['r']+': '+x['p'])
            else: esp+=x.get('cab') or x['lin']
        esp+=['Conclusão']+['%d.%s'%(i+1,x) for i,x in enumerate(D['conc'])]+(['Sugestão: '+D['sug']] if D['sug'] else [])+([D['nota']] if D['nota'] else [])+['DR. DIOGO S. RIBEIRO','CRM 5789/AL']
        ok([x for x in ps if x]==[x for x in esp if x],('Word fora de ordem',nm,[ (a,b) for a,b in zip([x for x in ps if x],[x for x in esp if x]) if a!=b][:1])); ok(r['t']==trechos(D),('tela ≠ arquivo',nm)); ok(n==(1 if any(k[0]==1 for k in r['pg']) else r['pg'][0][0]),('páginas',nm,n,r['pg']))
        doc=_zip.ZipFile(_io.BytesIO(_b64.b64decode(b[0]))).read('word/document.xml').decode(); cx=re.search(r'<w:tc>(?:(?!</w:tc>).)*w:fill="EEF2F4".*?</w:tc>',doc,re.S); ok(cx and all(x in cx.group(0) for x in [re.sub('&','&amp;',y).replace('<','&lt;').replace('>','&gt;').replace('"','&quot;') for y in D['conc']]),('caixa do Word sem a conclusão',nm))
        S=[]; ent=re.findall(rb'(\d{10}) (\d{5}) ([nf]) \n',raw[int(re.search(rb'startxref\n(\d+)\n',raw).group(1)):])
        for o in [int(x) for x in re.findall(rb'/Contents (\d+) 0 R',raw)]: i=int(ent[o][0]); a=raw.index(b'stream\n',i)+7; S.append(raw[a:raw.index(b'endstream',a)].decode('ascii'))
        ini=next(i for i,x in enumerate(c) if x[4]=='Conclusão'); fim=next(i for i,x in enumerate(c) if i>ini and (x[4]=='DR. DIOGO S. RIBEIRO' or x[3]<8)); bx=c[ini:fim]
        for k in {x[0] for x in bx}:
            R=[tuple(map(float,m)) for m in re.findall(r'0\.933 0\.949 0\.957 rg ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) re f',S[k])]; ok(len(R)==1 and all(R[0][1]-.1<=x[2] and x[2]+x[3]*.7<=R[0][1]+R[0][3]+.1 for x in bx if x[0]==k) and R[0][0]>=56 and R[0][0]+R[0][2]<=539 and S[k].index(' re f')<S[k].index('BT'),('caixa não cobre a conclusão',nm,k,R,[x[2] for x in bx if x[0]==k][:3]))
            ok(not any(R and R[0][1]<x[2]<R[0][1]+R[0][3] for x in c if x[0]==k and x not in bx),('texto de fora dentro da caixa',nm))
        ok(len({x[0] for x in bx})==1,('conclusão partida em duas folhas',nm))
        return n
    for nm,a,conc,sug in CL:
        a=dict(a); a.setdefault('w',P); r=pg.evaluate(_JL,a)
        if r is None: ok(False,('não abriu',nm)); continue
        ok(r['N']['conc']==conc,('conclusão',nm,[x for x in r['N']['conc'] if x not in conc][:2] or r['N']['conc'])); ok(r['N']['sug']==sug,('sugestão',nm,r['N']['sug'])); ok(not perdeu(r['cru'],r['N']),('perdeu',nm,perdeu(r['cru'],r['N'])[:2])); n=papel(nm,r); ok(n==1,('mais de uma página',nm,r['pg'])); ok(r['h']==0 and r['larg']<=0,('trecho invisível ou tela larga',nm,r['h'],r['larg']))
        ok(all(x[:60] in r['prev'] for x in conc) and (not sug or sug[:60] in r['prev']),('prévia da folha ≠ laudo',nm))
    # aleatórios
    rnd=random.Random(1532 if _eng(pg)=='chromium' else 2532); T=collections.Counter(); ORD={'Feto':1,'Embrião':1,'Útero e saco gestacional':0,'Útero e cavidade':0,'Vesícula vitelina e trofoblasto':2,'Ovários e pelve':3,'Biometria':4,'Marcadores do primeiro trimestre':5,'Doppler':6,'Anatomia':7,'Placenta, cordão e líquido':8,'Placenta e líquido amniótico':8,'Colo uterino':9,'Outros achados':10}
    NOR=re.compile(r'^(Gestação única|Peso adequado|Peso estimado de|Peso fetal estimado|Classificação de tamanho fetal incompleta|Doppler fetal (não avaliado|medido)|Parâmetros|Dopplerfluxometria|Ausência de (outras )?alterações|Avaliação |Marcadores ultrassonográficos avaliados|Translucência nucal, osso|Líquido amniótico normal|[^.;]+ não caracterizad[oa]s? nas condições do exame\.$)')
    for i in range(260):
        a=_aleat(rnd,i); r=pg.evaluate(_JL,a)
        if r is None: T['bloq']+=1; continue
        D=r['N']; T[r['tipo']]+=1; k=(i,a['sem'],r['tipo']); m=perdeu(r['cru'],D); ok(not m,('perdeu',k,m[:2])); ok(r['h']==0 and r['larg']<=0,('invisível ou larga',k,r['h'],r['larg']))
        H=[x['h'] for x in D['corpo'] if isinstance(x,dict) and 'h' in x]; ok(all(h in ORD for h in H) and [ORD[h] for h in H]==sorted(ORD[h] for h in H) and len(set(H))==len(H) and 'Outros achados' not in H and r['sec']==H,('seções',k,H))
        ok(all(not(isinstance(x,dict) and ('h' in x or 'cab' in x)) or (j+1<len(D['corpo']) and not(isinstance(D['corpo'][j+1],dict) and 'h' in D['corpo'][j+1])) for j,x in enumerate(D['corpo'])),('título sem conteúdo',k))
        cs=[bool(NOR.match(x)) for x in D['conc']]; ok(cs==sorted(cs),('item normal antes de alteração',k,D['conc'])) if r['tipo'] in('obs','m2') else None
        if r['urg']: ok(D['conc'][0]==r['urg'],('colo aberto não é o primeiro',k,D['conc'][:2]))
        ok(not re.search(r'\bPFE\b|\bCA\b|\bp\d|IP-A|CPR|undefined|null|NaN|\bPIG\b',' '.join(D['conc'])+D['sug']+D['nota']),('sigla ou lixo na conclusão',k,[x for x in D['conc'] if re.search(r'\bPFE\b|\bCA\b|\bp\d|IP-A|CPR|\bPIG\b',x)][:2])); ok(not re.search(r'Sugere-se|Recomenda-se','|'.join(D['conc'])) and not re.search(r'; *;|\.\.|; *\.|, *\.',D['sug']+' '.join(D['conc'])),('recomendação fora da sugestão',k,D['conc'],D['sug']))
        L={x['lin'][0]:x for x in D['corpo'] if isinstance(x,dict) and 'lin' in x}; tem=lambda n: n in L
        if r['ob']: ok(all(not x['lin'][3] and not x['al'] for x in L.values()) and 'percentil' not in tudo(D).lower() and [x[0] for x in D['id']]==['Idade gestacional'],('óbito com percentil ou DPP',k,L))
        else:
            if tem('Peso fetal estimado'): ok(bool(L['Peso fetal estimado']['al'])==(r['q']<10 or r['q']>90),('negrito do peso',k,r['q'],L['Peso fetal estimado']))
            if tem('Circunferência abdominal') and r['ca']: ok(bool(L['Circunferência abdominal']['al'])==(r['ca']['p'] or r['ca']['g']) and L['Circunferência abdominal']['lin'][3]!='',('negrito da CA',k,r['ca'],L['Circunferência abdominal']))
            for v,al,esp in (('Artéria umbilical',r['au']=='alto' or r['di'] in('zero','rev','int'),('elevado',r['au']=='alto')),('Artéria cerebral média',r['acm']=='baixo',('reduzido',r['acm']=='baixo')),('Relação cerebroplacentária',r['cpr']=='inv',('redistribuição',r['cpr']=='inv')),('Artérias uterinas, média',r['ut']=='alto',('elevado',r['ut']=='alto')),('Ducto venoso',r['dvip']=='alto' or r['dv'] in('aus','rev'),('elevado',r['dvip']=='alto'))):
                if tem(v): ok(bool(L[v]['al'])==bool(al) and bool(re.search('(?<!não )'+esp[0],L[v]['lin'][3]))==bool(esp[1]) and ('normal' not in L[v]['lin'][3] or (not al and not esp[1] and 'limítrofe' not in L[v]['lin'][3])),('tabela do Doppler',k,v,L[v],r['au'],r['di']))
        # cada valor na sua linha: oráculo próprio (Hadlock 1984) para "Equivale a" e o texto validado para peso, IP e percentil
        H84={'Diâmetro biparietal':lambda x:9.54+1.482*x+0.1676*x*x,'Circunferência cefálica':lambda x:8.96+0.540*x+0.0003*x**3,'Circunferência abdominal':lambda x:8.14+0.753*x+0.0036*x*x,'Comprimento do fêmur':lambda x:10.35+2.460*x+0.170*x*x}; crT=' ¶ '.join(x if isinstance(x,str) else x['tab'][0]+' '+x['tab'][1] for x in r['cru']['corpo']); pq=lambda s: re.sub(r'(abaixo|acima) do ','',s)
        for v,fn in H84.items():
            if tem(v):
                li=L[v]['lin']; ok(v+': '+li[1] in crT,('valor na linha errada',k,v,li))
                if li[1]!='______':
                    w_=fn(float(li[1].split()[0].replace(',','.'))); dd=math.floor((w_-math.floor(w_))*7+.5); se=math.floor(w_)+(dd>=7); dd%=7; esp='%d semana%s e %d dia%s'%(se,'' if se==1 else 's',dd,'' if dd==1 else 's'); ok(li[2]==(esp if 10<=w_<=44 else ''),('equivale a',k,v,li,esp))
                else: ok(li[2]=='' and li[3]=='',('linha vazia com leitura',k,li))
        for x in r['cru']['conc']:
            m_=re.match(r'Peso fetal estimado: ([\d.]+ g), percentil (?:(inferior|superior) a )?([\d,]+)',x)
            if m_: li=L['Peso fetal estimado']['lin']; ok(li[1]==m_.group(1) and ((m_.group(3) in li[3] and ('abaixo' in li[3])==(m_.group(2)=='inferior') and ('acima' in li[3])==(m_.group(2)=='superior')) or li[3] in('entre 90 e 97','entre 3 e 10')),('peso na tabela',k,x,li))
            m_=re.match(r'(?:Gestação|Idade gestacional) de (.+?), conforme',x)
            if m_: ok(dict(D['id'])['Idade gestacional'].startswith(m_.group(1)+', '),('IG do cabeçalho',k,x,D['id']))
            m_=re.match(r'Data provável do parto: (.+?)\.?$',x)
            if m_: ok(dict(D['id']).get('Data provável do parto')==m_.group(1),('DPP do cabeçalho',k,x,D['id']))
        for v,rx in (('Artéria umbilical',r'Artéria umbilical: IP ([\d,]+) \(([<>])?\s*p([\d,]+)\)'),('Artéria cerebral média',r'Artéria cerebral média: IP ([\d,]+) \(([<>])?\s*p([\d,]+)\)'),('Ducto venoso',r'Ducto venoso: IP ([\d,]+) \(([<>])?\s*p([\d,]+)\)'),('Artérias uterinas, média',r'IP médio ([\d,]+) \(([<>])?\s*p([\d,]+)\)')):
            m_=re.search(rx,crT); ok(bool(m_)==(tem(v) and L[v]['lin'][1]!='–' and 'sem referência nesta idade' not in L[v]['lin'][3]),('linha do Doppler sobrando ou faltando',k,v)); mn=re.search(v+r': IP ([\d,]+) \(não classificável',crT); ok(not mn or (tem(v) and L[v]['lin'][1]==mn.group(1) and L[v]['lin'][2]=='–' and 'sem referência nesta idade' in L[v]['lin'][3]),('IP sem referência',k,v))
            if m_ and tem(v): li=L[v]['lin']; ok(li[1]==m_.group(1) and li[2]=={'<':'abaixo do ','>':'acima do ',None:''}[m_.group(2)]+m_.group(3),('IP ou percentil trocado',k,v,li,m_.group(0))); pv=float(m_.group(3).replace(',','.')); ok('normal' not in li[3] or (5<=pv<=95 and not m_.group(2)) or (m_.group(2)=='>' and pv==5) or (m_.group(2)=='<' and pv==95),('"normal" com percentil fora de 5 a 95',k,v,li))
        ids=dict(D['id']); g='%d semana'%a['sem']; perda=bool(re.search('óbito|perda gestacional|abortamento|localização desconhecida',' '.join(D['conc'])))
        if r['tipo'] in('obs','m2') and not r['ob']: ok(ids.get('Idade gestacional','').startswith(g) and re.match(r'\d\d/\d\d/\d{4}$',ids.get('Data provável do parto','')),('IG e DPP no cabeçalho',k,ids))
        if perda and r['tipo']=='ini': ok('Data provável do parto' not in ids,('DPP em perda',k))
        if i%4==0: T['2 páginas']+=papel(k,r)>1
    ok(min(T['obs'],T['m2'],T['ini'],T['m1'])>=12,('sorteio pobre',dict(T)))
    print('laudo estruturado, sorteio:',dict(T)); pg.evaluate("()=>$('bRst').click()"); grupo('72 Laudo estruturado: conclusão por classe, nada se perde, tela = Word = PDF (R15.32)',N[0],F)

def g_r1532b(pg0):
    """Grupo 73 (R15.32): "Começar novo laudo" sempre à vista: guarda antes de limpar, pede segundo toque se não conseguiu guardar; laudo guardado
    por R15.30/R15.31 continua abrindo e gerando; a versão de emergência continua lendo o que a nova guardou; "genitália externa"; folha legível
    (contraste, toque, larguras de 320 a 440); linha acrescentada ganha seção própria; trecho apagado some do papel sem deixar título solto."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300)
    q.evaluate(r"""()=>{ Object.defineProperty(navigator,'canShare',{value:()=>false,configurable:true}); HTMLAnchorElement.prototype.click=function(){}; window.__le=()=>JSON.parse(localStorage.getItem('dop_laudos_v1')||'[]');
      window.__abre=(sem,f,nome,idade,w)=>{ $('bRst').click(); setModo('bio'); $('sem').value=sem; $('dias').value=0; IGSRC='mao'; run(); Object.keys(f).forEach(k=>$(k).value=f[k]); run(); $('bWord').click(); $('wxNome').value=nome; $('wxIdade').value=idade; WX.set('plLoc',['anterior']); Object.keys(w||{}).forEach(k=>WX.set(k,w[k])); $('wxGerar').click(); };
      window.__ed=(e,t)=>{ e.textContent=t; e.dispatchEvent(new Event('input',{bubbles:true})); }; }""")
    BIO={'bDBP':'5.9','bCC':'22','bCA':'19','bFL':'4.3','mbv':'5','auip':'1.1','acmip':'1.8'}; ab=lambda *a: q.evaluate("(a)=>__abre(...a)",list(a)); le=lambda: q.evaluate("()=>__le()")
    est=lambda: q.evaluate("()=>[$('lvOv').className,$('wxOv').className,$('bDBP').value,$('sem').value,$('wxNome').value,WX.lv().n,$('lvPg').innerHTML]"); LIMPO=['teo','teo','','','',0,'']
    # 1) botão: à vista desde a abertura, inclusive em tela pequena; um toque guarda e limpa; "Desfazer" traz o exame de volta
    for w,h in ((440,956),(390,664),(320,568)):
        q.set_viewport_size({'width':w,'height':h}); ab(24,BIO,'Ana Reis','28'); r=q.evaluate("()=>{ const b=$('lvProx').getBoundingClientRect(), f=document.querySelector('.lvFoot').getBoundingClientRect(), p=$('lvPdf').getBoundingClientRect(); return {t:$('lvProx').textContent,v:!$('lvProx').hidden,dentro:b.top>0&&b.bottom<=innerHeight&&b.left>=0&&b.right<=innerWidth,h:b.height,longe:b.top-p.bottom,folha:$('lvBd').getBoundingClientRect().height}; }")
        ok(r['t']=='Começar novo laudo' and r['v'] and r['dentro'] and r['h']>=44 and r['longe']>=8 and r['folha']>=h*.5,('botão à vista',w,h,r))
        if w==440:
            q.evaluate("()=>__ed(document.querySelector('#lvPg .lvL.s-c .lvE'),'Editado sem salvar.')"); q.evaluate("()=>$('lvProx').click()"); a=le(); ok(est()==LIMPO and len(a)==1 and a[0]['ent'] is None and 'Editado sem salvar.' in a[0]['D']['corpo'] and a[0]['pac']['nome']=='Ana Reis',('guarda e limpa',est()[:6],len(a)))
            ok(q.is_visible('#undoBar') and q.inner_text('#lsN')=='1',('desfazer e contador',)); q.evaluate("()=>$('undoBt').click()"); ok(q.evaluate("()=>[$('bDBP').value,$('sem').value]")==['5.9','24'],('desfazer devolve o exame',))
        else: q.evaluate("()=>{$('lvX').click();$('wxX').click();}")
    q.set_viewport_size({'width':440,'height':956}); q.evaluate("()=>localStorage.clear()")
    # memória cheia: um toque avisa, o segundo limpa; com o arquivo já gerado, um toque basta; o aviso desarma sozinho e ao editar
    q.evaluate("()=>{ window.__set=Storage.prototype.setItem; Storage.prototype.setItem=function(){ throw new DOMException('cheio','QuotaExceededError'); }; }"); ab(24,BIO,'Bia','30')
    q.evaluate("()=>$('lvProx').click()"); r=q.evaluate("()=>[$('lvOv').className,$('lvProx').textContent,$('lvMsg').textContent,$('bDBP').value]"); ok(r[0]=='teo on' and 'Toque de novo' in r[1] and 'não ficou guardado' in r[2] and r[3]=='5.9',('sem guardar: um toque não apaga',r))
    q.evaluate("()=>__ed(document.querySelector('#lvPg .lvL.s-c .lvE'),'x')"); ok(q.inner_text('#lvProx')=='Começar novo laudo',('editar desarma',)); q.evaluate("()=>$('lvProx').click()"); q.wait_for_timeout(4200); ok(q.inner_text('#lvProx')=='Começar novo laudo' and q.evaluate("()=>$('lvOv').className")=='teo on',('desarma sozinho',)); q.evaluate("()=>{$('lvProx').click();$('lvProx').click();}"); ok(est()==LIMPO,('segundo toque limpa',est()[:6]))
    ab(24,BIO,'Bia','30'); q.evaluate("()=>$('lvPdf').click()"); q.wait_for_timeout(150); q.evaluate("()=>$('lvProx').click()"); ok(est()==LIMPO,('com o PDF gerado, um toque',est()[:6])); q.evaluate("()=>{ Storage.prototype.setItem=window.__set; localStorage.clear(); }")
    # 2) guardado no formato antigo (R15.30/R15.31) abre, mostra a caixa, edita e gera; e o novo continua legível pela regra antiga
    ANT={'titulo':'ULTRASSONOGRAFIA OBSTÉTRICA COM DOPPLERFLUXOMETRIA','corpo':['Feto único, em situação longitudinal e apresentação cefálica.','Biometria fetal:',{'tab':['Diâmetro biparietal:','5,9 cm']},{'tab':['Relação CC/CA:','1,16']},'Placenta de localização anterior, grau 0 (Grannum).'],'conc':['Gestação de 24 semanas e 0 dias, conforme datação obstétrica estabelecida.','Data provável do parto: 16/04/2027.']}
    q.evaluate("(D)=>{ const n=Date.now(); localStorage.setItem('dop_laudos_v1',JSON.stringify([{id:'antigo',t:n-864e5,m:n-864e5,tipo:'Obstétrica 2º/3º trimestre',ent:'pdf',em:n-864e5,D:D,pac:{nome:'Carla Dias',idade:'33',data:'24/12/2026'}}])); $('bLaudos').click(); document.querySelector('.lsAb').click(); }",ANT)
    ok(q.evaluate("()=>WX.final()")==ANT and q.locator('#lvPg .lvCx .lvL.s-k').count()==2 and '24/12/2026' in q.inner_text('#lvPg') and not q.is_visible('#lvProx') and not q.is_visible('#lvPg .lvHx'),('laudo antigo reabre igual',))
    b=q.evaluate(_JB,[ANT,{'nome':'Carla Dias','idade':'33','data':'24/12/2026'}]); ps,_=doc_txt(_b64.b64decode(b[0])); P,n=pdf_txt(_b64.b64decode(b[1])); J=lambda t: re.sub(r'\s+','',t); ok(n==1 and J(''.join(x[4] for x in P))==J(''.join(ps)) and all(x in ps for x in ('Diâmetro biparietal:','5,9 cm','Biometria fetal:','Carla Dias')),('laudo antigo em PDF e Word',ps[:12]))
    q.evaluate("()=>{ __ed(document.querySelector('#lvPg .lvL.lvTb .lvE'),'6,0 cm'); document.querySelector('#lvPg .lvMais').click(); __ed(document.querySelector('#lvPg .lvMais').previousElementSibling.querySelector('.lvE'),'Linha a mais.'); $('lvX').click(); }"); x=le()[0]; ok('N' not in x and x['D']['corpo'][2]=={'tab':['Diâmetro biparietal:','6,0 cm']} and x['D']['corpo'][-1]=='Linha a mais.' and x['t']<x['m'],('laudo antigo editado continua no formato antigo',x['D']['corpo'][-2:])); q.evaluate("()=>$('lsX').click()")
    ab(24,BIO,'Dora','29',{'sexo':'masculino'}); x=[y for y in le() if y['pac']['nome']=='Dora'][0]
    lsBom31=lambda x: isinstance(x['D']['titulo'],str) and all(isinstance(c,str) for c in x['D']['conc']) and all(isinstance(c,str) or (list(c)==['tab'] and len(c['tab'])==2 and all(isinstance(z,str) for z in c['tab'])) for c in x['D']['corpo'])
    ok(lsBom31(x) and x['N']['v']==2 and x['D']==q.evaluate("()=>WX.plano(WX.final())"),('versão de emergência lê o laudo novo',)); t=J(json.dumps(x['D'],ensure_ascii=False)); ok(all(J(z) in t or J(z.replace('acima do ','acima do percentil ').replace('abaixo do ','abaixo do percentil ')) in t for z in trechos(x['N']) if z!='–'),('versão corrida incompleta',[z for z in trechos(x['N']) if J(z) not in t][:3]))
    q.evaluate("()=>{ $('lvX').click(); $('wxX').click(); const a=__le(); a.forEach(y=>{ if(y.pac.nome==='Dora') y.D.corpo[0]='Mexido na versão de emergência.'; }); localStorage.setItem('dop_laudos_v1',JSON.stringify(a)); $('bLaudos').click(); [...document.querySelectorAll('.lsIt')].filter(e=>/Dora/.test(e.textContent))[0].querySelector('.lsAb').click(); }"); ok('Mexido na versão de emergência.' in q.inner_text('#lvPg'),('edição feita na versão de emergência se perdeu',)); q.evaluate("()=>{$('lvX').click();$('lsX').click();}")
    for ruim in ('{"v":2}','{"v":2,"titulo":"x","id":[["a"]],"corpo":[],"conc":[],"sug":"","nota":""}','{"v":2,"titulo":"x","id":[],"corpo":[{"lin":["a"]}],"conc":[],"sug":"","nota":""}','5','null'):
        q.evaluate("(z)=>{ localStorage.setItem('dop_laudos_v1',JSON.stringify([{id:'r',t:Date.now(),m:Date.now(),tipo:'T',ent:null,em:0,D:{titulo:'T',corpo:['corrido'],conc:['k']},N:JSON.parse(z),pac:{nome:'R',idade:'30',data:'25/12/2026'}}])); $('bLaudos').click(); document.querySelector('.lsAb').click(); }",ruim); ok('corrido' in q.inner_text('#lvPg'),('desenho corrompido não derruba',ruim)); q.evaluate("()=>{$('lvX').click();$('lsX').click();}")
    q.evaluate("()=>localStorage.clear()")
    # 3) genitália externa: nenhum "sexo fetal" no laudo, no rótulo nem nos arquivos
    for v,e in (('feminino','feminina'),('masculino','masculina')):
        for tit in ('obst','morfo'):
            r=q.evaluate("(a)=>{ __abre(24,a[0],'E','30'); $('lvX').click(); WX.titulo(a[2]); const f=document.querySelector('.wxF[data-k=sexo]').innerText; WX.set('sexo',a[1]); $('wxGerar').click(); const o=[f,JSON.stringify(WX.final()),JSON.stringify(WX.monta())]; $('lvX').click(); $('wxX').click(); return o; }",[BIO,v,tit]); ok('Genitália externa' in r[0] and e in r[0] and all('Genitália externa '+e+'.' in x and not re.search('sexo',x,re.I) for x in r[1:]),('genitália externa',v,tit,r[0]))
    # 4) apagar e acrescentar na tela
    ab(24,BIO,'F','30'); q.evaluate("()=>{ [...document.querySelectorAll('#lvPg .lvT.lvDp .lvTr')].forEach(l=>__ed(l.querySelector('.lvE'),'')); __ed(document.querySelector('#lvPg .lvL.s-n .lvE'),''); __ed([...document.querySelectorAll('#lvPg .lvL.s-g .lvE')][1],''); }"); D=q.evaluate("()=>WX.final()"); H=[x.get('h') or x.get('cab',[0])[0] for x in D['corpo'] if isinstance(x,dict) and ('h' in x or 'cab' in x)]; ok('Doppler' not in H and 'Vaso' not in H and 'Biometria' in H and D['nota']=='' and [x[0] for x in D['id']]==['Idade gestacional'],('título solto depois de apagar',H,D['id']))
    q.evaluate("()=>{ const m=document.querySelectorAll('#lvPg .lvMais'); m[0].click(); }"); D=q.evaluate("()=>WX.final()"); ok(not any(isinstance(x,dict) and x.get('h')=='Outros achados' for x in D['corpo']) and q.is_visible('#lvPg .lvHx'),('linha nova vazia não cria seção no papel',)); q.evaluate("()=>{ $('lvX').click(); $('wxGerar').click(); }"); ok(q.is_visible('#lvPg .lvHx'),('seção da linha nova some ao voltar',)); q.evaluate("()=>{$('lvX').click();$('wxX').click(); if($('wxOv').className!=='teo') $('wxX').click();}")
    # número mudado na conclusão avisa que o valor antigo ainda está na tabela
    ab(24,BIO,'G','30'); r=q.evaluate("()=>{ const i=[...document.querySelectorAll('#lvPg .lvL.s-k .lvE')].filter(e=>/ g, no percentil/.test(e.textContent))[0], v=i.textContent, p=v.match(/([\\d.]+) g/)[1]; __ed(i,v.replace(p,'999')); return [p,i.parentElement.querySelector('.lvN').textContent]; }"); ok('ainda aparece em outra linha' in r[1] and r[0] in r[1],('valor antigo na tabela',r))
    # 5) legibilidade da folha: contraste ≥ 4,5:1 nos dois temas do app, letra ≥ 16 px em tudo que se edita (senão o iPhone dá zoom), larguras sem corte
    for w in (320,375,440):
        q.set_viewport_size({'width':w,'height':800})
        for tema in ('claro','escuro'):
            r=q.evaluate(r"""(tema)=>{ document.documentElement.setAttribute('data-tema',tema); const rgb=s=>(s.match(/[\d.]+/g)||[]).map(Number), L=c=>{c=c.slice(0,3).map(v=>{v/=255; return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4);}); return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2];};
              const fundo=e=>{ while(e){ const b=rgb(getComputedStyle(e).backgroundColor); if(b.length<4||b[3]>0.95) return b; e=e.parentElement; } return [255,255,255]; }; const ruim=[], pq=[], corta=[];
              document.querySelectorAll('#lvPg *').forEach(e=>{ if(![].some.call(e.childNodes,n=>n.nodeType===3&&n.nodeValue.trim())||e.offsetHeight===0) return; const a=L(rgb(getComputedStyle(e).color)), b=L(fundo(e)), c=(Math.max(a,b)+.05)/(Math.min(a,b)+.05); if(c<4.5) ruim.push(e.className+' '+c.toFixed(2)); });
              document.querySelectorAll('#lvPg .lvE').forEach(e=>{ if(parseFloat(getComputedStyle(e).fontSize)<16) pq.push(e.className); const r=e.getBoundingClientRect(), p=document.querySelector('.lvPg').getBoundingClientRect(); if(r.right>p.right+.5||r.left<p.left-.5||e.scrollWidth>e.clientWidth+1) corta.push(e.textContent.slice(0,30)); });
              const o=[...new Set(ruim)]; document.documentElement.removeAttribute('data-tema'); return [o,pq,corta]; }""",tema); ok(r==[[],[],[]],('legibilidade',w,tema,r))
    ok(not er,('erro de JavaScript',er[:3])); q.close(); grupo('73 Começar novo laudo, laudos antigos, genitália externa e leitura da folha (R15.32)',N[0],F)

def g_r1533(pg0):
    """Grupo 74 (R15.33): auditoria do laudo novo. (a) trato urinário: 576 combinações de pelve, cálices, parênquima, ureter e bexiga, com oráculo próprio
    (Nguyen 2022): nada do que foi marcado some do texto nem da conclusão, medida normal não vira achado, concordância; (b) medida isolada fora da faixa
    citada na frase da morfologia; (c) estrutura não caracterizada concorda; (d) colo aberto e anomalia não somem quando a IG é corrigida para o 1º trimestre;
    (e) incisura sozinha = exame com Doppler; (f) "Começar novo laudo" volta para a Datação; celular deitado com folha legível."""
    F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300)
    BIO={15:dict(bDBP='3.0',bCC='11.0',bCA='9.2',bFL='1.8',mbv='4.5'),22:dict(bDBP='5.3',bCC='19.8',bCA='17.3',bFL='3.8',mbv='4.5'),30:dict(bDBP='7.6',bCC='27.9',bCA='25.6',bFL='5.6',mbv='4.5')}
    RJ=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.sem; $('dias').value=0; IGSRC='usant'; run(); Object.keys(a.b).forEach(k=>$(k).value=a.b[k]); run(); const m=a.tit==='morfo'; document.querySelector('#segTit button[data-t="'+a.tit+'"]').click();
      $('bWord').click(); $('wxNome').value='Ana'; $('wxIdade').value='30'; WX.set('plLoc',['anterior']); return a.L.map(f=>{ Object.keys(a.z).forEach(k=>$(k).value=''); Object.keys(f).forEach(k=>$(k).value=f[k]); run(); const c=WX.monta(), n=WX.arruma(c);
        const an=[], S=[]; let s=''; n.corpo.forEach(x=>{ if(x.h) s=x.h; else if(s==='Anatomia') an.push(typeof x==='string'?x:(x.r+': '+x.p)); else if(s==='Outros achados') S.push(typeof x==='string'?x:JSON.stringify(x)); });
        return {an:an,out:S,conc:n.conc,sug:n.sug,crua:c.conc,cru:c,n:n,app:$('ldConc').textContent,ld:$('ldT').textContent}; }); }"""
    Z={k:'' for k in ('ePel','eCal','ePar2','eUreUTD','eBexUTD','eUre','eDbo','eCer','eCT','eBex')}
    # ---- (a) trato urinário
    import itertools, random, math
    comb=[dict(zip(('ePel','eCal','ePar2','eUreUTD','eBexUTD'),c)) for c in itertools.product(('','0.3','0.5','0.8'),('','nao','cen','per'),('','norm','fino','eco'),('','norm','dil'),('','norm','alt'))]
    ANA={'morfo':'Parede abdominal íntegra, com estômago, rins e bexiga identificados, sem alterações evidentes.','obst':'Sem alterações evidentes nas estruturas avaliadas'}
    SGN='correlação clínica e seguimento conforme protocolo assistencial.'
    for sem,tit,passo in ((22,'morfo',1),(22,'obst',3),(30,'morfo',5),(15,'morfo',5),(15,'obst',7)):
        L=comb[::passo]; R=q.evaluate(RJ,dict(sem=sem,b=BIO[sem],tit=tit,L=L,z=Z))
        for f,r in zip(L,R):
            mm=float(f['ePel'])*10 if f['ePel'] else None; cal=f['eCal'] in('cen','per'); par=f['ePar2'] in('fino','eco'); ure=f['eUreUTD']=='dil'; bex=f['eBexUTD']=='alt'; fx=None
            if sem>=16 and mm is not None: t1,t2=((4,7) if sem<28 else (7,10)); fx='a23' if mm>=t2 else('a1' if mm>=t1 else 'normal')
            gate=cal or (mm is not None and mm>=4); a23=sem>=16 and (fx=='a23' or cal or (gate and (par or ure or bex))); alt=a23 or fx=='a1' or cal or par or ure or bex; onde=(sem,tit,{k:v for k,v in f.items() if v})
            an=' '.join(r['an']); co=' '.join(r['conc']); ab=an.lower()
            termos=[(cal,'cálices '+('periféricos' if f['eCal']=='per' else 'centrais')),(par,'parênquima renal '+('afilado' if f['ePar2']=='fino' else 'hiperecogênico ou com cistos')),(ure,'ureter dilatado'),(bex,'bexiga ')]
            for c,t in termos:
                if c: ok((t in ab if t!='bexiga ' else ('bexiga anormal' in ab or 'bexiga de aspecto anormal' in ab)),('marcado e sumiu do texto',onde,t,an[:260]))
            if mm is not None: ok(('%.2f'%(mm/10)).replace('.',',')+' cm' in an,('pelve medida sumiu',onde,an[:260]))
            ok(not r['out'],('caiu em "Outros achados"',onde,r['out']))
            if alt:
                ok('chado morfológico: ' in co or 'chados morfológicos: ' in co,('achado renal fora da conclusão',onde,r['conc'])); ok('chado morfológico' in r['app'] or 'chados morfológicos' in r['app'],('achado renal fora da conclusão do app',onde,r['app'][:200]))
                ok('Ausência de alterações' not in co and ANA[tit] not in an,('normal ao lado do achado',onde,co[:200]))
                if a23: ok(('dilatação do trato urinário (UTD A2-3'+(('; pelve de '+('%.1f'%(mm/10)).replace('.',',')+' cm') if fx in('a1','a23') else '')+')') in co and 'dilatação urinária A2-3' in r['app'] and 'UTD A2-3' in an and co.count('UTD')==1 and not re.search('cálices|ureter|parênquima|bexiga',co+r['app']),('A2-3',onde,co[:200]))
                else:
                    ok('A2-3' not in co+an+r['app'],('A2-3 sem critério',onde,co[:200],an[:200]))
                    for c,t in termos[:3]:
                        if c: ok(t in co.lower() and t in r['app'].lower(),('termo fora da conclusão',onde,t,co[:200]))
                    if bex: ok('bexiga de aspecto anormal' in co.lower(),('bexiga fora da conclusão',onde,co[:200]))
                    if fx=='a1': comp=f['eCal']=='nao' and f['ePar2']=='norm' and f['eUreUTD']=='norm' and f['eBexUTD']=='norm'; ok(('dilatação do trato urinário (UTD A1; pelve de '+('%.1f'%(mm/10)).replace('.',',')+' cm)' in co)==comp and ('pelve renal na faixa UTD A1' in co)==(not comp),('A1',onde,co[:200]))
                ok(r['sug']==('avaliação em medicina fetal.' if a23 or par or ure or bex or f['eCal']=='per' else SGN),('sugestão',onde,r['sug']))   # R15.39
            else:
                ok('morfológico' not in co and 'morfológico' not in r['app'] and ANA[tit] in an and 'achados descritos a seguir' not in an,('medida normal virou achado',onde,co[:200],an[:200])); ok('Líquido amniótico normal.' in r['conc'],('líquido normal sumiu',onde,r['conc'])); ok(r['sug']=='',('sugestão sem achado',onde,r['sug']))
                if tit=='morfo': ok('Ausência de alterações morfológicas evidentes nas estruturas adequadamente avaliadas.' in r['conc'],('frase da anatomia sumiu',onde,r['conc']))
            m=re.search(r'pendente \((.+?)\)',an)
            if m:
                p=m.group(1); k=p.replace(' e ',', ').split(' não ')[0].split(', '); ok(p.endswith('não avaliados' if len(k)>1 or k==['cálices'] else ('não avaliada' if k==['bexiga'] else 'não avaliado')) and (len(k)==1 or ' e '+k[-1] in p),('concordância',onde,p))
            ok(not re.search(r'; [A-Z][a-zà-ú]',an),('maiúscula depois do ponto e vírgula',onde,an[:200])); pe=perdeu(r['cru'],r['n']); ok(not pe,('desenho perdeu',onde,pe[:2]))
    for mb,oli,e in (('','','cálices, parênquima, ureter e bexiga não avaliados; maior bolsão de líquido não medido'),('','sim','cálices, parênquima, ureter e bexiga não avaliados; oligoâmnio de origem urinária não confirmado'),('1.0','','cálices, parênquima, ureter e bexiga não avaliados; origem do oligoâmnio não avaliada'),('4.5','','cálices, parênquima, ureter e bexiga não avaliados')):
        r=q.evaluate(RJ,dict(sem=22,b=dict(BIO[22],mbv=mb,eOligoUrin=oli),tit='obst',L=[dict(ePel='0.5')],z=Z))[0]; ok('pendente ('+e+').' in ' '.join(r['an']) and e in r['ld'],('pendência do líquido',mb,oli,r['an']))
    # medida do ureter em cm é só registro; origem urinária marcada com oligoâmnio não some
    r=q.evaluate(RJ,dict(sem=22,b=BIO[22],tit='morfo',L=[dict(eUre='0.5'),dict(ePel='0.3',eUre='0.5')],z=Z)); ok(all('Ureter medindo 0,50 cm.' in ' '.join(x['an']) and 'Ausência de alterações morfológicas evidentes nas estruturas adequadamente avaliadas.' in x['conc'] for x in r),('ureter medido',r[0]['conc']))
    r=q.evaluate(RJ,dict(sem=22,b=dict(BIO[22],mbv='1.0',eOligoUrin='sim'),tit='obst',L=[{}],z=Z))[0]; ok('Oligoâmnio com suspeita de origem urinária.' in r['an'] and any(x.startswith('Oligoâmnio') for x in r['conc']),('origem urinária',r['an'],r['conc']))
    r=q.evaluate(RJ,dict(sem=22,b=dict(BIO[22],eBexUTD='norm'),tit='morfo',L=[dict(eBex='4',eBexUTD='norm',ePel='0.3')],z=Z))[0]; ok('requer revisão' not in ' '.join(r['an'])+r['ld'] and 'Classificação UTD indeterminada neste exame' in ' '.join(r['an']) and 'megacistia' in ' '.join(r['conc']),('discordância da bexiga',r['an'],r['conc']))
    r=q.evaluate(RJ,dict(sem=22,b=dict(BIO[22],mFoco='pres'),tit='obst',L=[dict(eUre='0.8',eCal='cen'),dict(eUre='0.8')],z=Z)); a=r[0]['an']; ok([x.split()[0] for x in a]==['Estruturas','Dilatação','Ureter','Marcadores'],('ordem das linhas',a)); ok(r[1]['an'][-2:]==['Ureter medindo 0,80 cm.','Marcadores observados: foco ecogênico intracardíaco.'],('ordem das linhas',r[1]['an']))
    for t in ('morfo','obst'):
        r=q.evaluate(RJ,dict(sem=22,b=dict(BIO[22],bFL='2.9'),tit=t,L=[{}],z=Z))[0]; ok('Osso longo abaixo do percentil 3: fêmur.' in ' '.join(r['an']),('nome do osso',t,r['an']))
    # ---- (b) medida isolada
    AU='Ausência de alterações morfológicas evidentes nas estruturas adequadamente avaliadas; '; CE='cerebelo com diâmetro transverso acima do esperado para a idade gestacional'
    for f,e in ((dict(eDbo='4.5'),'diâmetro biocular acima do percentil 90'),(dict(eDbo='2.6'),'diâmetro biocular abaixo do percentil 10'),(dict(eCer='3.4'),CE),(dict(eCT='14.4'),'relação entre as circunferências torácica e abdominal no limite inferior'),(dict(eDbo='4.5',eCer='3.4'),CE+' e diâmetro biocular acima do percentil 90')):
        a,b=[q.evaluate(RJ,dict(sem=22,b=BIO[22],tit=t,L=[f],z=Z))[0] for t in ('morfo','obst')]; ok(AU+e+'.' in a['conc'] and 'chado morfológico' not in ' '.join(a['conc']),('medida isolada',f,a['conc'])); ok('achados descritos a seguir' in ' '.join(b['an']) and 'morfológic' not in ' '.join(b['conc']),('medida isolada no obstétrico',f,b['conc']))
    r=q.evaluate(RJ,dict(sem=22,b=BIO[22],tit='morfo',L=[dict(eDbo='4.5',ePel='0.8')],z=Z))[0]; ok('Ausência' not in ' '.join(r['conc']) and 'A2-3' in ' '.join(r['conc']) and 'Diâmetro biocular de 4,50 cm' in ' '.join(r['an']),('medida isolada com achado',r['conc']))
    # ---- (c) não caracterizada
    NC=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.sem; $('dias').value=0; IGSRC=a.sem<14?'ccn':'usant'; run(); Object.keys(a.b).forEach(k=>$(k).value=a.b[k]); run(); document.querySelector('#segTit button[data-t="morfo"]').click(); $('bWord').click(); return a.L.map(l=>{ WX.set(a.c,l); const n=WX.arruma(); return {c:n.conc.filter(x=>/caracterizad/.test(x)),b:n.corpo.filter(x=>x.r&&/^Não caracterizad/.test(x.p)).map(x=>x.r+': '+x.p)}; }); }"""
    E2={('sFace',):'face não caracterizada',('sCol',):'coluna não caracterizada',('sFace','sCol'):'face e coluna não caracterizadas',('sTor',):'tórax e coração não caracterizados',('sAbd',):'abdome não caracterizado',('sMem',):'membros não caracterizados',('sSNC',):'crânio e sistema nervoso central não caracterizados',('sFace','sTor'):'face, tórax e coração não caracterizados',('sSNC','sFace','sMem'):'crânio, sistema nervoso central, face e membros não caracterizados'}
    E1={('sFace',):'face não caracterizada',('sColMem',):'coluna e membros não caracterizados',('sAbd1',):'abdome não caracterizado',('sFace','sColMem'):'face, coluna e membros não caracterizados'}
    B1={'Face':'a','Coluna':'a','Tórax e coração':'os','Abdome':'o','Membros':'os','Crânio e sistema nervoso central':'os','Coluna e membros':'os'}
    for sem,c,b,E in ((22,'nc2',BIO[22],E2),(12,'nc1',dict(rCCN='6.0',semBcf='pres',rTN='0.15'),E1)):
        K=list(E); R=q.evaluate(NC,dict(sem=sem,b=b,c=c,L=[list(k) for k in K]))
        for k,r in zip(K,R): ok(len(r['c'])==1 and r['c'][0].endswith('; '+E[k]+' nas condições do exame.'),('não caracterizada: conclusão',k,r['c'])); ok(len(r['b'])==len(k) and all(x.split(': ')[1]=='Não caracterizad'+B1[x.split(': ')[0]]+' nas condições do exame.' for x in r['b']),('não caracterizada: texto',k,r['b']))
    # com achado morfológico a frase "Ausência…" não sai: a estrutura não caracterizada continua na conclusão, depois dos achados, como item próprio
    for sem,c,b,L,e in ((22,'nc2',dict(BIO[22],ePel='0.8'),['sCol'],'Coluna não caracterizada nas condições do exame.'),(22,'nc2',dict(BIO[22],eAtr='1.2'),['sFace','sTor'],'Face, tórax e coração não caracterizados nas condições do exame.'),(12,'nc1',dict(rCCN='6.0',semBcf='pres',eBex='0.9'),['sFace'],'Face não caracterizada nas condições do exame.')):
        r=q.evaluate(NC.replace("c:n.conc.filter(x=>/caracterizad/.test(x))","c:n.conc"),dict(sem=sem,b=b,c=c,L=[L]))[0]['c']; ok(e in r and any('chado morfológico' in x for x in r[:r.index(e)]) and 'Ausência' not in ' '.join(r),('limitação com achado',L,r))
    r=q.evaluate(RJ,dict(sem=22,b=BIO[22],tit='morfo',L=[dict(ePel='0.8'),dict(ePel='0.3'),dict(ePel='0.5',eCal='nao',ePar2='norm',eUreUTD='norm',eBexUTD='norm'),dict(eDbo='4.5')],z=Z)); t=[' '.join(x['an']) for x in r]; ok(not re.search(r'APRPD|\bp\d+',' '.join(t)) and 'definida por: diâmetro anteroposterior da pelve renal na faixa A2-3. Diâmetro anteroposterior da pelve renal de 0,80 cm.' in t[0] and 'Pelve renal com diâmetro anteroposterior de 0,30 cm, abaixo' in t[1] and 'UTD A1 (diâmetro anteroposterior da pelve renal de 0,50 cm).' in t[2] and 'acima do percentil 90 para a idade gestacional (Sukonpan 2008)' in t[3],('por extenso',t))
    # ---- (d) colo aberto, membranas protrusas e anomalia são achados desta paciente: corrigir a IG para o 1º trimestre esconde a aba, mas não apaga o achado do laudo
    HJ=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=28; $('dias').value=0; IGSRC='mao'; run(); a.m.forEach(i=>{$(i).checked=true;}); run(); $('sem').value=a.sem; run(); $('rCCN').value=a.ccn; $('semBcf').value='pres'; run(); $('bWord').click(); WX.titulo(a.tit); const n=WX.arruma(); $('wxX').click(); return [n.conc,CTX]; }"""
    for m,e in ((['cAb'],'Colo uterino aberto em toda a extensão — achado que requer avaliação obstétrica imediata.'),(['cProt'],'Membranas protrusas pelo orifício externo do colo uterino — achado que requer avaliação obstétrica imediata.'),(['cAb','cProt'],'Colo uterino aberto em toda a extensão, com membranas protrusas pelo orifício externo — achado que requer avaliação obstétrica imediata.')):
        for sem,ccn,tit in ((10,'3.2','obst'),(12,'5.8','morfo')):
            r=q.evaluate(HJ,dict(m=m,sem=sem,ccn=ccn,tit=tit)); ok(r[1]=='B' and r[0][0]==e,('colo aberto some ao corrigir a IG',m,sem,r[0][:2]))
    r=q.evaluate(HJ,dict(m=['anom'],sem=12,ccn='5.8',tit='morfo')); ok(any('Anomalia congênita marcada' in x for x in r[0]) and 'Ausência de alterações' not in ' '.join(r[0]),('anomalia some ao corrigir a IG',r[0]))
    # ---- óbito: medida sem percentil e sem "pequeno para a idade"; achado que não depende da idade continua
    OJ=r"""(f)=>{ $('bRst').click(); setModo('bio'); $('sem').value=33; $('dias').value=0; IGSRC='usant'; run(); $('bCC').value='25'; $('bFL').value='5.2'; Object.keys(f).forEach(k=>$(k).value=f[k]); $('obito').checked=true; run(); $('bWord').click(); const n=WX.arruma(), ld=$('ldT').textContent; $('wxX').click(); return [n.corpo.map(x=>typeof x==='string'?x:JSON.stringify(x)).join(' '),n.conc.join(' '),ld]; }"""
    for f,mede,fica in ((dict(eCer='2.3'),'Cerebelo com diâmetro transverso de 2,30 cm.',None),(dict(eCer='6.0'),'Cerebelo com diâmetro transverso de 6,00 cm.',None),(dict(eDbo='4.0'),'Diâmetro biocular de 4,00 cm.',None),(dict(eDbo='7.0',eDio='3.4'),'Distância interocular de 3,40 cm.',None),(dict(eDio='0.9',eAtr='1.6'),'Distância interocular de 0,90 cm.','ventriculomegalia')):
        r=q.evaluate(OJ,f); T=' '.join(r); ok(mede in r[0] and mede in r[2] and not re.search(r'percentil|\bp\d+\b|esperado|cerebelo pequeno|interocular (abaixo|acima)',T) and 'bito fetal' in r[1] and (fica is None)==('morfológico' not in r[1]) and (not fica or fica in r[1]) and ((' achados descritos a seguir' in r[0])==bool(fica)),('óbito: tamanho pela idade',f,r[:2]))
    r=q.evaluate(OJ,dict(bCA='26')); ok(not re.search(r'pequeno para a idade|percentil|\bp\d+\b',' '.join(r)) and '26,0 cm' in r[0],('óbito: CA sem percentil',r))
    # ---- (e) incisura sozinha
    r=q.evaluate("()=>{ $('bRst').click(); setModo('bio'); $('sem').value=30; $('dias').value=0; IGSRC='usant'; $('bDBP').value='7.6'; $('incD').value='pres'; $('incE').value='pres'; run(); $('bWord').click(); const o=[WX.arruma().titulo,$('wxMod').innerText,$('ldT').textContent.split('\\n')[0]]; $('wxX').click(); return o; }"); ok(r[0]=='Ultrassonografia obstétrica com Doppler' and 'com Doppler' in r[1] and 'com Doppler' in r[2],('incisura no título',r))
    # ---- (f) começar novo laudo e celular deitado
    AB="(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=22; $('dias').value=0; IGSRC='mao'; run(); Object.keys(a).forEach(k=>$(k).value=a[k]); run(); document.querySelector('.tab[data-p=\"p3\"]').click(); $('bWord').click(); $('wxNome').value='Ana'; $('wxIdade').value='30'; WX.set('plLoc',['anterior']); $('wxGerar').click(); }"
    q.evaluate(AB,BIO[22]); ok(q.evaluate("()=>document.querySelector('.tab.on').dataset.p")=='p3',('estava na aba Laudo',)); q.evaluate("()=>$('lvProx').click()"); q.wait_for_timeout(100); r=q.evaluate("()=>[document.querySelector('.tab.on').dataset.p,document.querySelector('.pane.on').id,$('sem').value,scrollY,$('undoBar').className]"); ok(r==['p0','p0','',0,'undoBar on'],('começa pela Datação',r)); q.evaluate("()=>$('undoBt').click()"); ok(q.evaluate("()=>[$('sem').value,$('bDBP').value]")==['22','5.3'],('desfazer',)); q.evaluate("()=>localStorage.clear()")
    for w,h in ((956,440),(844,390),(667,375)):
        q.set_viewport_size({'width':w,'height':h}); q.evaluate(AB,BIO[22]); r=q.evaluate("()=>{ const g=i=>$(i).getBoundingClientRect(), a=[g('lvPdf'),g('lvWord'),g('lvProx')]; return {linha:a.every(x=>Math.abs(x.top-a[0].top)<1),alt:Math.min(...a.map(x=>x.height)),dentro:a.every(x=>x.top>0&&x.bottom<=innerHeight&&x.left>=0&&x.right<=innerWidth),solto:a[1].left-a[0].right>=8&&a[2].left-a[1].right>=8,folha:g('lvBd').height/innerHeight,aviso:$('lvAv').hidden||g('lvAv').width>w0()}; function w0(){ return innerWidth*.9; } }"); ok(r['linha'] and r['alt']>=44 and r['dentro'] and r['solto'] and r['folha']>=.54 and r['aviso'],('celular deitado',w,h,r)); q.evaluate("()=>{$('lvX').click();$('wxX').click();}")
    q.set_viewport_size({'width':440,'height':956}); q.evaluate(AB,BIO[22]); r=q.evaluate("()=>[$('lvProx').getBoundingClientRect().top>$('lvPdf').getBoundingClientRect().bottom+7,getComputedStyle(document.querySelector('.lvRot')).display]"); ok(r==[True,'block'],('em pé não muda',r))
    # ---- 1º trimestre: saco na mesma unidade no texto e na conclusão; faixa única de FC, e o valor sempre fora dela
    r=q.evaluate("()=>{ $('bRst').click(); setModo('bio'); setViabMode('sac_only'); $('sem').value=6; $('dias').value=0; IGSRC='dum'; run(); setViabMode('sac_only'); $('dmsg').value='2.4'; run(); $('bWord').click(); const n=WX.arruma(); $('wxX').click(); return [n.corpo.filter(x=>typeof x==='string').join(' '),n.conc.join(' ')]; }"); ok('Diâmetro médio de 2,40 cm.' in r[0] and '2,40 cm' in r[1] and ' mm' not in r[0]+r[1],('saco em cm',r))
    SB={6:(96,124),6.5:(105,143),7:(113,157),7.5:(136,168),8:(148,176),8.5:(158,183),9:(164,186),9.5:(155,191),10:(151,179)}   # Silva & Bailão 2000, -2DP e +2DP
    R=q.evaluate("()=>{ const o=[]; for(let d=50;d<70;d++) for(const v of [100,112,130,147,157,163,177,184,187,192,200]){ $('bRst').click(); setModo('bio'); $('sem').value=Math.floor(d/7); $('dias').value=d%7; IGSRC='ccn'; run(); const t=fcfTextos(getGA(),v); o.push([d,v,t.corpo,t.conc]); } return o; }")
    for d,v,c,k in R:
        g=d/7; x,y=SB[math.floor(g*2)/2],SB[min(14,math.floor(g*2+.5)/2)]; lo,hi=min(x[0],y[0]),max(x[1],y[1])
        if d<=56 and v<110: ok('110 bpm' in c,('FC: limite de 110',d,v,c)); continue
        fora=(v<x[0] and v<y[0]) or (v>x[1] and v>y[1]); m=re.search(r'\((\d+) a (\d+) bpm\)',c); ok(' ou ' not in c+(k or '') and bool(m)==fora==(k is not None) and (not fora or ((int(m.group(1)),int(m.group(2)))==(lo,hi) and not lo<=v<=hi and ('abaixo' if v<lo else 'acima') in c)),('FC: faixa única',d,v,c,(lo,hi)))
    # ---- (g) sorteio com os campos que o grupo 72 não sorteava: nada se perde, texto limpo, achado marcado na conclusão
    q.evaluate("()=>localStorage.clear()"); rnd=random.Random(1533); i=n=0; XX=(('eUreUTD',['norm','dil']),('eBexUTD',['norm','alt']),('ePar2',['norm','fino','eco']),('eCal',['nao','cen','per']),('eOligoUrin',['sim','nao']),('eUre',['0.4','0.8']),('eCT',['12','16','20','25']),('eEix',['45','75']),('eDio',['1.2','2.0','3.1']),('mCpc',['pres']),('plForma',['bilob','acess']),('incD',['pres','aus']),('incE',['pres','aus']))
    while n<110:
        i+=1; a=_aleat(rnd,i)
        if a['sem']<14: continue
        for k,v in XX:
            if rnd.random()<.28: a['f'][k]=rnd.choice(v)
        r=q.evaluate(_JL,a)
        if not r: continue
        n+=1; f=a['f']; T=tudo(r['N']); co=' '.join(r['N']['conc']); onde=(i,a['sem'],r['tipo'],{k:f[k] for k,_ in XX if k in f}); pe=perdeu(r['cru'],r['N']); ok(not pe,('sorteio: perdeu',onde,pe[:2]))
        ok(not re.search(r'undefined|NaN|null|\[object|  |\.\.|;;| ,| \.|\( |\(\)|: \.|não avaliados não|UTD UTD',T),('sorteio: texto sujo',onde,(re.search(r'.{30}(undefined|NaN|null|  |\.\.|;;| ,| \.|\(\)).{0,20}',T) or [''])[0]))
        a23='UTD A2-3' in co
        for c,t in ((f.get('eUreUTD')=='dil','ureter dilatado'),(f.get('ePar2')=='fino','parênquima renal afilado'),(f.get('ePar2')=='eco','parênquima renal hiperecogênico'),(f.get('eCal')=='cen','cálices centrais'),(f.get('eCal')=='per','cálices periféricos')):
            if c: ok(t in T.lower() and (a23 or t in co.lower()),('sorteio: marcado e fora do laudo ou da conclusão',onde,t,co[:300]))
        ok(r['h']==0 and r['larg']<=0,('sorteio: peça invisível ou folha larga',onde,r['h'],r['larg']))
    ok(not er,('erro de JavaScript',er[:3])); q.close(); grupo('74 Auditoria do laudo novo: trato urinário, medidas isoladas, concordância, celular deitado (R15.33)',N[0],F)

def g_r1534(pg0):
    """Grupo 75 (R15.34): achados com um toque. (a) nada marcado = laudo normal, sem nenhum desses nomes; (b) cada marca entra na descrição e na
    conclusão (circular, só na descrição), com oráculo escrito à mão; malformação substitui a frase normal da região nos quatro modelos;
    (c) a marca do exame e a da folha são a mesma, nos dois sentidos; (d) fechar para corrigir não apaga, "Nova paciente" apaga, Desfazer devolve;
    (e) medida ao lado do diagnóstico = a do corpo; (f) toque de verdade, larguras; (g) sorteio: nada se perde e o marcado está lá."""
    import itertools, random; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300)
    BIO={12:dict(rCCN='6.2',semBcf='pres',rTN='0.16'),22:dict(bDBP='5.3',bCC='19.8',bCA='17.3',bFL='3.8',eUme='3.6',mbv='4.5'),32:dict(bDBP='8.1',bCC='29.6',bCA='27.8',bFL='6.1',mbv='4.5'),8:dict(rCCN='1.9',semBcf='pres')}
    AB=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.sem; $('dias').value=0; IGSRC=a.sem<14?'ccn':'usant'; run(); if(CTX==='B') document.querySelector('.viaViabBtn[data-viab="tv"]').click(); Object.keys(a.b).forEach(k=>{const e=$(k); if(e.type==='checkbox') e.checked=true; else e.value=a.b[k];}); run(); document.querySelector('#segTit button[data-t="'+a.tit+'"]').click(); $('bWord').click(); if(WX.campos().indexOf('plLoc')>=0) WX.set('plLoc',['anterior']); const mA=document.querySelector('.wxMais'); mA&&mA.click(); }"""
    LE=r"""()=>{ const c=WX.monta(), n=WX.arruma(c), S={}; let s=''; n.corpo.forEach(x=>{ if(x.h) s=x.h; else (S[s]=S[s]||[]).push(typeof x==='string'?x:x.p!==undefined?x.r+': '+x.p:(x.lin||x.cab||x.tab).join('|')); }); return {S:S,conc:n.conc,sug:n.sug,cru:c,n:n,ld:$('ldT').textContent,cc:$('ldConc').textContent,tit:n.titulo}; }"""
    def roda(sem,tit,w={},b={}):
        q.evaluate(AB,dict(sem=sem,tit=tit,b=dict(BIO[sem],**b)))
        for k,v in w.items(): q.evaluate("(a)=>WX.set(a[0],a[1],a[2]===null?undefined:a[2])",[k,v[0],v[1]] if isinstance(v,tuple) else [k,v,None])
        r=q.evaluate(LE); r['corpo']=' '.join(x for L in r['S'].values() for x in L); r['co']=' '.join(r['conc']); q.evaluate("()=>$('wxX').click()"); return r
    LAC='______'; SG='correlação clínica e seguimento conforme protocolo assistencial.'; VIT='Gestação única, com vitalidade fetal presente.'; NOMES=re.compile(r'ecogênico|hiperecogênico|cisto|acessório|bilobada|velamentosa|umbilical única|circular|hematoma|descolamento da|mioma|malforma|hidropisia|extrass|arritmia',re.I)
    # ---- (a) nada marcado
    for sem,tit in ((22,'morfo'),(32,'obst'),(12,'morfo'),(8,'obst')):
        r=roda(sem,tit); ok(not NOMES.search(r['corpo']+' '+r['co']) and LAC not in r['corpo'].replace('Diâmetro',''),('nada marcado',sem,(NOMES.search(r['corpo']+r['co']) or [''])[0])); ok(sem==8 or VIT in r['conc'],('vitalidade',sem,r['conc']))
    # ---- (b) uma marca de cada vez: seção, frase do corpo, item da conclusão, sugestão, continua com "Gestação única"?
    A='Marcador ultrassonográfico: '
    E=[('marc',['foco'],'Anatomia','Marcadores observados: foco ecogênico intracardíaco.',A+'foco ecogênico intracardíaco.',SG,1),('marc',['int'],'Anatomia','Marcadores observados: intestino hiperecogênico.',A+'intestino hiperecogênico.','avaliação em medicina fetal.',1),('marc',['cpc'],'Anatomia','Marcadores observados: cisto de plexo coroide.',A+'cisto de plexo coroide.',SG,1),
      ('plc',['bilob'],'Placenta, cordão e líquido','Placenta bilobada.','Placenta bilobada.','pesquisa de vasa prévia por via transvaginal com Doppler colorido.',1),('plc',['acess'],'Placenta, cordão e líquido','Lobo placentário acessório (placenta sucenturiada).','Lobo placentário acessório (placenta sucenturiada).','pesquisa de vasa prévia por via transvaginal com Doppler colorido.',1),('plc',['velam'],'Placenta, cordão e líquido','Inserção velamentosa do cordão umbilical.','Inserção velamentosa do cordão umbilical.','pesquisa de vasa prévia por via transvaginal com Doppler colorido.',1),
      ('plc',['auu'],'Placenta, cordão e líquido','Cordão umbilical com dois vasos (artéria umbilical única).','Achado morfológico: artéria umbilical única.',SG,0),('plc',['circ'],'Placenta, cordão e líquido','Cordão umbilical com três vasos. Circular cervical de cordão observada neste exame.',None,'',1),
      ('plc',['hem'],'Placenta, cordão e líquido','Hematoma placentário.','Hematoma placentário.',SG,0),('plc',['dpp'],'Placenta, cordão e líquido','Imagem sugestiva de descolamento da placenta (hematoma retroplacentário).','Imagem sugestiva de descolamento da placenta (hematoma retroplacentário) — achado que requer avaliação obstétrica imediata.','',0),('mio','um','Útero','Mioma uterino.','Mioma uterino.','',1),('mio','var','Útero','Miomas uterinos.','Miomas uterinos.','',1)]
    for sem,tit in ((22,'morfo'),(32,'obst'),(32,'morfo'),(22,'obst')):
        for k,v,sec,co,cc,sg,vit in E:
            r=roda(sem,tit,{k:v}); on=(sem,tit,v); ok(co in ' '.join(r['S'].get(sec,[])),('não entrou na descrição',on,r['S'].get(sec))); ok(not r['S'].get('Outros achados'),('caiu em outros achados',on))
            ok((cc in r['conc']) if cc else not NOMES.search(r['co']),('conclusão',on,r['conc'])); ok(r['sug']==sg,('sugestão',on,r['sug'])); ok((VIT in r['conc'] and 'Líquido amniótico normal.' in r['conc'])==bool(vit),('vitalidade ao lado do achado',on,r['conc']))
            if cc: ok(r['conc'][0]==cc and r['co'].count(cc)==1,('achado primeiro, uma vez',on,r['conc']))
            if tit=='morfo': ok(('Ausência de outras alterações' in r['co'])==(k=='marc' or v==['auu']) and 'alterações morfológicas evidentes' in r['co'],('frase da anatomia',on,r['conc']))
            if k=='marc' or v[0] in('bilob','acess','velam','auu'): ok(cc.lower() in r['cc'].lower().replace('conclusão','') and co.split(' (')[0].lower() in r['ld'].lower() or v==['auu'],('texto do app',on,r['cc']))
    # combinações
    r=roda(32,'obst',{'marc':['foco','int'],'plc':['acess','circ','hem'],'mio':'var','mioL':'fun','mioM':'4.25'}); ok(r['conc'][:4]==['Achados morfológicos: 2 marcadores de aneuploidia (foco ecogênico intracardíaco e intestino hiperecogênico).','Lobo placentário acessório (placenta sucenturiada).','Hematoma placentário.','Miomas uterinos, o maior no fundo uterino, medindo 4,25 cm.'],('combinação',r['conc'])); ok('ircular' not in r['co'],('circular na conclusão',r['co']))
    r=roda(32,'obst',{'plc':['dpp']},{'cAb':1}); ok(r['conc'][0].startswith('Colo uterino aberto') and r['conc'][1].startswith('Imagem sugestiva de descolamento'),('ordem da urgência',r['conc']))
    for m,l,e in (('3','ant','Mioma uterino na parede anterior, medindo 3,0 cm.'),('','pos','Mioma uterino na parede posterior.'),('2.5','','Mioma uterino, medindo 2,5 cm.'),('1.25','ld','Mioma uterino na parede lateral direita, medindo 1,25 cm.'),('0','le','Mioma uterino na parede lateral esquerda.'),('6','ist','Mioma uterino na região do istmo, medindo 6,0 cm.')):
        for sem,tit in ((32,'obst'),(12,'morfo'),(8,'obst')): r=roda(sem,tit,{'mio':'um','mioL':l,'mioM':m}); ok(e in r['conc'] and e in r['corpo'] and ', com morfologia preservada' not in r['corpo'],('mioma',sem,m,l,r['conc']))
    ok(q.evaluate("(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a; $('dias').value=0; IGSRC='mao'; run(); $('bWord').click(); document.querySelector('.wxMais').click(); const v=!!document.querySelector('[data-v=\"dpp\"]'), h=!!document.querySelector('[data-v=\"hem\"]'); $('wxX').click(); return [v,h]; }",19)==[False,True],('descolamento antes de 20 semanas',)); ok(q.evaluate("()=>{ $('sem').value=20; run(); $('bWord').click(); document.querySelector('.wxMais').click(); const v=!!document.querySelector('[data-v=\"dpp\"]'); $('wxX').click(); return v; }"),('descolamento a partir de 20',))
    # malformações
    M={'anen':('Crânio e sistema nervoso central','anencefalia','Calota craniana'),'fen':('Face','fenda labial','rbitas, perfil'),'esp':('Coluna','espinha bífida','Coluna vertebral sem'),'car':('Tórax e coração','cardiopatia estrutural','Tórax de conformação'),'hdc':('Tórax e coração','hérnia diafragmática','Tórax de conformação'),'onf':('Abdome','onfalocele','arede abdominal íntegra'),'gas':('Abdome','gastrosquise','arede abdominal íntegra'),'pe':('Membros','pé torto','embros superiores e inferiores'),'pol':('Membros','polidactilia','embros superiores e inferiores')}
    up=lambda s:s[0].upper()+s[1:]
    for z,(reg,nm,nor) in M.items():
        r=roda(22,'morfo',{'mal':[z]}); a=r['S']['Anatomia']; ok(reg+': '+up(nm)+'.' in a and nor not in ' '.join(a) and len(a)==6,('região no morfológico',z,a)); ok(r['conc'][0]=='Malformação fetal: '+nm+'.' and 'Ausência' not in r['co'] and r['sug']=='avaliação em medicina fetal'+{'esp':', com neurossonografia fetal','car':', com ecocardiografia fetal','hdc':', com ecocardiografia fetal','onf':', com ecocardiografia fetal'}.get(z,'')+'.' and VIT not in r['conc'],('conclusão da malformação',z,r['conc'],r['sug']))
        r=roda(32,'obst',{'mal':[z]}); a=r['S']['Anatomia']; ok(a==['Estruturas fetais avaliadas, com os achados descritos a seguir.',up(nm)+'.'] and r['conc'][0]=='Malformação fetal: '+nm+'.',('malformação no obstétrico',z,a,r['conc']))
        reg1={'Coluna':'Coluna e membros','Membros':'Coluna e membros'}.get(reg,reg); r=roda(12,'morfo',{'mal':[z]}); a=r['S']['Anatomia']; ok(reg1+': '+up(nm)+'.' in a and r['conc'][0]=='Malformação fetal: '+nm+'.' and 'Ausência' not in r['co'],('malformação no 1º trimestre',z,a,r['conc']))
        r=roda(32,'obst',{'mal':[z]},{'obito':1}); ok('Malformação fetal: '+nm+'.' in r['conc'] and r['conc'][0].startswith('Óbito fetal') and up(nm)+'.' in r['corpo'] and not re.search('percentil',r['co']),('malformação no óbito',z,r['conc']))
    r=roda(22,'morfo',{'mal':['pe','fen','hid']}); ok(r['conc'][:2]==['Malformações fetais: fenda labial e pé torto.','Hidropisia fetal.'] and 'Hidropisia fetal.' in r['S']['Anatomia'] and r['sug']=='avaliação em medicina fetal em curto prazo, com ecocardiografia fetal.',('várias',r['conc'],r['S']['Anatomia']))
    r=roda(22,'morfo',{'mal':(['out'],'agenesia de corpo caloso.')}); ok(r['conc'][0]=='Malformação fetal: agenesia de corpo caloso.' and 'Outra malformação: agenesia de corpo caloso.' in r['S']['Anatomia'],('outra',r['conc'],r['S']['Anatomia']))
    r=roda(22,'morfo',{'mal':['car']},{'eAtr':'1.1','eCT':'12'}); ok(any(x.startswith('Tórax e coração: Cardiopatia estrutural; relação circunferência') for x in r['S']['Anatomia']) and r['conc'][:2]==['Malformação fetal: cardiopatia estrutural.','Achados morfológicos: ventriculomegalia leve (1,1 cm) e tórax pequeno.'],('malformação e medida',r['conc'],r['S']['Anatomia']))
    r=roda(22,'morfo',{'mal':['fen'],'nc2':['sFace','sCol']}); ok('Face: Fenda labial.' in r['S']['Anatomia'] and 'Coluna não caracterizada nas condições do exame.' in r['conc'] and 'Face' not in r['co'].replace('Face:',''),('não caracterizada com malformação',r['conc']))
    r=roda(32,'obst',{'mal':['gas']},{'bCA':'24.5'}); ok('em feto com anomalia congênita' in r['co'] and 'estrição de crescimento' not in r['co'],('critérios de crescimento com anomalia',r['conc']))
    for sem,tit in ((22,'morfo'),(32,'obst')): r=roda(sem,tit,{},{'anom':1}); ok('nomalia congênita marcada no exame' in ' '.join(r['S']['Anatomia']) and any('Anomalia congênita marcada no exame: '+LAC in x for x in r['conc']),('anomalia sem dizer qual aparece no texto',sem,r['S']['Anatomia'][:1])); r=roda(sem,tit,{'mal':['onf']},{'anom':1}); ok('marcada no exame' not in r['corpo']+r['co'],('anomalia especificada',sem,r['conc']))
    # digitação dispensada
    for k,v,co,cc in (('vv','aum','Vesícula vitelina aumentada.','Vesícula vitelina aumentada.'),('vv','calc','Vesícula vitelina calcificada.','Vesícula vitelina calcificada.'),('imp','baixa','de implantação baixa, com','Implantação baixa do saco gestacional.'),('desc','alt','Área de descolamento ovular.','Área de descolamento ovular.'),('anx','cd','Cisto no ovário direito.','Cisto no ovário direito.'),('anx','ce','Cisto no ovário esquerdo.','Cisto no ovário esquerdo.')):
        r=roda(8,'obst',{k:v}); ok(co in r['corpo'] and cc in r['conc'] and LAC not in r['corpo']+r['co'] and not r['S'].get('Outros achados'),('1º trimestre sem digitar',k,v,r['conc'],r['corpo'][:300]))
        if k=='desc': ok(r['sug']=='controle ultrassonográfico em 2 a 4 semanas.',('controle do descolamento',r['sug']))
    for v,co,cc in (('ext','com extrassístoles','Extrassístoles fetais.'),('taq','com taquiarritmia','Taquiarritmia fetal.'),('bra','com bradiarritmia','Bradiarritmia fetal.')): r=roda(32,'obst',{'rit':v}); ok(co in ' '.join(r['S']['Feto']) and 'rítmicos' not in ' '.join(r['S']['Feto']) and r['conc'][0]==cc,('ritmo',v,r['conc']))
    # ---- (c) a mesma marca nos dois lugares
    for k,v,i,val in (('marc','foco','mFoco','pres'),('marc','int','mInt','pres'),('marc','cpc','mCpc','pres'),('plc','auu','mAu','pres'),('plc','bilob','plForma','bilob'),('plc','acess','plForma','acess'),('plc','velam','plVel',True)):
        q.evaluate(AB,dict(sem=22,tit='obst',b=BIO[22])); T="(a)=>{ document.querySelector('.wxC[data-k=\"'+a[0]+'\"][data-v=\"'+a[1]+'\"]').click(); const e=$(a[2]); return [e.type==='checkbox'?e.checked:e.value, WX.estado()[a[0]].indexOf(a[1])>=0]; }"
        a=q.evaluate(T,[k,v,i]); b=q.evaluate(T,[k,v,i]); ok(a==[val,True] and b==[False if val is True else '',False],('folha → exame',v,a,b)); q.evaluate("(a)=>{ $('wxX').click(); const e=$(a[0]); if(a[1]===true) e.checked=true; else e.value=a[1]; run(); $('bWord').click(); }",[i,val]); ok(q.evaluate("(a)=>WX.estado()[a[0]].indexOf(a[1])>=0&&document.querySelector('.wxC[data-k=\"'+a[0]+'\"][data-v=\"'+a[1]+'\"]').classList.contains('on')",[k,v]),('exame → folha',v)); q.evaluate("()=>$('wxX').click()")
    q.evaluate(AB,dict(sem=22,tit='obst',b=BIO[22])); r=q.evaluate("()=>{ const c=(k,v)=>document.querySelector('.wxC[data-k=\"'+k+'\"][data-v=\"'+v+'\"]').click(); c('plc','bilob'); c('plc','circ'); c('plc','acess'); return [WX.estado().plc.sort(),$('plForma').value]; }"); ok(r==[['acess','circ'],'acess'],('bilobada e lobo acessório se excluem',r)); q.evaluate("()=>$('wxX').click()")
    q.evaluate(AB,dict(sem=32,tit='obst',b=BIO[32])); r=q.evaluate("()=>{ const o=[]; const c=v=>{document.querySelector('.wxC[data-k=\"mal\"][data-v=\"'+v+'\"]').click(); o.push($('anom').checked);}; c('onf'); c('pe'); c('onf'); c('pe'); return o; }"); ok(r==[True,True,True,False],('anomalia acompanha a malformação',r)); q.evaluate("()=>$('wxX').click()")
    q.evaluate(AB,dict(sem=32,tit='obst',b=dict(BIO[32],anom=1))); r=q.evaluate("()=>{ const f=document.querySelector('.wxF[data-k=\"mal\"]').className, p=$('wxPrev').innerText; const c=v=>document.querySelector('.wxC[data-k=\"mal\"][data-v=\"'+v+'\"]').click(); c('fen'); c('fen'); return [f,/Falta marcar:.*malformação/i.test(p),$('anom').checked]; }"); ok('falta' in r[0] and r[1] and not r[2],('anomalia sem malformação pede qual; sem marca nenhuma, some',r)); q.evaluate("()=>$('wxX').click()")
    # ---- (d) memória
    q.evaluate(AB,dict(sem=32,tit='obst',b=BIO[32])); r=q.evaluate("""()=>{ const c=(k,v)=>document.querySelector('.wxC[data-k="'+k+'"][data-v="'+v+'"]').click(); c('plLoc','posterior'); c('plc','circ'); c('mio','um'); c('mioL','ant'); const m=document.querySelector('.wxN[data-k="mioM"]'); m.value='3'; m.dispatchEvent(new Event('input',{bubbles:true})); c('mal','pe'); c('mal','out'); const t=document.querySelector('.wxT[data-k="mal"]'); t.value='higroma'; t.dispatchEvent(new Event('input',{bubbles:true})); $('wxNome').value='Ana Lima'; const a=WX.arruma().conc.join(' '), g=WX.estado().plGrau;
      $('wxX').click(); $('sem').value=26; $('bCA').value='22'; run(); $('bWord').click(); const b=WX.arruma().conc.join(' '), c2=WX.arruma().corpo.map(x=>typeof x==='string'?x:'').join(' '), g2=WX.estado().plGrau, nm=$('wxNome').value, mem=document.body.innerHTML.indexOf('Ana Lima'); $('wxX').click(); $('bRst').click(); const lim=$('wxMem').value; $('undoBt').click(); const volta=$('wxMem').value!==''; $('bWord').click(); const d=WX.arruma().conc.join(' '); $('wxX').click(); $('bRst').click(); $('sem').value=32; IGSRC='mao'; run(); $('bWord').click(); const n=WX.arruma().conc.join(' ')+' '+JSON.stringify(WX.arruma().corpo); $('wxX').click(); return {a,b,c2,g,g2,nm,mem,lim,volta,d,n,an:$('anom').checked}; }""")
    M1='Malformações fetais: pé torto e higroma.'; M2='Mioma uterino na parede anterior, medindo 3,0 cm.'; ok(all(M1 in r[k] and M2 in r[k] for k in ('a','b','d')) and 'Circular cervical' in r['c2'] and 'Placenta anterior e posterior' in r['c2'],('fechar para corrigir não apaga',r['b'],r['c2'][:200])); ok(r['g']=='I' and r['g2']=='0',('o que não foi tocado continua dependendo da IG',r['g'],r['g2'])); ok(r['lim']=='' and r['volta'] and not r['an'] and not NOMES.search(r['n']),('Nova paciente apaga; Desfazer devolve',r['lim'],r['volta'],r['n'][:200])); ok(r['nm']=='' and r['mem']<0,('nome não fica na página',r['nm'],r['mem']))
    r=q.evaluate("""()=>{ $('bRst').click(); setModo('bio'); $('sem').value=22; $('dias').value=0; IGSRC='mao'; run(); $('bDBP').value='5.3'; run(); $('bWord').click(); document.querySelector('.wxMais').click(); document.querySelector('.wxC[data-k="mal"][data-v="fen"]').click(); $('wxX').click(); document.querySelector('.btL[data-para="mFen"] .btC').click(); $('bWord').click(); const a=[WX.estado().mal.length,$('anom').checked]; $('wxX').click(); return a; }"""); ok(r==[0,False],('desmarcar no exame tira a malformação',r))
    r=q.evaluate("""()=>{ $('bRst').click(); setModo('bio'); $('sem').value=13; $('dias').value=0; IGSRC='mao'; run(); document.querySelector('#segTit button[data-t="morfo"]').click(); $('bWord').click(); document.querySelector('.wxMais').click(); document.querySelector('.wxC[data-k="mal"][data-v="onf"]').click(); $('wxX').click(); const a=$('anom').checked; $('sem').value=22; run(); $('bWord').click(); const o=[a,$('anom').checked,WX.arruma().conc[0]]; $('wxX').click(); return o; }"""); ok(r==[True,True,'Malformação fetal: onfalocele.'],('malformação marcada no 1º trimestre e IG corrigida',r))
    # ---- (e) medida ao lado do diagnóstico
    for sem,b,e in ((22,dict(eAtr='1.1'),'Achado morfológico: ventriculomegalia leve, 1,1 cm.'),(22,dict(eAtr='1.35'),'Achado morfológico: ventriculomegalia moderada, 1,35 cm.'),(22,dict(eAtr='1.8'),'Achado morfológico: ventriculomegalia grave, 1,8 cm.'),(22,dict(eColo='1.6'),'Colo curto, 1,6 cm (achado materno).'),(22,dict(eColo='1.6',cFun=1),'Colo curto com afunilamento, 1,6 cm (achado materno).'),(32,dict(eColo='1.8'),'Comprimento cervical reduzido, 1,8 cm (achado materno).'),(22,dict(cFun=1),'Colo uterino com afunilamento (achado materno).'),(22,dict(eCer='1.7'),'Achado morfológico: cerebelo pequeno, 1,7 cm.'),(22,dict(ePrg='0.7'),'Achado morfológico: prega nucal espessa, 0,7 cm.'),
        (22,dict(eCis='1.2'),'Achado morfológico: cisterna magna aumentada, 1,2 cm.'),(22,dict(ePel='0.8'),'Achado morfológico: dilatação do trato urinário (UTD A2-3; pelve de 0,8 cm).'),(22,dict(ePel='0.5'),'Achado morfológico: pelve renal na faixa UTD A1, 0,5 cm.'),(22,dict(eCal='cen'),'Achado morfológico: dilatação do trato urinário (UTD A2-3).'),(22,dict(eCal='cen',ePel='0.3'),'Achado morfológico: dilatação do trato urinário (UTD A2-3).'),(22,dict(bFL='2.9'),'Achado morfológico: osso longo abaixo do percentil 3 (fêmur).'),(22,dict(eBex='4',ePar='0.4'),'Achados morfológicos: megacistia (4,0 cm) e parede vesical espessada (0,4 cm).'),(22,dict(eDio='0.9'),'Achado morfológico: distância interocular (0,9 cm) abaixo do percentil 10.'),(22,dict(eAtr='1.4',eCer='1.7',ePel='0.8'),'Achados morfológicos: ventriculomegalia moderada (1,4 cm), cerebelo pequeno (1,7 cm) e dilatação do trato urinário (UTD A2-3; pelve de 0,8 cm).'),(12,dict(eBex='0.9'),'Achado morfológico: megabexiga, 9,0 mm.'),(12,dict(eBex='1.8'),'Achado morfológico: megabexiga, 18,0 mm (acima de 15 mm).')):
        r=roda(sem,'morfo' if sem!=32 else 'obst',{},b); ok(e in r['conc'],('medida na conclusão',b,r['conc']))
    # ---- (f) telas
    q.evaluate(AB,dict(sem=22,tit='morfo',b=BIO[22])); q.evaluate("()=>{ document.querySelector('.wxC[data-k=\"mio\"][data-v=\"um\"]').click(); }")
    for w in (320,375,440,820):
        q.set_viewport_size({'width':w,'height':900}); r=q.evaluate("()=>{ const b=$('wxBd'), a=[...document.querySelectorAll('#wxCampos .wxC,#wxCampos .wxMais,#wxCampos .wxN')].map(e=>e.getBoundingClientRect()); return [b.scrollWidth-b.clientWidth,Math.min(...a.map(x=>x.height)),Math.max(...a.map(x=>x.right))<=innerWidth-8,a.length]; }"); ok(r[0]<=0 and r[1]>=38 and r[2] and r[3]>40,('folha em',w,r))
    q.set_viewport_size({'width':440,'height':956}); q.evaluate("()=>$('wxX').click()")
    q.evaluate(AB,dict(sem=32,tit='obst',b=BIO[32])); a=q.evaluate("()=>{ $('wxBd').scrollTop=900; return $('wxBd').scrollTop; }"); q.locator('.wxC[data-k="mio"][data-v="um"]').click(); b=q.evaluate("()=>[$('wxBd').scrollTop,!!document.querySelector('.wxF[data-k=\"mioL\"]'),document.activeElement.tagName]"); ok(abs(b[0]-a)<400 and b[1] and b[2]!='INPUT',('tocar em mioma não pula a tela nem abre o teclado',a,b)); q.evaluate("()=>$('wxX').click()")
    q.evaluate(AB,dict(sem=8,tit='obst',b=BIO[8])); r=q.evaluate("()=>{ document.querySelector('.wxC[data-k=\"mio\"][data-v=\"um\"]').click(); document.body.classList.add('tecl'); const b=$('wxBd'), e=document.querySelector('.wxN[data-k=\"mioM\"]'); b.scrollTop=1e6; const y=Math.round(e.getBoundingClientRect().bottom); document.body.classList.remove('tecl'); return y; }"); ok(r<=560,('com o teclado aberto, o último campo não sobe acima dele',r)); q.evaluate("()=>$('wxX').click()")
    # ---- (g) sorteio com as marcas novas
    rnd=random.Random(1534); i=n=0
    while n<130:
        i+=1; a=_aleat(rnd,i); t1=a['sem']<14; w=a['w']; X=lambda p: rnd.random()<p
        if X(.4): w['mal']=rnd.sample(list(M)+['hid'],rnd.randint(1,3))
        if X(.4): w['mio']=rnd.choice(['um','var']); w['mioL']=rnd.choice(['','ant','fun']); w['mioM']=rnd.choice(['','3','4.25'])
        if not t1:
            if X(.5): w['plc']=rnd.sample(['velam','auu','circ','hem']+(['dpp'] if a['sem']>=20 else [])+[rnd.choice(['bilob','acess'])],rnd.randint(1,4))
            if X(.4): w['marc']=rnd.sample(['foco','int','cpc'],rnd.randint(1,3))
            if X(.3): w['rit']=rnd.choice(['ext','taq','bra'])
        else: w.update({k:v for k,v in (('vv',rnd.choice(['aum','calc'])),('anx',rnd.choice(['cd','ce'])),('imp','baixa'),('desc','alt')) if X(.35)})
        r=q.evaluate(_JL,a)
        if not r: continue
        n+=1; T=tudo(r['N']); co=' '.join(r['N']['conc']); tp=r['tipo']; bo='\n'.join(c if isinstance(c,str) else c.get('p','') for c in r['N']['corpo']); on=(i,a['sem'],tp,{k:v for k,v in w.items() if k in('mal','plc','marc','mio','rit','vv','anx','imp','desc')}); pe=perdeu(r['cru'],r['N']); ok(not pe,('sorteio: perdeu',on,pe[:2]))
        ok(not re.search(r'undefined|NaN|null|\[object|  |\.\.|;;| ,| \.|\(\)|: \.|\) \(',T),('sorteio: texto sujo',on,(re.search(r'.{30}(undefined|NaN|null|  |\.\.|;;| ,| \.|\(\)|\) \().{0,20}',T) or [''])[0])); ok(r['h']==0 and r['larg']<=0,('sorteio: peça invisível ou folha larga',on,r['h'],r['larg']))
        L=[]
        if tp!='ini': L+=[(M[z][1],1,1) for z in w.get('mal',[]) if z!='hid']+([('hidropisia fetal',1,1)] if 'hid' in w.get('mal',[]) else [])
        if w.get('mio'): L.append(('mioma',1,1))
        if tp in('obs','m2'):
            L+=[({'velam':'inserção velamentosa','auu':'artéria umbilical única','circ':'circular cervical','hem':'hematoma placentário','dpp':'sugestiva de descolamento','bilob':'placenta bilobada','acess':'lobo placentário acessório'}[z],1,0 if z=='circ' else 1) for z in w.get('plc',[])]
            L+=[({'foco':'foco ecogênico','int':'intestino hiperecogênico','cpc':'cisto de plexo'}[z],1,1) for z in w.get('marc',[])]
            if w.get('rit') in('ext','taq','bra') and not r['ob']: L.append(({'ext':'extrassístoles','taq':'taquiarritmia','bra':'bradiarritmia'}[w['rit']],1,1))
        for t,bb,cc in L: ok(t in bo.lower() and (t in co.lower())==bool(cc),('sorteio: marcado e fora do lugar',on,t,co[:400]))
        ok(not (w.get('mal') and tp!='ini' and 'Ausência de' in co and 'alterações morfológicas' in co),('sorteio: normal ao lado de malformação',on,co[:300]))
    ok(not er,('erro de JavaScript',er[:3])); q.evaluate("()=>localStorage.clear()"); q.close(); grupo('75 Achados com um toque: descrição e conclusão, exame = folha, memória, medida ao lado do diagnóstico (R15.34)',N[0],F)

def g_r1535(pg0):
    """Grupo 76 (R15.35): menus viram botões e onda "a" sempre normal até o médico marcar outra coisa (regra da R15.36; na R15.35 havia trava). (a) cada botão = a opção do menu, com o mesmo laudo; outro toque desfaz;
    (b) nenhum menu à vista fora a corionicidade e a datação, altura de toque, larguras; (c) marcadores e "demais ausentes"; (d) trato urinário e "restante
    normal", que não passa por cima do que o exame contradiz; (e) onda a no 2º/3º trimestre e (f) no 1º, com oráculo próprio (cor do cartão de cada vaso);
    (g) na folha, os botões e o aviso só quando há outro Doppler alterado; (h) úmero só quando medido; (i) sorteio."""
    import itertools, random; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300)
    q.evaluate(r"""()=>{ window.__ab=(s,o,n)=>{ if(!n) $('bRst').click(); setModo('bio'); $('sem').value=s; $('dias').value=0; IGSRC='mao'; run(); Object.keys(o||{}).forEach(k=>{ const e=$(k); if(e.type==='checkbox') e.checked=!!o[k]; else e.value=o[k]; }); run(); };
      { const t0=window.__ab; window.__ab=(s,o,n)=>{ t0(s,o,n); if(o&&o.rUtD==='3.2') [...document.querySelectorAll('.viaUtBtn[data-via=tv]')].pop().click(); }; }
      window.__tq=(id,v)=>document.querySelector('.btL[data-para="'+id+'"] .btC[data-v="'+v+'"]').click(); window.__on=id=>[...document.querySelectorAll('.btL[data-para="'+id+'"] .btC.on')].map(b=>b.dataset.v).join();
      window.__cor=id=>{ const e=$(id); return e.className.indexOf(' on')<0&&!/\bon\b/.test(e.className)?'':(/bad/.test(e.className)?'bad':/wr/.test(e.className)?'wr':'ok'); }; }""")
    # ---- (a) botão = menu
    CASO={'semBcf':(8,dict(rCCN='1.9')),'vColo':(8,dict(rCCN='1.9',semBcf='aus')),'vDesc':(8,dict(rCCN='1.9',semBcf='pres')),'vDloc':(8,dict(rCCN='1.9',semBcf='pres',vDesc='pres',vDa='2')),'vDpro':(8,dict(rCCN='1.9',semBcf='pres',vDesc='pres')),
      'segTipo':(8,dict(rCCN='1.9',semBcf='aus',segDias='15')),'segViaAnt':(8,dict(rCCN='1.9',semBcf='aus',segDias='15',segTipo='sacsem')),'segBcfAnt':(8,dict(rCCN='1.9',semBcf='aus',segDias='15')),'rON':(12,dict(rCCN='6.2',semBcf='pres',rTN='0.16')),'rDV':(12,dict(rCCN='6.2',semBcf='pres',rTN='0.16')),'rTRdur':(12,dict(rCCN='6.2',semBcf='pres',rTN='0.16',rTR='70')),'plTip':(32,dict(bDBP='8.1',plRec=1))}
    M2=dict(bDBP='5.3',bCC='19.8',bCA='17.3',bFL='3.8',mbv='4.5'); IDS=q.evaluate("()=>Object.keys(BT)"); ok(len(IDS)==45,('quantidade de menus',len(IDS)))
    for i in IDS:
        sem,b=CASO.get(i,(22,dict(M2,cFun=1) if i=='cFunF' else dict(M2,ePel='0.5') if i[0]=='e' else M2)); pre="()=>0"
        if i in('vCav','vFlu','vPrev','vVV'): sem,b=8,(dict(dmsg='1.8') if i=='vVV' else {} if i=='vCav' else dict(vCav='het')); pre="()=>{ $('%s').click(); }"%('vNada' if i!='vVV' else 'vSac')
        for v in q.evaluate("(i)=>btOpcoes(i)",i):
            r=q.evaluate("(a)=>{ __ab(a.s,{}); (%s)(); Object.keys(a.b).forEach(k=>{ const e=$(k); if(e.type==='checkbox') e.checked=true; else e.value=a.b[k]; }); run(); const n0=$(a.i).options[0].value, t0=$('ldT').textContent; $(a.i).value=a.v; if(a.i==='dv'||a.i==='rDV') $(a.i+'Aut').value='m'; run(); const t1=$('ldT').textContent; $(a.i).value=n0; if(a.i==='dv'||a.i==='rDV') $(a.i+'Aut').value=''; run(); const t2=$('ldT').textContent; __tq(a.i,a.v); const t3=$('ldT').textContent, on=__on(a.i), val=$(a.i).value, ap=document.querySelectorAll('.btL[data-para=\"'+a.i+'\"] [aria-pressed=true]').length; __tq(a.i,a.v); return [t1===t3,t0===t2,on,val,ap,$(a.i).value,n0,__on(a.i),$('ldT').textContent===t0]; }"%pre,dict(s=sem,b=b,i=i,v=v))
            ok(r[0] and r[1] and r[2]==v and r[3]==v and r[4]==1,('botão ≠ menu',i,v,r))
            ok(r[5]==r[6] and r[7]=='' and r[8],('outro toque desfaz',i,v,r))
    # o que está ESCRITO no botão, conferido à mão: rótulo → frase que sai no laudo (um rótulo trocado viraria outro diagnóstico)
    ROT={'semBcf':'presente=pres|ausente=aus','vCav':'conteúdo heterogêneo=het|vazia=vaz','vFlu':'presente=sim|ausente=nao','vPrev':'sim=sim|não=nao','vVV':'presente=ok|ausente=nv','vColo':'fechado=fec|aberto=abe','vDesc':'ausente=aus|presente=pres','vDloc':'anterior=anterior|posterior=posterior|fúndica=fúndica|lateral D=lateral direita|lateral E=lateral esquerda|junto ao orifício interno=oi',
      'vDpro':'menos de 10%=p|10 a 50%=m|mais de 50%=g','segTipo':'saco sem vesícula=sacsem|saco com vesícula=saccom','segViaAnt':'transvaginal=tv|transabdominal=ta','segBcfAnt':'não, ou sem embrião=nao|sim=sim','plForma':'bilobada=bilob|lobo acessório=acess','cFunF':'em Y=Y|em V=V|em U=U','eBexUTD':'normal=norm|anormal=alt','eUreUTD':'não dilatado=norm|dilatado=dil','eCal':'ausente=nao|centrais=cen|periféricos=per',
      'ePar2':'normal=norm|afilado=fino|hiperecogênico ou cistos=eco','eOligoUrin':'não=nao|sim, suspeito=sim','diast':'presente=pres|zero=zero|reversa=rev','dv':'ausente=aus|reversa=rev|não avaliada=na','plTip':'totalmente=tot|parcialmente=par','rON':'presente=pres|ausente ou hipoplásico=aus','rDV':'ausente=aus|reversa=rev|não avaliada=na','rTRdur':'menos de metade da sístole=menor|metade ou mais=maior','mFoco':'foco ecogênico=pres','mInt':'intestino hiperecogênico=pres','mCpc':'cisto de plexo coroide=pres','mAu':'artéria umbilical única=pres',
      'mAnen':'anencefalia=pres','mEsp':'espinha bífida=pres','mFen':'fenda labial=pres','mCar':'cardiopatia=pres','mHdc':'hérnia diafragmática=pres','mOnf':'onfalocele=pres','mGas':'gastrosquise=pres','mPe':'pé torto=pres','mPol':'polidactilia=pres','mHid':'hidropisia=pres','mOut':'outra=pres',
      'plHem':'hematoma=pres','plDpp':'descolamento=pres','plCir':'circular de cordão=pres','xMio':'um=um|múltiplos=var','xMioL':'anterior=ant|posterior=pos|fúndico=fun|lateral D=ld|lateral E=le|istmo=ist'}
    r=q.evaluate("()=>{ __ab(22,{}); const o={}; document.querySelectorAll('.btL').forEach(l=>o[l.dataset.para]=[...l.children].map(b=>b.textContent+'='+b.dataset.v).join('|')); return o; }"); ok(r==ROT,('rótulo dos botões',{k:(r.get(k),ROT.get(k)) for k in set(r)|set(ROT) if r.get(k)!=ROT.get(k)}))
    TOC=lambda i,t: "[...document.querySelectorAll('.btL[data-para=\"%s\"] .btC')].filter(b=>b.textContent==='%s')[0].click();"%(i,t)
    for sem,b,i,t,fr in ((32,dict(M2,auip='1.0'),'diast','zero','ausência de fluxo diastólico|diástole zero|diástole ausente'),(32,dict(M2,auip='1.0'),'diast','reversa','revers'),(32,dict(M2,auip='1.0'),'dv','ausente','onda ‘a’ ausente'),(32,dict(M2,auip='1.0'),'dv','reversa','onda ‘a’ reversa'),(12,dict(rCCN='6.2',rTN='0.16',semBcf='pres'),'rDV','ausente','onda A ausente'),(12,dict(rCCN='6.2',rTN='0.16',semBcf='pres'),'rDV','reversa','onda A reversa'),(12,dict(rCCN='6.2',rTN='0.16',semBcf='pres'),'rON','ausente ou hipoplásico','[Oo]sso nasal (ausente|hipopl)'),
        (22,dict(M2,ePel='0.5'),'eCal','periféricos','cálices periféricos'),(22,dict(M2,ePel='0.5'),'eCal','centrais','cálices centrais'),(22,dict(M2,ePel='0.5'),'ePar2','afilado','afilado'),(22,dict(M2,ePel='0.5'),'ePar2','hiperecogênico ou cistos','hiperecogênico'),(22,dict(M2,ePel='0.3'),'eUreUTD','dilatado','Ureter dilatado'),(22,dict(M2,ePel='0.3'),'eBexUTD','anormal','Bexiga de aspecto anormal'),(32,dict(bDBP='8.1',plRec=1),'plTip','totalmente','recobrindo totalmente'),(32,dict(bDBP='8.1',plRec=1),'plTip','parcialmente','recobrindo parcialmente'),(22,M2,'plForma','bilobada','[Pp]lacenta bilobada'),(22,M2,'plForma','lobo acessório','acessório'),
        (22,M2,'mFoco','foco ecogênico','foco ecogênico'),(22,M2,'mInt','intestino hiperecogênico','intestino hiperecogênico'),(22,M2,'mCpc','cisto de plexo coroide','cisto de plexo'),(22,M2,'mAu','artéria umbilical única','artéria umbilical única'),(8,dict(rCCN='1.9',semBcf='pres'),'vDesc','ausente','Sem área de descolamento'),(8,dict(rCCN='1.9',semBcf='pres',vDesc='pres'),'vDloc','lateral D','lateral direita'),(8,dict(rCCN='1.9',semBcf='pres',vDesc='pres'),'vDloc','lateral E','lateral esquerda'),(8,dict(rCCN='1.9',semBcf='pres',vDesc='pres'),'vDpro','mais de 50%','mais de 50%'),
        (8,dict(rCCN='1.9'),'semBcf','ausente','sem atividade cardíaca'),(8,dict(rCCN='1.9'),'semBcf','presente','com atividade cardíaca|atividade cardíaca presente'),(8,dict(rCCN='1.9',semBcf='aus'),'vColo','aberto','colo uterino aberto|Colo uterino aberto')):
        t0,x=q.evaluate("(a)=>{ __ab(a.s,a.b); const t0=$('ldT').textContent; %s return [t0,$('ldT').textContent]; }"%TOC(i,t),dict(s=sem,b=b)); ok(re.search(fr,x) and not re.search(fr,t0),('o que está escrito no botão não é o que saiu no laudo',i,t,x[-260:]))
    # ---- (b) o que se vê
    q.evaluate("()=>{ __ab(22,%s); document.querySelectorAll('details').forEach(d=>d.open=true); }"%json.dumps(dict(M2,ePel='0.5',auip='1.1',cFun=1)))
    for w in (320,375,440,820):
        q.set_viewport_size({'width':w,'height':900})
        for sem,abas in ((22,('p0','p1','p6','p2')),(8,('p0','p4')),(12,('p0','p4','p5'))):
            q.evaluate("(s)=>{ $('sem').value=s; run(); }",sem)
            for a in abas:
                r=q.evaluate("""(a)=>{ const t=document.querySelector('.tab[data-p="'+a+'"]'); if(!t||t.offsetParent===null) return null; t.click(); const p=$(a), vis=e=>e.offsetParent!==null&&e.getBoundingClientRect().height>0; const S=[...p.querySelectorAll('select')].filter(e=>vis(e)&&getComputedStyle(e).opacity!=='0').map(e=>e.id), B=[...p.querySelectorAll('.btC,.btN')].filter(vis).map(e=>e.getBoundingClientRect()); return [S,B.length,Math.min(99,...B.map(r=>r.height)),B.every(r=>r.left>=0&&r.right<=innerWidth-8),document.scrollingElement.scrollWidth-innerWidth]; }""",a)
                if r is None: continue
                ok(not [x for x in r[0] if x not in('corion','dtModo')],('menu ainda à vista',w,sem,a,r[0])); ok(r[2]>=43.99 and r[3] and r[4]<=0,('botões em',w,sem,a,r[1:]))
    q.set_viewport_size({'width':440,'height':956})
    ok(q.evaluate("()=>{ __ab(24,{}); const a=btOpcoes('diast').indexOf('int')<0; $('gemelar').checked=true; run(); $('corion').value='mc'; run(); const b=!!document.querySelector('.btL[data-para=diast] [data-v=int]'); $('gemelar').checked=false; run(); return a&&b&&!document.querySelector('.btL[data-para=diast] [data-v=int]'); }"),('diástole intermitente só em monocoriônica',))
    # toque de verdade
    q.evaluate("()=>{ __ab(22,%s); }"%json.dumps(M2)); q.click('.tab[data-p="p6"]'); q.evaluate("()=>{ document.querySelectorAll('#p6 details').forEach(d=>d.open=true); }"); q.click('.btL[data-para="mFoco"] .btC'); q.click('#mkDem'); q.click('.btL[data-para="eCal"] .btC[data-v="cen"]'); q.click('#utdNorm')
    ok(q.evaluate("()=>[$('mFoco').value,$('mInt').value,$('mCpc').value,$('mAu').value,$('eCal').value,$('eUreUTD').value,document.activeElement.tagName].join()")=='pres,aus,aus,aus,cen,norm,BUTTON',('toque de verdade',))
    # ---- (c) marcadores
    MK=('mFoco','mInt','mCpc','mAu'); q.evaluate("()=>__ab(22,%s)"%json.dumps(M2)); est=['']*4; dem=False; rnd=random.Random(35)
    for z in range(160):
        k=rnd.randrange(5)
        if k==4: est=[('' if x=='aus' else x) for x in est] if dem else [(x or 'aus') for x in est]; q.evaluate("()=>$('mkDem').click()")
        else: est[k]=('aus' if dem else '') if est[k]=='pres' else 'pres'; q.evaluate("(i)=>__tq(i,'pres')",MK[k])
        dem='' not in est and 'aus' in est; r=q.evaluate("(M)=>[M.map(i=>$(i).value),M.map(i=>__on(i)),$('mkDem').classList.contains('on')]",list(MK)); ok(r==[est,[x if x=='pres' else '' for x in est],dem],('marcadores',z,k,est,r))
    r=q.evaluate("()=>{ __ab(22,%s); $('mkDem').click(); $('bWord').click(); document.querySelector('.wxMais').click(); const c=v=>document.querySelector('.wxC[data-k=marc][data-v='+v+']').click(); c('foco'); const a=$('mFoco').value; c('foco'); const b=$('mFoco').value; $('wxX').click(); return [a,b,marcDemais()]; }"%json.dumps(M2)); ok(r==['pres','aus',True],('desmarcar na folha mantém "ausente"',r))
    # ---- (d) trato urinário
    UT=('eBexUTD','eUreUTD','eCal','ePar2','eOligoUrin'); NR=dict(eBexUTD='norm',eUreUTD='norm',eCal='nao',ePar2='norm',eOligoUrin='nao')
    for i,c in enumerate(itertools.product(('','alt'),('','dil'),('','cen','per'),('','fino'),('','sim'))):
        for ex,tr in (({},()),(dict(eUre='0.8'),('eUreUTD',)),(dict(mbv='1.0'),('eOligoUrin',)),(dict(eBex='4'),('eBexUTD',)))[:4 if i%5==0 else 1]:
            b=dict(zip(UT,c)); r=q.evaluate("(a)=>{ __ab(22,a); $('utdNorm').click(); const x=%s.map(i=>$(i).value), on=$('utdNorm').classList.contains('on'), t=$('ldT').textContent; $('utdNorm').click(); return [x,%s.map(i=>$(i).value),on,t]; }"%(json.dumps(UT),json.dumps(UT)),dict(M2,ePel='0.5',**{k:v for k,v in dict(b,**ex).items() if v}))
            e=[v or ('' if k in tr else NR[k]) for k,v in zip(UT,c)]; ok(r[0]==e and r[1]==list(c) and r[2]==any(x==NR[k] for k,x in zip(UT,e)),('restante normal',c,ex,r[:3])); lt=r[3]
            if not any(c) and not ex: ok('UTD A1' in lt and 'pendente' not in lt,('restante normal fecha A1',lt[-400:]))
            if any(c[:4]) and not ex: ok('UTD A2-3' in lt,('alterado + restante normal',c,lt[-300:]))
    # ---- (e) onda a no 2º/3º trimestre
    TX='Ducto venoso'; BI=dict(bDBP='8.1',bCC='29.6',bCA='27.8',bFL='6.1',mbv='4.5')
    def le(): return q.evaluate("()=>[$('dv').value,$('dvAut').value,__on('dv'),$('dv').classList.contains('falta'),$('ldT').textContent,$('dvRes').textContent,$('chk').textContent]")
    for nm,b,e in (('sem Doppler',{},''),('só uterinas',dict(utD='0.7',utE='0.7'),''),('só uterinas altas',dict(utD='1.9',utE='1.9'),''),('umbilical normal',dict(auip='0.95'),'n'),('cerebral normal',dict(acmip='1.9'),'n'),('diástole presente',dict(diast='pres'),'n'),('PSV normal',dict(psv='45'),'n'),('IP do ducto normal',dict(dvip='0.55'),'n'),('tudo normal',dict(auip='0.95',acmip='1.9',utD='0.7',utE='0.7',diast='pres',psv='45',dvip='0.55'),'n'),
        ('umbilical alta',dict(auip='1.9'),'p'),('cerebral baixa',dict(acmip='1.0'),'p'),('RCP baixa',dict(auip='1.2',acmip='1.35'),'p'),('IP do ducto alto',dict(dvip='1.3'),'p'),('PSV alta',dict(psv='80'),'p'),('uterinas altas',dict(auip='0.95',utD='1.9',utE='1.9'),'p'),('diástole zero',dict(diast='zero'),'p'),('diástole reversa',dict(diast='rev',auip='0.95'),'p'),('óbito',dict(auip='0.95',obito=1),'')):
        q.evaluate("(b)=>__ab(32,b)",dict(BI,**b)); r=le(); ob='obito' in b
        ok(r[:4]==['norm' if e else 'na','a' if e else '','',False],('onda a',nm,r[:4])); ok(('onda ‘a’ anterógrada' in r[4])==bool(e) and ('onda ‘a’' in r[4])==bool(e),('texto da onda a',nm,r[4][-300:])); ok(('Vai sair normal, com outro Doppler alterado' in r[5])==(e=='p') and ('Normal até você marcar outra opção' in r[5])==(e=='n') and ('vai sair como normal' in r[6])==(e=='p'),('aviso da onda a',nm,r[5],r[6][:200]))
        if e=='' and not ob and not b: ok('Doppler' not in r[4].split('\n')[0],('título sem Doppler',r[4][:80]))
        # o que ele toca manda, antes e depois de mudar o resto
        for v in ('aus','rev','na'):
            r=q.evaluate("(a)=>{ __ab(32,a.b); __tq('dv',a.v); const x=[$('dv').value,__on('dv')]; $('auip').value='1.9'; run(); x.push($('dv').value); $('auip').value='0.95'; run(); x.push($('dv').value,$('dv').classList.contains('falta')); __tq('dv',a.v); x.push($('dv').value+$('dvAut').value,__on('dv')); return x; }",dict(b=dict(BI,**b),v=v)); ok(r==[v,v,v,v,False,'na' if ob else 'norma',''],('escolha do médico mandou?',nm,v,r))
    r=q.evaluate("(b)=>{ __ab(32,b); const o=[], t=(k,v)=>{ $(k).value=v; run(); o.push($('dv').value+$('dvAut').value); }; t('auip','2'); t('auip','2.0'); t('auip',''); t('auip','0.95'); t('auip','1.95'); t('auip','0.95'); t('diast','zero'); t('diast','pres'); t('sem',''); t('sem','32'); $('bRst').click(); o.push($('dv').value+$('dvAut').value); $('undoBt').click(); o.push($('dv').value+$('dvAut').value); __ab(32,{auip:'0.95'}); __tq('dv','na'); o.push($('dv').value+$('dvAut').value); __ab(32,{auip:'0.95'}); o.push($('dv').value+$('dvAut').value); $('sem').value=9; run(); o.push($('dv').value+$('dvAut').value); return o; }",BI)
    ok(r==['norma','norma','na','norma','norma','norma','norma','norma','na','norma','na','norma','nam','norma','na'],('onda a ao digitar, apagar, desfazer e trocar de paciente',r))
    r=q.evaluate("""(b)=>{ __ab(32,b); $('gemelar').checked=true; run(); $('corion').value='dc'; run(); $('auip').value='0.95'; run(); const o=[$('dv').value]; $('fB').click(); o.push($('dv').value); ['bDBP','bCC','bCA','bFL'].forEach(k=>$(k).value=b[k]); $('auip').value='1.9'; run(); o.push($('dv').value); __tq('dv','aus'); $('fA').click(); o.push($('dv').value+$('dvAut').value); $('fB').click(); o.push($('dv').value+$('dvAut').value); $('gemelar').checked=false; run(); return o; }""",BI); ok(r==['norm','na','norm','norma','ausm'],('onda a por feto',r))
    q.evaluate("(b)=>__ab(32,b)",dict(BI,auip='1.9')); q.evaluate("()=>{ document.querySelector('.tab[data-p=p1]').click(); }"); r=q.evaluate("()=>{ $('acmip').value='1.9'; $('utD').value='0.7'; $('utE').value='0.7'; run(); const r=[$('estPend').offsetParent!==null&&/pend/.test($('estPend').textContent),$('dv').classList.contains('falta')]; document.querySelector('.tab[data-p=p2]').click(); focaJa('dv'); return r; }"); ok(r==[False,False],('a onda a não é mais pendência',r)); q.wait_for_timeout(900)
    r=q.evaluate("()=>{ const e=document.querySelector('.btL[data-para=dv]').getBoundingClientRect(); return [$('p2').className.indexOf('on')>=0,e.top>120&&e.bottom<innerHeight,document.activeElement.tagName!=='SELECT']; }"); ok(r==[True,True,True],('ir até um menu de botões: rola até ele e não abre o seletor',r))
    ok(q.evaluate("(b)=>{ __ab(32,b); __tq('dv','rev'); apagaCampos(['dv']); run(); return [$('dv').value,$('dvAut').value].join(); }",dict(BI,auip='0.95'))=='norm,a',('apagar os dados do ducto volta ao automático',))
    r=q.evaluate("""(b)=>{ $('bRst').click(); $('sem').value=32; $('dias').value=0; IGSRC='mao'; $('gemelar').checked=true; run(); $('corion').value='dc'; ['fB','fA'].forEach(f=>{ $(f).click(); Object.keys(b).forEach(k=>$(k).value=b[k]); $('auip').value='1.9'; $('acmip').value='1.9'; run(); }); const x=[$('estPend').offsetParent!==null&&/pend/.test($('estPend').textContent),Math.round($('estBar').getBoundingClientRect().height)]; $('gemelar').checked=false; run(); return x; }""",BI); ok(r[0] is False and r[1]<=44,('gemelar com umbilical alta: sem pendência, faixa em uma linha',r))
    # ---- (f) 1º trimestre
    B1=dict(rCCN='6.2',semBcf='pres')
    for nm,sem,b,e in (('nada',12,{},''),('só TN',12,dict(rTN='0.16'),''),('só uterinas',12,dict(rUtD='1.6',rUtE='1.6'),''),('TN e uterinas',12,dict(rTN='0.16',rUtD='1.6',rUtE='1.6'),'n'),('TN e tricúspide',12,dict(rTN='0.16',rTR='40',rTRdur='menor'),'n'),('só IP do ducto',12,dict(rDVIP='0.95'),'n'),('TN alta',12,dict(rTN='0.4',rUtD='1.6',rUtE='1.6'),'p'),('osso nasal ausente',12,dict(rTN='0.16',rON='aus',rUtD='1.6',rUtE='1.6'),'p'),('tricúspide alterada',12,dict(rTN='0.16',rTR='90',rTRdur='maior'),'p'),('IP do ducto alto',12,dict(rDVIP='1.4'),'p'),('uterinas altas (via vaginal)',12,dict(rTN='0.16',rUtD='3.2',rUtE='3.2'),'p'),('fora da janela',10,dict(rTN='0.16',rUtD='1.6',rUtE='1.6'),''),('sem batimento',12,dict(rTN='0.16',rUtD='1.6',rUtE='1.6',semBcf='aus'),'')):
        r=q.evaluate("(a)=>{ __ab(a.s,a.b); return [$('rDV').value,$('rDVAut').value,__on('rDV'),$('rDV').classList.contains('falta'),$('ldT').textContent,$('rDVRes').textContent,$('chk').textContent]; }",dict(s=sem,b=dict(B1,**b))); ok(r[:4]==['pos' if e else 'na','a' if e else '','',False] and ('onda A positiva' in r[4])==bool(e) and ('com outro marcador alterado' in r[5])==(e=='p') and ('vai sair como normal' in r[6])==(e=='p'),('onda A no 1º trimestre',nm,r[:4],r[4][-200:]))
        for v in ('aus','rev','na'): r=q.evaluate("(a)=>{ __ab(a.s,a.b); __tq('rDV',a.v); $('rTN').value='0.4'; run(); const x=$('rDV').value; $('rTN').value='0.16'; run(); return [x,$('rDV').value]; }",dict(s=sem,b=dict(B1,**b),v=v)); ok(r==[v,v],('1º trimestre: a escolha manda',nm,v,r))
    # ---- (g) folha
    JF="(a)=>{ __ab(a.s,a.b); if(a.m) document.querySelector('#segTit button[data-t=morfo]').click(); $('bWord').click(); const h=!!document.querySelector('.wxF[data-k=dva]'), p=/vai sair como normal/.test($('wxPrev').innerText); let o=null; if(h&&a.v){ document.querySelector('.wxC[data-k=dva][data-v='+a.v+']').click(); const n=WX.arruma(); o=[$(a.s<14?'rDV':'dv').value,JSON.stringify(n),/vai sair como normal/.test($('wxPrev').innerText),!!document.querySelector('.wxC.on[data-k=dva]')]; } $('wxX').click(); $('bWord').click(); const h2=!!document.querySelector('.wxF[data-k=dva]'); $('wxX').click(); return [h,p,o,h2]; }"
    r=q.evaluate("(b)=>{ __ab(32,b); $('bWord').click(); const c=()=>document.querySelector('.wxC[data-k=dva][data-v=rev]').click(), o=[]; c(); o.push($('dv').value); c(); o.push($('dv').value+$('dvAut').value,!!document.querySelector('.wxF[data-k=dva]'),!document.querySelector('.wxC.on[data-k=dva]')); $('wxX').click(); return o; }",dict(BI,auip='1.9')); ok(r==['rev','norma',True,True],('na folha, outro toque volta ao normal',r))
    for b,h in ((dict(BI),0),(dict(BI,auip='0.95'),0),(dict(BI,auip='1.9'),1),(dict(BI,auip='0.95',utD='1.9',utE='1.9'),1)):
        r=q.evaluate(JF,dict(s=32,b=b)); ok(r[0]==bool(h) and r[1]==bool(h) and r[3]==bool(h),('aviso e botões da onda a na folha',b,r))
        if h:
            for v,t in (('aus','ausente'),('rev','reversa'),('na',None)): r=q.evaluate(JF,dict(s=32,b=b,v=v)); ok(r[2][0]==v and (('onda ‘a’ '+t) in r[2][1] if t else 'onda ‘a’' not in r[2][1]) and not r[2][2] and r[2][3] and not r[3],('resposta na folha',v,r[2][:1],r[2][2:],r[3]))
    for v,t in (('aus','ausente'),('rev','reversa'),('na',None)): r=q.evaluate(JF,dict(s=12,b=dict(B1,rTN='0.4',rUtD='1.6',rUtE='1.6'),v=v,m=1)); ok(r[0] and r[2][0]==v and ((t in r[2][1].lower()) if t else not re.search(r'[Dd]ucto venoso[^"]*onda',r[2][1])),('folha no 1º trimestre',v,r[0],r[2] and r[2][0]))
    # ---- (h) úmero
    for m,b in ((1,{}),(1,dict(eUme='3.6')),(0,{}),(0,dict(eUme='3.6'))):
        r=q.evaluate("(a)=>{ __ab(22,a.b); document.querySelector('#segTit button[data-t='+(a.m?'morfo':'obst')+']').click(); $('bWord').click(); WX.set('plLoc',['anterior']); const s=JSON.stringify(WX.arruma()); $('wxX').click(); return s; }",dict(m=m,b=dict(M2,**b))); ok(('úmero' in r.lower())==bool(b) and '______' not in r,('úmero só quando medido',m,b,re.findall(r'.{40}______.{10}',r)[:1]))
    # ---- (i) sorteio: há Doppler fetal com leitura = onda a normal; o aviso aparece se, e só se, algum cartão de vaso está vermelho (ou a RCP abaixo de 1)
    rnd=random.Random(1535); C=lambda *L: rnd.choice(L); vis=[0,0,0]
    for z in range(400):
        sem=C(20,24,28,32,36,40); b=dict(BI,auip=C('','','0.8','1.0','1.3','1.9'),acmip=C('','','1.0','1.5','2.0'),utD=C('','','0.7','1.8'),utE=C('','','0.7','1.8'),dvip=C('','','0.5','1.2'),psv=C('','','','45','85'),diast=C('na','na','pres','zero','rev')); b={k:v for k,v in b.items() if v}
        r=q.evaluate("(a)=>{ __ab(a.s,a.b); return [$('dv').value,['auRes','acmRes','utRes','cprRes','dvipRes','psvRes'].map(__cor),$('ldT').textContent,/vai sair como normal/.test($('chk').textContent),ST.cpr?ST.cpr.flag:'']; }",dict(s=sem,b=b)); c=r[1]; fet=any(c[k] for k in(0,1,4,5)) or b.get('diast','na')!='na'; alt='bad' in c or b.get('diast') in('zero','rev')
        alt=alt or r[4]=='inv-abs'; e='norm' if fet else 'na'; vis[1 if fet and alt else 0 if fet else 2]+=1; ok((r[0]==e and r[3]==(fet and alt)) or 'indisponível' in r[2],('sorteio da onda a',sem,b,r[:2],r[3:]))
    ok(min(vis)>5,('sorteio cobre os três casos',vis)); ok(not er,('erro de JavaScript',er[:3])); q.evaluate("()=>localStorage.clear()"); q.close(); grupo('76 Menus viram botões; "demais ausentes" e "restante normal"; onda a sempre normal até marcar (R15.35, R15.36)',N[0],F)

def g_r1536(pg0):
    """Grupo 77 (R15.36): placenta que recobre o orifício interno. (a) total, parcial ou sem informar × quanto passa × IG × via × acretismo, com o texto esperado escrito à mão
    no app, na descrição e na conclusão do laudo; (b) borda em 0 cm; (c) distância e "quanto ultrapassa" nunca se misturam nem somem caladas; (d) tela, toque, unidades, teto de
    digitação, Nova paciente e Desfazer; (e) sorteio."""
    import itertools, random; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300)
    J=r"""(a)=>{ $('bRst').click(); setModo('bio'); if(UNIDADE!=='cm') setUnidade('cm'); $('sem').value=a.s; $('dias').value=0; IGSRC='mao'; run(); const b=Object.assign({bDBP:'8.1',bCC:'29.6',bCA:'27.8',bFL:'6.1',mbv:'4.5'},a.b); Object.keys(b).forEach(k=>{ const e=$(k); if(e.type==='checkbox') e.checked=!!b[k]; else e.value=b[k]; }); run();
      $('bWord').click(); WX.set('plLoc',['anterior']); const n=WX.arruma(), i=[...document.querySelectorAll('.wxInfo')].filter(e=>/orifício interno/.test(e.textContent)).map(e=>e.querySelector('.wxIn').textContent).join(); $('wxX').click(); const P=n.corpo.filter(x=>typeof x==='string'&&/lacenta/.test(x)).join(' '); return {ld:$('ldT').textContent,P:P,co:n.conc,sg:n.sug,card:$('plRes').textContent,res:$('resPla').textContent,i:i,tudo:JSON.stringify(n)}; }"""
    # ---- (a)
    for s,tip,ult,via,acr in itertools.product((14,22,27,28,34,39),('','tot','par'),(None,'0.8','2.6','2.65'),('ta','tv'),(0,1)):
        b=dict(plRec=1,plVia=via); on=(s,tip,ult,via,acr)
        if tip: b['plTip']=tip
        if ult: b['plUlt']=ult
        if acr: b['plAcr']=1
        r=q.evaluate(J,dict(s=s,b=b)); u=(ult or '').replace('.',','); w={'':'','tot':'totalmente ','par':'parcialmente '}[tip]; av='avaliação '+('transvaginal' if via=='tv' else 'transabdominal')
        cauda='' if not u else (', com a borda avançando '+u+' cm sobre ele' if tip=='par' else ' e ultrapassando-o em '+u+' cm'); base='recobrindo '+w+'o orifício interno do colo'+cauda; ac=', com sinais ultrassonográficos sugestivos de acretismo placentário' if acr else ''
        ok('Placenta: '+base+' ('+av+').' in r['ld'],('texto do app',on,r['ld'][-400:]))
        ok(('Recobre '+w+'o orifício interno do colo'+cauda.replace(' e ultrapassando',', ultrapassando')+' ('+av+').') in r['P'] and 'Placenta: ' not in r['P'] and r['P'].startswith('Placenta anterior, grau'),('descrição do laudo',on,r['P']))
        e=None if s<16 else ('Placenta prévia, '+base+ac+'.' if s>=28 else 'Suspeita de placenta prévia ('+base+')'+ac+'.'); c=[x for x in r['co'] if 'orifício' in x]
        ok(c==([e] if e else []),('conclusão',on,r['co'])); ok(('32 semanas' in r['sg'])==(16<=s<28),('reavaliação com 32 semanas',on,r['sg'])); ok(not acr or 'acretismo' in r['P'],('acretismo na descrição',on))
        ok(('Recobre '+w+'o orifício interno') in r['card'] and (not u or u+' cm' in r['card']) and r['i']=='recobre '+w+'o orifício interno do colo'+cauda.replace(' e ultrapassando-o em',', ultrapassa')+' (do app; entra no laudo)',('cartão',on,r['card'][:120],r['i'])); ok(not re.search(r'0,00|undefined|NaN|null',r['tudo']+r['ld']),('sujeira',on))
    # ---- (b) borda em 0 e distância comum
    for s,via in itertools.product((14,22,34),('ta','tv')):
        av=' (avaliação '+('transvaginal' if via=='tv' else 'transabdominal')+').'
        for v,cor,con in (('0','atingindo o orifício interno do colo, sem recobri-lo','atingindo o orifício interno do colo, sem recobri-lo'),('1.5','a 1,50 cm do orifício interno do colo, sem recobri-lo','a 1,50 cm do orifício interno do colo, sem recobri-lo'),('2','a 2,00 cm do orifício interno do colo, sem recobri-lo','a 2,00 cm do orifício interno do colo, sem recobri-lo'),('2.01','a 2,01 cm do orifício interno do colo.',None),('4','a 4,00 cm do orifício interno do colo.',None)):
            r=q.evaluate(J,dict(s=s,b=dict(plOI=v,plVia=via))); on=(s,via,v); ok('Borda inferior da placenta '+cor+(av if con else '') in r['P'],('borda: descrição',on,r['P'])); c=[x for x in r['co'] if 'orifício' in x]
            e=[] if not con or s<16 else ['Placenta prévia, com borda placentária '+con+'.' if s>=28 else 'Suspeita de placenta prévia (borda placentária '+con+').']; ok(c==e,('borda: conclusão',on,r['co'])); ok('0,00' not in r['tudo'].replace('2,00','').replace('4,00','') and 'ecobrindo' not in r['tudo'] and 'Recobre' not in r['P'],('borda × recobre',on)); ok(r['i']==('borda encosta, sem recobrir' if v=='0' else 'borda a '+cor.split(' cm')[0][2:]+' cm')+' (do app; entra no laudo)',('a folha mostra a distância',on,r['i']))
    # ---- (c) uma coisa ou outra
    for tip,ult in itertools.product(('','tot','par'),('','2.6')):
        r=q.evaluate(J,dict(s=34,b=dict(plRec=1,plOI='1.5',plTip=tip,plUlt=ult))); ok('1,5' not in r['tudo']+r['ld']+r['card']+r['i'],('com "recobre", a distância não vale',tip,ult,r['P'])); r=q.evaluate(J,dict(s=34,b=dict(plRec=0,plOI='1.5',plTip=tip,plUlt=ult))); ok('2,6' not in r['tudo']+r['ld']+r['card']+r['i'] and 'almente' not in r['P']+' '.join(r['co']) and 'a 1,50 cm' in r['P'],('sem "recobre", o quanto ultrapassa não vale',tip,ult,r['P']))
    r=q.evaluate(J,dict(s=34,b=dict(plRec=1,plUlt='0'))); ok('ultrapass' not in r['tudo'] and 'Medida 0' in r['card'],('ultrapassa 0 cm: avisa',r['P'],r['card'][:150])); r=q.evaluate(J,dict(s=34,b=dict(plTip='tot',plUlt='3'))); ok('orifício' not in r['P']+r['i'] and not [x for x in r['co'] if 'lacenta' in x],('campo escondido sozinho não vale nada',r['P'],r['co']))
    for b in (dict(plRec=1,plOI='15'),dict(plRec=1,plOI='-3'),dict(plRec=0,plUlt='26'),dict(plRec=0,plUlt='-1')): r=q.evaluate(J,dict(s=34,b=b)); ok('indisponível' not in r['ld'] and not re.search(r'orifício interno de|plausibilidade',r['ld']+q.evaluate("()=>$('chk').textContent")),('valor absurdo num campo escondido não trava o laudo',b,r['ld'][:200]))
    # ---- (d) tela
    V="()=>{ const v=i=>$(i).offsetParent!==null; return [v('plOI'),v('plUlt'),document.querySelector('.btL[data-para=plTip]').offsetParent!==null,$('plUltRot').textContent,v('plPrev')]; }"
    q.evaluate(J,dict(s=34,b={})); q.click('.tab[data-p="p1"]'); q.evaluate("()=>{ $('sPLA').open=true; }"); ok(q.evaluate(V)[:3]==[True,False,False],('sem marcar: só a distância',q.evaluate(V)))
    q.click('#plRec'); a=q.evaluate(V); q.click('.btL[data-para="plTip"] [data-v="par"]'); b=q.evaluate(V); q.click('.btL[data-para="plTip"] [data-v="tot"]'); c=q.evaluate(V); ok(a==[False,True,True,'Quanto ultrapassa o orifício',True] and b[3]=='Quanto avança sobre o orifício' and c[3]==a[3],('ao marcar "recobre"',a,b,c))
    q.fill('#plUlt','2.6'); ok(q.evaluate("()=>/Placenta: recobrindo totalmente o orifício interno do colo e ultrapassando-o em 2,6 cm/.test($('ldT').textContent)"),('toque de verdade',)); q.click('.btL[data-para="plTip"] [data-v="tot"]'); ok(q.evaluate("()=>$('plTip').value===''&&/Placenta: recobrindo o orifício interno do colo e ultrapassando-o em 2,6 cm/.test($('ldT').textContent)"),('outro toque desfaz',))
    for w in (320,375,440,820):
        q.set_viewport_size({'width':w,'height':900}); r=q.evaluate("()=>{ const c=$('plCobre').getBoundingClientRect(), b=[...document.querySelectorAll('#plCobre .btC')].map(e=>e.getBoundingClientRect()); return [document.scrollingElement.scrollWidth-innerWidth,Math.min(...b.map(x=>x.height)),Math.max(...b.map(x=>x.right),c.right)<=innerWidth]; }"); ok(r[0]<=0 and r[1]>=44 and r[2],('largura',w,r))
    q.set_viewport_size({'width':440,'height':956})
    r=q.evaluate("()=>{ const t=()=>$('ldT').textContent, o=[]; setUnidade('mm'); o.push($('plUlt').value,/em 2,6 cm/.test(t())); $('plUlt').value='31'; run(); o.push(/em 3,1 cm/.test(t())); setUnidade('cm'); o.push($('plUlt').value,/em 3,1 cm/.test(t())); $('plUlt').value='26'; run(); o.push(/ultrapassando/.test(t()),/Laudo indisponível/.test(t())&&/plUlt/.test($('chk').innerHTML)); document.querySelector('[data-plc=plUlt]').click(); o.push(/em 26,0 cm/.test(t())); return o; }"); ok(r==['26',True,True,'3.1',True,False,True,True],('unidades e teto de digitação',r))
    r=q.evaluate("()=>{ $('plUlt').value='-2'; run(); return [/ultrapassando/.test($('ldT').textContent),/negativo/.test($('chk').textContent)]; }"); ok(r==[False,True],('negativo não entra e avisa',r))
    r=q.evaluate("(a)=>{ (%s)(a); $('bRst').click(); const x=[$('plTip').value,$('plUlt').value,$('plRec').checked,$('plCobre').style.display]; $('undoBt').click(); return x.concat($('plTip').value,$('plUlt').value,$('plRec').checked,$('plCobre').style.display); }"%J,dict(s=34,b=dict(plRec=1,plTip='par',plUlt='0.8'))); ok(r==['','',False,'none','par','0.8',True,''],('Nova paciente e Desfazer',r))
    # ---- (e) sorteio
    rnd=random.Random(1536); C=lambda *L: rnd.choice(L)
    for z in range(250):
        s=rnd.randint(16,41); b=dict(plRec=C(0,1),plTip=C('','tot','par'),plUlt=C('','0','0.5','1.25','3'),plOI=C('','0','0.7','2','3.3'),plVia=C('ta','tv'),plCes=C(0,1),plAcr=C(0,1),plVel=C(0,1),plForma=C('','bilob','acess'),eColo=C('','1.8','3.5')); r=q.evaluate(J,dict(s=s,b=b)); co=' '.join(r['co']); prev=b['plRec'] or b['plOI'] in('0','0.7','2')
        ok(('lacenta prévia, ' in co)==(bool(prev) and s>=28) and ('uspeita de placenta prévia (' in co)==(bool(prev) and s<28),('sorteio: prévia',s,b,r['co'])); ok(('totalmente' in co)==bool(b['plRec'] and b['plTip']=='tot') and ('parcialmente' in co)==bool(b['plRec'] and b['plTip']=='par'),('sorteio: total/parcial',s,b,r['co']))
        ok(bool(re.search('ultrapassando|avançando',co))==bool(b['plRec'] and b['plUlt'] not in('','0')) and co.count('ultrapassando')+co.count('avançando')==(r['P'].count('ultrapassando')+r['P'].count('avançando')),('sorteio: quanto passa',s,b,r['co'],r['P'])); ok(('acretismo' in co)==bool(prev and b['plAcr']),('sorteio: acretismo',s,b,r['co'])); ok(not re.search(r'undefined|NaN|null|  |\.\.| ,|,,|\( |0,00',r['P']+co),('sorteio: sujeira',s,b,r['P'],co))
    ok(not er,('erro de JavaScript',er[:3])); q.evaluate("()=>localStorage.clear()"); q.close(); grupo('77 Placenta que recobre o orifício: total, parcial, quanto passa; borda em 0 cm (R15.36)',N[0],F)

def g_r1537(pg0):
    """Grupo 78 (R15.37): laudo grave não sai sem sugestão. (a) placenta prévia, suspeita e acretismo × via × IG × urgência × óbito; (b) óbito fetal e perda confirmada no
    1º trimestre; (c) arritmias; (d) aviso de placenta fúndica que recobre o orifício; (e) propriedade no sorteio: achado grave tem sugestão ou "avaliação imediata"."""
    import itertools, random; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300)
    J=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.s; $('dias').value=0; IGSRC='mao'; run(); const vt=document.querySelector('.viaViabBtn[data-viab="'+(a.tv?'tv':'ta')+'"]'); if(vt) vt.click(); if(a.clica) $(a.clica).click(); Object.keys(a.b).forEach(k=>{ const e=$(k); if(e.type==='checkbox') e.checked=!!a.b[k]; else e.value=a.b[k]; }); run(); if(a.morfo) document.querySelector('#segTit button[data-t=morfo]').click();
      $('bWord').click(); if(WX.campos().indexOf('plLoc')>=0&&!(a.w||{}).plLoc) WX.set('plLoc',['anterior']); Object.keys(a.w||{}).forEach(k=>WX.set(k,a.w[k][0],a.w[k][1])); const n=WX.arruma(); $('wxX').click(); return {ld:$('ldT').textContent,co:n.conc,sg:n.sug,cp:JSON.stringify(n.corpo)}; }"""
    BI=dict(bDBP='8.1',bCC='29.6',bCA='27.8',bFL='6.1',mbv='4.5'); RF='encaminhamento precoce a serviço de referência em gestação de alto risco'; TV32='reavaliação por via transvaginal com 32 semanas'; TV='complementação por via transvaginal'; AO='avaliação obstétrica'; OB='avaliação obstétrica e investigação da causa'; SG='correlação clínica e seguimento conforme protocolo assistencial'
    # ---- (a)
    for s,pl,via,acr,urg,ob in itertools.product((14,22,27,28,34,39),(dict(plRec=1),dict(plRec=1,plTip='tot',plUlt='2.6'),dict(plOI='0'),dict(plOI='1.5'),dict(plOI='3')),('ta','tv'),(0,1),('','colo','dpp'),(0,1)):
        if urg=='dpp' and (s<20 or ob): continue
        b=dict({k:v for k,v in BI.items() if k in('bDBP','mbv')},plVia=via,**pl)
        if acr: b['plAcr']=1
        if urg=='colo': b['cAb']=1
        if ob: b['obito']=1
        r=q.evaluate(J,dict(s=s,b=b,w=dict(plc=[['dpp']]) if urg=='dpp' else {})); on=(s,pl,via,acr,urg,ob); prev='plRec' in pl or pl['plOI']!='3'; cls='' if not prev or s<16 else 'pp' if s>=28 else 'susp'; A=[]
        if cls=='susp' and not ob: A.append(TV32)
        if cls=='pp' and not ob and not urg and via=='ta': A.append(TV)
        if prev and acr: A.append(RF)   # R15.38: antes de 16 semanas também
        elif cls=='pp' and not ob and not urg: A.append(AO)
        e=' e '.join(A)+' (placenta)' if A else ''
        if urg=='dpp' and cls=='pp' and acr and via=='ta': e=TV+' e '+RF+' (placenta)'
        got=[x.strip() for x in r['sg'].rstrip('.').split('; ') if x.strip()]; esp=([OB] if ob else [])+([e] if e else []); ok(sorted(got)==sorted(esp),('sugestão da placenta',on,r['sg'],esp)); ok('ugere-se' not in ' '.join(r['co'])+r['cp'],('sugestão sobrou na conclusão',on,r['co']))
        if urg!='dpp': ok(('; sugere-se '+' e '.join(A)+'.') in r['ld'] if A else 'lacenta' not in ''.join(re.findall(r'; sugere-se [^.]*',r['ld'])),('texto do app',on,r['ld'][-420:]))
        ok(bool(cls)==any('lacenta prévia' in x for x in r['co']) and (not urg or any('imediata' in x for x in r['co'])),('conclusão da placenta',on,r['co']))
    # ---- (b)
    for s,b in itertools.product((15,18,22,34,40),({},dict(mFoco='pres'),dict(eAtr='1.3'),dict(cAb=1),dict(plVel=1),dict(eColo='1.8'))):
        r=q.evaluate(J,dict(s=s,b=dict(BI,obito=1,**b))); ok(r['sg'].startswith(OB) and r['ld'].count('Sugere-se avaliação obstétrica e investigação da causa.')==1 and r['co'][0].startswith(('Óbito fetal','Colo uterino aberto')),('óbito fetal',s,b,r['co'],r['sg'])); ok('obito' not in b and 'ugere-se' not in ' '.join(r['co']),('óbito: conclusão limpa',s,b,r['co']))
        r=q.evaluate(J,dict(s=s,b=dict(BI,**b))); ok('investigação da causa' not in r['sg']+r['ld'],('sem óbito, sem a sugestão do óbito',s,b,r['sg']))
    P1='avaliação obstétrica.'
    for nm,a,e in (('embrião 9 mm TV',dict(s=7,tv=1,b=dict(rCCN='0.9',semBcf='aus')),P1),('embrião 16 mm TA',dict(s=8,tv=0,b=dict(rCCN='1.6',semBcf='aus')),P1),('feto 62 mm',dict(s=12,tv=1,b=dict(rCCN='6.2',semBcf='aus')),P1),('feto 62 mm morfológico',dict(s=12,tv=1,morfo=1,b=dict(rCCN='6.2',semBcf='aus',rTN='0.16')),P1),('embrião 9 mm, colo aberto',dict(s=7,tv=1,b=dict(rCCN='0.9',semBcf='aus',vColo='abe')),P1),('saco de 26 mm TV',dict(s=8,tv=1,clica='vSac',b=dict(dmsg='2.6')),P1),
        ('embrião 5 mm TV',dict(s=6,tv=1,b=dict(rCCN='0.5',semBcf='aus')),None),('embrião 9 mm TA',dict(s=7,tv=0,b=dict(rCCN='0.9',semBcf='aus')),None),('saco de 18 mm',dict(s=6,tv=1,clica='vSac',b=dict(dmsg='1.8')),None),('embrião vivo',dict(s=8,tv=1,b=dict(rCCN='1.6',semBcf='pres')),None)):
        r=q.evaluate(J,a); per='perda gestacional precoce (' in r['ld'] or 'anembrionada' in r['ld']; ok(per==bool(e),('1º trimestre: caso',nm,r['ld'][-300:])); ok((r['sg']==e) if e else ('avaliação obstétrica' not in r['sg']+r['ld']),('1º trimestre: sugestão',nm,r['sg'])); ok(not e or r['ld'].count('Sugere-se avaliação obstétrica.')==1,('1º trimestre: texto do app',nm,r['ld'][-300:]))
    r=q.evaluate(r"""()=>{ const o=[]; for(const [v,c] of [['tv','0.4'],['ta','1.6']]){ $('bRst').click(); $('sem').value=7; $('dias').value=0; IGSRC='mao'; run(); document.querySelector('.viaViabBtn[data-viab="'+v+'"]').click(); $('rCCN').value=c; $('semBcf').value='aus'; $('segBcfAnt').value='sim'; $('segTipo').value='saccom'; $('segDias').value='10'; $('segViaAnt').value='tv'; run(); $('bWord').click(); const n=WX.arruma(); $('wxX').click(); o.push([/previamente documentada/.test($('ldT').textContent),n.sug]); } return o; }"""); ok(r==[[True,P1],[True,P1]],('perda depois de batimento documentado',r))
    # ---- (c)
    for s,v,cc,e in ((34,'ext','Extrassístoles fetais.','reavaliação do ritmo cardíaco em 1 a 2 semanas e, se persistentes ou frequentes, ecocardiografia fetal.'),(22,'taq','Taquiarritmia fetal.','ecocardiografia fetal em curto prazo.'),(38,'bra','Bradiarritmia fetal.','ecocardiografia fetal em curto prazo.'),(30,'alt','Ritmo cardíaco fetal irregular: pausas.','ecocardiografia fetal.'),(30,'norm',None,'')):
        for mo in (0,1): r=q.evaluate(J,dict(s=s,b=dict(bDBP='8.1',mbv='4.5'),morfo=mo,w=dict(rit=[v]+(['pausas.'] if v=='alt' else [])))); ok((cc in r['co'] if cc else not any('itm' in x for x in r['co'])) and (e==r['sg'] or (e and e.rstrip('.')+'; ' in r['sg']) or not e) and ('ecocardiografia' in r['sg'])==bool(e),('arritmia',s,v,mo,r['co'],r['sg']))
    r=q.evaluate(J,dict(s=34,b=dict(bDBP='8.1',mbv='4.5',plRec=1),w=dict(rit=['taq'],plc=[['hem']]))); ok(sorted(r['sg'].rstrip('.').split('; '))==sorted([TV+' e '+AO+' (placenta)','ecocardiografia fetal em curto prazo']),('três sugestões juntas, uma vez cada',r['sg']))
    # ---- (d)
    D=r"""(a)=>{ $('bRst').click(); $('sem').value=34; $('dias').value=0; IGSRC='mao'; run(); Object.keys(a.b).forEach(k=>{ const e=$(k); if(e.type==='checkbox') e.checked=!!a.b[k]; else e.value=a.b[k]; }); run(); $('bWord').click(); const t=()=>[(document.querySelector('.wxF[data-k=plLoc] .wxDi')||{textContent:''}).textContent,/não combinam/.test($('wxPrev').innerText)], o=[t()]; a.l.forEach(v=>document.querySelector('.wxC[data-k=plLoc][data-v="'+v+'"]').click()); o.push(t()); document.querySelector('.wxC[data-k=plLoc][data-v="'+a.l[0]+'"]').click(); o.push(t()); const n=JSON.stringify(WX.arruma()); $('wxX').click(); return o.concat(/não combinam/.test(n)); }"""
    for b,l,e in ((dict(plRec=1),['fúndica'],'Placenta fúndica e recobrindo o orifício interno não combinam: confira.'),(dict(plOI='0'),['fúndica'],'Placenta fúndica e encostando no orifício interno não combinam: confira.'),(dict(plOI='1.5'),['fúndica','posterior'],'Placenta fúndica e a 1,50 cm do orifício interno não combinam: confira.'),(dict(plRec=1),['anterior'],''),(dict(plRec=1,plForma='acess'),['fúndica'],''),(dict(plRec=1,plForma='bilob'),['fúndica'],''),(dict(plOI='4'),['fúndica'],''),({},['fúndica'],'')):
        r=q.evaluate(D,dict(b=b,l=l)); ok(r==[['',False],[e,bool(e)],['',False],False],('fúndica × orifício',b,l,r))
    # ---- (e)
    GR=re.compile(r'lacenta prévia|acretismo|arritmia|Extrassístoles|Óbito|óbito|perda gestacional precoce|Malforma|Hidropisia|ligoâmnio|olidrâmnio|Restrição|gravidade|Colo curto|Colo uterino aberto|protrusas|descolamento da placenta|Hematoma|anemia'); rnd=random.Random(1537); n=i=g=0
    while n<150:
        i+=1; a=_aleat(rnd,i); w=a['w']; t1=a['sem']<14
        if not t1:
            if rnd.random()<.5: w['rit']=rnd.choice(['ext','taq','bra'])
            if rnd.random()<.4: a['f'].update(plVia=rnd.choice(['ta','tv']),**rnd.choice([dict(plOI='0'),dict(plOI='1.2'),dict(plOI='0.5')]))
            if rnd.random()<.3 and a['sem']>=20: w['plc']=rnd.sample(['dpp','hem','circ'],2)
        r=q.evaluate(_JL,a)
        if not r: continue
        n+=1; co=' '.join(r['N']['conc']); sg=r['N']['sug']; on=(i,a['sem'],r['tipo'],co[:330],sg); pe=perdeu(r['cru'],r['N']); ok(not pe,('sorteio: perdeu',on,pe[:2])); g+=bool(GR.search(co))
        ok(not GR.search(co) or sg or 'imediata' in co,('achado grave sem sugestão',on)); ok(not ('imediata' in co and re.search(r'(^|; |e )avaliação obstétrica( \(placenta\))?(;|\.$)',sg)),('"imediata" ao lado de "avaliação obstétrica"',on)); ok(not re.search(r'  |\.\.|;;|; ;|undefined|\( |\(\)',sg) and (not sg or sg.endswith('.')),('sugestão suja',on)); L=[x.strip() for x in sg.rstrip('.').split('; ')]; ok(len(L)==len(set(L)),('sugestão repetida',on))
    ok(g>60,('sorteio com achado grave',g,n)); ok(not er,('erro de JavaScript',er[:3])); q.evaluate("()=>localStorage.clear()"); q.close(); grupo('78 Laudo grave não sai sem sugestão; placenta fúndica × orifício (R15.37)',N[0],F)

def g_r1538(pg0):
    """Grupo 79 (R15.38): (a) FC medida × IG × ritmo marcado × urgência × óbito; (b) acretismo antes de 16 semanas; (c) risco de vasa prévia; (d) 1º trimestre: megabexiga,
    implantação baixa, vesícula aumentada e os prazos que se cruzam; (e) gemelar; (f) sorteio: a mesma conduta não sai duas vezes e nada se perde."""
    import itertools, random; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300)
    J=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.s; $('dias').value=a.d||0; IGSRC='mao'; run(); const vt=document.querySelector('.viaViabBtn[data-viab="'+(a.ta?'ta':'tv')+'"]'); if(vt&&a.s<14) vt.click(); if(a.clica) $(a.clica).click(); Object.keys(a.b).forEach(k=>{ const e=$(k); if(e.type==='checkbox') e.checked=!!a.b[k]; else e.value=a.b[k]; }); run();
      $('bWord').click(); if(WX.campos().indexOf('plLoc')>=0&&!(a.w||{}).plLoc) WX.set('plLoc',['anterior']); Object.keys(a.w||{}).forEach(k=>WX.set(k,a.w[k][0],a.w[k][1])); const n=WX.arruma(), t=WX.tipo(); $('wxX').click(); return {ld:$('ldT').textContent,co:n.conc,sg:n.sug,t:t}; }"""
    P=lambda r:[x.strip() for x in r['sg'].rstrip('.').split('; ') if x.strip()]
    BI=dict(bDBP='8.1',bCC='29.6',bCA='27.8',bFL='6.1',mbv='4.5'); AO='avaliação obstétrica'; ECO='ecocardiografia fetal em curto prazo'; RF='encaminhamento precoce a serviço de referência em gestação de alto risco'; VP='pesquisa de vasa prévia por via transvaginal com Doppler colorido'; IMP='avaliação obstétrica imediata'
    # ---- (a) FC medida
    for s,v,rit,urg in itertools.product((18,22,27,28,34,40),(55,95,109,110,111,119,120,160,161,179,180,181,230),('','taq','ext','alt'),('','dpp','colo','prev')):
        if (urg=='dpp' and s<20) or (rit and v not in(95,110,150,180,230)) or (urg and rit and s not in(22,34)): continue
        b=dict(bDBP='8.1',mbv='4.5',fcf2=str(v)); w={}
        if urg=='colo': b['cAb']=1
        if urg=='prev': b.update(plRec=1,plVia='tv')
        if urg=='dpp': w['plc']=[['dpp']]
        if rit: w['rit']=[rit]+(['pausas'] if rit=='alt' else [])
        r=q.evaluate(J,dict(s=s,b=b,w=w)); on=(s,v,rit,urg,r['sg']); g=P(r); k=s>=28; lento=v<110 if k else v<=110; rap=v>=180; cond=', se a %s persistir'%('bradicardia' if lento else 'taquicardia'); im=urg in('dpp','colo')
        eco=[x for x in g if 'ecocardiografia fetal' in x and 'reavaliação do ritmo' not in x]; aval=[x for x in g if re.search(r'avaliação obstétrica',x)]
        if (lento or rap) and urg!='dpp': esp=[ECO] if rit in('taq','alt') else [(AO+' e ' if k and not im and not(urg=='prev') else '')+ECO+cond]
        elif (lento or rap) and rit: esp=[ECO] if rit!='ext' else []   # com descolamento a FC não acrescenta exame, mas o ritmo marcado sim, e com FC muito alterada ele é em curto prazo
        else: esp={'taq':[ECO],'alt':['ecocardiografia fetal']}.get(rit,[])
        ok(eco==esp,('FC: ecocardiografia',on,esp)); quer=(k and (lento or rap) and not im) or (urg=='prev' and s>=28); ok((len(aval)==1)==bool(quer) and len(aval)<2,('FC: avaliação obstétrica uma vez, ou nenhuma ao lado de "imediata"',on,quer))
        ap=re.findall(r'Sugere-se [^.]*cardia persistir\.',r['ld']); ok(ap==(['Sugere-se '+(AO+' e ' if k and not urg else '')+ECO+cond+'.'] if lento or rap else []),('FC: texto do app',on,ap)); ok('ugere-se' not in ' '.join(r['co']),('FC: sugestão sobrou na conclusão',on,r['co'])); ok(not((lento or rap) and k) or AO in r['ld'],('FC: o pedido de avaliação obstétrica continua no texto',on,r['ld'][-400:]))
        nome='Bradicardia' if lento else 'Taquicardia' if (rap or (k and v>160)) else None; ok(any(x.startswith((nome or '#')+' fetal: frequência cardíaca de %d bpm'%v) for x in r['co'])==bool(nome),('FC: conclusão',on,r['co'])); ok(not im or any(IMP in x for x in r['co']),('urgência na conclusão',on,r['co']))
    for v in ('95','230'):   # a FC digitada só na folha vale igual
        r=q.evaluate(J,dict(s=34,b=dict(bDBP='8.1',mbv='4.5'),w=dict(fc=[v]))); ok(any(x.startswith(AO+' e '+ECO+', se a ') for x in P(r)) and 'cardia persistir' not in r['ld'],('FC só na folha',v,r['sg']))
    r=q.evaluate(J,dict(s=34,b=dict(BI,obito=1),w={})); ok('ecocardiografia' not in r['sg']+r['ld'],('óbito sem ecocardiografia',r['sg']))
    # ---- (b) acretismo antes de 16 semanas
    AC='Sinais ultrassonográficos sugestivos de acretismo placentário.'
    for (s,d),pl,via,acr,urg,ob in itertools.product(((14,0),(15,0),(15,6),(16,0)),(dict(plRec=1),dict(plOI='0'),dict(plOI='1.9'),dict(plOI='3')),('ta','tv'),(0,1),('','colo'),(0,1)):
        b=dict(bDBP='3.0',plVia=via,**pl)
        if acr: b['plAcr']=1
        if urg: b['cAb']=1
        if ob: b['obito']=1
        r=q.evaluate(J,dict(s=s,d=d,b=b)); on=(s,d,pl,via,acr,urg,ob); vale=acr and pl.get('plOI')!='3'; ced=s<16
        ok((AC in r['co'])==bool(vale and ced),('acretismo precoce na conclusão',on,r['co'])); ok(((RF+' (placenta)' in P(r)) if ced or ob else any(RF in x for x in P(r)))==bool(vale),('acretismo precoce: sugestão',on,r['sg']))
        ok(not ced or not any('prévia' in x for x in r['co']+P(r)),('antes de 16 semanas não se fala em prévia',on,r['co'],r['sg'])); ok(r['ld'].count('acretismo')==(2 if vale else 0) and r['ld'].count(RF)==(1 if vale else 0),('acretismo: texto do app',on,r['ld'][-400:])); ok(not ob or r['co'][0].startswith('Óbito') or urg,('óbito primeiro',on,r['co']))
    # ---- (c) vasa prévia
    for s,fo,ve,pl,urg,ob in itertools.product((14,20,30,38),('','bilob','acess'),(0,1),({},dict(plRec=1,plVia='ta'),dict(plRec=1,plVia='tv'),dict(plOI='4')),('','colo','prot','dpp'),(0,1)):
        if urg=='dpp' and (s<20 or ob): continue
        b=dict(bDBP=BI['bDBP'],mbv='4.5',**pl)
        if fo: b['plForma']=fo
        if ve: b['plVel']=1
        if ob: b['obito']=1
        if urg in('colo','prot'): b['cAb' if urg=='colo' else 'cProt']=1
        r=q.evaluate(J,dict(s=s,b=b,w=dict(plc=[([fo] if fo else [])+(['velam'] if ve else [])+['dpp']]) if urg=='dpp' else {})); on=(s,fo,ve,pl,urg,ob,r['sg']); e=bool((fo or ve) and not urg and not ob)
        ok(P(r).count(VP)==int(e) and sum('vasa' in x for x in P(r))==int(e),('vasa prévia: sugestão',on)); ok(r['ld'].count('Sugere-se '+VP+'.')==int(e or (urg=='dpp' and bool(fo or ve))),('vasa prévia: texto do app',on,r['ld'][-300:]))
        ok((('Placenta bilobada.' if fo=='bilob' else 'Lobo placentário acessório (placenta sucenturiada).') in r['co']) if fo else True,('forma na conclusão',on,r['co'])); ok(('Inserção velamentosa do cordão umbilical.' in r['co'])==bool(ve) and 'ugere-se' not in ' '.join(r['co']),('velamentosa na conclusão',on,r['co']))
    r=q.evaluate(J,dict(s=30,b=BI,w=dict(plc=[['velam']]))); ok(VP in P(r) and VP in r['ld'],('velamentosa marcada na folha',r['sg'],r['ld'][-200:]))
    # ---- (d) 1º trimestre
    V8=dict(rCCN='1.6',semBcf='pres'); MF='avaliação em medicina fetal, com discussão de estudo genético fetal'; U7='nova ultrassonografia em 7 a 10 dias'; IB='controle ultrassonográfico por via transvaginal e, se houver cesárea anterior, avaliação da cicatriz uterina'; CI='avaliação da cicatriz uterina por via transvaginal, se houver cesárea anterior'; D24='controle ultrassonográfico em 2 a 4 semanas'; CR='avaliação da cicatriz uterina por via transvaginal, em serviço de referência'; C7='controle ultrassonográfico em 7 a 10 dias'; PE='avaliação obstétrica'
    N12=dict(rCCN='6.2',semBcf='pres'); X12=dict(rCCN='6.2',semBcf='aus')
    for nm,a,e in (('bexiga 6 mm',dict(s=12,b=dict(N12,eBex='0.6')),[]),('bexiga 7 mm',dict(s=12,b=dict(N12,eBex='0.7')),[MF]),('bexiga 15 mm',dict(s=12,b=dict(N12,eBex='1.5')),[MF]),('bexiga 16 mm',dict(s=13,b=dict(N12,eBex='1.6')),[MF]),('TN 4 mm e bexiga 8 mm',dict(s=12,b=dict(N12,eBex='0.8',rTN='0.40')),['cálculo de risco em software específico','avaliação em medicina fetal, com ecocardiografia fetal e discussão de estudo genético fetal']),('bexiga 8 mm e TN normal',dict(s=12,b=dict(N12,eBex='0.8',rTN='0.16')),[MF]),
        ('baixa',dict(s=8,b=V8,w=dict(imp=['baixa'])),[IB]),('baixa, abdominal',dict(s=8,ta=1,b=V8,w=dict(imp=['baixa'])),[IB]),('baixa com texto',dict(s=8,b=V8,w=dict(imp=['baixa','próxima ao istmo.'])),[IB]),('baixa junto à cicatriz',dict(s=6,b=V8,w=dict(imp=['baixa','junto à cicatriz de cesárea'])),[CR]),('baixa na cicatriz e perda',dict(s=8,b=dict(V8,semBcf='aus'),w=dict(imp=['baixa','sobre a cicatriz'])),[PE,CR]),('baixa na cicatriz e descolamento',dict(s=8,b=dict(V8,vDesc='pres'),w=dict(imp=['baixa','em cicatriz de cesárea'])),[CR,D24]),('baixa longe da cicatriz',dict(s=8,b=V8,w=dict(imp=['baixa','longe da cicatriz'])),[IB]),('baixa com conduta escrita',dict(s=8,b=V8,w=dict(imp=['baixa','repetir em uma semana'])),[]),('baixa e perda',dict(s=8,b=dict(V8,semBcf='aus'),w=dict(imp=['baixa'])),[PE,CI]),('baixa e suspeita',dict(s=6,b=dict(rCCN='0.4',semBcf='aus'),w=dict(imp=['baixa'])),[U7,CI]),
        ('baixa e descolamento',dict(s=8,b=dict(V8,vDesc='pres'),w=dict(imp=['baixa'])),[CI,D24]),('baixa e saco de 20 mm',dict(s=6,clica='vSac',b=dict(dmsg='2.0'),w=dict(imp=['baixa'])),[U7,CI]),('baixa e saco de 10 mm',dict(s=5,clica='vSac',b=dict(dmsg='1.0',vVV='nv'),w=dict(imp=['baixa'])),['nova ultrassonografia após 14 dias',CI]),('fúndica',dict(s=8,b=V8,w=dict(imp=['fúndica'])),[]),
        ('aumentada',dict(s=8,b=V8,w=dict(vv=['aum'])),[U7]),('aumentada e perda',dict(s=8,b=dict(V8,semBcf='aus'),w=dict(vv=['aum'])),[PE]),('aumentada e suspeita',dict(s=6,b=dict(rCCN='0.4',semBcf='aus'),w=dict(vv=['aum'])),[U7]),('aumentada e descolamento',dict(s=8,b=dict(V8,vDesc='pres'),w=dict(vv=['aum'])),[U7]),('aumentada e FC baixa',dict(s=7,b=dict(rCCN='1.0',semBcf='pres',fcf1='95'),w=dict(vv=['aum'])),[C7]),('aumentada e baixa',dict(s=8,b=V8,w=dict(vv=['aum'],imp=['baixa'])),[CI,U7]),
        ('calcificada',dict(s=8,b=V8,w=dict(vv=['calc'])),[]),('habitual',dict(s=8,b=V8,w=dict(vv=['ok'])),[]),('só descolamento',dict(s=8,b=dict(V8,vDesc='pres')),[D24]),('normal',dict(s=8,b=V8),[]),('óbito de 12 semanas',dict(s=12,b=X12),[PE])):
        r=q.evaluate(J,a); ok(sorted(P(r))==sorted(e),('1º trimestre: sugestão',nm,r['sg'],e,r['co'],r['ld'][-200:])); ok('ugere-se' not in ' '.join(r['co']),('1º trimestre: conclusão limpa',nm,r['co']))
        if nm.startswith('bexiga'): ok(('Sugere-se '+MF+'.' in r['ld'])==(MF in e) and any(x.startswith('Achado morfológico: megabexiga') for x in r['co'])==(MF in e),('megabexiga: textos',nm,r['co'],r['ld'][-260:]))
        if nm.startswith('baixa'): ok(any(x.startswith('Implantação baixa do saco gestacional') for x in r['co']),('implantação na conclusão',nm,r['co']))
        if 'aumentada' in nm: ok('Vesícula vitelina aumentada.' in r['co'],('vesícula na conclusão',nm,r['co']))
    # ---- (e) gemelar: a placenta é da gestação e a FC é de cada feto
    G=r"""(v)=>{ $('bRst').click(); setModo('bio'); $('sem').value=30; $('dias').value=0; IGSRC='mao'; run(); $('gemelar').checked=true; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); $('plVel').checked=true; $('fcf2').value=v; run(); return $('ldT').textContent; }"""
    for v,e in (('150',0),('95',1),('230',1)):
        t=q.evaluate(G,v); ok(t.count('Sugere-se '+VP+'.')==1 and t.count('cardia persistir.')==e,('gemelar',v,t[-500:]))
    # ---- (f) sorteio
    rnd=random.Random(1538); n=i=h=0
    while n<170:
        i+=1; a=_aleat(rnd,i); w=a['w']; t1=a['sem']<14
        if t1:
            if rnd.random()<.45: w['imp']=rnd.choice(['baixa','fúndica'])
            if rnd.random()<.45: w['vv']=rnd.choice(['aum','calc'])
            if rnd.random()<.3: a['f']['vDesc']='pres'
        else:
            if rnd.random()<.4 and not a['f'].get('obito'): a['f']['fcf2']=str(rnd.choice([60,95,110,165,180,190,220]))
            if rnd.random()<.35: w['rit']=rnd.choice(['ext','taq','bra'])
            if rnd.random()<.35: a['f'].update(rnd.choice([dict(plVel=1),dict(plForma='bilob'),dict(plForma='acess'),dict(plRec=1,plAcr=1),dict(plRec=1)]))
            if rnd.random()<.2 and a['sem']>=20: w['plc']=['dpp']
        r=q.evaluate(_JL,a)
        if not r: continue
        n+=1; co=' '.join(r['N']['conc']); sg=r['N']['sug']; on=(i,a['sem'],r['tipo'],co[:330],sg); L=[x.strip() for x in sg.rstrip('.').split('; ') if x.strip()]; pe=perdeu(r['cru'],r['N']); ok(not pe,('sorteio: perdeu',on,pe[:2])); ok(len(L)==len(set(L)) and not re.search(r'  |\.\.|;;|; ;|undefined|\( |\(\)',sg) and (not sg or sg.endswith('.')),('sugestão suja ou repetida',on))
        ok(sum(x.count('avaliação obstétrica') for x in L)<=1 or 'investigação da causa' in sg,('avaliação obstétrica duas vezes',on)); ok(not (IMP in co and any(x.startswith((AO,VP)) and 'investigação' not in x for x in L)),('"imediata" ao lado da comum',on)); ok(sum('ecocardiografia' in x and 'reavaliação do ritmo' not in x for x in L)<=1,('ecocardiografia duas vezes',on))
        ok(not ('7 a 10 dias' in sg and '2 a 4 semanas' in sg) and sum(bool(re.search(r'^(controle ultrass|nova ultrass)',x)) for x in L)<=1,('dois controles',on))
        for ac,su in ((r'Bradicardia fetal|Taquicardia fetal: frequência cardíaca de (1[89]\d|2\d\d)','ecocardiografia|imediata'),('acretismo','serviço de referência'),('bilobada|acessório|velamentosa','vasa prévia|imediata|Óbito|óbito'),('megabexiga','medicina fetal'),('Implantação baixa','cicatriz uterina'),('Vesícula vitelina aumentada','dias|avaliação obstétrica|complementação')):
            if re.search(ac,co): h+=1; ok(re.search(su,sg+co),('achado sem a sua sugestão',ac,on))
    ok(h>70,('sorteio com os achados da R15.38',h,n)); ok(not er,('erro de JavaScript',er[:3])); q.evaluate("()=>localStorage.clear()"); q.close(); grupo('79 FC medida, acretismo precoce, vasa prévia e 1º trimestre com sugestão (R15.38)',N[0],F)

def g_r1539(pg0):
    """Grupo 80 (R15.39): (a) circunferência cefálica: percentil e alerta contra a curva oficial; (b) sugestão específica: achado sozinho e em pares, com oráculo próprio; (c) FC antes de
    18 semanas; (d) uterinas: a curva que vale para a via e a idade; (e) nenhum valor digitado some do laudo; (f) malformações, líquido, TN; (g) gemelar; (h) sorteio."""
    import itertools, random, math; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300)
    J=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.s; $('dias').value=a.d||0; IGSRC='mao'; run(); const vt=document.querySelector('.viaViabBtn[data-viab="'+(a.vb||'tv')+'"]'); if(vt&&a.s<14) vt.click(); if(a.cur&&CURVA_UT!==a.cur) document.querySelector('.curvaUtBtn').click(); if(a.via) document.querySelector('.viaUtBtn[data-via="'+a.via+'"]').click();
      if(a.psv) $('lnkPsv').click(); if(a.dir) setModo('dir'); Object.keys(a.b).forEach(k=>{ const e=$(k); if(e.type==='checkbox') e.checked=!!a.b[k]; else e.value=a.b[k]; }); run(); if(a.t) document.querySelector('#segTit button[data-t='+a.t+']').click();
      $('bWord').click(); if(WX.campos().indexOf('plLoc')>=0) WX.set('plLoc',['anterior']); Object.keys(a.w||{}).forEach(k=>WX.set(k,a.w[k][0],a.w[k][1])); const fa=$('wxFalta').textContent, n=WX.arruma(), cru=WX.monta(), t=WX.tipo(); $('wxX').click();
      const L=[], B={}; n.corpo.forEach(x=>{ if(typeof x==='string') L.push(x); else if(x.lin){ L.push(x.lin.join(' | ')); B[x.lin[0]]=x.lin.concat([x.al]); } else if(x.p) L.push(x.r+': '+x.p); });
      return {ld:$('ldT').textContent,co:n.conc,sg:n.sug,cp:L,B:B,nt:n.nota,t:t,cc:$('bCCIg').textContent,ut:($('rUtRes').textContent||'')+($('utRes').textContent||''),bt:document.querySelector('.curvaUtBtn').textContent,fa:fa,chk:$('chk').textContent,cru:cru,N:n}; }"""
    P=lambda r:[x.strip() for x in r['sg'].rstrip('.').split('; ') if x.strip()]; V=lambda x,c: ('%.*f'%(c,x)).replace('.',',')
    GE='correlação clínica e seguimento conforme protocolo assistencial'; MF='avaliação em medicina fetal'; NE='neurossonografia fetal'; EC='ecocardiografia fetal'; GN='discussão de estudo genético fetal'; AO='avaliação obstétrica'; DO='Doppler obstétrico'; CD='controle por Doppler'; PL='pesquisa de perda de líquido amniótico'; PP='medidas de prevenção do parto prematuro'; PO='investigação das causas maternas e fetais do polidrâmnio'
    def medf(ex=(),curto=0,cond=''):
        e=[x for x in (NE,EC,GN) if x in ex]; s=lst(e).replace(NE+' e '+EC,'neurossonografia e ecocardiografia fetal'); return MF+(' em curto prazo' if curto else '')+(', com '+s if e else '')+cond
    def lst(a): return a[0] if len(a)==1 else ', '.join(a[:-1])+' e '+a[-1] if a else ''
    def obsf(ex=()): e=[x for x in (DO,CD,PL,PP) if x in ex]; return AO+(', com '+lst(e) if e else '')
    # ---- (a) circunferência cefálica. Tabela oficial INTERGROWTH-21st (semanas exatas): p3, p50 e p97 em mm
    OF={28:(243.6,260.4,277.2),29:(252.5,269.6,286.7),30:(261.0,278.4,295.8),32:(276.3,294.4,312.5),34:(289.1,308.1,327.1),36:(299.2,319.4,339.6),38:(306.1,328.1,350.0),40:(309.6,333.9,358.3)}
    for s,(a,b,c) in OF.items():
        z=q.evaluate("(a)=>a.map(x=>ccZ(x[0],x[1]))",[[a,s],[b,s],[c,s]]); ok(abs(z[0]+1.881)<.012 and abs(z[1])<.012 and abs(z[2]-1.881)<.012,('curva da CC',s,z))
    def msd(g): L=math.log(g); return -28.2849+1.69267*g*g-0.397485*g*g*L, 1.98735+0.0136772*g**3-0.00726264*g**3*L+0.000976253*g**3*L*L
    TX={'micro':'circunferência cefálica abaixo de 3 desvios-padrão (sugestiva de microcefalia)','baixa':'circunferência cefálica abaixo de 2 desvios-padrão','alta':'circunferência cefálica acima de 2 desvios-padrão'}; TB={'micro':'abaixo de 3','baixa':'abaixo de 2','alta':'acima de 2'}
    for (s,d),z0,t in itertools.product(((14,0),(16,3),(20,0),(24,5),(28,0),(31,6),(34,0),(37,2),(40,0)),(-4.5,-3.06,-2.94,-2.06,-1.94,-.7,0,1.3,1.94,2.06,3.5),('obst','morfo')):
        g=s+d/7; m,sd=msd(g); v=round((m+z0*sd)/10,2)
        if not 7<=v<=38: continue
        z=(v*10-m)/sd; fl='micro' if z<-3 else 'baixa' if z<-2 else 'alta' if z>2 else 'ok'; r=q.evaluate(J,dict(s=s,d=d,t=t,b=dict(bCC=str(v),mbv='4.5'))); on=(s,d,v,round(z,2),t); pc=50*(1+math.erf(z/math.sqrt(2))); lin=r['B'].get('Circunferência cefálica') or ['']*5
        esp='abaixo do 1' if pc<1 else 'acima do 99' if pc>99 else None; ok(lin[3]==esp if esp and abs(pc-1)>.05 and abs(pc-99)>.05 else re.match(r'^\d+$|^(abaixo|acima) do ',lin[3]) and abs(float(re.search(r'\d+',lin[3]).group())-pc)<=.6,('percentil da CC na tabela',on,lin,round(pc,2)))
        ok(lin[4]==(0 if fl=='ok' else 1) and 'INTERGROWTH-21st' in r['nt'] and 'cefálica' in r['nt'],('CC: destaque e referência',on,lin,r['nt'])); cc=' '.join(r['co'])
        if fl=='ok': ok('cefálica' not in cc and 'desvios-padrão' not in r['ld']+' '.join(r['cp']) and NE not in r['sg'] and ' DP' not in r['cc'],('CC normal com alerta',on,r['co'],r['cc']))
        else:
            ln='Circunferência cefálica de %s cm, %s desvios-padrão para a idade gestacional (INTERGROWTH-21st).'%(V(v,2),TB[fl]); ok('Achado morfológico: '+TX[fl]+'.' in r['co'],('CC: conclusão',on,r['co'])); ok(ln in r['ld'] and sum(ln.rstrip('.') in x for x in r['cp'])==1,('CC: descrição',on,r['cp'][:6])); ok(P(r)==[NE if fl=='alta' else medf([NE])],('CC: sugestão',on,r['sg'])); ok(TB[fl]+' DP' in r['cc'],('CC: aviso na tela',on,r['cc']))
            ok('Ausência de alterações' not in cc and not any(x.startswith('Sem alterações evidentes') for x in r['cp']) and TX[fl] in r['ld'],('CC alterada ao lado de "normal"',on,r['co'],r['cp'][:4]))
    for id_,v in (('bCC','38.6'),('bCA','45'),('bDBP','12'),('bFL','9.5')):   # valor fora da faixa: o aviso tem de estar à vista, ao lado do peso
        r=q.evaluate("(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=39; $('dias').value=0; IGSRC='mao'; Object.assign($('bDBP'),{value:'9.4'}); $('bCC').value='34'; $('bCA').value='35'; $('bFL').value='7.4'; $(a[0]).value=a[1]; run(); document.querySelector('.tab[data-p=p1]').click(); const e=[...document.querySelectorAll('.res [data-plc=\"'+a[0]+'\"]')]; return e.map(x=>x.getBoundingClientRect().height>0); }",[id_,v]); ok(r==[True],('aviso de valor fora da faixa escondido',id_,r))
    for a in (dict(s=41,b=dict(bCC='28',mbv='4')),dict(s=34,b=dict(bCC='24',mbv='4',obito=1)),dict(s=34,dir=1,b=dict(bCC='24',pDir='2200',mbv='4'))):
        r=q.evaluate(J,a); ok('desvios-padrão' not in r['ld']+' '.join(r['co']+r['cp']) and NE not in r['sg'] and (r['B'].get('Circunferência cefálica') or ['']*4)[3]=='',('CC sem curva, no óbito ou com peso informado',a,r['co'],r['sg'],r['B'].get('Circunferência cefálica')))
    # ---- (b) sugestão específica: cada achado diz o que pede; em par, soma sem repetir
    X=lambda **k: dict(dict(med=0,ex=(),curto=0,obs=(),aval=0,ou=(),uri=0,ger=0,psv=0,urg=0),**k)
    B22=dict(bDBP='5.4',bCC='19.8',bCA='17.3',bFL='3.8',mbv='4.8'); B32=dict(bDBP='8.0',bCC='29.4',bCA='27.8',bFL='6.1',mbv='4.8')
    A22=[('átrio',dict(eAtr='1.2'),X(med=1,ex=(NE,))),('cerebelo',dict(eCer='1.5'),X(med=1,ex=(NE,))),('cisterna obliterada',dict(eCis='0.1'),X(med=1,ex=(NE,))),('cisterna aumentada',dict(eCis='1.2'),X(med=1,ex=(NE,))),('eixo',dict(eEix='75'),X(med=1,ex=(EC,))),('prega',dict(ePrg='0.7'),X(med=1)),('osso nasal',dict(eON='0.2'),X(med=1)),('um osso curto',dict(eUme='2.4'),X(ger=1)),('dois ossos curtos',dict(eUln='2.0',eTib='2.0'),X(med=1)),
         ('bexiga anormal',dict(eBexUTD='alt'),X(med=1)),('ureter',dict(eUreUTD='dil'),X(med=1)),('parênquima',dict(ePar2='fino'),X(med=1,uri=1)),('cálices',dict(eCal='per'),X(med=1,uri=1)),('pelve A2-3',dict(ePel='0.9'),X(med=1,uri=1)),('pelve A1',dict(ePel='0.5'),X(ger=1)),('intestino',dict(mInt='pres'),X(med=1,marc=1)),('foco',dict(mFoco='pres'),X(ger=1,marc=1)),('dois marcadores',dict(mFoco='pres',mCpc='pres'),X(med=1)),('artéria única',dict(mAu='pres'),X(ger=1,marc=1)),
         ('colo curto',dict(eColo='2.0'),X(obs=(PP,),aval=1)),('oligo',dict(mbv='1.5'),X(obs=(PL,),aval=1)),('poli',dict(mbv='9'),X(ou=(PO,))),('anemia',dict(psv='55'),X(med=1,curto=1,psv=1)),('CC pequena',dict(bCC='17.5'),X(med=1,ex=(NE,))),('CC grande',dict(bCC='22.0'),X(ou=(NE,))),('restrição sem Doppler',dict(bCA='13.0'),X(obs=(DO,),aval=1)),('colo aberto',dict(cAb=1),X(urg=1)),('nada',{},X())]
    A32=[('PIG sem alteração',dict(bCA='25.6',bFL='5.8',auip='0.95',acmip='1.9',diast='pres'),X(ou=('controle do crescimento fetal e do Doppler em 2 a 3 semanas',),pig=1)),('restrição com Doppler alterado',dict(bCA='23.5',auip='1.45',acmip='1.3',diast='pres'),X(obs=(CD,),aval=1)),('colo reduzido',dict(eColo='2.0'),X(aval=1)),('oligo',dict(mbv='1.5'),X(obs=(PL,),aval=1)),('átrio',dict(eAtr='1.6'),X(med=1,ex=(NE,))),('eixo',dict(eEix='75'),X(med=1,ex=(EC,))),('umbilical alta',dict(auip='1.5',acmip='2.1',diast='pres'),X(obs=(CD,),aval=1)),('diástole zero',dict(auip='2.0',acmip='1.3',diast='zero'),X(grave=1)),('nada',{},X())]
    def espera(L):
        o=dict(med=any(x['med'] for x in L),ex=set().union(*[x['ex'] for x in L]),curto=any(x['curto'] for x in L),obs=set().union(*[x['obs'] for x in L]),aval=any(x['aval'] for x in L),ou=[u for x in L for u in x['ou']]); uri=any(x['uri'] for x in L); o['med']=o['med'] or sum(x.get('marc',0) for x in L)>1; urg=any(x['urg'] for x in L); gr=any(x.get('grave') for x in L)
        if PL in o['obs'] and uri: o['obs'].discard(PL); o['med']=True; o['aval']=any(x['aval'] and PL not in x['obs'] for x in L)
        if gr: o['aval']=any(PP in x['obs'] for x in L); o['obs']-={PL,CD,DO}
        if DO in o['obs'] and any(x['psv'] for x in L): o['obs'].discard(DO); o['obs'].add(CD)   # já há Doppler: o que falta é o controle
        S=[]
        if o['med']: S.append(medf(o['ex'],o['curto']))
        for u in dict.fromkeys(o['ou']):
            if u==NE and NE in o['ex']: continue
            S.append(u)
        if (o['obs'] or o['aval']) and not urg: S.append(obsf(o['obs']))
        return S
    for s,B0,LL in ((22,B22,A22),(32,B32,A32)):
        for i,(n1,f1,x1) in enumerate(LL):
            for n2,f2,x2 in LL[i:]:
                if n1!=n2 and set(f1)&set(f2): continue
                if n1!=n2 and (x1.get('pig') or x2.get('pig')) and 'nada' not in(n1,n2): continue   # o par muda a classe do crescimento
                if n1!=n2 and s==32 and 'restrição' in n1+n2 and 'auip' in dict(f1,**f2) and 'diast' in f1 and 'diast' in f2: continue
                L=[x1] if n1==n2 else [x1,x2]; b=dict(B0,**f1); b.update(f2); t='morfo' if (i+len(n2))%2 else 'obst'; r=q.evaluate(J,dict(s=s,t=t,b=b,psv='psv' in b)); on=(s,n1,n2,t); e=espera(L); g=P(r)
                if not e: e=[GE] if any(x['ger'] or x.get('grave') for x in L) and not any(x['urg'] for x in L) else []
                ok(sorted(g)==sorted(e),('sugestão',on,g,e)); ok('ugere-se' not in ' '.join(r['co']),('sugestão sobrou na conclusão',on,r['co'])); lx=re.findall(r'Sugere-se ([^.]*)\.',r['ld']); ok(sorted(lx)==sorted(e),('sugestão no texto do app',on,lx,e))
                ok(not any(x['urg'] for x in L) or 'imediata' in r['co'][0],('urgência primeiro',on,r['co']))
    r=q.evaluate(J,dict(s=22,b=dict(eColo='1.8'))); ok(P(r)==[obsf([PP])] and 'Sugere-se '+obsf([PP])+'.' in r['ld'] and r['co'][0].startswith('Colo curto'),('colo curto sem mais nada medido',r['co'],r['sg'],r['ld']))
    r=q.evaluate(J,dict(s=38,b=dict(bDBP='9.0',bCC='32.4',bCA='31.4',bFL='6.9',mbv='4',auip='0.8',acmip='1.6',diast='pres'))); ok(any('pequeno para a idade' in x for x in r['co']) and P(r)==[obsf([CD])],('feto pequeno a termo não espera 2 a 3 semanas',r['co'],r['sg']))
    # ---- (c) FC antes de 18 semanas
    for (s,d),v in itertools.product(((8,1),(8,6),(9,3),(9,6),(10,0),(10,2),(10,3),(11,0),(12,4),(13,6),(14,0),(15,3),(17,6)),(60,90,110,111,125,150,165,179,180,200)):
        g=s+d/7; tri=s<14; b=dict(fcf1=str(v),semBcf='pres',rCCN={8:'1.7',9:'2.5',10:'3.4',11:'4.6',12:'6.2',13:'7.9'}[s]) if tri else dict(fcf2=str(v),bDBP='3.0',mbv='4'); r=q.evaluate(J,dict(s=s,d=d,b=b)); on=(s,d,v); co=' '.join(r['co']); len_=v<=110; rap=v>=180; bre=', se a %s persistir'%('bradicardia' if len_ else 'taquicardia')
        if r['fa'] and 'requência' in r['fa']: continue
        fc=[x for x in r['co'] if 'requência cardíaca' in x]; g_=[x for x in P(r) if x!=GE]
        if s<10 or (s==10 and d<3): ok(('controle ultrassonográfico em 7 a 10 dias' in g_)==len_,('FC antes de 10+3: controle',on,r['co'],r['sg'])); ok(bool(fc) if len_ else (s==10)<=(not fc),('FC antes de 10+3: conclusão',on,r['co']))
        elif s<14: ok((medf([EC],0,bre) in g_)==len_ and not(rap and g_),('FC de 10+3 a 13+6: sugestão',on,r['sg'])); ok(not fc or fc[0].endswith('; reavaliar.'),('FC de 10+3 a 13+6: reavaliar',on,fc)); ok(bool(fc)>=len_,('FC muito baixa sem conclusão',on,r['co']))
        else: ok((g_==[medf([EC],0,bre)])==(len_ or rap) and bool(fc)==(len_ or rap) and (not fc or fc[0]==('Bradicardia' if len_ else 'Taquicardia')+' fetal: frequência cardíaca de %d bpm (%s); confirmar se persistente.'%(v,'110 bpm ou menos' if len_ else '180 bpm ou mais')),('FC de 14 a 17+6',on,r['co'],r['sg']))
        ok('ugere-se' not in co and str(v)+' bpm' in ' '.join(r['cp']),('FC: valor no corpo, conclusão limpa',on,r['cp'][:3],r['co']))
    # ---- (d) uterinas
    comp=lambda c,g,via: (11<=g<=41 and via==('tv' if g<15 else 'ta')) if c=='gomez' else (10<=g<=39 and via=='ta'); NMC={'gomez':'Gómez','cavoretto':'Cavoretto'}
    CN={10:'3.4',11:'4.6',12:'6.2',13:'7.9'}
    for (s,d),via,cur,ip in itertools.product(((10,0),(10,6),(11,0),(12,3),(13,6),(14,0),(14,6),(15,0),(22,0),(39,0),(39,3),(41,0)),('ta','tv'),('gomez','cavoretto'),(('0.70','0.80'),('3.40','3.20'),('1.00',None),(None,'1.10'))):
        g=s+d/7; tri=s<14; k=('rUtD','rUtE') if tri else ('utD','utE'); b=dict(rCCN=CN[s],semBcf='pres') if tri else dict(bDBP='3.0',mbv='4'); b.update({a:x for a,x in zip(k,ip) if x}); r=q.evaluate(J,dict(s=s,d=d,via=via,cur=cur,b=b)); gu=q.evaluate("()=>utGA()") if tri else g; on=(s,d,via,cur,ip); T=' '.join(r['cp'])
        ef=cur if comp(cur,gu,via) else ({'gomez':'cavoretto','cavoretto':'gomez'}[cur] if comp({'gomez':'cavoretto','cavoretto':'gomez'}[cur],gu,via) else None)
        if None in ip: ok('Artéria uterina '+('direita' if ip[0] else 'esquerda')+': IP '+V(float(ip[0] or ip[1]),2)+'; '+('esquerda' if ip[0] else 'direita')+' não medida, sem classificação.' in T,('uterina de um lado só',on,r['cp'])); ok('Só um lado da uterina' in r['chk'],('um lado: aviso',on,r['chk'][:200])); continue
        md=(float(ip[0])+float(ip[1]))/2; ok(V(md,2) in T,('IP médio fora do laudo',on,r['cp']))
        if ef is None: ok('sem referência aplicável para esta idade gestacional e via' in T and 'percentil 95' not in ' '.join(r['co']),('uterinas sem curva',on,r['cp'],r['co'])); continue
        p95=q.evaluate("(a)=>a[0]==='cavoretto'?interpN(T_UT_CAV,a[1])[7]:interp(T_UT,a[1])[2]",[ef,gu]); alto=md>p95; ok((NMC[ef] in (T if tri else r['nt'])) and NMC[ef] in r['bt'],('curva usada: laudo e botão',on,ef,r['nt'],r['bt'])); ok(('acima do percentil 95' in T or bool(re.search(r'(?<!não )elevado',T)))==alto and ('uterinas' in ' '.join(r['co']) and 'percentil' in ' '.join(r['co']))==alto,('uterinas: classificação',on,round(md,2),p95,r['cp'],r['co'])); ok(('cálculo do risco de pré-eclâmpsia em software validado' in P(r))==(alto and tri),('uterinas: sugestão',on,r['sg']))
    # ---- (e) valor digitado aparece no laudo, normal ou não, com ou sem referência
    VA=dict(eAtr=('0.7','1.0','1.3'),eCer=('1.6','2.2','4.4','5.5'),eCis=('0.1','0.5','1.3'),ePrg=('0.3','0.8'),eDio=('1.1','1.7','2.5'),eDbo=('3.1','4.2','5.9'),eON=('0.2','0.7'),ePFN=('0.3','0.8'),eUme=('2.0','3.7','6.0'),eRad=('1.5','4.6'),eUln=('1.7','5.0'),eTib=('1.6','5.2'),eFib=('1.6','5.1'),ePel=('0.2','0.6','1.8'),eUre=('0.2','0.9'),eBex=('1.2','3.4'),ePar=('0.1','0.6'),eCT=('9.0','17.0','26.0'),eEix=('45','80'),ePla=('1.1','2.4','6.2'),eColo=('1.2','2.7','3.5','4.8'),mbv=('1.2','4.6','11.0'),ila=('3.0','14.0','31.0'),auip=('0.62','1.91'),acmip=('0.83','2.41'),psv=('31.0','88.0'),dvip=('0.31','1.27'),plOI=('1.3','4.4'),fcf2=('95','144','190'))
    def tem(T,k,v):
        x=float(v)
        if k in('eEix','fcf2'): return re.search(r'(?<!\d)'+v+r'(°| bpm)',T)
        return any(re.search(r'(?<![\d,])'+re.escape(V(x,c))+r'(?!\d)',T) for c in (1,2))
    for s,t,ob in ((15,'obst',0),(18,'morfo',0),(22,'obst',0),(22,'morfo',0),(34,'obst',0),(34,'morfo',0),(41,'obst',0),(30,'obst',1)):
        for k,vs in VA.items():
            for v in vs:
                if ob and k in('auip','acmip','psv','dvip','fcf2'): continue
                r=q.evaluate(J,dict(s=s,t=t,psv=k=='psv',b=dict({k:v},bDBP='3.33',**(dict(obito=1) if ob else {}),**(dict(eBex='6.0') if k=='ePar' else {})))); T=' // '.join(r['cp'])
                if 'bloque' in r['fa'] or 'Confira a freq' in r['fa']: continue
                ok(tem(T,k,v),('valor digitado sumiu do laudo',s,t,ob,k,v,T[-420:]))
    VB=[('rTN','0.18','1,8 mm'),('rTN','0.42','4,2 mm'),('eBex','0.4','4,0 mm'),('eBex','0.9','9,0 mm'),('rDVIP','1.12','1,12'),('rTR','85','85 cm/s'),('fcf1','160','160 bpm')]
    for (k,v,e),t,bc in itertools.product(VB,('obst','morfo'),('pres','aus')):
        if bc=='aus' and k in('rTR','fcf1'): continue
        r=q.evaluate(J,dict(s=12,t=t,b={'rCCN':'6.2','semBcf':bc,k:v})); ok(e in ' '.join(r['cp']),('1º trimestre: valor sumiu',k,v,t,bc,r['cp']))
    for tr,du,e in (('50','na','Ausência'),('50','maior','Ausência'),('60','na','Ausência'),('61','na','sem a duração'),('85','menor','Ausência'),('85','maior','Regurgitação tricúspide presente'),(None,'menor','Ausência'),(None,'maior','sem a medida do pico'),(None,'na',None)):
        r=q.evaluate(J,dict(s=12,t='morfo',b=dict({'rCCN':'6.2','semBcf':'pres','rTRdur':du},**({'rTR':tr} if tr else {})))); T=[x for x in r['cp'] if 'ricúspide' in x]; ok((len(T)==1 and e in T[0]) if e else not T,('tricúspide',tr,du,T)); ok(('Tricúspide' in r['chk'])==bool(e and e.startswith('sem')),('tricúspide: aviso',tr,du,r['chk'][:160]))
    for s,b,e in ((12,dict(semBcf='pres',rTN='0.18'),'Translucência nucal de 1,8 mm, sem classificação: a referência vale para comprimento cabeça-nádegas de 45 a 84 mm.'),(10,dict(rCCN='3.4',semBcf='pres',rTN='0.18'),'Translucência nucal de 1,8 mm, sem classificação'),(10,dict(rCCN='3.4',semBcf='pres',rTR='85'),'Fluxo tricúspide com pico de 85 cm/s, sem classificação fora de 11+0 a 13+6 semanas.'),(12,dict(rCCN='6.2',semBcf='pres',rTN='0.18'),'Translucência nucal de 1,8 mm (')):
        r=q.evaluate(J,dict(s=s,b=b)); T=' '.join(r['cp']); ok(e in T and T.count('ranslucência')+T.count('ricúspide')==1 and 'alterados' not in ' '.join(r['co']),('TN ou tricúspide fora da referência',s,b,r['cp'],r['co']))
    for m_ in ('vSac','vNada'):   # morfológico escolhido e só o saco (ou nada) à vista: não se descreve feto vivo
        r=q.evaluate("(m)=>{ $('bRst').click(); $('sem').value=12; $('dias').value=0; IGSRC='mao'; run(); $(m).click(); run(); document.querySelector('#segTit button[data-t=morfo]').click(); $('bWord').click(); const n=JSON.stringify(WX.arruma()), t=WX.tipo(); $('wxX').click(); return [t,n]; }",m_); ok(r[0]=='ini' and not re.search('vitalidade|feto único|Identifica-se|morfológicas',r[1]),('sem embrião virou morfológico',m_,r[0],r[1][:400]))
    for s,e in ((17,0),(30,1)): r=q.evaluate(J,dict(s=s,b=dict(bDBP='3.7',auip='1.1',acmip='1.9',dvip='0.5'))); ok(('Ciobanu' in r['nt'])==bool(e),('referência citada sem classificar',s,r['nt']))
    # sobra de antes: trocar para "só o saco" ou "sem saco" não pode levar bexiga, TN ou tricúspide do feto que não está mais lá; nada sai repetido
    for m_,ut in itertools.product(('sac_only','none'),(0,1)):
        r=q.evaluate(r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=12; $('dias').value=0; IGSRC='mao'; run(); document.querySelector('.viaViabBtn[data-viab="tv"]').click(); const P={rCCN:'6.2',semBcf:'pres',rTN:'0.42',eBex:'0.9',rTR:'85',rDVIP:'1.9'}; if(a[1]) Object.assign(P,{rUtD:'3.4',rUtE:'3.6'}); Object.keys(P).forEach(k=>{ $(k).value=P[k]; }); run(); const v=/medicina fetal/.test($('ldT').textContent);
          setViabMode(a[0]); if(a[0]==='none'){ $('vCav').value='vaz'; $('vColo').value='abe'; } else { $('dmsg').value='1.0'; $('vVV').value='ok'; } run(); $('bWord').click(); const n=WX.arruma(); $('wxX').click(); return [v,$('ldT').textContent,JSON.stringify(n),$('chk').textContent]; }""",[m_,ut])
        ok(r[0] and not re.search(r'[Bb]exiga|megabexiga|ricúspide|ranslucência|medicina fetal|pré-eclâmpsia|ucto venoso',r[1]+r[2]) and 'ricúspide' not in r[3],('sobra do feto no exame sem embrião',m_,ut,r[1][-300:],r[2][-300:])); ok(('3,50' in r[2])==bool(ut),('uterina digitada sem embrião',m_,ut,r[2][-300:])); ok(m_!='none' or r[2].count('Colo uterino aberto')==1,('colo repetido',r[2][:500]))
    # ---- (f) malformações, líquido livre, TN e líquido com medida
    ML={'anen':(),'fen':(),'esp':(NE,),'car':(EC,),'hdc':(EC,),'onf':(EC,),'gas':(),'pe':(),'pol':()}
    for z in [(a,) for a in ML]+list(itertools.combinations(ML,2)):
        for hid,at,rit in ((0,0,''),(1,0,''),(0,1,''),(0,0,'taq')):
            r=q.evaluate(J,dict(s=22,t='morfo',b=dict(B22,**(dict(eAtr='1.2') if at else {})),w=dict(mal=[list(z)+(['hid'] if hid else [])],**(dict(rit=[rit]) if rit else {})))); ex=set().union(*[ML[a] for a in z])|({EC} if hid else set())|({NE} if at else set()); ec=EC in ex
            e=[medf(ex,hid or (rit and ec))]+([EC+' em curto prazo'] if rit and not ec else []); ok(sorted(P(r))==sorted(e) and 'ugere-se' not in ' '.join(r['co']),('malformação: sugestão',z,hid,at,rit,r['sg'],e))
    for a,e in ((dict(s=22,b=dict(B22,obito=1),w=dict(mal=[['car','hid']])),['avaliação obstétrica e investigação da causa']),(dict(s=12,t='morfo',b=dict(rCCN='6.2',semBcf='aus'),w=dict(mal=[['onf']])),[AO]),(dict(s=22,b=B22,w=dict(mal=[['out'],'teratoma sacrococcígeo'])),[MF]),(dict(s=22,b=B22,w=dict(mal=[['out'],'teratoma. Sugere-se ressonância fetal'])),None),(dict(s=22,b=B22,w=dict(plc=[['hem']])),[GE]),(dict(s=22,b=dict(B22,eAtr='1.2'),w=dict(plc=[['hem']])),[medf([NE])]),
        (dict(s=8,b=dict(rCCN='1.6',semBcf='pres'),w=dict(ll=['mod'])),[AO+' em curto prazo']),(dict(s=8,b=dict(rCCN='1.6',semBcf='aus'),w=dict(ll=['mod'])),[AO+' em curto prazo']),(dict(s=8,b=dict(rCCN='1.6',semBcf='pres'),w=dict(ll=['peq'])),[]),
        (dict(s=12,t='morfo',b=dict(rCCN='6.2',semBcf='pres',rTN='0.35')),['cálculo de risco em software específico',medf([EC,GN])]),(dict(s=12,t='morfo',b=dict(rCCN='6.2',semBcf='pres',rTN='0.34')),['cálculo de risco em software específico','aconselhamento e correlação clínica']),(dict(s=12,t='morfo',b=dict(rCCN='6.2',semBcf='pres',rTN='0.40',eBex='0.9')),['cálculo de risco em software específico',medf([EC,GN])])):
        r=q.evaluate(J,a); ok(sorted(P(r))==sorted(e) if e is not None else MF not in r['sg'],('sugestão da folha',a.get('w') or a['b'],r['sg'],e,r['co']))
        if a['b'].get('rTN'): ok(any('translucência nucal aumentada ('+V(float(a['b']['rTN'])*10,1)+' mm)' in x for x in r['co']),('TN sem a medida na conclusão',r['co']))
    for s,(k,v,e) in itertools.product((30,32),(('mbv','1.5','Oligoâmnio, maior bolsão de 1,5 cm.'),('mbv','0','Oligoâmnio, maior bolsão de 0,0 cm.'),('mbv','9','Polidrâmnio leve, maior bolsão de 9,0 cm.'),('mbv','13','Polidrâmnio moderado, maior bolsão de 13,0 cm.'),('mbv','17','Polidrâmnio grave, maior bolsão de 17,0 cm.'),('ila','3','Oligoâmnio, ILA de 3,0 cm.'),('ila','26','Polidrâmnio leve, ILA de 26,0 cm.'))):
        r=q.evaluate(J,dict(s=s,b=dict({k2:v2 for k2,v2 in B32.items() if k2!='mbv'},**{k:v}))); ok(e in r['co'],('líquido com medida e grau',k,v,r['co']))
    # ---- (g) gemelar: a conduta sai uma vez para a gestação
    BG=dict(bDBP='7.6',bCC='27.8',bCA='26.0',bFL='5.7',mbv='4.5')
    for A_,B_,cor,e in ((BG,BG,'dc',[]),(dict(BG,eAtr='1.2'),BG,'dc',[medf([NE])]),(dict(BG,eAtr='1.2'),dict(BG,eEix='75'),'dc',[medf([NE,EC])]),(BG,dict(BG,psv='75'),'dc',[medf((),1)]),(dict(BG,eAtr='1.2'),dict(BG,eAtr='1.3'),'mc',[medf([NE])]),(dict(BG,mbv='1.5'),BG,'dc',[obsf([PL])]),(dict(BG,mFoco='pres'),BG,'dc',[GE]),(dict(BG,mFoco='pres'),dict(BG,bCC='24.5'),'dc',[medf([NE])])):
        t=q.evaluate("(c)=>{ if(c.B.psv) $('lnkPsv').click(); return ("+_JS_CMP+")(c).ld; }",dict(tipo='g',sem=30,dias=0,cor=cor,A=A_,B=B_)); g=re.findall(r'Sugere-se ([^.]*)\.',t); ok(sorted(g)==sorted(e),('gemelar: sugestão',{k:v for k,v in A_.items() if BG.get(k)!=v},{k:v for k,v in B_.items() if BG.get(k)!=v},cor,g,e,t[-400:]))
    # ---- (h) sorteio
    rnd=random.Random(1539); n=i=h=0
    while n<230:
        i+=1; a=_aleat(rnd,i); w=a['w']; t1=a['sem']<14
        if not t1:
            if rnd.random()<.3: w['mal']=rnd.sample(['anen','fen','esp','car','hdc','onf','gas','pe','hid'],rnd.choice([1,2]))
            if rnd.random()<.25 and a['sem']>=20: w['plc']=rnd.sample(['dpp','hem','bilob','velam'],2)
            if rnd.random()<.25: w['rit']=rnd.choice(['ext','taq','bra'])
            if rnd.random()<.3: a['f'].update(eTib='%.1f'%rnd.uniform(1.5,6),eRad='%.1f'%rnd.uniform(1.5,5))
        elif rnd.random()<.3: w['ll']='mod'
        r=q.evaluate(_JL,a)
        if not r: continue
        n+=1; co=' '.join(r['N']['conc']); sg=r['N']['sug']; L=[x.strip() for x in sg.rstrip('.').split('; ') if x.strip()]; on=(i,a['sem'],r['tipo'],co[:330],sg); T=' // '.join(x if isinstance(x,str) else ' | '.join(y for y in x['lin'] if y) if 'lin' in x else x['r']+': '+x['p'] for x in r['N']['corpo'] if isinstance(x,str) or 'lin' in x or 'p' in x)
        ok(len(L)==len(set(L)) and sum(x.startswith(MF) for x in L)<=1 and sum(bool(re.match(AO+r'(,| em curto prazo|$)',x)) for x in L)<=1,('conduta repetida',on)); ok(GE not in L or len(L)==1,('frase genérica ao lado de uma específica',on)); ok(not perdeu(r['cru'],r['N']),('sorteio: perdeu',on,perdeu(r['cru'],r['N'])[:2])); ok(not re.search(r'  |\.\.|;;|; ;|undefined|null|NaN|\( |\(\)|, com (?=[.;]|$)',sg+co+T),('texto sujo',on,re.findall(r'.{12}(?:  |\.\.|;;|undefined|null|NaN|\( |\(\)).{12}',sg+co+T)[:2]))
        fr=[y.strip() for x in r['N']['corpo'] for y in re.split(r'(?<=[a-zà-ú)])\. ',x if isinstance(x,str) else x.get('p','')) if len(y.strip())>14]; ok(len(fr)==len(set(z.rstrip('.') for z in fr)),('frase repetida no corpo',on,[y for y in fr if fr.count(y)>1][:2]))
        ok(not('Óbito fetal' in co and (MF in sg or 'Doppler' in sg)),('óbito com conduta de feto vivo',on)); ok('imediata' not in co or not any(re.match(AO+r'(,|$)',x) for x in L),('"imediata" ao lado da comum',on)); ok(sum('ecocardiografia' in x and 'reavaliação do ritmo' not in x for x in L)<=1,('ecocardiografia duas vezes',on))
        if not a.get('dir') and not r['ob']:
            for k in ('eAtr','eCer','eCis','ePrg','eColo','ePel','eDbo','eTib','eRad','eUme','auip','acmip','psv','dvip','mbv','ila'):
                if k in a['f'] and not t1: h+=1; ok(tem(T,k,a['f'][k]),('sorteio: valor digitado sumiu',k,a['f'][k],on,T[-300:]))
    ok(h>200,('sorteio com valores digitados',h)); ok(not er,('erro de JavaScript',er[:3])); q.evaluate("()=>localStorage.clear()"); q.close(); grupo('80 Circunferência cefálica, sugestão específica, uterinas do 1º trimestre e nada some (R15.39)',N[0],F)

def g_r1540(pg0):
    """Grupo 81 (R15.40): caixas curtas. (a) nenhuma caixa traz nome de fonte, ano ou nota interna; (b) tamanho; (c) a faixa escrita na caixa é a mesma que classifica; (d) o que saiu está no "?";
    (e) peso normal com CA fora sai em amarelo na 1ª linha; (f) caixa das uterinas não sobrevive ao exame anterior; (g) linha vazia, palavra repetida e cartão vazio não ocupam a tela; (h) alerta e conduta continuam."""
    import random; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300)
    J=r"""(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.s; $('dias').value=a.d||0; IGSRC=a.o||'mao'; run(); if(a.via&&a.s<14) document.querySelector('.viaViabBtn[data-viab="'+a.via+'"]').click(); if(a.modo) $(a.modo).click(); if(a.rel) $('lnkSacoRel').click();
      Object.keys(a.b).forEach(k=>{ const e=$(k); if(e.type==='checkbox') e.checked=!!a.b[k]; else e.value=a.b[k]; }); run(); const o={}; document.querySelectorAll('.res').forEach(e=>{ if(/\bon\b/.test(e.className)&&e.style.display!=='none'){ const g=s=>{ const x=e.querySelector(s); if(!x) return ''; const y=x.cloneNode(true); y.querySelectorAll('.pq').forEach(z=>z.remove()); return y.textContent.replace(/\s+/g,' ').trim(); };
        o[e.id]={c:e.className.replace(/res(Duo)?|on|gemOnly/g,'').trim(),t:g('.t'),s:g('.s'),d:g('.d')}; } }); return o; }"""
    # ---- (a) e (b): 420 exames sorteados, todas as caixas
    FONTE=re.compile(r'FEBRASGO|ISUOG|Ciobanu|Hadlock|INTERGROWTH|Gómez|Cavoretto|SMFM|SRU|Doubilet|Nguyen|Maizels|Liao|Pruksanusak|Khalil|Sukonpan|\bMari\b|Bennett|FIGO|RCOG|ACOG|Mari 2000|Bonilla|Vintzileos|Campbell|Hohler|Tongprasert|Faria|Bromley|Rowling|Nyberg|Silva &|Pettersen|Cochrane|CBR|Protocolo|\bR1[45]\b|\bet al|(?<!\d)(?:19|20)\d\d(?!\d| g)|validação publicada|sem fonte')
    LIVRE={'sintRes':(r'Delphi/ISUOG',r'RCF suspeita pela FEBRASGO'),'pRes':(r'Troque para Hadlock',),'vRes':(r'A curva (?:INTERGROWTH-21st|Hadlock) \([^)]*\) não cobre',)}
    rd=random.Random(4040); r2=lambda a,b,c=2: ('%.*f'%(c,rd.uniform(a,b)))
    ESC=lambda g:dict(bDBP=(.012*g*g*0+ .285*g-1.0),bCC=1.02*g-2.5,bCA=1.0*g-4.2,bFL=.235*g-1.4)
    TAM={}
    for i in range(420):
        s=rd.choice([5,6,7,8,9,10,11,12,13,13,14,15,16,18,20,20,22,22,23,24,26,28,30,32,34,36,38,40,41]); b={}; a=dict(s=s,d=rd.randint(0,6),b=b)
        if s>=14:
            k=rd.choice([.86,.93,1,1,1,1.05,1.12]); g=s+a['d']/7
            for c,v in ESC(g).items():
                if rd.random()<.85: b[c]='%.1f'%(max(1,v*k*rd.uniform(.96,1.04)))
            P=dict(mbv=r2(1,17,1),ila=r2(3,36,1),fcf2=str(rd.randint(90,200)),auip=r2(.5,2.2),acmip=r2(.8,2.8),psv=str(rd.randint(18,95)),utD=r2(.4,2.4),utE=r2(.4,2.4),dvip=r2(.3,1.4),eCer=r2(1.2,5),eAtr=r2(.4,1.8),eCis=r2(.1,1.4),ePrg=r2(.2,.9),
                   eDbo=r2(2,6),eDio=r2(.6,2.4),eON=r2(.2,1),ePFN=r2(.2,.9),ePel=r2(.1,1.3),eUre=r2(.2,.9),eBex=r2(.8,6),ePar=r2(.1,.6),eCT=r2(9,30,1),eEix=str(rd.randint(5,95)),ePla=r2(1,6,1),eColo=r2(.6,4.6),eUme=r2(1.5,6.5),eRad=r2(1.2,5.5),eTib=r2(1.4,6.2),plOI=r2(0,3))
            for c in rd.sample(sorted(P),rd.randint(5,16)): b[c]=P[c]
            for c,L in dict(diast=['pres','zero','rev'],dv=['aus','rev'],eCal=['nao','cen','per'],ePar2=['norm','fino','eco'],eUreUTD=['norm','dil'],eBexUTD=['norm','alt'],eOligoUrin=['nao','sim'],incD=['pres'],incE=['pres']).items():
                if rd.random()<.25: b[c]=rd.choice(L)
            if rd.random()<.2: b.update(vPeso=str(rd.randint(200,3000)),vD='1',vM=str(rd.choice([10,11,12])),vY='2026')
        else:
            a['via']=rd.choice(['tv','ta']); m=rd.random()
            if m<.2: a['modo']='vSac'; b.update(dmsg=r2(.4,3.2)); b.update(vVV=rd.choice(['','ok','nv']))
            elif m<.3: a['modo']='vNada'; b.update(vCav=rd.choice(['het','vaz']),vPrev=rd.choice(['','sim','nao']))
            else:
                if rd.random()<.4: a['rel']=1; b['dmsg']=r2(.5,4)
                b.update(rCCN=r2(.2,8.8),semBcf=rd.choice(['pres','pres','pres','aus','']))
                for c,v in dict(fcf1=str(rd.randint(70,200)),rTN=r2(.08,.5),rDVIP=r2(.5,1.6),rTR=str(rd.randint(30,90)),eBex=r2(.3,2)).items():
                    if rd.random()<.6: b[c]=v
                for c,L in dict(rON=['pres','aus'],rDV=['aus','rev'],rTRdur=['menor','maior'],vDesc=['aus','pres'],vDpro=['p','m','g'],segTipo=['sacsem','saccom']).items():
                    if rd.random()<.5: b[c]=rd.choice(L)
                if 'segTipo' in b: b.update(segDias=str(rd.choice([5,11,14,20])),segViaAnt=rd.choice(['tv','ta']),segBcfAnt=rd.choice(['sim','nao']))
            b.update(rUtD=r2(.8,3.4),rUtE=r2(.8,3.4))
        r=q.evaluate(J,a)
        for k,x in r.items():
            if k in ('q1Term',): continue   # "Para o laudo": é o próprio texto do laudo
            tx=' | '.join(z for z in (x['t'],x['s'],x['d'].replace(' apagar','')) if z); y=tx
            for z in LIVRE.get(k,()): y=re.sub(z,'',y)
            m=FONTE.search(y); ok(not m,('fonte ou nota interna dentro da caixa',k,m and m.group(),tx[:220]))
            ok(not re.search(r'undefined|NaN|\bnull\b|\.\.|  |,,|: \.|\(\)| \.|\. [a-zà-ú]',tx.replace('... ','')),('texto quebrado na caixa',k,tx[:220]))
            lim=999 if 'plausibilidade' in x['d'] else 170 if k=='eCerRes' and x['c']=='ok' else 130 if x['c']=='ok' else 400 if k in ('sintRes','plRes') else 330; ok(len(x['d'])<=lim,('caixa comprida',k,x['c'],len(x['d']),x['d'][:420])); TAM[k]=max(TAM.get(k,0),len(x['d']))
    ok(len(TAM)>=38,('poucas caixas exercitadas',len(TAM),sorted(TAM)))
    # ---- (c) a faixa escrita na caixa é a que classifica: valores logo antes e logo depois de cada corte
    num=lambda t:[float(z.replace(',','.')) for z in re.findall(r'\d+(?:,\d+)?',t)]
    B22=dict(bDBP='5.4',bCC='19.8',bCA='17.3',bFL='3.8')
    def faixa(d):
        m=re.search(r'(?:normal|faixa|Normal|Faixa)[^0-9]*?(abaixo de|até|acima de|de)? ?(\d+(?:,\d+)?)(?: ?°)?(?: a (\d+(?:,\d+)?))?( cm ou mais)?',d)
        if not m: return None
        v=float(m.group(2).replace(',','.')); w=m.group(3)
        if w: return lambda x:v<=x<=float(w.replace(',','.'))
        if m.group(4): return lambda x:x>=v
        return (lambda x:x<v) if m.group(1)=='abaixo de' else (lambda x:x<=v)
    CASOS=[(22,'mbv',['1.9','2.0','5.0','7.9','8.0','12.0','16.0']),(34,'mbv',['1.9','2.0','7.9','8.0']),(30,'ila',['4.9','5.0','23.9','24.0','30.0','35.0']),(22,'eAtr',['0.89','0.90','0.99','1.00','1.29','1.30','1.51']),(22,'eCis',['0.19','0.20','1.00','1.01']),
           (20,'ePrg',['0.59','0.60']),(22,'eON',['0.44','0.45']),(22,'ePel',['0.39','0.40','0.69','0.70']),(27,'ePel',['0.39','0.40']),(28,'ePel',['0.69','0.70','0.99','1.00']),(34,'ePel',['0.69','0.70']),(22,'eEix',['24','25','65','66']),(22,'ePar',['0.30','0.31']),(12,'eBex',['0.60','0.61','0.69','0.70','1.50','1.51']),
           (22,'fcf2',['119','120','160','161']),(30,'fcf2',['109','110','160','161']),(30,'eBex',['3.20','3.21','4.20','4.21']),(12,'rTR',['60'])]
    for s,k,L in CASOS:
        for v in L:
            r=q.evaluate(J,dict(s=s,via='tv',b=dict(B22 if s>=14 else dict(rCCN='6.2',semBcf='pres'),**dict({k:v},**(dict(eBex='5.0') if k=='ePar' else {}))))); x=r.get(k+'Res'); f=x and faixa(x['d'][x['d'].rfind('Normal'):] if k=='ePel' and 'Normal' in x['d'] else x['d'])
            if k=='fcf2' and x and not f: f=faixa(x['s'].replace('(','normal ').replace('–',' a ')) if 'faixa habitual' in x['s'] else (lambda t:False)
            if k=='eBex' and s==30 and x: ok(abs(num(x['d'])[0]-3.2)<.001,('bexiga: habitual = IG + 2 mm',v,x)); f=(lambda t:t<=3.2)
            ok(x and f,('caixa sem a faixa normal',s,k,v,x)); 
            if x and f: ok((x['c']=='ok' or x['s']=='Faixa normal')==f(float(v)),('a faixa escrita não é a que classifica',s,k,v,x))
    for s,v,c in ((20,'2.50','Curto'),(20,'2.51','Limítrofe'),(20,'3.00','Limítrofe'),(20,'3.01','Adequado'),(26,'2.50','Comprimento cervical reduzido'),(26,'2.51','Adequado')):
        x=q.evaluate(J,dict(s=s,b=dict(B22,eColo=v)))['eColoRes']; ok(x['s'].startswith('Colo curto' if c=='Curto' else c) and ('2,50' in x['d'] or '3,00' in x['d']),('colo',s,v,x))
    # Doppler e TN: p5, p50 e p95 da caixa = os da folha "Valores da IG"/motor
    for s,k,st in ((24,'auip','au'),(31,'acmip','acm'),(36,'auip','au'),(24,'dvip','dvip')):
        x=q.evaluate(J,dict(s=s,b=dict(B22,**{k:'1.10'})))[{'auip':'auRes','acmip':'acmRes','dvip':'dvipRes'}[k]]; p=q.evaluate("(k)=>ST[k].p",st); ok(all(abs(a-b)<=.0051 for a,b in zip(num(re.sub(r'p5 |p50 |p95 ','',x['d']))[:3],p)),('percentis da caixa',s,k,x['d'],p))
    # ---- (d) o que saiu da caixa está no "?" (texto do próprio app)
    H=q.evaluate("()=>{ const o={}; document.querySelectorAll('.dica').forEach(e=>o[e.id]=e.textContent.replace(/\\s+/g,' ')); Object.keys(AJUDA).forEach(k=>o['h_'+k]=Object.values(AJUDA[k]).join(' ').replace(/<[^>]+>/g,'')); o.bt=[...document.querySelectorAll('.qbtn[data-dica]')].map(b=>b.dataset.dica); return o; }")
    for k,L in dict(dPeso=('±10%','1.000 g','10 a 41 semanas','FEBRASGO nº 43','sem validação publicada','Papageorghiou','ACOG','Vintzileos','ISUOG 2023','FIGO 2015','INTERGROWTH-21st'),dLA=('SMFM Consult #46','FEBRASGO nº 43','Cochrane','30 a 34,9','12 a menos de 16'),dProp=('Hadlock 1983','63%','Hohler','Campbell'),
                    dOssos=('Chitty','7,2','14 a 22 semanas','Sukonpan'),dAU=('Ciobanu','Mari 2000','SMFM Clinical Guideline #8','1,3 a 1,49','Delphi/ISUOG','FIGO 2021'),dUT=('46–64%','algoritmo da FMF','CBR/FEBRASGO'),dUT1=('46–64%','Fetal Medicine Foundation'),
                    dViab=('Hadlock 1992','Nyberg','Doubilet & Benson 1995','Silva & Bailão','Pettersen & Faria','Bennett 1996','Bromley 1991','Rowling 1997','4,5 cm'),h_eBex=('Liao','24–25%','90%','Maizels','45%'),h_eCis=('97%',),h_plOI=('FEBRASGO 2025','RCOG','inserção baixa'),h_eCal=('Nguyen 2022',),h_ePla=('Bonilla-Musoles',),
                    h_eON=('6,6','FEBRASGO'),h_ePrg=('FEBRASGO','SMFM #57'),h_eDio=('Sukonpan',),h_eColo=('FEBRASGO nº 43','ISUOG 2022'),h_eCT=('0,89',),h_ePel=('Nguyen 2022','16 a 27+6')).items():
        for z in L: ok(z in H.get(k,''),('saiu da caixa e não está no "?"',k,z))
    for k in ('dPeso','dLA','dProp','dOssos','dAU','dUT','dUT1','dViab','dBio','dDV'): ok(k in H['bt'],('sem botão "?"',k))
    r=q.evaluate("()=>{ const d=$('dUT1'), b=document.querySelector('.qbtn[data-dica=dUT1]'), a=getComputedStyle(d).display; b.click(); const z=getComputedStyle(d).display; b.click(); return [a,z,getComputedStyle(d).display]; }"); ok(r[0]=='none' and r[1]!='none' and r[2]=='none',('o "?" das uterinas do 1º trimestre não abre e fecha',r))
    ok(q.evaluate("()=>[...document.querySelectorAll('.dica')].filter(e=>getComputedStyle(e).display!=='none').length")==0,'explicação aberta sem ninguém tocar')
    lx=q.evaluate("()=>{ const e=[...document.querySelectorAll('.warn')].filter(x=>x.textContent.includes('Léxico 2024')); return [e.length,!!(e[0]&&e[0].closest('details'))]; }"); ok(lx==[1,True],('léxico fora da tabela recolhida',lx))
    # ---- (e) peso normal com a CA fora
    for ca,cor,s,d in (('17.3','ok','Adequado para a idade gestacional',None),('19.4','wr','Peso normal, mas CA acima do p90','classificado como GIG'),('15.2','wr','Peso normal, mas CA abaixo do p','a CA pequena conta como o peso')):
        r=q.evaluate(J,dict(s=22,b=dict(B22,bCA=ca,bFL='3.9' if ca=='15.2' else '3.7',bDBP='5.7' if ca=='15.2' else '5.2'))); x=r['pRes']; qz=q.evaluate("()=>[ST.pfe.q,ST.ca.flag,ST.ca.acima90,ST.sint.cls]"); ok(10<=qz[0]<=90,('caso do teste fora do peso normal',ca,qz))
        ok(x['c']==cor and x['s'].startswith(s) and (d is None or x['d'].startswith(d)) and (cor!='wr' or ('acima' in s)==bool(qz[2])),('peso normal e CA',ca,x,qz)); ok(cor=='ok' or not qz[2] or 'gig' in qz[3],('disse GIG e a síntese não',qz,x))
        cp=q.evaluate("()=>[$('bCA').className,$('bCAIg').className]"); ok(('vOk' in cp[0])==(cor=='ok') and ('vLim' in cp[0] or 'vAlt' in cp[0])==(cor=='wr') and (('dif' in cp[1] or 'mto' in cp[1])==(cor=='wr')),('cor do campo da CA ≠ caixa do peso',ca,cp,cor))
    lim=q.evaluate("()=>[ST.ca.p90,ST.ca.p97]"); v='%.2f'%((lim[0]+lim[1])/20); r=q.evaluate(J,dict(s=22,b=dict(B22,bCA=v,bFL='3.7',bDBP='5.2')))   # entre o p90 e o p97: também não pode ficar verde
    cp=q.evaluate("()=>[ST.ca.flag,ST.ca.acima90,$('bCA').className,$('bCAIg').className]"); ok(cp[0]=='ok' and cp[1] and 'vLim' in cp[2] and 'dif' in cp[3] and r['pRes']['c']=='wr',('CA entre p90 e p97 ainda verde',v,cp,r['pRes']))
    # ---- (f) nada do exame anterior na tela
    V="()=>[...document.querySelectorAll('.res')].filter(e=>/\\bon\\b/.test(e.className)&&e.textContent.trim()).map(e=>e.id)"
    for a in (dict(s=12,via='ta',b=dict(rCCN='6.2',semBcf='pres',rTN='0.38',rON='aus',rTR='75',rTRdur='maior',rUtD='3.1',rUtE='3.2',rDVIP='1.4',fcf1='105',vDesc='pres')),dict(s=30,b=dict(B22,mbv='1.5',ila='30',auip='1.6',acmip='1.1',utD='2',utE='2',psv='80',eAtr='1.2',ePel='1.2',eColo='2',plOI='1',fcf2='100',vPeso='900',vD='1',vM='11',vY='2026'))):
        q.evaluate(J,a); n0=len(q.evaluate(V)); ok(n0>=8,('caso pobre',n0)); q.evaluate("()=>$('bRst').click()"); v=q.evaluate(V); ok(not v,('caixa da paciente anterior na tela',a['s'],v))
    q.evaluate(J,dict(s=12,via='ta',b=dict(rCCN='6.2',semBcf='pres',rUtD='3.1',rUtE='3.2')))
    for k in ('rUtD','rUtE'):
        q.evaluate("(k)=>{ $(k).value=''; $(k).dispatchEvent(new Event('input',{bubbles:true})); }",k); ok('rUtRes' not in q.evaluate(V),('uterinas apagadas e a caixa ficou',k))
    # ---- (g) espaço: linha vazia, palavra repetida, cartão vazio
    VI=r"""()=>{ const h=i=>{ const e=$(i); return e?Math.round(e.getBoundingClientRect().height):-1; }; document.querySelectorAll('details').forEach(d=>{ if(!d.classList.contains('pq')) d.open=true; }); const o={}; ['mbvFx','ilaFx','eAtrIg','eCisIg','eCerIg','ePelIg','eColoIg','bCCIg','bCAIg','bDBPIg','igpCard','pSub','eUmeIg'].forEach(i=>o[i]=h(i));
      o.dist=['mbv','ila'].map(i=>Math.round($(i+'Res').getBoundingClientRect().top-$(i).getBoundingClientRect().bottom)); return o; }"""
    q.evaluate(J,dict(s=24,b=dict(bDBP='6.0',bCC='22.0',bCA='19.5',bFL='4.3',mbv='4.8',ila='14',eAtr='0.7',eCis='0.5',eCer='2.6',ePel='0.3',eColo='3.6',eUme='4.0'))); q.evaluate("()=>document.querySelector('.tab[data-p=p1]').click()"); r=q.evaluate(VI)
    ok(r['mbvFx']==0 and r['ilaFx']==0 and all(0<=x<=16 for x in r['dist']),('espaço vazio entre o campo e a caixa do líquido',r)); ok(r['igpCard']==0 and r['pSub']==0 and r['eColoIg']==0 and r['bCCIg']>0 and r['bCAIg']>0 and r['bDBPIg']>0,('cartão vazio, legenda ou palavra repetida ainda na tela, ou percentil sumido',r))
    q.evaluate("()=>document.querySelector('.tab[data-p=p6]').click()"); r=q.evaluate(VI); ok(all(r[k]==0 for k in ('eAtrIg','eCisIg','eCerIg','ePelIg')) and r['eUmeIg']>0 and r['bCCIg']>0,('morfologia: palavra repetida ou percentil do osso sumido',r))
    q.evaluate(J,dict(s=24,b=dict(bDBP='6.0'))); q.evaluate("()=>document.querySelector('.tab[data-p=p1]').click()"); r=q.evaluate(VI); ok(r['mbvFx']>0 and r['ilaFx']>0,('faixa do campo vazio sumiu',r)); ok(q.evaluate("()=>$('mbvFx').textContent").startswith('normal 2,0'),'texto da faixa no campo vazio')
    q.evaluate("()=>{ $('bRst').click(); setModo('bio'); $('sem').value=''; $('bDBP').value='6.0'; $('bCC').value='22.0'; $('bCA').value='19.5'; $('bFL').value='4.3'; run(); }"); r=q.evaluate("()=>[$('igpCard').style.display,$('bBioApply').style.display,ST.podeDatar]"); ok(r[0]=='' or r[1]=='none',('botão de datar pela biometria escondido junto com o cartão',r))
    # líquido: a caixa de concordância só fala quando acrescenta
    for m,i,esp in (('4.8','14',None),('1.5','4',None),('9','26',None),('9','31','graus diferentes'),('4.8','26','aumento do líquido'),('1.5','14','redução do líquido'),('1.5','26','incompatíveis')):
        x=q.evaluate(J,dict(s=30,b=dict(mbv=m,ila=i))).get('laCoer'); ok((x is None) if esp is None else (x and esp in x['t']+x['s']),('caixa dos dois métodos do líquido',m,i,x))
    # ---- (h) alerta e conduta continuam na caixa
    AL=[(22,dict(eAtr='1.2'),'eAtrRes',('Checar','cavum','coluna','CMV')),(22,dict(eCis='1.2'),'eCisRes',('vérmis','Dandy-Walker')),(22,dict(eCis='0.1'),'eCisRes',('coluna','espinha bífida')),(22,dict(ePrg='0.7'),'ePrgRes',('coração','osso nasal','T21')),(22,dict(eON='0.3'),'eONRes',('prega nucal','T21')),
        (22,dict(eEix='80'),'eEixRes',('4 câmaras','hérnia')),(30,dict(eBex='5.0'),'eBexRes',('não esvazia','fechadura')),(30,dict(eBex='4.0'),'eBexRes',('reavalie','"normal"','"anormal"')),(22,dict(bCA='17.3',eCT='11'),'eCTRes',('displasia','hérnia')),(20,dict(eColo='1.4'),'eColoRes',('avaliação obstétrica','sintomas','lama')),
        (30,dict(cAb=1),'eColoRes',('emergência',)),(30,dict(auip='1.3',acmip='1.0',psv='80'),'psvRes',('centralização','sensibilização')),(30,dict(fcf2='100'),'fcf2Res',('eleva o IP',)),(30,dict(fcf2='190'),'fcf2Res',('reduz o IP',)),(30,dict(dv='rev'),'dvRes',('Avaliação obstétrica imediata',)),
        (30,dict(utD='2.0',utE='2.0'),'utRes',('pré-eclâmpsia',)),(34,dict(auip='1.6',acmip='1.0'),'cprRes',('contributivo da RCF tardia',)),(20,dict(plOI='1.0'),'plRes',('32 semanas','vasa prévia')),(30,dict(plOI='1.0'),'plRes',('vasa prévia','transvaginal')),(22,dict(ePel='0.9'),'ePelRes',('Critério','Veja também','bexiga')),
        (22,dict(ePel='0.5'),'ePelRes',('Falta','cálices')),(22,dict(ePar2='fino'),'ePelRes',('Achado','cálice dilatado')),(22,dict(eBexUTD='norm',eBex='4.5',ePel='0.3'),'ePelRes',('Reconfira',)),(22,dict(eUme='2.4',eTib='2.1',eRad='1.9'),'ossosRes',('displasia esquelética','mineralização'))]
    for s,b,k,L in AL:
        x=q.evaluate(J,dict(s=s,b=dict(B22,**b))).get(k); ok(x and x['c'] in ('bad','wr','nt') and all(z in x['t']+' '+x['s']+' '+x['d'] for z in L),('alerta ou conduta sumiu da caixa',s,b,x))
    AL1=[(dict(via='tv',b=dict(rCCN='0.9',semBcf='aus')),'viabRes',('fecha o diagnóstico','0,7 cm')),(dict(via='ta',b=dict(rCCN='0.9',semBcf='aus')),'viabRes',('transvaginal','1,5 cm')),(dict(via='tv',modo='vSac',b=dict(dmsg='2.6')),'viabRes',('anembrionada','2,5 cm','fecha o diagnóstico')),(dict(via='ta',modo='vSac',b=dict(dmsg='2.6')),'viabRes',('transvaginais','date pelo CCN')),
         (dict(via='tv',rel=1,b=dict(rCCN='0.9',semBcf='pres',dmsg='1.2')),'relRes',('não diagnóstico','7 a 10 dias')),(dict(via='tv',b=dict(rCCN='0.9',semBcf='pres',fcf1='80')),'fcf1Res',('pior prognóstico','repetir o exame'))]
    for a,k,L in AL1:
        x=q.evaluate(J,dict(a,s=7)).get(k); ok(x and all(z in x['t']+' '+x['s']+' '+x['d'] for z in L),('1º trimestre: alerta ou conduta sumiu da caixa',a,x))
    x=q.evaluate(J,dict(s=12,via='tv',b=dict(rCCN='6.2',semBcf='pres',rTN='0.38')))['rTNRes']; ok('ecocardiografia fetal' in x['d'],('TN',x))
    ok(q.evaluate("()=>BT.eBexUTD.norm")=='normal' and q.evaluate("()=>[].concat(BT.eBexUTD.alt)[0]")=='anormal','o botão citado na caixa da bexiga mudou de nome')
    ok(not er,('erro JS',er[:3])); q.close(); grupo('81 Caixas curtas: referência no "?", faixa que classifica, alerta e conduta mantidos',N[0],F)
def _sa41(x):
    """escrita à parte, sem olhar o app: o que pode sair da conclusão na R15.41"""
    for a_,b_ in ((' (Ciobanu 2019/FMF)',''),(' (referência Ciobanu 2019/FMF)',''),(' (Khalil et al. 2019)',''),(' (Pruksanusak 2014)',''),('; nomenclatura ISUOG 2025)',')'),(', ISUOG 2025)',')'),('critérios de Khalil et al. 2019','critérios do consenso Delphi'),('(Khalil et al. 2019: ','(consenso Delphi: '),(' citado pela ISUOG 2025',''),
        (' do padrão INTERGROWTH-21st para peso',' da curva de peso'),(' de peso por Hadlock 1991',' de peso'),('FEBRASGO 2023','FEBRASGO')): x=x.replace(a_,b_)
    return re.sub(r'; (?:Hadlock 1991|(?:o )?INTERGROWTH-21st) não tem percentil','; a curva de peso não tem percentil',re.sub(r'fim da tabela de [^);]+','fim da tabela',x))
def g_r1541(pg0):
    """Grupo 82 (R15.41): malformação, hematoma, descolamento, circular e mioma marcados nas abas. (a) lugar e toques; (b) cada marca sai na descrição e na conclusão, nos dois textos, e some ao desmarcar;
    (c) aba e folha mexem no mesmo campo; (d) a folha só mostra o que está marcado; (e) malformação × critérios de restrição; (f) paciente, desfazer, gemelar; (g) descolamento em cima; (h) conclusão sem autor nem ano;
    (i) 1º trimestre; (j) IG corrigida de trimestre; (k) telas; (l) texto livre."""
    import random; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300); E=q.evaluate
    E(r"""()=>{ window.__n=(s,b,d,n)=>{ if(!n) $('bRst').click(); setModo('bio'); $('sem').value=s; $('dias').value=d||0; IGSRC=s<14?'ccn':'usant'; run(); if(CTX==='B') document.querySelector('.viaViabBtn[data-viab="tv"]').click(); Object.keys(b||{}).forEach(k=>{ const e=$(k); if(e.type==='checkbox') e.checked=!!b[k]; else e.value=b[k]; }); run(); };
      window.__t=(i,v)=>document.querySelector('.btL[data-para="'+i+'"] .btC[data-v="'+(v||'pres')+'"]').click(); window.__d=(i,v)=>{ $(i).value=v; $(i).dispatchEvent(new Event('input',{bubbles:true})); };
      window.__app=()=>{ const t=$('ldT').textContent, i=t.indexOf('CONCLUSÃO'); return [i<0?t:t.slice(0,i),i<0?'':t.slice(i)]; };
      window.__fx=()=>{ $('wxX').click(); if($('wxOv').className!=='teo') $('wxX').click(); };
      window.__comp=(so)=>{ $('bWord').click(); if(WX.campos().indexOf('plLoc')>=0) WX.set('plLoc',['anterior']); const N=WX.arruma(), o={co:N.conc,sug:N.sug,nota:N.nota,cp:N.corpo.map(x=>typeof x==='string'?x:x.h?'#'+x.h:x.p?x.r+': '+x.p:(x.lin||x.tab||x.cab).join('|')),ch:[...document.querySelectorAll('.wxC')].filter(b=>['marc','plc','mio','mioL','mal'].includes(b.dataset.k)).map(b=>b.dataset.k+':'+b.dataset.v+(b.classList.contains('on')?'+':'')),mais:document.querySelectorAll('.wxMais').length,sec:[...document.querySelectorAll('.wxSec')].pop().textContent}; if(!so) __fx(); return o; }; }""")
    B32=dict(bDBP='8.1',bCC='29.2',bCA='28.0',bFL='6.1',mbv='5'); B22=dict(bDBP='5.4',bCC='19.8',bCA='17.3',bFL='3.8',mbv='5'); B12=dict(rCCN='6.0',semBcf='pres')
    # ---- (a) lugar e toques
    for s,b,pane,tit in ((22,B22,'p6','Malformação'),(32,B32,'p6','Malformação'),(12,B12,'p4','Malformação e mioma'),(8,dict(rCCN='1.6',semBcf='pres'),'p4','Malformação e mioma')):
        E("(a)=>__n(a[0],a[1])",[s,b]); r=E("()=>[$('malBox').closest('.pane').id,$('malTit').textContent,$('malBox').open,$('mioBlk').closest('.pane').id,$('sPLA').open,$('malRows').style.display,document.querySelectorAll('#malBox').length]")
        ok(r==[pane,tit,False,'p1' if s>13 else 'p4',False,'',1],('lugar da linha de malformação e do mioma',s,r))
    E("()=>{ __n(6,{}); $('vSac').click(); $('dmsg').value='1.5'; run(); }"); ok(E("()=>[$('malTit').textContent,$('malRows').style.display]")==['Mioma','none'],('sem embrião não se oferece malformação',))
    r=E("()=>{ const v=document.body.innerText.length, t=[...document.querySelectorAll('#p1 summary,#p1 label')].map(e=>e.textContent).join(' '); const a=$('anom'); return [/nomalia/.test(t),a.hidden,a.offsetParent===null]; }"); ok(r==[False,True,True],('a pergunta antiga saiu de Medidas',r))
    r=E("()=>{ __n(32,%s); document.querySelector('.tab[data-p=p6]').click(); document.querySelector('#malBox>summary').click(); return [$('malBox').open,document.querySelectorAll('#malBox .btC').length,[...document.querySelectorAll('#malBox .btC')].every(b=>b.offsetHeight>=40)]; }"%json.dumps(B32)); ok(r==[True,11,True],('dois toques: abre e marca',r))
    # ---- (b) cada marca, nos dois textos
    MED='avaliação em medicina fetal'; ECO=', com ecocardiografia fetal'
    M=[('mAnen','Anencefalia.','alformação fetal: anencefalia.',MED+'.'),('mEsp','Espinha bífida.','alformação fetal: espinha bífida.',MED+', com neurossonografia fetal.'),('mFen','Fenda labial.','alformação fetal: fenda labial.',MED+'.'),('mCar','Cardiopatia estrutural.','alformação fetal: cardiopatia estrutural.',MED+ECO+'.'),
       ('mHdc','Hérnia diafragmática.','alformação fetal: hérnia diafragmática.',MED+ECO+'.'),('mOnf','Onfalocele.','alformação fetal: onfalocele.',MED+ECO+'.'),('mGas','Gastrosquise.','alformação fetal: gastrosquise.',MED+'.'),('mPe','Pé torto.','alformação fetal: pé torto.',MED+'.'),('mPol','Polidactilia.','alformação fetal: polidactilia.',MED+'.'),
       ('mHid','Hidropisia fetal.','idropisia fetal.',MED+' em curto prazo'+ECO+'.'),('plHem','Hematoma placentário.','Hematoma placentário.','correlação clínica e seguimento conforme protocolo assistencial.'),('plDpp','Imagem sugestiva de descolamento da placenta (hematoma retroplacentário).','avaliação obstétrica imediata.',''),('plCir','Circular cervical de cordão observada neste exame.',None,''),
       ('xMio','Mioma uterino.','Mioma uterino.','')]
    for s,b in ((22,B22),(32,B32)):
        for id_,co,cc,su in M:
            E("(a)=>__n(a[0],a[1])",[s,b]); a0=E("()=>$('ldT').textContent"); c0=E("()=>__comp()"); v='um' if id_=='xMio' else 'pres'; E("(a)=>__t(a[0],a[1])",[id_,v]); a=E("()=>__app()"); c=E("()=>__comp()"); cp=' '.join(c['cp']); cx=' '.join(c['co'])
            ok(a[0].count(co)==1 and (cc is None or a[1].count(cc)==1) and (cc is not None or 'ircular' not in a[1]),('marca no texto do app',id_,s,a)); ok(co in cp and (cc is None or cx.count(cc)==1) and (cc is not None or 'ircular' not in cx),('marca no laudo completo',id_,s,c['co'],cp[-300:]))
            if su: ok(su in a[1] and c['sug']==su,('sugestão da marca',id_,s,a[1][-200:],c['sug']))
            ok(a[1].count('CONCLUSÃO')<=1 and not re.search(r'undefined|\bnull\b|NaN|\.\.|  ',a[0]+a[1]),('texto do app limpo',id_,a))
            E("(a)=>__t(a[0],a[1])",[id_,v]); ok(E("()=>$('ldT').textContent")==a0 and E("()=>JSON.stringify([__comp(),$('anom').checked])")==json.dumps([c0,False],ensure_ascii=False,separators=(',',':')),('desmarcou, voltou ao que era',id_,s))
    E("(b)=>{ __n(32,b); ['mCar','mPe','mHid','plHem','plCir'].forEach(x=>__t(x)); __t('xMio','var'); __t('xMioL','fun'); __d('xMioM','4.25'); }",B32); a=E("()=>__app()"); c=E("()=>__comp()")
    ok('Malformações fetais: cardiopatia estrutural e pé torto. Hidropisia fetal. Sugere-se avaliação em medicina fetal em curto prazo, com ecocardiografia fetal.' in a[1] and a[1].count('medicina fetal')==1 and 'Miomas uterinos, o maior no fundo uterino, medindo 4,25 cm.' in a[1],('várias marcas, uma sugestão',a[1]))
    ok(c['co'][:2]==['Malformações fetais: cardiopatia estrutural e pé torto.','Hidropisia fetal.'] and c['sug']=='avaliação em medicina fetal em curto prazo, com ecocardiografia fetal.',('várias marcas no completo',c['co'],c['sug']))
    ok(E("()=>[$('resMal').textContent,$('resPla').textContent]")==['· cardiopatia · pé torto · hidropisia','· hematoma · circular · miomas'],('linha fechada diz o que está marcado',E("()=>[$('resMal').textContent,$('resPla').textContent]")))
    # ---- (c) mesma marca nos dois lugares
    for k,v,i in [('mal',k,i) for k,i in dict(anen='mAnen',fen='mFen',esp='mEsp',car='mCar',hdc='mHdc',onf='mOnf',gas='mGas',pe='mPe',pol='mPol',hid='mHid',out='mOut').items()]+[('plc','circ','plCir'),('plc','hem','plHem'),('plc','dpp','plDpp')]:
        E("(b)=>{ __n(22,b); $('bWord').click(); document.querySelector('.wxMais').click(); }",B22); T="(a)=>{ document.querySelector('.wxC[data-k=\"'+a[0]+'\"][data-v=\"'+a[1]+'\"]').click(); return [$(a[2]).value,WX.estado()[a[0]].indexOf(a[1])>=0,$('anom').checked]; }"; h=(k=='mal')
        a=E(T,[k,v,i]); b=E(T,[k,v,i]); ok(a==['pres',True,h] and b==['',False,False],('folha → aba',v,a,b)); E("(i)=>{ __fx(); __t(i); $('bWord').click(); }",i); ok(E("(a)=>WX.estado()[a[0]].indexOf(a[1])>=0&&document.querySelector('.wxC[data-k=\"'+a[0]+'\"][data-v=\"'+a[1]+'\"]').classList.contains('on')",[k,v]),('aba → folha',v)); E("()=>__fx()")
    r=E("""(b)=>{ __n(22,b); $('mFoco').value='aus'; $('mInt').value='aus'; run(); $('bWord').click(); document.querySelector('.wxMais').click(); const c=(k,v)=>document.querySelector('.wxC[data-k="'+k+'"][data-v="'+v+'"]').click(), n=(s,v)=>{ const e=document.querySelector(s); e.value=v; e.dispatchEvent(new Event('input',{bubbles:true})); };
      c('mio','var'); c('mioL','ist'); n('.wxN[data-k=mioM]','5.5'); c('mal','out'); n('.wxT[data-k=mal]','higroma cístico'); c('plc','hem'); c('plc','hem'); const o=[$('xMio').value,$('xMioL').value,$('xMioM').value,$('malT').value,$('plHem').value]; __fx(); o.push(__app()[1]); __d('xMioM','6'); __d('malT','ectopia cordis'); __t('xMioL','ant'); $('bWord').click(); o.push(WX.estado().mioM,WX.estado().mal_t,WX.estado().mioL,WX.arruma().conc.join(' ')); __fx(); return o; }""",B22)
    ok(r[:5]==['var','ist','5.5','higroma cístico',''] and 'higroma cístico' in r[5] and 'na região do istmo, medindo 5,5 cm' in r[5] and r[6:9]==['6','ectopia cordis','ant'] and 'ectopia cordis' in r[9] and 'na parede anterior, medindo 6,0 cm' in r[9],('mioma e texto livre ida e volta',r))
    # ---- (d) folha enxuta
    E("(b)=>__n(32,b)",B32); c=E("()=>__comp()"); ok(c['ch']==[] and c['mais']==1 and c['sec']=='Achados',('folha sem achado mostra só o botão',c['ch'],c['mais'],c['sec']))
    E("()=>{ __t('mFoco'); __t('plHem'); __t('xMio','um'); __t('xMioL','pos'); __t('mGas'); }"); c=E("()=>__comp()"); ok(c['ch']==['marc:foco+','plc:hem+','mio:um+','mal:gas+'] and c['mais']==1 and c['sec']=='Achados marcados nas abas',('folha só com o que está marcado',c['ch'],c['sec']))
    r=E("""()=>{ $('bWord').click(); const s=()=>document.querySelector('.wxC[data-k=mal][data-v=gas]'), m=()=>document.querySelector('.wxC[data-k=mio]'), o=[m().textContent]; s().click(); o.push($('mGas').value,!!s(),s().classList.contains('on'),$('anom').checked); s().click(); o.push($('mGas').value); m().click(); o.push($('xMio').value,!!m()); m().click(); o.push($('xMio').value,$('xMioL').value); document.querySelector('.wxMais').click(); o.push(document.querySelectorAll('.wxMais').length,document.querySelectorAll('.wxC[data-k=mal]').length,document.querySelectorAll('.wxC[data-k=plc]').length,document.querySelectorAll('.wxC[data-k=marc]').length,!!document.querySelector('.wxN[data-k=mioM]')); __fx(); return o; }""")
    ok(r==['✓ um, posterior','',True,False,False,'pres','',True,'um','pos',0,11,7,3,True],('toque errado se desfaz; + achado abre tudo',r))
    r=E("()=>{ $('bWord').click(); const a=[$('wxMem').value,document.querySelectorAll('.wxC[data-k=mal]').length]; __fx(); return a; }"); ok(r[1]==1 and 'gas' not in r[0] and 'hem' not in r[0],('a folha reabre fechada e a marca mora no exame',r))
    # ---- (e) malformação × restrição
    P32=dict(bDBP='7.6',bCC='28.0',bCA='24.0',bFL='5.6',auip='1.7',mbv='4')
    E("(b)=>__n(32,b)",P32); r=[E("()=>[ST.sint.cls,$('malAv').textContent,$('anom').checked]")]; E("()=>__t('mPol')"); r.append(E("()=>[ST.sint.cls,$('malAv').textContent,$('anom').checked,__app()[1]]")); E("()=>__t('mPol')"); r.append(E("()=>[ST.sint.cls,$('malAv').textContent,$('anom').checked]"))
    ok(r[0][0]=='rcf' and r[0][1]=='' and r[1][0]=='rcf-anom' and 'Delphi' in r[1][1] and r[1][2] and 'em feto com anomalia congênita/fetal conhecida' in r[1][3] and 'segundo critérios Delphi' not in r[1][3] and r[2]==r[0],('malformação troca a leitura do crescimento, com aviso, e volta',r))
    r=E("()=>{ __t('mPol'); $('obito').checked=true; $('obito').dispatchEvent(new Event('change',{bubbles:true})); return $('malAv').textContent; }"); ok(r=='',('no óbito não se fala em restrição',r))
    for d,av in ((10,True),(12,False)): E("(a)=>{ __n(a[0],a[1]); __t('mOnf'); }",[d,dict(rCCN='3.3' if d==10 else '6.0',semBcf='pres')]); r=E("()=>$('malAv').textContent"); ok(('herniação fisiológica' in r)==av and 'Delphi' not in r,('onfalocele antes de 12 semanas',d,r))
    # ---- (f) paciente, desfazer, gemelar
    TUDO="()=>[malMarc().join(),$('malT').value,$('anom').checked,$('plHem').value,$('plDpp').value,$('plCir').value,$('xMio').value,$('xMioL').value,$('xMioM').value]"
    E("(b)=>{ __n(30,b); ['mCar','mOut','plHem','plDpp','plCir'].forEach(x=>__t(x)); __d('malT','x y'); __t('xMio','um'); __t('xMioL','ant'); __d('xMioM','3'); $('malBox').open=true; $('bRst').click(); }",B32); ok(E(TUDO)==['','',False,'','','','','',''] and E("()=>[$('malBox').open,$('resMal').textContent,$('resPla').textContent,/\\bon\\b/.test($('dppRes').className)]")==[False,'','',False],('Nova paciente limpa tudo',E(TUDO)))
    E("()=>$('undoBt').click()"); ok(E(TUDO)==['car,out','x y',True,'pres','pres','pres','um','ant','3'],('Desfazer devolve tudo',E(TUDO)))
    E("(b)=>{ __n(28,b); $('gemelar').checked=true; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); __t('mCar'); __t('plCir'); __t('plHem'); trocaFeto('B'); }",dict(bDBP='7.0',bCC='26',bCA='24',bFL='5.2',mbv='4.5')); ok(E(TUDO)==['','',False,'pres','','','','',''],('malformação e circular são de cada feto; hematoma, da gestação',E(TUDO)))
    E("(b)=>{ Object.keys(b).forEach(k=>$(k).value=b[k]); run(); __t('mOut'); __d('malT','21 dedos'); }",dict(bDBP='6.9',bCC='25.8',bCA='23.5',bFL='5.1',mbv='4')); b_=E("()=>$('ldT').textContent"); E("()=>trocaFeto('A')"); a_=E("()=>$('ldT').textContent"); A_=a_[a_.find('— Feto A —'):a_.find('— Feto B —')]; B_=a_[a_.find('— Feto B —'):a_.find('CONCLUSÃO')]
    ok(a_==b_ and 'Cardiopatia estrutural.' in A_ and 'Circular' in A_ and '21 dedos' not in A_ and 'Outra malformação: 21 dedos.' in B_ and 'Cardiopatia' not in B_ and a_.count('Hematoma placentário.')==2 and re.search(r'Feto A: .*alformação fetal: cardiopatia estrutural\.',a_) and re.search(r'Feto B: .*alformação fetal: 21 dedos\.',a_) and a_.count('medicina fetal')==1 and 'indisponível' not in a_,('gemelar: cada achado no seu feto, igual com qualquer feto aberto',a_)); E("()=>{ $('gemelar').checked=false; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); }")
    r=E("(b)=>{ __n(28,b); $('gemelar').checked=true; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); __t('mOut'); __d('malT','higroma cístico'); trocaFeto('B'); const o=[$('malT').value]; Object.keys(b).forEach(k=>$(k).value=b[k]); __t('mOut'); __d('malT','21 dedos'); trocaFeto('A'); o.push($('malT').value,$('ldT').textContent); trocaFeto('B'); o.push($('malT').value); $('gemelar').checked=false; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); return o; }",dict(bDBP='7.0',bCC='26',bCA='24',bFL='5.2',mbv='4.5')); ok(r[0]=='' and r[1]=='higroma cístico' and r[3]=='21 dedos' and r[2].count('higroma cístico')==2 and r[2].count('21 dedos')==2,('texto livre de cada feto',r))
    # ---- (g) descolamento
    E("(b)=>{ __n(30,b); __t('plDpp'); __t('mPe'); $('cAb').checked=true; run(); }",B32); a=E("()=>__app()[1]"); c=E("()=>__comp()"); L=a.split('\n'); ok('Colo uterino aberto' in L[0] and L[1].startswith('Imagem sugestiva de descolamento') and 'olo uterino aberto' in c['co'][0] and c['co'][1].startswith('Imagem sugestiva de descolamento'),('colo aberto, depois descolamento',L[:3],c['co'][:3]))
    E("()=>{ $('cAb').checked=false; run(); }"); a=E("()=>__app()[1]"); ok(a.startswith('CONCLUSÃO: Imagem sugestiva de descolamento') and a.count('CONCLUSÃO')==1 and E("()=>/\\bon\\b/.test($('dppRes').className)&&/imediata/.test($('dppRes').textContent)"),('descolamento em cima e com alerta no cartão',a[:200]))
    E("()=>{ $('obito').checked=true; $('obito').dispatchEvent(new Event('change',{bubbles:true})); __t('plHem'); __t('xMio','um'); }"); a=E("()=>__app()[1]"); L=a.split('\n'); ok('óbito fetal' in L[0] and L[1].startswith('Imagem sugestiva de descolamento') and 'Malformação fetal: pé torto.' in a and 'medicina fetal' not in a and a.count('Hematoma placentário.')==1 and a.count('Mioma uterino.')==1,('óbito com descolamento, malformação, hematoma e mioma',a))
    for s,v in ((18,False),(20,True)): E("(a)=>__n(a[0],a[1])",[s,B22]); ok(E("()=>getComputedStyle($('plDpp').parentNode).display!=='none'")==v,('descolamento só a partir de 20 semanas',s))
    # ---- (h) conclusão sem autor nem ano; a fonte fica nas referências do laudo completo
    AUT=re.compile(r'Ciobanu|Khalil|Pruksanusak|Sukonpan|Hadlock|INTERGROWTH|FMF|et al|(?:19|20)\d\d(?!\d| g)'); rd=random.Random(4141); r2=lambda a,b,c=2:('%.*f'%(c,rd.uniform(a,b))); vis=0; nt=0
    for i in range(260):
        s=rd.choice([12,12,13,18,20,22,24,26,28,30,32,34,36,38,40]); 
        if s<14: b=dict(rCCN=r2(5,8),semBcf='pres',rTN=r2(.1,.4),rDVIP=r2(.8,1.7),rON='pres',rTR='40',rUtD=r2(1,3.2),rUtE=r2(1,3.2))
        else:
            g=s; k=rd.choice([.86,.93,1,1,1.1]); b=dict(bDBP='%.1f'%((.285*g-1)*k),bCC='%.1f'%((1.02*g-2.5)*k),bCA='%.1f'%((g-4.2)*k),bFL='%.1f'%((.235*g-1.4)*k),mbv=r2(1,10,1),auip=r2(.6,2),acmip=r2(.9,2.4),utD=r2(.5,2),utE=r2(.5,2),dvip=r2(.4,1.2),psv=str(rd.randint(25,80)))
            for z in list(b):
                if rd.random()<.2 and z[0]!='b': del b[z]
        E("(a)=>__n(a[0],a[1],a[2])",[s,b,rd.randint(0,6)]); a=E("()=>__app()[1]"); m=AUT.search(a); ok(not m,('autor ou ano na conclusão do app',m and a[max(0,m.start()-80):m.end()+20])); c=E("()=>__comp()"); x=' '.join(c['co'])+' '+c['sug']; m=AUT.search(x); ok(not m,('autor ou ano na conclusão do laudo completo',m and x[max(0,m.start()-80):m.end()+20])); vis+='relação cerebroplacentária' in a
        if s>=20 and ('auip' in b or 'acmip' in b) and not E("()=>LAUDO_INDISP"): nt+=1; ok('Ciobanu 2019' in c['nota'],('a fonte continua nas referências',s,b.get('auip'),c['nota']))
    for s,d,cv in ((41,5,''),(41,5,'ig21'),(15,0,'ig21')):
        E("(a)=>{ $('bRst').click(); if(a[2]){ CURVA=a[2]; } __n(a[0],a[3],a[1],1); }",[s,d,cv,dict(bDBP='9.3',bCC='34',bCA='35',bFL='7.4') if s>40 else dict(bDBP='3.0',bCC='11',bCA='9',bFL='1.7')]); c=E("()=>__comp()"); x=' '.join(c['co']); ok('não calculado' in x and not AUT.search(x) and 'curva de peso' in x,('peso sem percentil: motivo sem nome de fonte',s,cv,x[:300]))
    ok(vis>12 and nt>80,('poucos casos exercitados',vis,nt))
    E("(b)=>{ __n(28,b); $('gemelar').checked=true; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); $('corion').value='mc'; $('corion').dispatchEvent(new Event('change',{bubbles:true})); $('auip').value='1.0'; $('mbv').value='9'; trocaFeto('B'); }",dict(bDBP='7.0',bCC='26',bCA='24',bFL='5.2')); E("(b)=>{ Object.keys(b).forEach(k=>$(k).value=b[k]); run(); }",dict(bDBP='6.2',bCC='23',bCA='19.5',bFL='4.5',mbv='1.5',auip='1.9',psv='60')); a=E("()=>__app()[1]"); ok('Restrição seletiva' in a and 'consenso Delphi' in a and 'FEBRASGO' in a and not AUT.search(a),('gemelar: critério nomeado, sem autor nem ano',a)); E("()=>{ $('gemelar').checked=false; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); }")
    # ---- (i) 1º trimestre
    E("(b)=>{ __n(12,b); __t('mAnen'); __t('xMio','um'); }",B12); a=E("()=>__app()"); c=E("()=>__comp()"); ok('Anencefalia.' in a[0] and 'Mioma uterino.' in a[0] and a[1].startswith('CONCLUSÃO: Malformação fetal: anencefalia.') and 'medicina fetal' in a[1] and a[1].rstrip().endswith('Mioma uterino.') and 'Malformação fetal: anencefalia.' in c['co'] and any(x.startswith('Anencefalia') or 'nencefalia' in x for x in c['cp']) and MED in c['sug'],('1º trimestre inicial',a,c['co'],c['sug']))
    E("(b)=>{ __n(12,b); __t('mCar'); __t('mHid'); }",dict(B12,rTN='0.38',rON='pres')); a=E("()=>__app()[1]"); c=E("()=>__comp()"); L=a.split('\n'); ok(L[1:3]==['Malformação fetal: cardiopatia estrutural.','Hidropisia fetal.'] and a.count('Sugere-se avaliação em medicina fetal')==1 and 'em curto prazo, com ecocardiografia fetal e discussão de estudo genético fetal' in a and c['sug'].count('medicina fetal')==1 and 'genético' in c['sug'] and 'curto prazo' in c['sug'],('conduta do rastreio e da malformação numa frase só',a,c['sug']))
    E("(b)=>{ __n(12,b); __t('mGas'); }",dict(B12,eBex='0.9')); a=E("()=>__app()[1]"); ok(a.count('medicina fetal')==1 and 'gastrosquise' in a and 'megabexiga' in a,('com megabexiga',a))
    E("(b)=>{ __n(11,b); __t('mAnen'); __t('xMio','um'); }",dict(rCCN='4.5',semBcf='aus')); a=E("()=>$('ldT').textContent"); c=E("()=>__comp()"); ok('Anencefalia.' in a and 'Mioma uterino.' in a and 'medicina fetal' not in a+c['sug'] and any('anencefalia' in x for x in c['co']),('perda no 1º trimestre: descreve sem sugerir medicina fetal',a,c['co'],c['sug']))
    E("()=>{ __n(12,{}); __t('mPe'); }"); a=E("()=>$('ldT').textContent"); ok('Pé torto.' in a and 'Malformação fetal: pé torto.' in a and 'Preencha' not in a,('só a malformação marcada, sem mais nada',a)); c=E("()=>{ __t('xMio','um'); return __comp(); }"); ok(sum(x.count('Malformação fetal: pé torto.') for x in c['co'])==1 and sum(x.count('Mioma uterino.') for x in c['co'])==1 and sum(x.count('Pé torto.') for x in c['cp'])==1 and sum(x.count('Mioma uterino.') for x in c['cp'])==1,('só marcas no app: o laudo completo não repete',c['co'],c['cp']))
    for bt in ('vSac','vNada'):
        r=E("(a)=>{ __n(7,a[0]); __t('mCar'); __t('xMio','um'); $(a[1]).click(); if(a[1]==='vSac') $('dmsg').value='1.4'; else $('vCav').value='vaz'; run(); const o=[$('ldT').textContent,$('malRows').style.display,$('malTit').textContent,$('resMal').textContent,$('anom').checked]; const c=__comp(); $('bWord').click(); document.querySelector('.wxMais').click(); o.push(document.querySelectorAll('.wxC[data-k=mal]').length); __fx(); $('vEmb').click(); o.push(malMarc().join(),$('anom').checked,/cardiopatia/i.test($('ldT').textContent)); return [o,c]; }",[dict(rCCN='1.0',semBcf='pres'),bt]); o,c=r
        ok('ardiopatia' not in o[0]+' '.join(c['co']+c['cp']) and 'Mioma uterino.' in o[0] and sum(x.count('Mioma uterino.') for x in c['co'])==1 and 'medicina fetal' not in o[0]+c['sug'] and o[1:6]==['none','Mioma','· mioma',False,0] and o[6:]==['car',True,True],('sem embrião não sai malformação; voltou o embrião, voltou a marca',bt,o,c['co']))
    E("()=>{ $('bRst').click(); __t('mPe'); }"); a=E("()=>$('ldT').textContent"); ok('Falta a idade gestacional' in a,('marca sem IG pede a IG',a))
    # ---- (j) IG corrigida de trimestre
    r=E("""(b)=>{ __n(22,b); __t('mOnf'); __t('xMio','um'); __t('plDpp'); $('sem').value=12; IGSRC='mao'; run(); const a=[malMarc().join(),$('malBox').closest('.pane').id,$('outroTri').textContent.indexOf('placenta e colo')>=0,/descolamento da placenta/.test($('ldT').textContent)]; $('sem').value=22; run(); a.push(malMarc().join(),$('malBox').closest('.pane').id,$('mioBlk').closest('.pane').id,$('plDpp').value,/descolamento da placenta/.test($('ldT').textContent)); return a; }""",B22); ok(r==['onf','p4',True,False,'onf','p6','p1','pres',True],('IG corrigida: a malformação acompanha, a placenta é avisada',r))
    # ---- (k) telas
    for w in (320,375,440,820):
        q.set_viewport_size({'width':w,'height':900})
        for s,b,pa in ((22,B22,'p6'),(12,B12,'p4'),(22,B22,'p1')):
            E("(a)=>{ __n(a[0],a[1]); document.querySelector('.tab[data-p='+a[2]+']').click(); $('malBox').open=true; $('sPLA').open=true; ['mCar','mOut'].forEach(x=>__t(x)); __t('xMio','var'); if(a[0]>13){ __t('plCir'); __t('plHem'); __t('plDpp'); } }",[s,b,pa]); r=E("()=>{ const v=[...document.querySelectorAll('.pane.on .btC,.pane.on #malT,.pane.on #xMioM')].filter(e=>e.offsetParent), a=v.map(e=>e.getBoundingClientRect()); return [document.documentElement.scrollWidth-innerWidth,Math.min(...a.map(x=>x.height)),Math.max(...a.map(x=>x.right))<=innerWidth-8,v.length>5,[...document.querySelectorAll('.pane.on #malT')].every(e=>parseFloat(getComputedStyle(e).fontSize)>=16)]; }"); ok(r[0]<=0 and r[1]>=40 and r[2] and r[3] and r[4],('telas',w,pa,r))
    q.set_viewport_size({'width':440,'height':956})
    # ---- (l) texto livre
    for t,cc in (('trissomia do 21 por cariótipo','Anomalia congênita: trissomia do 21 por cariótipo.'),('síndrome de Turner.','Anomalia congênita: síndrome de Turner.'),('agenesia renal bilateral','Malformação fetal: agenesia renal bilateral.'),('','Malformação fetal: ______.'),('"y" & <b>x</b> 2','Malformação fetal: "y" & <b>x</b> 2.'),('  a \u0007 b  ','Malformação fetal: a b.')):
        E("(a)=>{ __n(22,a[0]); __t('mOut'); __d('malT',a[1]); }",[B22,t]); a=E("()=>__app()"); c=E("()=>__comp()"); lx=cc[0].lower()+cc[1:]; ok((cc in a[1] or lx in a[1]) and cc in c['co'],('texto livre',t,a[1],c['co']))
    E("(b)=>{ __n(22,b); __t('mCar'); __t('mOut'); __d('malT','síndrome de Down'); }",B22); a=E("()=>__app()"); ok('Malformação fetal: cardiopatia estrutural. Anomalia congênita: síndrome de Down. Sugere-se avaliação em medicina fetal, com ecocardiografia fetal.' in a[1],('malformação e síndrome juntas',a[1]))
    E("(b)=>{ __n(22,b); __t('mOut'); __d('malT','cisto renal simples, controle em 4 semanas'); }",B22); a=E("()=>__app()"); c=E("()=>__comp()"); ok('medicina fetal' not in a[1]+c['sug'],('texto que já traz a conduta não ganha outra',a[1],c['sug']))
    ok(E("()=>APP_VERSAO")>='R15.41',('versão',)); ok(not er,('erros JS',er[:3])); q.close()
    grupo('82 Malformação, placenta e mioma nas abas; folha enxuta; conclusão sem autor nem ano',N[0],F)


def g_r1542(pg0):
    """Grupo 83 (R15.42): curva do peso fetal em página extra, por botão. (a) só sai quando ele pede e só onde existe curva; (b) as linhas são as da curva ativa (conta refeita aqui, sem olhar o app);
    (c) o ponto está no peso e na idade do laudo, na tela, no PDF e no Word; (d) exame anterior; (e) IG pela biometria; (f) número mudado à mão; (g) laudos guardados; (h) próxima paciente; (i) rótulos sem encostar em nada; (j) telas."""
    import math, random, struct, zlib; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300); E=q.evaluate
    E(r"""()=>{ Object.defineProperty(navigator,'canShare',{value:()=>false,configurable:true}); HTMLAnchorElement.prototype.click=function(){}; localStorage.removeItem('dop_laudos_v1');
      window.__b=async(b)=>{const u=new Uint8Array(await b.arrayBuffer()); let s=''; for(let i=0;i<u.length;i+=8192) s+=String.fromCharCode.apply(null,u.subarray(i,i+8192)); return btoa(s);};
      window.__n=(s,d,b,src)=>{ const v=()=>{ if($('lvOv').className!=='teo') $('lvX').click(); for(let i=0;i<3&&$('wxOv').className!=='teo';i++) $('wxX').click(); }; v(); $('bRst').click(); setModo('bio'); $('sem').value=s; $('dias').value=d||0; IGSRC=src||(s<14?'ccn':'usant'); run(); if(CTX==='B') document.querySelector('.viaViabBtn[data-viab="tv"]').click();
        Object.keys(b||{}).forEach(k=>{ $(k).value=b[k]; }); run(); };
      window.__ant=(dias,w)=>{ const h=new Date($('dtHoje').value+'T12:00'); h.setDate(h.getDate()-dias); $('vD').value=h.getDate(); $('vM').value=h.getMonth()+1; $('vY').value=h.getFullYear(); $('vPeso').value=w; run(); };
      window.__ab=()=>{ $('bWord').click(); if(WX.campos().indexOf('plLoc')>=0) WX.set('plLoc',['anterior']); $('wxNome').value='Ana'; $('wxIdade').value='30'; $('wxGerar').click(); };
      window.__gv=()=>document.querySelector('#lvGr .gvBt'); window.__on=()=>{ __gv().click(); };
      window.__sv=()=>[!!document.querySelector('#lvGr svg'),__gv()?__gv().textContent:null,$('lvGr').innerText];
      window.__arq=async(t)=>{ $(t==='pdf'?'lvPdf':'lvWord').click(); return await __b(WX.ultimo); }; }""")
    B32=dict(bDBP='7.6',bCC='28.0',bCA='26.2',bFL='5.8',mbv='5'); B22=dict(bDBP='5.4',bCC='19.8',bCA='17.3',bFL='3.8',mbv='5'); D24=_b64.b64decode
    def PDF(): return D24(E("()=>__arq('pdf')"))
    def DOC(): return _zip.ZipFile(_io.BytesIO(D24(E("()=>__arq('docx')"))))
    # contas refeitas aqui: Hadlock 1991 (ln do peso, DP 0,12) e INTERGROWTH-21st (Stirnemann 2017, lambda-mi-sigma), sem usar o app
    ZQ={'p3':-1.8807936081512509,'p10':-1.2815515655446004,'p50':0.0,'p90':1.2815515655446004,'p97':1.8807936081512509}
    def peso(cur,z,g):
        if cur=='hadlock': return math.exp(.578+.332*g-.00354*g*g+z*.12)
        t=g/10; l=9.43643+9.41579*t**-2-83.5422*math.log(t)*t**-2; m=-2.42272+1.86478*math.sqrt(g)-1.93299e-5*g**3; s=.0193557+.0310716*t**-2-.0657587*math.log(t)*t**-2; return math.exp(m*(1+s*l*z)**(1/l))
    # ---- (a) só onde existe curva, e nunca ligada de fábrica
    for s,d,b,src,tem,nm in ((32,0,B32,None,True,'32 sem'),(22,0,B22,None,True,'22 sem'),(41,0,dict(bDBP='9.5',bCC='34.5',bCA='36',bFL='7.6',mbv='5'),None,True,'41+0'),(41,3,dict(bDBP='8.8',bCC='32',bCA='29',bFL='6.8',mbv='5'),None,False,'41+3, só sabe que está abaixo do p3'),
                             (41,3,dict(bDBP='9.5',bCC='34.5',bCA='36',bFL='7.6',mbv='5'),None,False,'41+3 sem percentil'),(30,0,dict(bDBP='7.4',bCC='27',mbv='5'),None,False,'sem peso'),(12,0,dict(rCCN='6.0',semBcf='pres'),None,False,'1º trimestre'),(32,0,dict(B32,obito=1),None,False,'óbito')):
        ob=b.pop('obito',None) if 'obito' in b else None; E("(a)=>{ __n(a[0],a[1],a[2],a[3]); if(a[4]){ $('obito').checked=true; $('obito').dispatchEvent(new Event('change',{bubbles:true})); } __ab(); }",[s,d,b,src,ob]); r=E("()=>[$('lvOv').className,__sv(),!!(WX.graf.atual()&&WX.graf.atual().on)]")
        ok(r[0]=='teo on' and r[1][0]==False and (r[1][1]=='+ curva de peso (página extra)')==tem and r[2]==False,('botão só onde há curva, desligado',nm,r)); 
        if ob: E("()=>{ $('lvX').click(); $('wxX').click(); $('obito').checked=false; $('obito').dispatchEvent(new Event('change',{bubbles:true})); }")
    E("(b)=>{ __n(32,0,b); __ab(); }",B32); a0=PDF(); d0=DOC(); P0,n0=pdf_txt(a0); ok(n0==1 and not any('Curva de peso' in x[4] for x in P0) and 'word/media/curva.png' not in d0.namelist(),('sem pedir, o laudo é o de sempre',n0))
    E("(b)=>{ __n(30,0,b); $('gemelar').checked=true; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); run(); window.__g0=[!!ST.pfe,WX.graf.dados()]; __ab(); }",dict(bDBP='7.2',bCC='27',bCA='25',bFL='5.5',mbv='5')); ok(E('()=>window.__g0')==[True,None],('gemelar: nem os dados da curva existem',)); ok(E("()=>$('lvOv').className!=='teo on'||(__sv()[1]===null&&!__sv()[0])"),('gemelar não tem curva',)); E("()=>{ if($('lvOv').className!=='teo') $('lvX').click(); for(let i=0;i<3&&$('wxOv').className!=='teo';i++) $('wxX').click(); $('gemelar').checked=false; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); }")
    # nome comprido, com acento, ou vazio: cabe no cabeçalho da página da curva sem encostar na idade gestacional
    for nm in ('Maria Aparecida da Conceição dos Santos Albuquerque Cavalcanti de Vasconcelos','JOSEFINA MARGARIDA WANDERLEY MENDONÇA WANDERLEY MENDONÇA','D’Ávila & Souza <teste>','Ana'):
        E("(a)=>{ __n(32,0,a[0]); __ant(28,1130); __ab(); $('lvX').click(); $('wxNome').value=a[1]; $('wxGerar').click(); __on(); }",[B32,nm]); P,n=pdf_txt(PDF()); p2=[x for x in P if x[0]==max(y[0] for y in P)]; ig=[x for x in p2 if x[4].startswith('32 semanas e 0')][0]; no=[x for x in p2 if x[1]<100 and ig[2]-30<x[2]<ig[2]+30 and abs(x[3]-ig[3])<.6 and x[4] and x[4].split()[0] in nm]
        lg=max(E("(a)=>{ const c=document.createElement('canvas').getContext('2d'); c.font=a[1]+'px Helvetica,Arial,sans-serif'; return c.measureText(a[0]).width; }",[x[4],x[3]]) for x in no) if no else 0; ok(n==2 and no and no[0][1]+lg<=ig[1]+1 and re.sub(r'\s','',nm) in re.sub(r'\s','',''.join(x[4] for x in p2)),('nome na página da curva',nm,n,no[:3],ig)); import xml.dom.minidom as _md; Z_=DOC(); _md.parseString(Z_.read('word/document.xml')); ok(Z_.testzip() is None,('Word com nome',nm))
    # ---- (b) as linhas
    for cur,ini in (('hadlock',10),('ig21',18)):
        rs=E("(a)=>{ const o=[]; for(let g=a[1];g<=41;g+=0.5) for(const z of a[2]) o.push([g,z,WX.graf.peso(a[0],z,g)]); return o; }",[cur,ini,list(ZQ.values())]); ok(len(rs)>200 and all(abs(w-peso(cur,z,g))<1e-6*w for g,z,w in rs),('linha da curva',cur,[x for x in rs if abs(x[2]-peso(cur,x[1],x[0]))>=1e-6*x[2]][:2]))
        rs=E("(a)=>{ const c0=CURVA; CURVA=a[0]; const o=[]; for(let g=a[1];g<=41;g+=0.25) a[2].forEach((z,i)=>o.push([g,i,pctAtivo(WX.graf.peso(a[0],z,g),g)])); CURVA=c0; return o; }",[cur,ini,list(ZQ.values())]); ok(all(x[2] is not None and abs(x[2]-(3,10,50,90,97)[x[1]])<1e-6 for x in rs),('o peso da linha volta ao mesmo percentil no app',cur,[x for x in rs if x[2] is None or abs(x[2]-(3,10,50,90,97)[x[1]])>=1e-6][:2]))
    # ---- (c) o ponto e as linhas, lidos do desenho: eixo → idade e peso
    def le(P):   # P: primitivas {t:'x',s,x,y} e {t:'c'}; devolve função (x,y) → (idade, peso)
        ey=sorted((float(p['s'].replace('.','')),p['y']) for p in P if p['t']=='x' and p['a']=='f'); ex=sorted((float(p['s']),p['x']) for p in P if p['t']=='x' and p['a']=='m' and re.fullmatch(r'\d\d',p['s'])); dy=ey[0][1]-[p['L'][0][1] for p in P if p['t']=='l' and len(p['L'])==2 and abs(p['L'][0][1]-p['L'][1][1])<1e-9 and p['w']==.9][0]
        return lambda x,y:(ex[0][0]+(x-ex[0][1])*(ex[-1][0]-ex[0][0])/(ex[-1][1]-ex[0][1]), ey[0][0]+(y+dy-ey[0][1])*(ey[-1][0]-ey[0][0])/(ey[-1][1]-ey[0][1]))
    rd=random.Random(1542); vis={'ant':0,'cedo':0,'ig21':0}; semrot=0; colid=[]; troca=0; trt=0
    for i in range(420):
        cur=rd.choice(['hadlock','hadlock','ig21']); g=round(rd.uniform(18 if cur=='ig21' else 14,41)*7)/7; w=min(6900,max(60,peso(cur,rd.choice([rd.gauss(0,1.2),rd.uniform(-3,3)]),g))); G=dict(cur=cur,g=g,w=w,p=rd.choice(['p50','p9,8','<\u202fp1','>\u202fp99']),n='50',bio=False,ant=None)
        if rd.random()<.55:
            ga=g-rd.randint(7,80)/7
            if ga>=(18 if cur=='ig21' else 10): G['ant']=dict(g=ga,w=max(50,peso(cur,rd.gauss(0,1.3),ga)),p='p28',n='28',dias=int(round((g-ga)*7)),sem=100.0); vis['ant']+=1
        vis['cedo']+=g<=26; vis['ig21']+=cur=='ig21'; W,H,k=rd.choice([(481.88,330,1),(372,330,1.22)]); o=E("(a)=>WX.graf.geo(a[0],a[1],a[2],a[3])",[G,W,H,k]); P=o['P']; f=le(P); cs=[p for p in P if p['t']=='c']; hj=cs[-1]; x,y=f(hj['x'],hj['y'])
        ok(abs(x-g)<.02 and abs(y-w)<max(4,.004*w),('ponto no lugar',G,x,y)); ok(len(cs)==(2 if G['ant'] else 1) and (not G['ant'] or (abs(f(cs[0]['x'],cs[0]['y'])[0]-G['ant']['g'])<.02 and abs(f(cs[0]['x'],cs[0]['y'])[1]-G['ant']['w'])<max(4,.004*w))),('ponto do exame anterior',G))
        L=[p for p in P if p['t']=='l' and len(p['L'])>20]; ok(len(L)==5,('cinco linhas',len(L)))
        for p,z in zip(L,ZQ.values()): ok(all(abs(f(*r)[1]-peso(cur,z,f(*r)[0]))<max(4,.006*f(*r)[1]) for r in p['L'][::6]),('linha desenhada fora do valor',cur,z))
        ok(all(-.5<=r[0]<=W+.5 and -.5<=r[1]<=H+.5 for p in P if p['t'] in 'lf' for r in p['L']),('desenho fora do quadro',G))
        # rótulos: cabem, não encostam nas curvas, nos pontos nem um no outro
        R=[p for p in P if p['t']=='x' and p['c']=='1A1F23']; bx=[]
        for p in R: wd=E("(a)=>{ const c=document.createElement('canvas').getContext('2d'); c.font=(a[1]?'bold ':'')+a[2]+'px Helvetica,Arial,sans-serif'; return c.measureText(a[0]).width; }",[p['s'],p['b'],p['tam']]); bx.append((p['x'],p['y']-p['tam']*.8,p['x']+wd,p['y']+p['tam']*.2))
        semrot+=len(R)<len(cs); fio=[p for p in P if p['t']=='l' and p['w']==.7]; ok(len(fio)==len(R) and all(any(abs(p['L'][0][0]-c['x'])<1e-6 and abs(p['L'][0][1]-c['y'])<1e-6 for p in fio) for c in cs),('cada rótulo tem o fio até o próprio ponto',G))
        for j,r in enumerate(bx):
            if r[0]<0 or r[2]>W or r[1]<0 or r[3]>H: colid.append(('fora',G))
            for p in L:
                if any(r[0]<=u[0]<=r[2] and r[1]<u[1]<r[3] for u in p['L']): colid.append(('curva',G)); break
            if len(cs)==2 and len(R)==2:
                dd=[((max(r[0]-c['x'],0,c['x']-r[2]))**2+(max(r[1]-c['y'],0,c['y']-r[3]))**2)**.5 for c in cs]; pr=0 if ':' in R[j]['s'][:6] else 1; troca+=dd[pr]>=dd[1-pr]; trt+=1
            for c in cs:
                if r[0]-2<c['x']<r[2]+2 and r[1]-2<c['y']<r[3]+2: colid.append(('ponto',G))
            for u in bx[j+1:]:
                if r[0]<u[2] and r[2]>u[0] and r[1]<u[3] and r[3]>u[1]: colid.append(('rótulo',G))
    ok(not colid,('rótulo encostado',len(colid),colid[:3])); ok(semrot==0,('sem rótulo',semrot)); ok(trt>300 and troca<=.04*trt,('rótulo mais perto do ponto errado',troca,trt)); ok(vis['ant']>150 and vis['cedo']>100 and vis['ig21']>80,('casos exercitados',vis))
    # ---- (c2) tela, PDF e Word dizem o mesmo que o laudo
    for cur in ('hadlock','ig21'):
        for s,d,b in ((32,0,B32),(32,4,dict(B32,bCA='24.0',bFL='5.4')),(38,2,dict(bDBP='9.6',bCC='34.4',bCA='37',bFL='7.5',mbv='5')),(22,1,B22),(40,5,dict(bDBP='9.4',bCC='34',bCA='35',bFL='7.4',mbv='5'))):
            E("(a)=>{ __n(a[0],a[1],a[2]); if(a[3]==='ig21'&&CURVA!=='ig21') $('bCurva')?$('bCurva').click():(CURVA='ig21',run()); run(); __ab(); __on(); }",[s,d,b,cur]); r=E("()=>({s:__sv(),w:ST.pfe.w,p:rotPfe(),g:getGA(),cur:ST.pfe.curva,t:WX.final().corpo.filter(c=>c.lin&&c.lin[0]==='Peso fetal estimado')[0].lin,al:document.querySelector('#lvGr svg').getAttribute('aria-label'),c:[...document.querySelectorAll('#lvGr circle')].length})")
            ps='{:,}'.format(round(r['w'])).replace(',','.')+' g'; fr='Exame atual: %s com %d semanas e %d dia%s, percentil %s.'%(ps,s,d,'' if d==1 else 's',r['p']['n']); T=re.sub(r'\s+',' ',r['s'][2]); ok(r['cur']==cur and r['s'][0] and r['s'][1]=='Tirar a curva de peso' and fr in T and r['t'][1]==ps and fr in r['al'] and r['c']==1 and ('Hadlock 1991' if cur=='hadlock' else 'INTERGROWTH-21st') in T,('tela',cur,s,T[:300],fr,r['t']))
            P,n=pdf_txt(PDF()); p2=[x for x in P if x[0]==n-1 or x[0]==n]; pgs=sorted(set(x[0] for x in P)); p2=[x for x in P if x[0]==pgs[-1]]; p1=[x for x in P if x[0]!=pgs[-1]]; j=lambda a: re.sub(r'\s+','',''.join(x[4] for x in a)).replace('\u2011','-'); ok(n==2 and re.sub(r'\s+','',fr) in j(p2) and 'Curvadepesofetal' in j(p2) and 'Ana' in j(p2) and 'página2de2' in j(p2) and 'página1de2' in j(p1) and 'Curvadepeso' not in j(p1),('PDF',cur,s,n,j(p2)[:300]))
            ok(all(40<=x[1]<=555 and 21<=x[2]<=803 for x in p2),('PDF fora da margem',[x for x in p2 if not(40<=x[1]<=555 and 21<=x[2]<=803)][:2]))
            Z_=DOC(); xm=Z_.read('word/document.xml').decode(); rl=Z_.read('word/_rels/document.xml.rels').decode(); im=Z_.read('word/media/curva.png'); wd,hg=struct.unpack('>II',im[16:24]); tx=re.sub(r'<[^>]+>','',xm); import xml.dom.minidom as _md; _md.parseString(xm); _md.parseString(rl)
            ok(im[:8]==b'\x89PNG\r\n\x1a\n' and wd>1500 and abs(hg/wd-330/482)<.01 and xm.count('<w:pageBreakBefore/>')==1 and xm.count('r:embed="rIdGr"')==1 and 'Id="rIdGr"' in rl and 'media/curva.png' in rl and fr in re.sub(r'\s+',' ',tx.replace('&lt;','<')) and tx.index('CRM 5789/AL')<tx.index('Curva de peso fetal') and len(set(re.findall(r'<wp:docPr id="(\d+)"',xm)))==xm.count('<wp:docPr'),('Word',cur,s,wd,hg))
            # imagem do Word não é vazia: há tinta escura e fundo branco
            idat=b''; o_=8
            while o_<len(im):
                ln,=struct.unpack('>I',im[o_:o_+4]); ty=im[o_+4:o_+8]; idat+=im[o_+8:o_+8+ln] if ty==b'IDAT' else b''; o_+=12+ln
            ok(len(zlib.decompress(idat))>1e6 and len(im)>30000,('imagem do Word',len(im)))
            E("()=>{ __on(); }"); ok(not E("()=>__sv()[0]") and pdf_txt(PDF())[1]==1 and 'word/media/curva.png' not in DOC().namelist(),('tirou a curva, volta ao laudo de sempre',cur,s))
    E("()=>{ $('lvX').click(); $('wxX').click(); CURVA='hadlock'; run(); }")
    # ---- (d) exame anterior
    E("(b)=>{ __n(32,0,b); __ant(28,1130); __ab(); __on(); }",B32); T=re.sub(r'\s+',' ',E("()=>__sv()[2]")); v=E("()=>({q:rotPfeQ(ST.vel.qPrev).n,s:ST.vel.porSem,w:ST.pfe.w})"); ok('Exame anterior: 1.130 g com 28 semanas e 0 dias, percentil %s.'%v['q'] in T and 'Entre os exames: 28 dias, ganho médio de %d g por semana.'%round((v['w']-1130)/4) in T and 'Com menos de 21 dias' not in T and E("()=>document.querySelectorAll('#lvGr circle').length")==2,('exame anterior',T,v)); ok('28+0: 1.130 g, p%s'%v['q'] in ' '.join(x[4] for x in pdf_txt(PDF())[0]) or '28+0:1.130g,p%s'%v['q'] in re.sub(r'\s','',''.join(x[4] for x in pdf_txt(PDF())[0])),('exame anterior no PDF',))
    for dias,w,tem,av,gan in ((3,1500,False,False,None),(14,1400,True,True,'ganho'),(20,1400,True,True,'ganho'),(21,1400,True,False,'ganho'),(28,1700,True,False,'sem')):
        E("(a)=>{ __n(32,0,a[0]); __ant(a[1],a[2]); __ab(); __on(); }",[B32,dias,w]); T=re.sub(r'\s+',' ',E("()=>__sv()[2]")); ok(('Exame anterior:' in T)==tem and ('Com menos de 21 dias não dá para concluir' in T)==av and (gan!='sem' or 'sem ganho de peso' in T) and (gan!='ganho' or 'ganho médio de' in T),('intervalo entre exames',dias,T))
    # ---- (e) IG pela biometria do próprio exame
    E("(b)=>{ __n(22,0,b,'bio'); run(); __ab(); }",B22); r=E("()=>[IGSRC,__sv()]"); ok(r[0]=='bio' and 'o ponto tende ao meio da curva' in r[1][2],('IG pela biometria: avisa antes',r)); E("()=>__on()"); T=re.sub(r'\s+',' ',E("()=>__sv()[2]")); ok('Atenção: a idade gestacional foi estimada pela biometria deste exame.' in T and 'Atenção:aidadegestacionalfoiestimadapelabiometriadesteexame.' in re.sub(r'\s','',''.join(x[4] for x in pdf_txt(PDF())[0])) and 'foi estimada pela biometria deste exame' in DOC().read('word/document.xml').decode(),('IG pela biometria: avisa na página',T))
    E("(b)=>{ __n(22,0,b); __ab(); __on(); }",B22); ok('Atenção' not in E("()=>__sv()[2]"),('IG por exame anterior não leva o aviso',))
    # ---- (f) número mudado à mão
    ED="(a)=>{ const l=[...document.querySelectorAll('#lvPg .lvL')].filter(d=>new RegExp(a[0]).test(d.querySelector('.lvE').textContent))[a[2]||0], e=l.querySelector('.lvE'); e.textContent=a[1]; e.dispatchEvent(new Event('input',{bubbles:true})); return l.dataset.i; }"; UN="(i)=>document.querySelector('#lvPg .lvU[data-u=\"'+i+'\"]').click()"
    E("(b)=>{ __n(32,0,b); __ab(); __on(); }",dict(B32,bCA='24.5')); W_=E("()=>WX.final().corpo.filter(c=>c.lin&&c.lin[0]==='Peso fetal estimado')[0].lin")
    for alvo,novo,conf in (('^'+re.escape(W_[1])+'$','1.700 g',True),('^'+re.escape(W_[1])+'$','',True),('^'+re.escape(W_[3])+'$','40',True),('^32 semanas e 0 dias','33 semanas e 0 dias, conforme datação',True),('^Único','Único, em situação transversa.',False),('peso estimado de '+re.escape(W_[1]),'Feto pequeno, com peso de 1.800 g.',True)):
        i=E(ED,[alvo,novo]); r=E("()=>[__sv(),WX.graf.conflito()]"); n=pdf_txt(PDF())[1]
        if n==1 and not conf: n=pdf_txt(PDF())[1]
        ok(r[1]==conf and r[0][0]==(not conf) and ('não vai sair no arquivo' in r[0][2])==conf and n==(1 if conf else 2),('mudou à mão',alvo,novo,r,n)); E(UN,i); ok(E("()=>__sv()[0]") and not E("()=>WX.graf.conflito()"),('desfez, a curva volta',alvo))
    E("(b)=>{ __n(32,0,b); __ant(28,1130); __ab(); __on(); }",dict(B32,bCA='24.5'))
    for alvo,novo,conf in (('^Comparação com exame anterior','Exame anterior com data incerta.',True),('peso estimado de','Restrição de crescimento fetal, peso estimado de '+W_[1]+', a acompanhar.',False),('^Único','Único. No exame anterior, peso de 1.130 g.',False),('^Único','Único. Peso de 2.000 g.',True)):
        i=E(ED,[alvo,novo]); ok(E("()=>WX.graf.conflito()")==conf,('mudou à mão, com exame anterior',alvo,novo)); E(UN,i); ok(not E("()=>WX.graf.conflito()"),('desfez',alvo))
    # número mudado à mão, laudo guardado e reaberto: a curva antiga não pode sair junto do número novo
    for alvo,novo in (('^'+re.escape(W_[1])+'$','1.700 g'),('^32 semanas e 0 dias','33 semanas e 0 dias'),('^Comparação com exame anterior','')):
        E("(b)=>{ __n(32,0,b); __ant(28,1130); localStorage.removeItem('dop_laudos_v1'); __ab(); __on(); }",dict(B32,bCA='24.5')); E(ED,[alvo,novo]); E("()=>{ WX.ls.ja(); $('lvX').click(); $('wxX').click(); $('bRst').click(); $('bLaudos').click(); document.querySelector('#lsLista .lsAb').click(); }"); r=E("()=>[$('lvTit').textContent,WX.graf.conflito(),__sv()]"); ok(r[0]=='Laudo guardado' and r[1] is True and r[2][0] is False and pdf_txt(PDF())[1]==1 and 'word/media/curva.png' not in DOC().namelist(),('guardado já editado não leva a curva velha',alvo,r)); E("()=>{ $('lvX').click(); $('lsX').click(); }")
    # nenhum laudo sem edição acusa conflito
    n_=0
    for i in range(140):
        g=rd.uniform(16,40.9); fw=math.exp(rd.gauss(0,.13)); f_=rd.uniform(.92,1.08); b=dict(bDBP='%.1f'%(max(3,.27*g-.9)*f_),bCC='%.1f'%(max(10,1.02*g-4)*f_*.98),bCA='%.1f'%(max(9,1.06*g-6)*fw),bFL='%.1f'%(max(1.8,.235*g-1.4)*f_),mbv=rd.choice(['1.5','5','9']))
        r=E("(a)=>{ __n(a[0],a[1],a[2],a[3]); if(a[4]) __ant(a[4],a[5]); if(!ST.pfe){ return null; } __ab(); if(!__gv()) return [null,ST.pfe.lim||null,getGA()]; __on(); const r=[WX.graf.conflito(),$('lvTit').textContent]; return r; }",[int(g),int(g%1*7),b,rd.choice(['usant','bio']),rd.choice([0,21,30]),int(rd.uniform(.6,.9)*1000*math.exp(.0)*(g/28)**3)]); n_+=bool(r and r[0] is not None); ok(r is None or r[0] is not True,('laudo sem edição acusou conflito',b,int(g),r))
    ok(n_>90,('casos sem edição exercitados',n_))
    # ---- (g) laudos guardados
    E("(b)=>{ __n(32,0,b); __ant(28,1130); localStorage.removeItem('dop_laudos_v1'); __ab(); __on(); WX.ls.ja(); }",B32); ok(E("()=>WX.ls.le().length")==1,('um laudo guardado',)); g0=E("()=>WX.graf.atual()"); a1=pdf_txt(PDF()); E("()=>{ $('lvX').click(); $('wxX').click(); $('bRst').click(); }"); x=E("()=>WX.ls.le()[0]"); ok(x['G']['on'] is True and x['G']['w']==g0['w'] and 'G' not in x['N'] and x['ent']=='pdf',('guardou a curva junto',x.get('G')))
    AB="()=>{ $('bLaudos').click(); document.querySelector('#lsLista .lsAb').click(); }"; E(AB); r=E("()=>[$('lvTit').textContent,__sv(),WX.graf.atual()]"); b1=pdf_txt(PDF()); ok(r[0]=='Laudo guardado' and r[1][0] and r[2]==g0 and [y[4] for y in b1[0]]==[y[4] for y in a1[0]],('laudo guardado reabre com a mesma curva',r[0],r[1][1])); E("()=>{ $('lvX').click(); }"); ok('Editado depois' not in E("()=>$('lsLista').innerText"),('só abrir não conta como edição',)); E("()=>document.querySelector('#lsLista .lsAb').click()"); E("()=>{ __on(); $('lvX').click(); }"); t=E("()=>$('lsLista').innerText"); ok('Editado depois do último PDF' in t and E("()=>WX.ls.le()[0].G.on") is False,('tirou a curva do guardado: o PDF antigo ficou velho',t)); E("()=>document.querySelector('#lsLista .lsAb').click()"); ok(E("()=>__sv()[1]")=='+ curva de peso (página extra)' and pdf_txt(PDF())[1]==1,('guardado sem curva',)); E("()=>{ $('lvX').click(); $('lsX').click(); }")
    for ruim in ('{"g":32}','{"cur":"hadlock","g":99,"w":1500,"p":"p5","n":"5","bio":false,"ant":null,"ref":[["Idade gestacional","32"]],"on":true}','{"cur":"x","g":32,"w":1500,"p":"p5","n":"5","bio":false,"ant":null,"ref":[["Idade gestacional","32"]],"on":true}','"x"','[]','{"cur":"ig21","g":30,"w":1500,"p":"p5","n":"5","bio":false,"ant":{"g":12,"w":100,"p":"p5","n":"5","dias":126,"sem":70},"ref":[["Idade gestacional","32"]],"on":true}','{"cur":"hadlock","g":32,"w":1500,"p":"p5","n":"5","bio":false,"ref":[["a","b"]],"on":true}','{"cur":"hadlock","g":32,"w":1500,"p":"p5","n":"5","bio":false,"ant":null,"on":true}'):
        r=E("(g)=>{ const a=WX.ls.le(); a[0].G=JSON.parse(g); localStorage.setItem('dop_laudos_v1',JSON.stringify(a)); $('bLaudos').click(); document.querySelector('#lsLista .lsAb').click(); const r=[$('lvOv').className,__sv()]; $('lvX').click(); $('lsX').click(); return r; }",ruim); ok(r[0]=='teo on' and r[1]==[False,None,''],('curva estragada no aparelho não derruba o laudo',ruim[:50],r))
    E("(b)=>{ __n(12,0,{rCCN:'6.0',semBcf:'pres'}); localStorage.removeItem('dop_laudos_v1'); __ab(); WX.ls.ja(); }"); ok(E("()=>WX.ls.le().length===1&&WX.ls.le()[0].G===undefined"),('laudo sem curva guarda como antes',))
    # ---- (h) volta, corrige, gera de novo; próxima paciente
    E("(b)=>{ __n(32,0,b); __ab(); __on(); $('lvX').click(); $('wxX').click(); $('bCA').value='25.0'; run(); __ab(); }",B32); r=E("()=>[__sv()[0],WX.graf.atual().w===ST.pfe.w]"); ok(r==[True,True],('corrigiu a medida: a curva continua pedida e com o peso novo',r)); E("()=>{ $('lvX').click(); $('wxX').click(); }"); ok(E("()=>[$('lvGr').innerHTML,WX.graf.atual()]")==['',None],('fechou, nada fica na página',))
    E("(b)=>{ $('bRst').click(); __n(32,0,b); __ab(); }",B32); ok(E("()=>__sv()[0]") is False,('próxima paciente começa sem curva',)); E("()=>{ __on(); $('lvProx').click(); }"); E("(b)=>{ __n(30,0,b); __ab(); }",dict(bDBP='7.2',bCC='27',bCA='25',bFL='5.5',mbv='5')); ok(E("()=>__sv()[0]") is False,('Começar novo laudo também',))
    r=E("()=>{ $('lvPdf').click(); const a=$('lvMsg').textContent; __on(); return [a,$('lvMsg').textContent]; }"); ok('PDF gerado' in r[0] and r[1]=='',('ligou a curva depois do PDF: a mensagem do arquivo antigo sai',r))
    # ---- (j) telas
    for w in (320,375,440,820):
        q.set_viewport_size({'width':w,'height':900}); E("(b)=>{ __n(32,0,b,'bio'); __ant(28,1130); __ab(); }",B32); r=[E("()=>[__gv().offsetHeight,$('lvBd').scrollWidth-$('lvBd').clientWidth]")]; E("()=>__on()"); r+=E("()=>{ const s=document.querySelector('#lvGr svg').getBoundingClientRect(), m=Math.min(...[...document.querySelectorAll('#lvGr svg text')].map(t=>parseFloat(t.getAttribute('font-size'))*s.width/372)), b=$('lvBd').getBoundingClientRect(), g=$('lvGr').getBoundingClientRect(); return [[__gv().offsetHeight,$('lvBd').scrollWidth-$('lvBd').clientWidth],s.width>240,m,g.top<b.bottom-120&&g.top>b.top-5]; }"); ok(r[0][0]>=44 and r[0][1]<=0 and r[1][0]>=44 and r[1][1]<=0 and r[2] and r[3]>=(7 if w==320 else 8) and r[4],('telas',w,r))
    q.set_viewport_size({'width':440,'height':956}); E("()=>{ localStorage.removeItem('dop_laudos_v1'); }")
    ok(E("()=>APP_VERSAO")>='R15.42',('versão',)); ok(not er,('erros JS',er[:3])); q.close()
    grupo('83 Curva do peso fetal em página extra, por botão',N[0],F)


_MED43=r' ?Sugere-se avaliação em medicina fetal(?P<cp> em curto prazo)?(?:, com (?P<ex>(?:(?!, se a )[^.])+?))?(?P<cond>, se a (?:bradi|taqui)cardia persistir)?\.'
_ECO43=r' Sugere-se (?P<o>avaliação obstétrica e )?ecocardiografia fetal em curto prazo, se a (?:bradi|taqui)cardia persistir\.'
def _uma43(b):
    """R15.43: refaz em Python, a partir do texto SEM a regra, como a conclusão tem de ficar (cada sugestão uma vez, a mais forte, com os pedidos somados)"""
    if 'Óbito fetal' in b or 'óbito fetal' in b or 'sem atividade cardíaca' in b: return b
    M=list(re.finditer(_MED43,b)); firme=[m for m in M if not m['cond']]; firme_eco=any('ecocardiografia' in (m['ex'] or '') for m in firme); cp=any(m['cp'] for m in M); obs=False
    if firme_eco and re.search(_ECO43,b): obs=any(m['o'] for m in re.finditer(_ECO43,b)); b=re.sub(_ECO43,'',b); cp=True; obs=obs and 'avaliação obstétrica' not in b; mexe=True
    else: mexe=len(M)>1
    if firme and mexe:
        ped=' '.join(m['ex'] or '' for m in M); L=[n for n,k in (('neurossonografia','neurossonografia'),('ecocardiografia fetal','ecocardiografia'),('discussão de estudo genético fetal','genético')) if k in ped]
        if L and L[0]=='neurossonografia' and 'ecocardiografia fetal' not in L: L[0]='neurossonografia fetal'
        t=(', '.join(L[:-1])+' e '+L[-1]) if len(L)>1 else ''.join(L); fr='Sugere-se avaliação em medicina fetal'+(' em curto prazo' if cp else '')+(', com '+t if t else '')+'.'+(' Sugere-se avaliação obstétrica.' if obs else '')
        M=list(re.finditer(_MED43,b)); u=M[-1]; b=re.sub(_MED43,'',b[:u.start()])+(' ' if b[u.start()]==' ' else '')+fr+b[u.end():]
    if re.search(r'medicina fetal[^.]*neurossonografia',b): b=re.sub(r' ?Sugere-se neurossonografia fetal\.','',b)
    if 'avaliação obstétrica' in re.sub(_ECO43,'',b): b=b.replace('Sugere-se avaliação obstétrica e ecocardiografia fetal em curto prazo, se','Sugere-se ecocardiografia fetal em curto prazo, se')
    forte=re.search(r'avaliação obstétrica (imediata|especializada)',b)
    if forte: b=re.sub(r' ?Sugere-se avaliação obstétrica( em curto prazo)?'+('(, com [^.]+)?' if 'avaliação obstétrica imediata' in b else '')+r'\.','',b)
    if forte or re.search(r'Sugere-se avaliação obstétrica( em curto prazo)?(, com [^.]+)?\.',b): b=b.replace('; sugere-se complementação por via transvaginal e avaliação obstétrica.','; sugere-se complementação por via transvaginal.').replace('; sugere-se avaliação obstétrica.','.')
    return b
def g_r1543(pg0):
    """Grupo 84 (R15.43): a mesma sugestão não sai duas vezes na conclusão. (a) casos com a conclusão escrita por extenso, no texto da aba Laudo e no laudo completo; (b) exames aleatórios carregados de achados,
    com e sem gêmeos: o texto é o de antes com a regra refeita aqui em Python, e nada além da frase repetida some; (c) pedidos diferentes ao mesmo serviço continuam os dois; (d) cada achado que pede uma conduta ainda a tem."""
    import random; F=[]; N=[0]
    def ok(c,m):
        N[0]+=1
        if not c: F.append(m)
    q=pg0.context.browser.new_page(viewport={'width':440,'height':956}); er=[]; q.on('dialog',lambda d:d.accept()); q.on('pageerror',lambda e:er.append(str(e)[:160])); q.goto(pg0.url); q.wait_for_timeout(300); E=q.evaluate
    ok(E("()=>typeof umaVez==='function'"),('regra existe',))
    E(r"""()=>{ if(typeof umaVez!=='function') window.umaVez=function(T){return T;}; window.__uv=umaVez;
      window.__p=(a)=>{ $('bRst').click(); setModo('bio'); $('sem').value=a.s; $('dias').value=a.d||0; IGSRC=a.src||(a.s<14?'ccn':'usant'); run(); if(CTX==='B') document.querySelector('.viaViabBtn[data-viab="tv"]').click();
        const poe=(f)=>Object.keys(f).forEach(k=>{ const e=$(k); if(!e) return; if(e.type==='checkbox'){ e.checked=!!f[k]; e.dispatchEvent(new Event('change',{bubbles:true})); } else { e.value=f[k]; e.dispatchEvent(new Event('change',{bubbles:true})); } });
        if(a.g){ $('gemelar').checked=true; $('gemelar').dispatchEvent(new Event('change',{bubbles:true})); poe(a.f); run(); const o=document.querySelector('#segFeto button:not(.on)'); o.click(); poe(a.g); run(); } else { poe(a.f); run(); } };
      window.__t=()=>{ const t=$('ldT').textContent, i=t.search(/(^|\n)\n?CONCLUSÃO/); return [i<0?'':t.slice(i).trim(),$('ldConc').textContent,i<0?t:t.slice(0,i)]; };
      window.__cru=()=>{ const f=umaVez; umaVez=function(T){return T;}; run(); const r=__t(); umaVez=f; run(); return r; };
      window.__cp=()=>{ $('bWord').click(); if($('wxOv').className!=='teo on') return null; if(WX.campos().indexOf('plLoc')>=0) WX.set('plLoc',['anterior']); $('wxNome').value='Ana'; $('wxIdade').value='30'; $('wxGerar').click(); let r=null; if($('lvOv').className==='teo on'){ const D=WX.final(); r=[D.conc.join(' '),D.sug,D.conc]; $('lvX').click(); } for(let i=0;i<3&&$('wxOv').className!=='teo';i++) $('wxX').click(); return r; }; window.__cpc=()=>{ const f=umaVez; umaVez=function(T){return T;}; run(); const r=__cp(); umaVez=f; run(); return r; }; }""")
    def lc(on,c):   # a regra é do texto do app: o laudo completo tem de sair igual com ela e sem ela, e sem item repetido (foi assim que a bradicardia chegou a sair duas vezes antes de publicar)
        z=E('()=>__cpc()'); ok(c==z,('laudo completo muda com a regra',on,[x for x in (c or [0,0,[]])[2] if x not in (z or [0,0,[]])[2]],c and c[1],z and z[1])); ok(not c or len(c[2])==len(set(c[2])),('laudo completo com item repetido',on,c and c[2]))
    B22=dict(bDBP='5.4',bCC='19.8',bCA='17.3',bFL='3.8',mbv='5'); B30=dict(bDBP='7.6',bCC='27.8',bCA='26.0',bFL='5.7',mbv='5'); MF='Sugere-se avaliação em medicina fetal'; NE='neurossonografia fetal'; EC='ecocardiografia fetal'; NEE='neurossonografia e ecocardiografia fetal'; PV='; sugere-se complementação por via transvaginal'; ESP='recomenda-se avaliação obstétrica especializada.'
    # ---- (a) por extenso: o que tem de estar, uma vez, e o que não pode
    CASOS=[('cabeça grande e espinha bífida',dict(s=22,f=dict(B22,bCC='23.5',mEsp='pres')),[MF+', com '+NE+'.'],['Sugere-se '+NE],'avaliação em medicina fetal, com '+NE+'.'),
     ('só cabeça grande',dict(s=22,f=dict(B22,bCC='23.5')),['Sugere-se '+NE+'.'],[MF],None),
     ('bradicardia e onfalocele, 22 sem',dict(s=22,f=dict(B22,fcf2='102',mOnf='pres')),[MF+' em curto prazo, com '+EC+'.'],['persistir.','avaliação obstétrica'],'avaliação em medicina fetal em curto prazo, com '+EC+'.'),
     ('bradicardia e cardiopatia, 30 sem',dict(s=30,f=dict(B30,fcf2='100',mCar='pres')),[MF+' em curto prazo, com '+EC+'. Sugere-se avaliação obstétrica.'],['persistir.'],'avaliação em medicina fetal em curto prazo, com '+EC+'; avaliação obstétrica.'),
     ('taquicardia e hérnia diafragmática, 30 sem',dict(s=30,f=dict(B30,fcf2='190',mHdc='pres')),[MF+' em curto prazo, com '+EC+'. Sugere-se avaliação obstétrica.'],['persistir.'],None),
     ('bradicardia e espinha bífida, 22 sem',dict(s=22,f=dict(B22,fcf2='102',mEsp='pres')),['Sugere-se '+EC+' em curto prazo, se a bradicardia persistir.',MF+', com '+NE+'.'],[NEE],None),
     ('só bradicardia, 30 sem',dict(s=30,f=dict(B30,fcf2='100')),['Sugere-se avaliação obstétrica e '+EC+' em curto prazo, se a bradicardia persistir.'],[MF],'avaliação obstétrica e '+EC+' em curto prazo, se a bradicardia persistir.'),
     ('bradicardia, 16 sem, e espinha bífida',dict(s=16,f=dict(bDBP='3.5',bCC='12.5',bCA='10.5',bFL='2.1',mbv='4',fcf2='105',mEsp='pres')),[MF+', com '+NEE+'.'],['se a bradicardia persistir'],'avaliação em medicina fetal, com '+NEE+'.'),
     ('só bradicardia, 16 sem',dict(s=16,f=dict(bDBP='3.5',bCC='12.5',bCA='10.5',bFL='2.1',mbv='4',fcf2='105')),[MF+', com '+EC+', se a bradicardia persistir.'],[],None),
     ('só prévia',dict(s=30,f=dict(B30,plOI='1.5')),[PV+' e avaliação obstétrica.'],[],'complementação por via transvaginal e avaliação obstétrica (placenta).'),
     ('prévia e bradicardia',dict(s=30,f=dict(B30,plOI='1.5',fcf2='100')),['Sugere-se '+EC+' em curto prazo, se a bradicardia persistir.',PV+' e avaliação obstétrica.'],[],None),
     ('prévia e alteração hemodinâmica grave',dict(s=30,f=dict(B30,plOI='1.5',auip='1.8',acmip='1.2',diast='zero')),[ESP,PV+'.'],[' e avaliação obstétrica'],None),
     ('prévia, bradicardia e alteração grave',dict(s=30,f=dict(B30,plOI='1.5',fcf2='100',auip='1.8',acmip='1.2',diast='zero')),[ESP,PV+'.','Sugere-se '+EC+' em curto prazo, se a bradicardia persistir.'],[' e avaliação obstétrica','Sugere-se avaliação obstétrica'],None),
     ('prévia e Doppler alterado',dict(s=30,f=dict(B30,plOI='1.5',auip='1.5',acmip='1.35',diast='pres')),['Sugere-se avaliação obstétrica, com controle por Doppler.',PV+'.'],[' e avaliação obstétrica'],None),
     ('translucência aumentada e megabexiga',dict(s=12,f=dict(rCCN='6.5',semBcf='pres',rTN='0.40',eBex='1.8')),[MF],[],None),
     ('colo curto e alteração grave: pedidos diferentes, saem os dois',dict(s=22,f=dict(B22,eColo='1.4',auip='2.2',acmip='1.0',diast='rev')),['Sugere-se avaliação obstétrica, com medidas de prevenção do parto prematuro.',ESP],[],None),
     ('descolamento e feto pequeno com Doppler alterado: só a avaliação imediata',dict(s=30,f=dict(B30,bCA='22.5',auip='1.5',acmip='1.35',diast='pres',plDpp='pres')),['avaliação obstétrica imediata.'],['Sugere-se avaliação obstétrica'],None),
     ('bradicardia antes de 18 semanas e ventriculomegalia',dict(s=17,f=dict(bDBP='3.8',bCC='14.0',bCA='11.8',bFL='2.4',mbv='5',fcf2='110',eAtr='1.2',eEix='70')),['Bradicardia fetal: frequência cardíaca de 110 bpm (110 bpm ou menos)',MF+', com '+NEE+'.'],['persistir.','Sugere-se '+EC],None),
     ('nada alterado',dict(s=30,f=B30),[],['ugere-se'],'')]
    for nm,a,tem,nao,sg in CASOS:
        E('(a)=>__p(a)',a); t=E('()=>__t()'); c=E('()=>__cp()')
        for j in ((0,1) if a['s']>=14 else (0,)): ok(all(t[j].count(x)==1 for x in tem) and not any(x in t[j] for x in nao),('por extenso',nm,j,t[j][-420:]))
        lc(nm,c); ok(sg is None or (c and c[1]==sg),('laudo completo',nm,c and c[1])); ok(t[0]=='' or t[0].startswith('CONCLUSÃO: '),('começa com CONCLUSÃO',nm,t[0][:60]))
        ok(not re.search(r'  | \.|\.\.|;\.|; ;|undefined',t[0]) and not re.search(r'(^|\n) ',t[0]),('pontuação',nm,t[0][-300:]))
    # ---- (b) aleatórios
    rd=random.Random(1543); mud=0; gem=0; reg={'cpl':0,'fc':0,'med':0,'eco':0,'obs':0,'prev':0}; U=lambda a,b,c=1:('%.'+str(c)+'f')%rd.uniform(a,b)
    for i in range(520):
        g=rd.choice([rd.randint(14,40),rd.randint(20,36),rd.randint(20,36),rd.randint(11,13)]); s=g/40.
        def feto():
            if g<14: f=dict(rCCN='6.5',semBcf='pres'); f.update({k:v for k,v,p in (('rTN',rd.choice(['0.12','0.36','0.40']),.7),('eBex',rd.choice(['0.6','1.0','1.8']),.5),('fcf1',str(rd.choice([105,160,185])),.4)) if rd.random()<p}); return f
            f=dict(bDBP=U(9.6*s-.5,9.6*s+.4),bCC=U(34*s-3,34*s+3),bCA=U(34*s-5,34*s+3),bFL=U(7.4*s-.8,7.4*s+.3))
            for k,v,p in (('mbv',U(1,10),.8),('auip',U(.6,2.1,2),.5),('acmip',U(.9,2.8,2),.5),('psv',U(20,90),.2),('diast',rd.choice(['pres','zero','rev']),.3),('dv',rd.choice(['norm','aus','rev']),.15),('fcf2',str(rd.choice([95,102,110,140,165,182,195])),.6),('eAtr',U(.5,1.6),.3),('ePrg',U(.2,.8),.2),('ePel',U(.2,1.6),.2),('mInt','pres',.15),('mFoco','pres',.15)):
                if rd.random()<p: f[k]=v
            for k in rd.sample(['mAnen','mFen','mEsp','mCar','mHdc','mOnf','mGas','mPe','mPol','mHid'],rd.choice([0,0,1,1,2])): f[k]='pres'
            return f
        f=feto(); 
        if g>=14:
            for k,v,p in (('plOI',rd.choice(['-1','0','1.5','3']),.4),('eColo',U(.9,4.2) if g>24 else U(.9,2.8),.3 if g>24 else .5),('plAcr',1,.06),('plVel',1,.06),('cAb',1,.05),('cProt',1,.04),('cFun',1,.08),('obito',1,.03),('plHem','pres',.06),('plDpp','pres',.05)):
                if rd.random()<p: f[k]=v
            if f.get('obito'): f.pop('fcf2',None)
        a=dict(s=g,d=rd.randint(0,6),f=f); 
        if g>=14 and rd.random()<.2 and not f.get('obito'): a['g']=feto(); gem+=1
        E('(a)=>__p(a)',a); t=E('()=>__t()'); r=E('()=>__cru()'); ok(E('()=>__t()')==t,('rodar de novo muda o texto',i))
        nv=lambda x:' '.join(x.split()); e0,e1=nv(_uma43(r[0])),nv(_uma43(r[1])); ok(nv(t[0])==e0,('texto = o de antes sem a repetição',a,nv(t[0])[-500:],e0[-500:])); ok(nv(t[1])==e1,('caixa da conclusão',a,nv(t[1])[-300:],e1[-300:])); ok(t[2]==r[2],('o corpo do laudo mudou',i))
        mud+=nv(t[0])!=nv(r[0]); c=t[0]
        if 'Óbito' in c or 'óbito' in c: ok(t==r,('óbito não muda',i)); continue
        firme=len([m for m in re.finditer(_MED43,c) if not m['cond']]); reg['med']+=firme>0
        ok(firme<=1,('medicina fetal duas vezes',c[-400:])); ok(c.count('neurossonografia')<=1,('neurossonografia duas vezes',c[-400:])); ok(a.get('g') or c.count('ecocardiografia')<=1,('ecocardiografia duas vezes',c[-400:])); reg['eco']+='ecocardiografia' in c
        no=c.count('avaliação obstétrica')-c.count('com medidas de prevenção do parto prematuro'); al=c.count('avaliação obstétrica imediata')+c.count('avaliação obstétrica especializada'); ok(no<=max(1,al) or a.get('g'),('avaliação obstétrica repetida',a,c)); reg['obs']+=no>0; reg['prev']+='prevenção do parto' in c
        # (d) nenhum achado perdeu a conduta
        for ac,su in ((r'espinha bífida|microcefalia','neurossonografia'),(r'cardiopatia estrutural|hérnia diafragmática|onfalocele|idropisia fetal','ecocardiografia'),(r'Bradicardia fetal|Taquicardia fetal: frequência cardíaca de 1[89]\d','ecocardiografia|imediata'),(r'Placenta prévia','transvaginal|referência|imediata|avaliação obstétrica'),(r'alta gravidade','avaliação obstétrica especializada|medicina fetal')):
            if re.search(ac,c): ok(re.search(su,c),('achado sem conduta',ac,c[-400:]))
        ok(not re.search(r'  | \.|\.\.|;\.|undefined',c),('pontuação',c[-300:]))
        cp=E('()=>__cp()'); lc(a,cp); reg['cpl']+=bool(cp); reg['fc']+=bool(cp) and any(x.startswith(('Bradicardia','Taquicardia')) for x in cp[2])
        if cp: ok(sum(x.count('neurossonografia') for x in cp[:2])<=1 and len(re.findall('avaliação em medicina fetal',cp[1]))<=1 and not ('avaliação obstétrica especializada' in cp[0] and 'e avaliação obstétrica (placenta)' in cp[1]),('laudo completo repete',cp[1]))
    ok(mud>120 and gem>50 and min(reg['med'],reg['eco'],reg['obs'])>120 and reg['prev']>10 and reg['cpl']>300 and reg['fc']>100,('exercitou pouco',mud,gem,reg))
    ok(E("()=>APP_VERSAO")>='R15.43',('versão',)); ok(not er,('erros JS',er[:3])); q.close()
    grupo('84 A mesma sugestão não sai duas vezes na conclusão (R15.43)',N[0],F)


# ------------------------------------------------------------------ principal
def roda(alvo,webkit):
    RES.clear(); srv,url=servir(alvo)
    print('\nSuíte de regressão — %s  [%s]\n'%(os.path.basename(alvo),'WebKit' if webkit else 'Chromium'))
    with sync_playwright() as p:
        b=(p.webkit if webkit else p.chromium).launch()
        for g in (g_integridade,g_ca,g_ossos_dio,g_gemelar_ca,g_r27,g_r28,g_phi,g_data,g_rotulo,g_r33,g_r34,g_r35,g_via,g_lado,g_inc,g_r37,g_r38,g_r39,g_r41,g_r42,g_r44,g_r45,g_r46,g_r47,g_r48,g_r49,g_r50,g_r51,g_r52,g_r53,g_r54,g_r55,g_r56,g_r15,g_r152,g_digita,g_coerencia,g_idavolta,g_monot,g_toques,g_r153,g_ajuda,g_rcf_oraculo,g_r154,g_viab_seg,g_r155,g_r156,g_r158,g_r159,g_r1510,g_r1512,g_r1513,g_r1514,g_r1515,g_r1516,g_r1517,g_r1518,g_r1519,g_r1520,g_r1521,g_r1522,g_r1523,g_r1524,g_r1525,g_r1526,g_r1527,g_r1528,g_r1529,g_r1530,g_r1530b,g_r1531,g_r1532,g_r1532b,g_r1533,g_r1534,g_r1535,g_r1536,g_r1537,g_r1538,g_r1539,g_r1540,g_r1541,g_r1542,g_r1543):
            pg=b.new_page(viewport={'width':1024,'height':850}); erros=[]
            pg.on('dialog',lambda d:d.accept()); pg.on('pageerror',lambda e:erros.append(str(e)[:120]))
            pg.goto(url); pg.wait_for_timeout(500)
            try:
                g(pg,erros) if g is g_integridade else g(pg)
            except Exception as e:
                grupo('%s — ABORTOU'%g.__name__,1,[('exceção',str(e).splitlines()[0][:200])])
            if erros and g is not g_integridade: RES.setdefault('erros de JavaScript',{'checks':0,'falhas':[]})['falhas'].append((g.__name__,erros[:2]))
            pg.close()
        b.close()
    srv.shutdown(); tot=0; falhas=0
    for nome,r in RES.items():
        ok=not r['falhas']; tot+=r['checks']; falhas+=len(r['falhas'])
        print('  %s %-62s %d checagens%s'%('OK' if ok else '!!',nome,r['checks'],'' if ok else '  →  %d falha(s)'%len(r['falhas'])))
        for x in r['falhas'][:6]: print('       FALHOU:',json.dumps(x,ensure_ascii=False)[:220])
    print('\n  %d checagens · %d falha(s)'%(tot,falhas))
    return falhas

def main():
    av=sys.argv[1:]; ref=None; N=300
    if '--comparar' in av:
        i=av.index('--comparar')
        if i+1>=len(av): sys.exit('Use: --comparar <index.html da versão no ar>')
        ref=av[i+1]; del av[i:i+2]
        if not os.path.exists(ref): sys.exit('Arquivo de referência não encontrado: '+ref)
    if '--n' in av:
        i=av.index('--n'); N=int(av[i+1]); del av[i:i+2]
    args=[a for a in av if not a.startswith('--')]
    alvo=args[0] if args else 'index.html'
    if not os.path.exists(alvo): sys.exit('Arquivo não encontrado: '+alvo)
    motores=[False,True] if '--ambos' in av else ([True] if '--webkit' in av else [False])
    falhas=0 if '--so-comparar' in av else sum(roda(alvo,w) for w in motores)
    if falhas: print('\n  ATENÇÃO: antes de alterar o app, confirme se a expectativa do teste não é que está errada (CONTEXTO.md).')
    difs=sum(compara(alvo,ref,w,N) for w in motores) if ref else 0
    if ref or '--ambos' in av:
        ok=not falhas and not difs; so='--so-comparar' in av
        if ok and so: print('\n  PORTÃO DE PUBLICAÇÃO: diferencial IGUAL à versão no ar · a suíte NÃO foi rodada (tire --so-comparar)')
        elif ok and '--ambos' not in av: print('\n  PORTÃO DE PUBLICAÇÃO: incompleto — rode com --ambos (Chromium e WebKit)')
        else: print('\n  PORTÃO DE PUBLICAÇÃO: %s'%('suíte OK nos dois motores%s'%(' · diferencial IGUAL à versão no ar' if ref else ' · diferencial não rodado (use --comparar)') if ok
              else ('%d falha(s) na suíte'%falhas if falhas else '')+(' · ' if falhas and difs else '')+('%d diferença(s) a conferir no diferencial'%difs if difs else '')))
        if ok and ref and not so and '--ambos' in av: print('  Pode subir. Depois, antes do primeiro paciente: checklist de 5 minutos no iPhone (README.md, "Antes de publicar").')
    sys.exit(1 if falhas else (2 if difs else 0))

if __name__=='__main__': main()
