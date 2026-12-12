#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R107 · Le téléphone en marche.

Lancer :   python3 telephone.py           (ou ▶ dans VS Code)
Options :  --texte      téléphone dessiné dans le terminal (si le navigateur ne s'ouvre pas)
           --port N     port local (8765 par défaut)
           --no-browser n'ouvre pas le navigateur
           --fichier F  fichier de l'élève (mes_fonctions.py par défaut)

Rien à installer : uniquement la bibliothèque standard de Python (3.8 ou plus). Pensé pour Linux + VS Code.
Le serveur n'écoute QUE sur 127.0.0.1 (votre propre ordinateur).
Le code de l'élève s'exécute dans un processus séparé, avec un délai maximal par appel.
"""
import json
import os
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

DELAI_APPEL = 2.0          # secondes maximum par appel d'une fonction d'élève
SIGNAL_JOUR = [80, 78, 75, 72, 70, 62, 55, 50, 45, 40, 38, 35, 30, 28, 26, 24, 22, 20, 35, 50, 65, 75, 80, 82, 85]

# Version de démonstration (brouillée)
def _dechiffrer(t):
    """La version de démonstration est stockée brouillée : elle sert à faire tourner le téléphone, pas à être lue."""
    import base64
    import zlib
    cle = b"R107-telephone"
    donnees = zlib.decompress(base64.b85decode(t))
    return bytes(b ^ cle[i % len(cle)] for i, b in enumerate(donnees)).decode("utf-8")


SOURCE_DEMO = _dechiffrer('c-pO2%X8bt8DBgI3IJEciUz<3KuWepYU?<)D%<Q(c0&PJaV0|_1OXHvkw8bW6Q9C_on%_M<6Qg?<klW~)g?}S@FBVSkmTZNXF9!ga%@f+A5tGW(@U2RIi9FKv<+|H>~i<p-|NGB$TUGHa7;y*3-Jo>Rn?GelH*(5%hIBq_|Lw=fBcJoQS#77zw1ALz(Y<}i3IQ)z7=AGo#sXycZTtLNe2npAOmdK<U_-({`Zx4ZOwL45=L(3^OA|LrfHa%607+I$rIO*{rrI{7r}8sn!{Io3zK}SR?wJ^S-6(%9`fGM#Xb?{@KU^=xMdu~es&NJM@Z3Oh+SPZs)jtuwZ@ewR_43Y|H19p_1nQ64^MaMBFa@6uNRLiB<483CW!LdKoOO2Kgo_sce*n}sG`@&;P$u*Hu9i1^k-|B0HrSb$(`H7>tRoCqXH0B(_B?=#;Kjlhi%LqY)(6K7H}i<dtGz??)tP(>{q3#vY09Au%@%XPj+TEn4GIwWY^Q)lv}f%#FWvBo$AHwQk}9ga3^PyvL>GCbLW$9uKE2m`ShtbJU)_TZWKDb<We3Y9-4V@ys>99Az)i2FmJHUvUGENLqQ`Ah(<-I*PQGvJbRxNB#h4D;OCrNxDhT)b^?PDJ#`gNQ0kw({epBUOcT<Za3ryXtEe3&VdCz$$vj|2VS3jy_&TeSU=P2W;<Pwrb9{;&*|8wIo$I1d5SyhLe;kZ%&ltmXz*7z5cSly5nCB`WIJ$FtbM!xH@TJPXtjqdpyca->dsr1JjM20e%MRy6jT7hO3AY2Jlv}g4a>oN(u2v~BMe*L0qgiL?14l1y;X&k!jP#$h8y@ar>j&<7lXh)%=WFO@mK``~I0rPU7op`_)FnHHz&l-$U(cXm4yN4Zxe-+X%&^Q?gszX@WB^>5>a6SOO^mS}hW%*5ZF67;`u*7&UJM;8t73X4aXfY{PH(Q<XGG4=2|!s6?YkM$%6#3B%pHnE4eHd>jg2XPGq02jRs3rt<l*7AD>MXyp@|X(w?dB7O|iDhtk_YIs}xv;hejuxcvApng%!FcTC5CGn?a)HciP_GQCTry5A!&ny=cpJ`M{|vWx$c`7i&zRzCH7%%OFl}<OKPZoy`MdZVeCjVgZOdCd1TF(;8C#5R_>zn^g0L?$zXmlx)y5-$VZ=e*^Lp4J-ypNW$JE2R&|mFwnOU2E5OLnttQk-v=uSkTA!vHStt+6U??oNn}y1@zj4;Q%lE4sRN&3Jbf+O4{`>m=xS~AyHr$5Mt5(b&+!b9x%`V9EJzs0H7^-4(=0f3|Jb*&J5|AVy#FxTeeL0w+&YrzYn5}D|M&~`<X?2U*hqV8b3B3OnwH($MtBbRKkiobwN8XngcJPuNv)_hEd@ew^11l<Nkfosgvtl7f0}OhkSW3og^ddpBFnfmu5QX@zzR|oe^^w0=_D6&_#EuMHm>YvUx|;Ng7I(kE2Ys@5#7m1om=q&#U;U)F@V)7Zf2Wth;$cklZLD;zY`^gHAB>6s^r$1sW?tahT>1fO^R71=p_Ku3o6;&qpngG;OeT&=LpLbZdghVYJ7dn3PlhpRd^j6AZK(9uo`a0jzC?!Al9m2F^=>SosDh(^18>bph4_ZHFw{a<_*1Rwf4vYW&l^47XjSJoRq#Ae7_faoY2FF3AG$s7rE8^ETv$p!HrcAVta(-sw6^ltm|R##ZLa-WIE;7q#6mPr@(F8$4HR9{F-eA>7|7nS7{r0_J-fT+Z~Lj@4-Y%$u3k|-2628-pTrBQp5X^S~H4l6HO3&^fWjc>n!Z2w?dxYcV;qoKKg7gBRa+9C57PEJF{G(_i6OL?W5TQI?W09<ZnS7cwy$E$4|IVo}N##goGEp$<zkFu%a_r*Ln0!2}ls%Mg1TR8Bv+ro;dusv=VYMLkdN06k+{07qN5EkGchZ8AsSbr!!zADeuEAJkRrnWE7gGJR~HVFnvJs8f4XGgVC1a;E?qF{+91&7Ji#Cbk%WP;?cPYmaJW$(8*kCpod>}PJN60HYelr{)R;WhC0hsWOt&^3TSAkDA8{X%TBvx;P`#ApKgtKP=juSv5$9Of#BuNgq34U?`6Wt7f2-!|3tka=`S2W->%TF8Lh$V@Jd};vXW>6?Icm33|_in(0e7;6Lfc$v|XHi`sXt6#j5wSb>o8+D!{#%9J!RSe&nPoE4D!1Fbh`(QKRf^xr4UTJ&f)nHqVD7z`@5~L)Z+y=lA!EQ(TNKe$oEN9}<M2;=du-7uHc2!0Rr}5YpwQcwSODjbk7Sj;CF>F}<M|-J||1y~Mlo{6YETbG4jjWUQ1X$UEA;Xc{N~#F75&ulRN9epp1yp_P)suuI>^%G#2@AB=dZp;aVK-g(<pa%PMvw+C5=Dw1YT@8s`785X>3G>9Df_KF!C{Tu#+e^3')
PROF_PAR_DEFAUT = False   # True seulement dans telephone_prof.py (version de l'enseignant)

PAGE_HTML = '<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Le téléphone en marche</title>\n<style>\n:root{\n  color-scheme: light;\n  --papier:#EDF1EF; --panneau:#FFFFFF; --encre:#0F1F27; --muted:#55666F; --filet:#C9D4D8;\n  --sarcelle:#075E72; --sarcelle-clair:#D8EDF0; --violet:#2D1E6B;\n  --ambre:#8A5A00; --ambre-fond:#FCEFD2; --ambre-vif:#E8A33D;\n  --rouge:#BE4630; --rouge-fond:#FBE4DE; --vert:#1F7A66;\n  --pleine:#1F7A66; --moyenne:#E8A33D; --faible:#BE4630; --critique:#7A1530;\n  --sans:"Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;\n  --mono:"Cascadia Mono",Consolas,"DejaVu Sans Mono",Menlo,monospace;\n}\n*{box-sizing:border-box}\nhtml,body{margin:0;background:var(--papier);color:var(--encre);font-family:var(--sans);font-size:16px}\nbody{min-height:100vh;display:flex;flex-direction:column}\nbutton,input{font:inherit;color:inherit}\n:focus-visible{outline:3px solid var(--sarcelle);outline-offset:2px}\nheader{display:flex;align-items:center;gap:16px;padding:12px 24px;border-bottom:1px solid var(--filet);background:var(--panneau)}\nh1{font-size:20px;font-weight:800;letter-spacing:-.01em;margin:0}\nh1 small{display:block;font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}\n.fichier{margin-left:auto;display:flex;align-items:center;gap:10px;font-family:var(--mono);font-size:13px;color:var(--muted)}\n.pastille-etat{width:10px;height:10px;border-radius:50%;background:var(--vert);box-shadow:0 0 0 0 rgba(31,122,102,.5)}\n.pastille-etat.maj{animation:pouls 1s ease-out}\n@keyframes pouls{0%{box-shadow:0 0 0 0 rgba(31,122,102,.6)}100%{box-shadow:0 0 0 12px rgba(31,122,102,0)}}\n#bandeau-erreur{display:none;padding:10px 24px;background:var(--rouge-fond);color:#7c2314;border-bottom:1px solid #e8b5a9;font-weight:600}\nmain{flex:1;display:grid;grid-template-columns:minmax(560px,1.12fr) minmax(440px,1fr);gap:20px;padding:20px 24px;min-height:0}\n.zone-gauche{display:flex;flex-direction:column;gap:12px;min-width:0}\n.onglets{display:flex;gap:8px}\n.onglet{border:1.5px solid var(--filet);background:var(--panneau);border-radius:999px;padding:7px 16px;font-weight:700;cursor:pointer;font-size:14px}\n.onglet[aria-selected="true"]{background:var(--encre);color:#fff;border-color:var(--encre)}\n.onglet .cadenas{margin-left:6px}\n.onglet[aria-disabled="true"]{color:var(--muted);cursor:not-allowed}\n.etiquette{font-size:11px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--muted)}\n.vue-solo{display:grid;grid-template-columns:1fr 300px;gap:20px;align-items:start}\n.vue-solo > div:first-child{order:2}\n.vue-duel{display:none}\n\n/* ------------------------------------------------ le téléphone */\n.telephone{width:300px;border-radius:38px;background:#14242C;padding:12px;box-shadow:0 14px 30px rgba(15,31,39,.22)}\n.ecran{background:#F9FBFA;border-radius:28px;overflow:hidden;min-height:560px;display:flex;flex-direction:column}\n.barre-statut{display:flex;align-items:center;justify-content:space-between;padding:12px 16px 8px;font-family:var(--mono);font-size:13px}\n.wifi{display:flex;align-items:flex-end;gap:3px;height:20px}\n.wifi i{display:block;width:5px;border-radius:1.5px;background:#CFD9DC;transition:background .25s,transform .25s}\n.wifi i:nth-child(1){height:6px}.wifi i:nth-child(2){height:10px}.wifi i:nth-child(3){height:15px}.wifi i:nth-child(4){height:20px}\n.wifi i.on{background:var(--sarcelle)}\n.connexion{font-weight:700;font-size:12px;color:var(--violet)}\n.corps{padding:8px 18px 18px;display:flex;flex-direction:column;gap:14px;flex:1}\n.batterie-zone{text-align:center}\n.pct-grand{font-family:var(--mono);font-size:40px;font-weight:700;line-height:1;margin-top:4px}\n.batterie{position:relative;width:150px;height:216px;margin:18px auto 0;border:6px solid var(--encre);border-radius:22px;background:#fff;overflow:hidden}\n.batterie::before{content:"";position:absolute;top:-16px;left:50%;width:44px;height:10px;transform:translateX(-50%);background:var(--encre);border-radius:4px 4px 0 0}\n.niveau{position:absolute;left:0;right:0;bottom:0;height:50%;background:var(--pleine);transition:height .35s cubic-bezier(.3,.7,.2,1),background .2s}\n.etat-batterie{display:inline-flex;align-items:center;gap:8px;margin-top:10px;padding:5px 14px;border-radius:999px;font-weight:800;font-size:15px;color:#fff;background:var(--pleine);transition:background .2s}\n.etat-batterie .picto{font-size:14px}\n.autonomie{font-family:var(--mono);font-size:15px;text-align:center;background:var(--sarcelle-clair);border-radius:12px;padding:9px 10px;color:#04404E}\n.autonomie b{font-size:18px}\n.actions{display:flex;gap:10px}\n.btn{flex:1;border:0;border-radius:14px;padding:13px 8px;font-weight:800;font-size:15px;cursor:pointer;transition:transform .12s,background .2s,opacity .2s}\n.btn:active{transform:scale(.97)}\n.btn-brancher{background:var(--encre);color:#fff}\n.btn-envoyer{background:var(--sarcelle);color:#fff}\n.btn-envoyer[data-peut="0"]{background:#E3E9EB;color:#7A8A92}\n.btn.tremble{animation:tremble .38s}\n@keyframes tremble{0%,100%{transform:translateX(0)}20%{transform:translateX(-7px)}40%{transform:translateX(7px)}60%{transform:translateX(-5px)}80%{transform:translateX(5px)}}\n.bulles{position:relative;height:0}\n.bulle{position:absolute;left:50%;bottom:6px;transform:translateX(-50%);background:var(--sarcelle);color:#fff;font-weight:700;padding:8px 16px;border-radius:18px 18px 18px 4px;font-size:14px;white-space:nowrap;pointer-events:none;animation:voler 1.5s ease-out forwards}\n@keyframes voler{0%{opacity:0;transform:translate(-50%,10px)}15%{opacity:1}100%{opacity:0;transform:translate(-50%,-190px)}}\n.note-bulle{min-height:20px;font-size:13px;text-align:center;color:var(--muted)}\n\n.cible-active{outline:4px solid var(--sarcelle);outline-offset:4px;border-radius:12px;transition:outline-color .2s}\n.pulse{animation:flash .9s ease-out}\n/* ------------------------------------------------ étiquettes « démo / votre fonction » */\n.src{display:inline-block;font-family:var(--mono);font-size:10.5px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;padding:2px 7px;border-radius:999px;vertical-align:middle;white-space:nowrap}\n.src.demo{background:var(--ambre-fond);color:var(--ambre);border:1px solid #E6C27A}\n.src.eleve{background:var(--sarcelle);color:#fff;border:1px solid var(--sarcelle)}\n.src.branche{animation:flash .8s ease-out}\n@keyframes flash{0%{box-shadow:0 0 0 0 rgba(7,94,114,.7)}100%{box-shadow:0 0 0 14px rgba(7,94,114,0)}}\n\n/* ------------------------------------------------ réglages et film */\n.panneau{background:var(--panneau);border:1px solid var(--filet);border-radius:16px;padding:16px 18px}\n.reglage{display:grid;grid-template-columns:1fr 54px;align-items:center;gap:4px 10px;margin-top:12px}\n.reglage label{font-weight:700;font-size:14px}\n.reglage output{font-family:var(--mono);text-align:right;font-weight:700;font-size:15px}\n.reglage input[type=range]{grid-column:1/3;width:100%;accent-color:var(--sarcelle);height:26px}\n.case{display:flex;align-items:center;gap:10px;margin-top:14px;font-weight:700;font-size:14px}\n.case input{width:20px;height:20px;accent-color:var(--sarcelle)}\n.film-tete{display:flex;align-items:center;justify-content:space-between;gap:10px}\n.btn-film{border:0;background:var(--violet);color:#fff;border-radius:999px;padding:9px 18px;font-weight:800;cursor:pointer}\n.btn-film:disabled{opacity:.6;cursor:wait}\n#graphe{width:100%;height:150px;display:block;margin-top:10px}\n.film-lecture{font-family:var(--mono);font-size:13px;color:var(--muted);min-height:20px;margin-top:6px}\n\n/* ------------------------------------------------ défi deux téléphones */\n.vue-duel .arene{display:grid;grid-template-columns:1fr 150px 1fr;gap:14px;align-items:stretch}\n.mini-tel{background:var(--panneau);border:1px solid var(--filet);border-radius:18px;padding:14px;position:relative}\n.mini-tel h3{margin:0 0 6px;font-size:16px}\n.mini-tel .batt{height:22px;border:3px solid var(--encre);border-radius:8px;overflow:hidden;background:#fff;margin:10px 0 6px}\n.mini-tel .batt > div{height:100%;background:var(--pleine);transition:width .4s,background .3s}\n.mini-tel .ligne{display:flex;align-items:center;gap:10px;font-family:var(--mono);font-size:13px;margin-top:6px}\n.notif{min-height:46px;margin-top:10px;border-radius:12px;padding:9px 12px;font-weight:700;font-size:13.5px;display:flex;align-items:center;gap:8px;background:#fff;border:1.5px dashed var(--filet);color:var(--muted)}\n.notif.recu{background:var(--sarcelle-clair);border:1.5px solid var(--sarcelle);color:#04404E;animation:arrive .5s ease-out}\n.notif.echec{background:var(--rouge-fond);border:1.5px solid #E6A99B;color:#7c2314;animation:arrive .5s ease-out}\n.notif.envoye{background:#fff;border:1.5px solid var(--sarcelle);color:#04404E}\n@keyframes arrive{0%{transform:translateY(-14px);opacity:0}100%{transform:none;opacity:1}}\n.milieu{display:flex;flex-direction:column;align-items:center;gap:10px;padding-top:50px;position:relative}\n.chemin{position:relative;display:grid;grid-template-columns:repeat(5,1fr);gap:6px;margin-top:18px;padding:34px 8px 12px;background:var(--panneau);border:1px solid var(--filet);border-radius:16px}\n.chemin::before{content:"Le chemin du message";position:absolute;top:10px;left:16px;font-size:11px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--muted)}\n.fil{position:absolute;left:10%;right:10%;top:74px;height:4px;background:var(--filet);border-radius:2px}\n.etape{position:relative;z-index:1;text-align:center;display:flex;flex-direction:column;align-items:center;gap:4px}\n.etape b{font-size:13.5px}.etape code{font-family:var(--mono);font-size:11.5px;color:var(--violet)}.etape small{font-size:12px;color:var(--muted);min-height:30px}\n.puce{width:50px;height:50px;border-radius:50%;background:#fff;border:3px solid var(--filet);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:19px;color:var(--muted);transition:border-color .25s,background .25s,color .25s}\n.puce .wifi{height:22px}\n.etape.ok .puce{border-color:var(--sarcelle);background:var(--sarcelle-clair);color:var(--sarcelle)}\n.etape.ko .puce{border-color:var(--rouge);background:var(--rouge-fond);color:var(--rouge);animation:tremble .45s}\n.etape.ok::after,.etape.ko::after{position:absolute;top:-6px;right:calc(50% - 34px);width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:13px}\n.etape.ok::after{content:"✓";background:var(--sarcelle)}.etape.ko::after{content:"✗";background:var(--rouge)}\n.paquet{position:absolute;z-index:2;top:62px;left:10%;transform:translateX(-50%);width:34px;height:28px;border-radius:6px;background:var(--sarcelle);color:#fff;display:flex;align-items:center;justify-content:center;font-size:16px;opacity:0;transition:left .55s ease-in-out,opacity .2s;box-shadow:0 2px 6px rgba(7,94,114,.4)}\n.paquet.ko{background:var(--rouge)}\n.recus{display:flex;justify-content:space-between;margin-top:8px;font-family:var(--mono);font-size:13px;font-weight:700;min-height:22px}\n.recus span{color:var(--muted);opacity:.35;transition:opacity .3s,color .3s}.recus span.on{opacity:1;color:var(--sarcelle)}\n.resultat-duel{margin-top:12px;min-height:40px}\n.pilule-res{display:inline-flex;align-items:center;gap:10px;border-radius:999px;padding:9px 18px;font-weight:800;font-size:16px;border:2px solid transparent}\n.pilule-res code{font-family:var(--mono);font-size:14px;font-weight:700}\n.pilule-res.ok{background:#E3F2EC;color:#14503F;border-color:#9CCFBB}.pilule-res.ko{background:var(--rouge-fond);color:#6e1f10;border-color:#E6A99B}.pilule-res.attention{background:var(--ambre-fond);color:var(--ambre);border-color:#E6C27A}\n.chat{margin-top:10px;height:104px;overflow:hidden;display:flex;flex-direction:column;justify-content:flex-end;gap:6px;background:#F1F5F4;border:1px solid var(--filet);border-radius:14px;padding:8px}\n.chat .vide{margin:auto;color:var(--muted);font-size:13px;text-align:center}\n.bm{max-width:88%;padding:7px 11px;border-radius:14px;font-size:14px;font-weight:700;line-height:1.25}\n.bm small{display:block;font-family:var(--mono);font-size:11.5px;font-weight:700;margin-top:3px}\n.bm.env{align-self:flex-end;background:var(--sarcelle);color:#fff;border-bottom-right-radius:4px}\n.bm.env.echec{background:#fff;color:var(--rouge);border:2px solid var(--rouge)}\n.bm.env.partiel{background:#fff;color:#04404E;border:2px solid var(--sarcelle)}\n.bm.rec{align-self:flex-start;background:#fff;border:1px solid var(--filet);border-bottom-left-radius:4px}\n.bm.nonrecu{align-self:flex-start;background:var(--rouge-fond);color:var(--rouge);border:2px dashed var(--rouge)}\n.chatwrap{position:relative;margin-top:10px}.chatwrap .chat{margin-top:0}\n.ban{position:absolute;z-index:3;left:6px;right:6px;top:6px;height:36px;border-radius:12px;background:var(--encre);color:#fff;font-weight:700;font-size:13px;display:none;align-items:center;gap:8px;padding:0 12px;box-shadow:0 4px 10px rgba(15,31,39,.3)}\n.ban.on{display:flex}\n.mini-tel{transition:box-shadow .3s}.mini-tel.anneau{box-shadow:0 0 0 4px rgba(7,94,114,.4)}.mini-tel.anneau-ko{box-shadow:0 0 0 4px rgba(190,70,48,.35)}\n.callout{position:relative;margin-top:14px;border-radius:12px;padding:11px 16px 11px 52px;font-size:14px;line-height:1.35;border:1.5px solid}\n.callout::after{content:"";position:absolute;top:-8px;left:var(--cx,10%);width:14px;height:14px;background:inherit;border-top:1.5px solid;border-left:1.5px solid;border-color:inherit;transform:translateX(-50%) rotate(45deg)}\n.callout .ic{position:absolute;left:14px;top:50%;transform:translateY(-50%);width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:16px}\n.callout b{display:block;font-size:14.5px}\n.callout .conseil{margin-top:3px;font-family:var(--mono);font-size:12.5px;font-weight:700}\n.callout.ko{background:var(--rouge-fond);border-color:#E6A99B;color:#6e1f10}.callout.ko .ic{background:var(--rouge)}\n.callout.ok{background:#E3F2EC;border-color:#9CCFBB;color:#14503F}.callout.ok .ic{background:var(--sarcelle)}\n.note-envoi{margin-top:8px;font-size:13px;font-weight:700;text-align:left;min-height:34px;padding:7px 10px;border-radius:10px}\n.note-envoi.ko{background:var(--rouge-fond);color:#6e1f10}.note-envoi.ok{background:#E3F2EC;color:#14503F}\n\n.btn-duel{border:0;background:var(--sarcelle);color:#fff;border-radius:14px;padding:12px 14px;font-weight:800;cursor:pointer;width:100%}\n\n/* ------------------------------------------------ baie de brassage */\n.baie{display:flex;flex-direction:column;gap:10px;min-width:0}\n.baie-titre{display:flex;align-items:baseline;justify-content:space-between}\n.baie-titre h2{margin:0;font-size:18px;font-weight:800}\n.carte{background:var(--panneau);border:1px solid var(--filet);border-radius:14px;overflow:hidden}\n.carte-tete{display:flex;align-items:center;gap:12px;width:100%;padding:12px 14px;border:0;background:none;cursor:pointer;text-align:left}\n.prise{width:18px;height:18px;border-radius:50%;border:3px solid var(--filet);background:#fff;flex:none;position:relative}\n.prise::after{content:"";position:absolute;inset:3px;border-radius:50%;background:var(--filet)}\n.carte[data-statut="ok"] .prise{border-color:var(--sarcelle)}\n.carte[data-statut="ok"] .prise::after{background:var(--sarcelle)}\n.carte[data-statut="partiel"] .prise{border-color:var(--ambre-vif)}\n.carte[data-statut="partiel"] .prise::after{background:var(--ambre-vif)}\n.carte-titre{font-weight:800;font-size:15px;flex:1}\n.carte-etat{font-family:var(--mono);font-size:12.5px;font-weight:700;color:var(--muted);white-space:nowrap}\n.carte[data-statut="ok"] .carte-etat{color:var(--sarcelle)}\n.carte[data-statut="partiel"] .carte-etat{color:var(--ambre)}\n.carte-corps{display:none;padding:2px 14px 14px;border-top:1px solid var(--filet)}\n.carte.ouverte .carte-corps{display:block}\n.fn{margin-top:12px}\n.fn-tete{display:flex;align-items:center;gap:8px;flex-wrap:wrap}\n.fn-sig{font-family:var(--mono);font-weight:700;font-size:14px;color:var(--violet)}\n.raison{margin-top:6px;padding:8px 10px;border-radius:10px;background:var(--rouge-fond);color:#7c2314;font-size:13.5px;font-weight:600}\ntable.tests{border-collapse:collapse;width:100%;margin-top:8px;font-family:var(--mono);font-size:12.5px}\ntable.tests th{font-family:var(--sans);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);text-align:left;padding:3px 6px;border-bottom:1px solid var(--filet)}\ntable.tests td{padding:3px 6px;border-bottom:1px dashed #E3EAEC;vertical-align:top;word-break:break-word}\ntd.ok{color:var(--vert);font-weight:800}td.ko{color:var(--rouge);font-weight:800}\n.vide{color:var(--muted);font-size:14px;padding:6px 2px}\nsvg#cables{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:5}\n.toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:var(--encre);color:#fff;padding:10px 18px;border-radius:12px;font-weight:700;font-size:14px;opacity:0;transition:opacity .25s;pointer-events:none;z-index:9}\n.toast.vis{opacity:1}\n@media (max-width:1100px){\n  main{grid-template-columns:1fr}\n  .vue-solo{grid-template-columns:1fr}\n  .vue-solo > div:first-child{order:0}\n  svg#cables{display:none}\n}\n@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}\n</style>\n</head>\n<body>\n<header>\n  <h1><small>R107 · fonctions</small>Le téléphone en marche</h1>\n  <div class="fichier"><span class="pastille-etat" id="pastille"></span><span id="fichier-txt">…</span></div>\n</header>\n<div id="bandeau-erreur" role="alert"></div>\n<main>\n  <section class="zone-gauche" aria-label="Le téléphone">\n    <div class="onglets" role="tablist">\n      <button class="onglet" role="tab" id="onglet-solo" aria-selected="true">Un téléphone</button>\n      <button class="onglet" role="tab" id="onglet-duel" aria-selected="false" aria-disabled="true">Défi : deux téléphones <span class="cadenas" id="cadenas">🔒</span></button>\n    </div>\n\n    <div class="vue-solo" id="vue-solo">\n      <div>\n        <div class="telephone">\n          <div class="ecran">\n            <div class="barre-statut">\n              <div style="display:flex;align-items:center;gap:8px"><div class="wifi" id="wifi" aria-label="Barres Wi-Fi"><i></i><i></i><i></i><i></i></div><span class="connexion" id="connexion">—</span></div>\n              <span id="heure-tel">12:00</span>\n            </div>\n            <div class="corps">\n              <div class="batterie-zone">\n                <div class="pct-grand" id="pct-txt">50 %</div><div class="batterie" aria-label="Batterie"><div class="niveau" id="niveau"></div></div>\n                <div class="etat-batterie" id="etat"><span class="picto" id="picto">●</span><span id="etat-txt">…</span></div>\n              </div>\n              <div class="autonomie" id="zone-autonomie">Autonomie<br><b id="autonomie-txt">—</b></div>\n              <div class="bulles" id="bulles"></div>\n              <div class="actions">\n                <button class="btn btn-brancher" id="btn-brancher">Brancher</button>\n                <button class="btn btn-envoyer" id="btn-envoyer" data-peut="1">Envoyer</button>\n              </div>\n              <div class="note-envoi" id="note-bulle" aria-live="polite"></div>\n            </div>\n          </div>\n        </div>\n      </div>\n\n      <div style="display:flex;flex-direction:column;gap:14px">\n        <div class="panneau">\n          <div class="etiquette">Réglages du banc d\'essai</div>\n          <div class="reglage"><label for="r-pct">Batterie</label><output id="o-pct">50 %</output><input type="range" id="r-pct" min="0" max="100" value="50"></div>\n          <div class="reglage"><label for="r-s1">Signal de la borne 1</label><output id="o-s1">80</output><input type="range" id="r-s1" min="0" max="100" value="80"></div>\n          <div class="reglage"><label for="r-s2">Signal de la borne 2</label><output id="o-s2">40</output><input type="range" id="r-s2" min="0" max="100" value="40"></div>\n          <div class="reglage"><label for="r-conso">Consommation (% par heure)</label><output id="o-conso">6</output><input type="range" id="r-conso" min="1" max="25" value="6"></div>\n          <label class="case"><input type="checkbox" id="r-charge"> Téléphone en charge</label>\n          <div style="margin-top:12px;display:flex;flex-wrap:wrap;gap:6px;font-size:12.5px;color:var(--muted)">\n            <span>Wi-Fi <span class="src demo" data-src="barres_wifi">démo</span></span>\n            <span>Connexion <span class="src demo" data-src="meilleur_point">démo</span></span>\n            <span>État <span class="src demo" data-src="etat_batterie">démo</span></span>\n            <span>Envoyer <span class="src demo" data-src="peut_envoyer">démo</span></span>\n            <span>Brancher <span class="src demo" data-src="recharger">démo</span></span>\n            <span>Autonomie <span class="src demo" data-src="autonomie">démo</span></span>\n          </div>\n        </div>\n        <div class="panneau" id="zone-film">\n          <div class="film-tete">\n            <div><div class="etiquette">Exercice 3</div><strong>Le film de la journée</strong> <span class="src demo" data-src="simuler">démo</span></div>\n            <button class="btn-film" id="btn-film">▶ Lancer le film</button>\n          </div>\n          <canvas id="graphe" width="520" height="150" aria-label="Batterie au fil de la journée"></canvas>\n          <div class="film-lecture" id="film-lecture">Départ à 100 % avec la consommation réglée ci-dessus.</div>\n        </div>\n      </div>\n    </div>\n\n    <div class="vue-duel" id="vue-duel">\n      <div class="arene">\n        <div class="mini-tel" id="tel-a">\n          <h3>Téléphone A <span class="etiquette">expéditeur</span></h3>\n          <div class="reglage"><label for="d-pa">Batterie</label><output id="o-pa">50 %</output><input type="range" id="d-pa" min="0" max="100" value="50"></div>\n          <div class="reglage"><label for="d-sa">Signal</label><output id="o-sa">80</output><input type="range" id="d-sa" min="0" max="100" value="80"></div>\n          <div class="batt"><div id="batt-a"></div></div>\n          <div class="ligne"><div class="wifi" id="wifi-a"><i></i><i></i><i></i><i></i></div><span id="txt-a"></span></div>\n          <div class="chat" id="chat-a" aria-live="polite"><div class="vide">Aucun message envoyé</div></div>\n        </div>\n        <div class="milieu">\n          <button class="btn-duel" id="btn-duel">Envoyer A → B</button>\n          <div class="etiquette">message_possible <span class="src demo" data-src="message_possible">démo</span></div>\n        </div>\n        <div class="mini-tel" id="tel-b">\n          <h3>Téléphone B <span class="etiquette">destinataire</span></h3>\n          <div class="reglage"><label for="d-pb">Batterie</label><output id="o-pb">50 %</output><input type="range" id="d-pb" min="0" max="100" value="50"></div>\n          <div class="reglage"><label for="d-sb">Signal</label><output id="o-sb">80</output><input type="range" id="d-sb" min="0" max="100" value="80"></div>\n          <div class="batt"><div id="batt-b"></div></div>\n          <div class="ligne"><div class="wifi" id="wifi-b"><i></i><i></i><i></i><i></i></div><span id="txt-b"></span></div>\n          <div class="chatwrap"><div class="ban" id="ban-b" aria-live="polite"></div>\n          <div class="chat" id="chat-b" aria-live="polite"><div class="vide">Aucun message reçu</div></div></div>\n        </div>\n      </div>\n      <div class="chemin" id="chemin" role="group" aria-label="Le chemin du message">\n        <div class="fil"></div><div class="paquet" id="paquet" aria-hidden="true">✉</div>\n        <div class="etape" id="e1"><div class="puce">A</div><b>Téléphone A</b><code>peut_envoyer</code><small>10 % de batterie et 2 barres</small></div>\n        <div class="etape" id="e2"><div class="puce"><div class="wifi" id="e2w"><i></i><i></i><i></i><i></i></div></div><b>Wi-Fi de A</b><code>barres_wifi</code><small>au moins 2 barres</small></div>\n        <div class="etape" id="e3"><div class="puce">∞</div><b>Internet</b><code>toujours</code><small>le paquet passe</small></div>\n        <div class="etape" id="e4"><div class="puce"><div class="wifi" id="e4w"><i></i><i></i><i></i><i></i></div></div><b>Wi-Fi de B</b><code>barres_wifi</code><small>au moins 2 barres</small></div>\n        <div class="etape" id="e5"><div class="puce">B</div><b>Téléphone B</b><code>batterie</code><small>plus de 0 %</small></div>\n      </div>\n      <div class="recus"><span id="recu1">✓ envoyé</span><span id="recu2">✓✓ remis</span></div>\n      <div id="raison-chemin" aria-live="polite"></div>\n      <div class="resultat-duel" id="resultat-duel" aria-live="polite"></div>\n    </div>\n  </section>\n\n  <aside class="baie" aria-label="Vos fonctions">\n    <div class="baie-titre"><h2>Baie de brassage</h2><span class="etiquette" id="resume">…</span></div>\n    <div id="cartes"></div>\n  </aside>\n</main>\n<svg id="cables" aria-hidden="true"></svg>\n<div class="toast" id="toast" role="status"></div>\n\n<script>\n"use strict";\nvar $=function(id){return document.getElementById(id)};\nvar COULEURS={"Pleine":"#1F7A66","Moyenne":"#E8A33D","Faible":"#BE4630","Critique":"#7A1530"};\nvar PICTOS={"Pleine":"●","Moyenne":"◐","Faible":"▲","Critique":"✕"};\nvar etat=null, versionVue=-1, anciensStatuts={}, enFilm=false, mode="solo", ouvertes={};\n\nfunction toast(msg){var t=$("toast");t.textContent=msg;t.classList.add("vis");clearTimeout(toast.h);toast.h=setTimeout(function(){t.classList.remove("vis")},2600)}\nfunction lire(url){return fetch(url,{cache:"no-store"}).then(function(r){return r.json()})}\nfunction noeud(tag,attrs,enfants){var n=document.createElement(tag);for(var k in (attrs||{})){if(k==="class")n.className=attrs[k];else if(k==="text")n.textContent=attrs[k];else n.setAttribute(k,attrs[k])}(enfants||[]).forEach(function(c){if(c)n.appendChild(c)});return n}\n\n/* ----------------------------------------------------------- le téléphone */\nfunction reglages(){return {pct:+$("r-pct").value,s1:+$("r-s1").value,s2:+$("r-s2").value,conso:+$("r-conso").value,charge:$("r-charge").checked?1:0}}\nfunction majSorties(){["pct","s1","s2","conso"].forEach(function(k){$("o-"+k).textContent=$("r-"+k).value+(k==="pct"?" %":"")})}\nfunction wifiBarres(el,n){var b=el.children;for(var i=0;i<4;i++){b[i].classList.toggle("on",i<(n||0))}}\nfunction afficherBatterie(pct,nom){\n  $("niveau").style.height=Math.max(pct,2)+"%";$("niveau").style.background=COULEURS[nom]||"#55666F";\n  $("pct-txt").textContent=pct+" %";var e=$("etat");e.style.background=COULEURS[nom]||"#55666F";\n  $("etat-txt").textContent=nom||"?";$("picto").textContent=PICTOS[nom]||"?";\n}\nvar calculEnCours=null;\nfunction majTelephone(){\n  if(enFilm)return;var r=reglages();majSorties();\n  var q="pct="+r.pct+"&s1="+r.s1+"&s2="+r.s2+"&conso="+r.conso+"&charge="+r.charge;\n  lire("/api/calcul?"+q).then(function(c){\n    dernierCalcul.barres=c.barres1;wifiBarres($("wifi"),c.barres1);$("connexion").textContent=c.connexion==null?"?":c.connexion;\n    afficherBatterie(r.pct,c.etat);$("autonomie-txt").textContent=c.autonomie==null?"?":c.autonomie;\n    $("btn-envoyer").dataset.peut=c.peut?"1":"0";\n    majSources(c.sources);\n  }).catch(function(){});\n}\nfunction majSources(src){if(!src)return;document.querySelectorAll("[data-src]").forEach(function(e){var s=src[e.dataset.src]||"demo";e.className="src "+s+(e.classList.contains("branche")?" branche":"");e.textContent=s==="eleve"?"votre fonction":"démo"})}\nfunction bulle(texte){var b=noeud("div",{class:"bulle",text:texte});$("bulles").appendChild(b);setTimeout(function(){b.remove()},1600)}\nvar dernierCalcul={barres:4};\n$("btn-envoyer").addEventListener("click",function(){\n  var n=$("note-bulle"),r=reglages();\n  if($("btn-envoyer").dataset.peut==="1"){bulle("Message envoyé ✓");n.className="note-envoi ok";n.textContent="✓ Envoyé : "+r.pct+" % de batterie et "+(dernierCalcul.barres||0)+" barres de Wi-Fi, c\'est suffisant."}\n  else{var b=$("btn-envoyer");b.classList.remove("tremble");void b.offsetWidth;b.classList.add("tremble");\n    n.className="note-envoi ko";\n    n.textContent=r.pct<10?"✗ Impossible : la batterie est à "+r.pct+" %, il en faut au moins 10 %.":"✗ Impossible : seulement "+(dernierCalcul.barres||0)+" barre(s) de Wi-Fi, il en faut au moins 2."}\n});\n$("btn-brancher").addEventListener("click",function(){\n  var r=reglages();lire("/api/brancher?pct="+r.pct).then(function(d){\n    if(d.pct==null){toast("recharger ne renvoie rien : il manque un return ?");return}\n    var de=r.pct,vers=d.pct,t0=performance.now();\n    (function pas(t){var k=Math.min(1,(t-t0)/600);$("r-pct").value=Math.round(de+(vers-de)*k);majSorties();if(k<1)requestAnimationFrame(pas);else majTelephone()})(t0);\n  });\n});\n["r-pct","r-s1","r-s2","r-conso","r-charge"].forEach(function(id){$(id).addEventListener("input",function(){clearTimeout(majTelephone.h);majTelephone.h=setTimeout(majTelephone,60)})});\n\n/* ----------------------------------------------------------- le film de la journée */\nfunction dessinerGraphe(donnees,jusqua){\n  var c=$("graphe"),g=c.getContext("2d"),W=c.width,H=c.height,m={g:34,d:10,h:10,b:22};\n  g.clearRect(0,0,W,H);g.font="11px "+getComputedStyle(document.body).getPropertyValue("--mono");g.fillStyle="#55666F";g.strokeStyle="#D5DEE1";g.lineWidth=1;\n  [0,50,100].forEach(function(v){var y=H-m.b-(H-m.b-m.h)*v/100;g.beginPath();g.moveTo(m.g,y);g.lineTo(W-m.d,y);g.stroke();g.fillText(v,6,y+4)});\n  [0,6,12,18,24].forEach(function(h){var x=m.g+(W-m.g-m.d)*h/24;g.fillText(h+" h",x-12,H-6)});\n  if(!donnees)return;\n  g.lineWidth=3;g.strokeStyle="#0F1F27";g.beginPath();\n  for(var i=0;i<=jusqua&&i<donnees.length;i++){var p=donnees[i],x=m.g+(W-m.g-m.d)*p.h/24,y=H-m.b-(H-m.b-m.h)*p.pct/100;if(i===0)g.moveTo(x,y);else g.lineTo(x,y)}\n  g.stroke();\n  for(var j=0;j<=jusqua&&j<donnees.length;j++){var q=donnees[j],x2=m.g+(W-m.g-m.d)*q.h/24,y2=H-m.b-(H-m.b-m.h)*q.pct/100;g.fillStyle=COULEURS[q.etat]||"#55666F";g.beginPath();g.arc(x2,y2,j===jusqua?6:3.5,0,6.3);g.fill()}\n}\n$("btn-film").addEventListener("click",function(){\n  if(enFilm)return;var r=reglages();$("btn-film").disabled=true;\n  lire("/api/jour?pct=100&conso="+r.conso).then(function(jour){\n    enFilm=true;var h=0;var panne=null;\n    var minuterie=setInterval(function(){\n      var p=jour[h];dessinerGraphe(jour,h);\n      wifiBarres($("wifi"),p.barres);afficherBatterie(p.pct,p.etat);$("heure-tel").textContent=(h<10?"0":"")+h+":00";\n      $("btn-envoyer").dataset.peut=p.peut?"1":"0";$("r-pct").value=p.pct;$("r-s1").value=p.signal;majSorties();\n      if(p.pct===0&&panne===null)panne=h;\n      $("film-lecture").textContent=(h<10?"0":"")+h+" h · batterie "+p.pct+" % · signal "+p.signal+" · "+(p.peut?"envoi possible":"envoi impossible");\n      h++;\n      if(h>=jour.length){clearInterval(minuterie);enFilm=false;$("btn-film").disabled=false;\n        $("film-lecture").textContent=panne!==null?"Panne à "+panne+" h : la batterie tombe à 0 %.":"Il reste "+jour[24].pct+" % à minuit.";\n        setTimeout(majTelephone,50)}\n    },320);\n  }).catch(function(){$("btn-film").disabled=false});\n});\n\n/* ----------------------------------------------------------- défi deux téléphones */\nfunction duelValeurs(){return {pa:+$("d-pa").value,sa:+$("d-sa").value,pb:+$("d-pb").value,sb:+$("d-sb").value}}\nfunction majDuel(){\n  var v=duelValeurs();$("o-pa").textContent=v.pa+" %";$("o-sa").textContent=v.sa;$("o-pb").textContent=v.pb+" %";$("o-sb").textContent=v.sb;\n  lire("/api/duel?pa="+v.pa+"&sa="+v.sa+"&pb="+v.pb+"&sb="+v.sb).then(function(d){\n    $("batt-a").style.width=v.pa+"%";$("batt-a").style.background=COULEURS[d.etat_a]||"#55666F";\n    $("batt-b").style.width=v.pb+"%";$("batt-b").style.background=COULEURS[d.etat_b]||"#55666F";\n    wifiBarres($("wifi-a"),d.barres_a);wifiBarres($("wifi-b"),d.barres_b);\n    $("txt-a").textContent=(d.etat_a||"?");$("txt-b").textContent=(d.etat_b||"?");\n    majSources(etat&&etat.fonctions?Object.keys(etat.fonctions).reduce(function(o,k){o[k]=etat.fonctions[k].statut;return o},{}):null);\n  });\n}\n["d-pa","d-sa","d-pb","d-sb"].forEach(function(id){$(id).addEventListener("input",function(){clearTimeout(majDuel.h);majDuel.h=setTimeout(majDuel,60)})});\nfunction attendre(ms){return new Promise(function(r){setTimeout(r,ms)})}\nfunction etapesChemin(v,d){\n  var ba=d.barres_a||0,bb=d.barres_b||0;\n  return [\n    {nom:"Téléphone A",ok:d.peut_a===true,\n     raison:v.pa<10?"La batterie de A est à "+v.pa+" % : il en faut au moins 10 %.":"A n\'a que "+ba+" barre(s) de Wi-Fi : il en faut au moins 2.",\n     conseil:v.pa<10?"→ Rechargez A : mettez sa batterie à 10 % ou plus.":"→ Montez le signal de A jusqu\'à 25 ou plus."},\n    {nom:"Wi-Fi de A",ok:ba>=2,raison:"Le Wi-Fi de A ne donne que "+ba+" barre(s) : il en faut au moins 2.",conseil:"→ Montez le signal de A jusqu\'à 25 ou plus."},\n    {nom:"Internet",ok:true,raison:"",conseil:""},\n    {nom:"Wi-Fi de B",ok:bb>=2,raison:"Le Wi-Fi de B ne donne que "+bb+" barre(s) : il en faut au moins 2.",conseil:"→ Montez le signal de B jusqu\'à 25 ou plus."},\n    {nom:"Téléphone B",ok:v.pb>0,raison:"La batterie de B est à 0 % : il faut plus de 0 %.",conseil:"→ Mettez au moins 1 % de batterie à B."}];\n}\nfunction viderChat(id,texte){$(id).innerHTML="";$(id).appendChild(noeud("div",{class:"vide",text:texte}))}\nfunction ajouterMsg(id,classe,texte,petit){\n  var c=$(id),v=c.querySelector(".vide");if(v)v.remove();\n  var m=noeud("div",{class:"bm "+classe},[document.createTextNode(texte)]);\n  if(petit){var sm=noeud("small",{text:petit});m.appendChild(sm)}\n  c.appendChild(m);while(c.children.length>2)c.removeChild(c.firstChild);return m;\n}\nfunction majBulleEnvoi(m,classe,petit){m.className="bm env"+(classe?" "+classe:"");m.querySelector("small").textContent=petit}\nfunction reinitialiserChemin(){\n  for(var k=1;k<=5;k++){$("e"+k).className="etape"}\n  var p=$("paquet");p.classList.remove("ko");p.style.transition="none";p.style.opacity="0";p.style.left="10%";void p.offsetWidth;p.style.transition="";\n  $("recu1").classList.remove("on");$("recu2").classList.remove("on");\n  $("raison-chemin").innerHTML="";$("resultat-duel").innerHTML="";\n  $("tel-a").classList.remove("anneau","anneau-ko");$("tel-b").classList.remove("anneau","anneau-ko");$("ban-b").classList.remove("on");\n}\nfunction callout(classe,titre,texte,conseil,idx){\n  var c=noeud("div",{class:"callout "+classe},[noeud("span",{class:"ic",text:classe==="ok"?"✓":"✗"}),noeud("b",{text:titre}),noeud("div",{text:texte})]);\n  if(conseil)c.appendChild(noeud("div",{class:"conseil",text:conseil}));\n  c.style.setProperty("--cx",(10+idx*20)+"%");return c;\n}\nvar envoiEnCours=false;\n$("btn-duel").addEventListener("click",function(){\n  if(envoiEnCours)return;envoiEnCours=true;\n  var v=duelValeurs();reinitialiserChemin();\n  var msgA=ajouterMsg("chat-a","env","Salut !","… envoi en cours");\n  lire("/api/duel?pa="+v.pa+"&sa="+v.sa+"&pb="+v.pb+"&sb="+v.sb).then(function(d){\n    wifiBarres($("e2w"),d.barres_a);wifiBarres($("e4w"),d.barres_b);\n    var etapes=etapesChemin(v,d),paquet=$("paquet"),stop=-1,suite=Promise.resolve();\n    etapes.forEach(function(e,i){\n      suite=suite.then(function(){\n        if(stop>=0)return;\n        paquet.style.opacity="1";paquet.style.left=(10+i*20)+"%";\n        return attendre(700).then(function(){\n          $("e"+(i+1)).classList.add(e.ok?"ok":"ko");\n          if(!e.ok){stop=i;paquet.classList.add("ko")}\n          else if(i===1){$("recu1").classList.add("on");majBulleEnvoi(msgA,"partiel","✓ envoyé")}\n          else if(i===4)$("recu2").classList.add("on");\n          return attendre(250);\n        });\n      });\n    });\n    return suite.then(function(){\n      var aKo=!(etapes[0].ok&&etapes[1].ok),bKo=!(etapes[3].ok&&etapes[4].ok);\n      var attendu=aKo&&bKo?"Échec : les deux":(aKo?"Échec : téléphone A":(bKo?"Échec : téléphone B":"Message envoyé"));\n      var zone=$("raison-chemin");\n      if(stop<0){\n        majBulleEnvoi(msgA,"","✓✓ remis");\n        ajouterMsg("chat-b","rec","Salut !","reçu à l\'instant");\n        var ban=$("ban-b");ban.textContent="✉  Nouveau message de A : « Salut ! »";ban.classList.add("on");setTimeout(function(){ban.classList.remove("on")},3000);\n        $("tel-b").classList.add("anneau");setTimeout(function(){$("tel-b").classList.remove("anneau")},1800);\n        zone.appendChild(callout("ok","Livré : le message a traversé les 5 étapes","A pouvait envoyer, Internet a laissé passer, B pouvait recevoir.","",2));\n        setTimeout(function(){paquet.style.opacity="0"},700);\n      }else{\n        var e=etapes[stop];\n        zone.appendChild(callout("ko","Bloqué : "+e.nom,e.raison+(aKo&&bKo?" B aussi aurait échoué : "+(etapes[3].ok?etapes[4].raison:etapes[3].raison):""),e.conseil,stop));\n        if(aKo){majBulleEnvoi(msgA,"echec","✗ non envoyé");$("tel-a").classList.add("anneau-ko");ajouterMsg("chat-b","nonrecu","Rien reçu","aucun paquet n\'est arrivé")}\n        else{majBulleEnvoi(msgA,"partiel","✓ envoyé, ✗ non remis");$("tel-b").classList.add("anneau-ko");ajouterMsg("chat-b","nonrecu","Message non reçu","il n\'a pas pu arriver à B")}\n      }\n      var res=d.resultat,out=$("resultat-duel"),p=noeud("span",{class:"pilule-res"});\n      if(res==null){p.className="pilule-res ko";p.textContent="message_possible ne renvoie rien : il manque un return ?"}\n      else if(res!==attendu){p.className="pilule-res attention";p.textContent="⚠ Votre fonction renvoie « "+res+" », mais le chemin donne « "+attendu+" » : comparez avec le chemin."}\n      else{p.className="pilule-res "+(res==="Message envoyé"?"ok":"ko");p.appendChild(noeud("code",{text:"message_possible"}));p.appendChild(document.createTextNode(" → "+res))}\n      out.appendChild(p);\n      envoiEnCours=false;\n    });\n  }).catch(function(){envoiEnCours=false});\n});\n\n/* ----------------------------------------------------------- onglets */\nfunction choisirMode(m){\n  if(m==="duel"&&$("onglet-duel").getAttribute("aria-disabled")==="true"){toast("Réussissez d\'abord les exercices 1, 2 et 3 pour débloquer le défi.");return}\n  mode=m;$("onglet-solo").setAttribute("aria-selected",m==="solo");$("onglet-duel").setAttribute("aria-selected",m==="duel");\n  $("vue-solo").style.display=m==="solo"?"":"none";$("vue-duel").style.display=m==="duel"?"block":"none";\n  if(m==="duel")majDuel();else majTelephone();cacherCable();\n}\n$("onglet-solo").addEventListener("click",function(){choisirMode("solo")});\n$("onglet-duel").addEventListener("click",function(){choisirMode("duel")});\n\n/* ----------------------------------------------------------- baie de brassage */\nfunction libelleCarte(c){return c.statut==="ok"?(c.total>1?"toutes ✓":"✓ votre fonction"):(c.statut==="partiel"?c.ok+" / "+c.total+" ✓":"démo")}\nfunction rendreCartes(){\n  var zone=$("cartes");zone.innerHTML="";\n  if(!etat||!etat.cartes)return;\n  var premiere=etat.cartes.findIndex(function(c){return c.statut!=="ok"});\n  etat.cartes.forEach(function(c,i){\n    if(ouvertes[c.id]===undefined)ouvertes[c.id]=(i===premiere);\n    var carte=noeud("div",{class:"carte"+(ouvertes[c.id]?" ouverte":""),"data-statut":c.statut,"data-id":c.id});\n    var tete=noeud("button",{class:"carte-tete","aria-expanded":ouvertes[c.id]?"true":"false"},[\n      noeud("span",{class:"prise",id:"prise-"+c.id}),noeud("span",{class:"carte-titre",text:c.titre}),noeud("span",{class:"carte-etat",text:libelleCarte(c)})]);\n    tete.addEventListener("click",function(){ouvertes[c.id]=!ouvertes[c.id];carte.classList.toggle("ouverte");tete.setAttribute("aria-expanded",ouvertes[c.id])});\n    tete.addEventListener("mouseenter",function(){montrerCable(c.id,0,false)});tete.addEventListener("focus",function(){montrerCable(c.id,0,false)});\n    tete.addEventListener("mouseleave",cacherCable);tete.addEventListener("blur",cacherCable);\n    var corps=noeud("div",{class:"carte-corps"});\n    c.fonctions.forEach(function(nom){\n      var f=etat.fonctions[nom];\n      var fn=noeud("div",{class:"fn"},[noeud("div",{class:"fn-tete"},[noeud("span",{class:"fn-sig",text:f.sig}),noeud("span",{class:"src "+f.statut,text:f.statut==="eleve"?"votre fonction ✓":"démo"})])]);\n      if(f.raison)fn.appendChild(noeud("div",{class:"raison",text:f.raison}));\n      var t=noeud("table",{class:"tests"},[noeud("thead",{},[noeud("tr",{},[noeud("th",{text:"Appel"}),noeud("th",{text:"Attendu"}),noeud("th",{text:"Obtenu"}),noeud("th",{text:""})])])]);\n      var tb=noeud("tbody");\n      f.tests.forEach(function(x){tb.appendChild(noeud("tr",{},[noeud("td",{text:x.appel}),noeud("td",{text:x.attendu}),noeud("td",{text:x.obtenu}),noeud("td",{class:x.ok?"ok":"ko",text:x.ok?"✓":"✗"})]))});\n      t.appendChild(tb);fn.appendChild(t);corps.appendChild(fn);\n    });\n    carte.appendChild(tete);carte.appendChild(corps);zone.appendChild(carte);\n  });\n  var tot=etat.cartes.reduce(function(a,c){return a+c.ok},0),max=etat.cartes.reduce(function(a,c){return a+c.total},0);\n  $("resume").textContent=tot+" / "+max+" fonctions réussies";\n}\n\n/* ----------------------------------------------------------- câbles : une carte se branche sur la partie du téléphone qu\'elle fait fonctionner */\nvar ANCRES={p0:"wifi",ex1:"btn-envoyer",ex2:"zone-autonomie",ex3:"zone-film",defi:"onglet-duel"};\nvar cableActif=null,cableMinuterie=null,animerCable=false;\nfunction centre(el,cote){var r=el.getBoundingClientRect();return {x:cote==="d"?r.right:(cote==="g"?r.left:r.left+r.width/2),y:r.top+r.height/2,visible:r.width>0&&r.height>0}}\nfunction montrerCable(id,duree,animer){\n  clearTimeout(cableMinuterie);cableActif=id;animerCable=!!animer;tracerCables();\n  var a=$(ANCRES[id]);if(a){a.classList.add("cible-active");if(animer){a.classList.remove("pulse");void a.offsetWidth;a.classList.add("pulse")}}\n  if(duree)cableMinuterie=setTimeout(cacherCable,duree);\n}\nfunction cacherCable(){\n  clearTimeout(cableMinuterie);cableActif=null;document.querySelectorAll(".cible-active").forEach(function(e){e.classList.remove("cible-active")});tracerCables();\n}\nfunction tracerCables(){\n  var svg=$("cables");svg.innerHTML="";if(!etat||!etat.cartes||!cableActif||window.innerWidth<=1100)return;\n  var c=etat.cartes.filter(function(x){return x.id===cableActif})[0];if(!c)return;\n  var prise=$("prise-"+c.id),ancre=$(ANCRES[c.id]);if(!prise||!ancre)return;\n  var a=centre(ancre,c.id==="p0"?"g":"d"),j=centre(prise,"g");if(!a.visible||!j.visible)return;\n  var ok=c.statut==="ok",part=c.statut==="partiel";\n  var couleur=ok?"#075E72":(part?"#E8A33D":"#7C8F97");\n  var dx=Math.max(70,Math.abs(j.x-a.x)*0.45),sens=c.id==="p0"?-1:1;\n  var d="M"+a.x+" "+a.y+" C"+(a.x+sens*dx)+" "+a.y+" "+(j.x-dx)+" "+j.y+" "+j.x+" "+j.y;\n  var NS="http://www.w3.org/2000/svg",chemin=document.createElementNS(NS,"path");\n  chemin.setAttribute("d",d);chemin.setAttribute("fill","none");chemin.setAttribute("stroke-linecap","round");\n  chemin.setAttribute("stroke",couleur);chemin.setAttribute("stroke-width",ok?5:3.5);\n  svg.appendChild(chemin);\n  if(!ok){chemin.setAttribute("stroke-dasharray",part?"3 9":"1 9")}\n  else if(animerCable){var len=chemin.getTotalLength();chemin.setAttribute("stroke-dasharray",len);chemin.setAttribute("stroke-dashoffset",len);chemin.getBoundingClientRect();chemin.style.transition="stroke-dashoffset .9s ease-out";chemin.setAttribute("stroke-dashoffset",0)}\n  [[a.x,a.y],[j.x,j.y]].forEach(function(pt){var k=document.createElementNS(NS,"circle");k.setAttribute("cx",pt[0]);k.setAttribute("cy",pt[1]);k.setAttribute("r",ok?7:5);k.setAttribute("fill",ok?couleur:"#fff");k.setAttribute("stroke",couleur);k.setAttribute("stroke-width",3);svg.appendChild(k)});\n}\nwindow.addEventListener("resize",tracerCables);\ndocument.addEventListener("scroll",tracerCables,true);\n\n/* ----------------------------------------------------------- interrogation du serveur */\nfunction actualiser(){\n  lire("/api/etat").then(function(e){\n    if(e.version===versionVue){return}\n    var premiere=versionVue===-1;versionVue=e.version;var ancien=etat;etat=e;\n    $("fichier-txt").textContent=e.fichier+" · analysé à "+e.heure;\n    var p=$("pastille");p.classList.remove("maj");void p.offsetWidth;p.classList.add("maj");\n    var bandeau=$("bandeau-erreur");\n    if(e.erreur_chargement){bandeau.style.display="block";bandeau.textContent="Dans votre fichier : "+e.erreur_chargement+"."}else bandeau.style.display="none";\n    var ongletDuel=$("onglet-duel");ongletDuel.setAttribute("aria-disabled",e.defi_debloque?"false":"true");$("cadenas").textContent=e.defi_debloque?"🔓":"🔒";\n    if(!e.defi_debloque&&mode==="duel")choisirMode("solo");\n    rendreCartes();\n    if(mode==="solo")majTelephone();else majDuel();\n    if(ancien&&e.cartes){e.cartes.forEach(function(c,i){var av=ancien.cartes&&ancien.cartes[i];if(av&&av.statut!=="ok"&&c.statut==="ok"){toast("Câble branché : "+c.titre.split(" · ")[1]+" ✓");setTimeout(function(){montrerCable(c.id,2600,true)},120)}})}\n  }).catch(function(){$("fichier-txt").textContent="serveur arrêté : relance telephone.py"});\n}\ndessinerGraphe(null,0);majSorties();actualiser();setInterval(actualiser,1000);\n</script>\n</body>\n</html>\n'

# nom -> (signature affichée, cartes, liste de tests (arguments, attendu))
ORDRE = ["barres_wifi", "meilleur_point", "etat_batterie", "peut_envoyer", "recharger", "minutes_restantes",
         "format_duree", "autonomie", "simuler", "message_possible"]
SIGNATURES = {
    "barres_wifi": "barres_wifi(signal)", "meilleur_point": "meilleur_point(s1, s2)",
    "etat_batterie": "etat_batterie(pct, en_charge)", "peut_envoyer": "peut_envoyer(pct, signal)",
    "recharger": "recharger(pct, gain=10)", "minutes_restantes": "minutes_restantes(pct, conso)",
    "format_duree": "format_duree(minutes)", "autonomie": "autonomie(pct, conso)",
    "simuler": "simuler(pct, conso, heures)",
    "message_possible": "message_possible(pct_a, signal_a, pct_b, signal_b)",
}
CARTES = [
    ("p0", "Partie 0 · vos fonctions de la séance", ["barres_wifi", "meilleur_point", "etat_batterie"]),
    ("ex1", "Exercice 1 · envoyer un message", ["peut_envoyer"]),
    ("ex2", "Exercice 2 · l'autonomie", ["recharger", "minutes_restantes", "format_duree", "autonomie"]),
    ("ex3", "Exercice 3 · le film de la journée", ["simuler"]),
    ("defi", "Défi · deux téléphones", ["message_possible"]),
]
TESTS = {
    "barres_wifi": [((80,), 4), ((50,), 3), ((24,), 1), ((75,), 4), ((74,), 3), ((25,), 2), ((0,), 1), ((100,), 4)],
    "meilleur_point": [((80, 40), "Borne 1"), ((30, 90), "Borne 2"), ((60, 60), "Égalité")],
    "etat_batterie": [((80, "non"), "Pleine"), ((60, "non"), "Pleine"), ((59, "non"), "Moyenne"),
                      ((20, "non"), "Moyenne"), ((19, "oui"), "Faible"), ((19, "non"), "Critique"),
                      ((0, "non"), "Critique")],
    "peut_envoyer": [((50, 80), True), ((9, 80), False), ((50, 20), False), ((10, 25), True), ((10, 24), False)],
    "recharger": [((85, 30), 100), ((40, 30), 70), ((50,), 60), ((95,), 100)],
    "minutes_restantes": [((35, 12), 175), ((100, 25), 240), ((0, 10), 0), ((50, 20), 150)],
    "format_duree": [((175,), "2 h 55 min"), ((59,), "0 h 59 min"), ((240,), "4 h 0 min"), ((60,), "1 h 0 min")],
    "autonomie": [((100, 25), "4 h 0 min"), ((35, 12), "2 h 55 min"), ((10, 20), "0 h 30 min")],
    "simuler": [((100, 10, 3), 70), ((20, 15, 3), 0), ((50, 0, 5), 50), ((100, 10, 0), 100), ((100, 10, 10), 0)],
    "message_possible": [((50, 80, 50, 80), "Message envoyé"), ((5, 80, 50, 80), "Échec : téléphone A"),
                         ((50, 80, 50, 20), "Échec : téléphone B"), ((5, 80, 0, 20), "Échec : les deux"),
                         ((50, 80, 0, 80), "Échec : téléphone B")],
}


# =============================================================================== processus « travailleur »
def travailleur(chemin):
    """Charge le code de l'élève et répond aux appels (une ligne JSON par commande, sur stdin/stdout)."""
    import builtins
    import io
    try:
        import signal
        signal.signal(signal.SIGINT, signal.SIG_IGN)   # Ctrl+C dans le terminal : seul le serveur s'arrête
    except Exception:   # noqa
        pass
    canal = sys.stdout
    sys.stdout = sys.stderr            # les print de l'élève ne doivent pas abîmer le canal
    sys.stdin = io.StringIO("")

    def pas_de_input(*a, **k):
        raise EOFError("input() n'est pas disponible ici : une fonction ne lit pas le clavier")
    builtins.input = pas_de_input

    demo = {"__name__": "demo"}
    exec(compile(SOURCE_DEMO, "<solutions>", "exec"), demo)
    ns = {"__name__": "eleve"}
    originaux = {}
    erreur_chargement = None
    try:
        if chemin == "@demo":
            code = SOURCE_DEMO
        else:
            with open(chemin, "r", encoding="utf-8") as f:
                code = f.read()
        exec(compile(code, os.path.basename(chemin), "exec"), ns)
    except SyntaxError as e:
        erreur_chargement = "erreur de syntaxe ligne %s : %s" % (e.lineno, e.msg)
        ns = {"__name__": "eleve"}
    except BaseException as e:   # noqa
        erreur_chargement = "erreur au chargement : %s : %s" % (type(e).__name__, e)
        ns = {"__name__": "eleve"}
    for nom in ORDRE:
        if callable(ns.get(nom)):
            originaux[nom] = ns[nom]

    def repondre(obj):
        canal.write(json.dumps(obj) + "\n")   # ASCII pur : pas de souci d'encodage sous Windows
        canal.flush()

    repondre({"pret": True, "erreur_chargement": erreur_chargement,
              "definies": [n for n in ORDRE if n in originaux]})
    for ligne in sys.__stdin__:
        try:
            cmd = json.loads(ligne)
        except ValueError:
            continue
        if cmd["cmd"] == "override":
            for nom, f in originaux.items():
                ns[nom] = f
            for nom in cmd["noms"]:
                if nom in demo:
                    ns[nom] = demo[nom]
            repondre({"ok": True})
        elif cmd["cmd"] in ("call", "test"):
            f = ns.get(cmd["fn"])
            if not callable(f):
                repondre({"ok": False, "err": "NameError", "msg": "la fonction %s n'existe pas : vérifiez son nom" % cmd["fn"]})
                continue
            try:
                v = f(*cmd["args"])
            except BaseException as e:   # noqa
                repondre({"ok": False, "err": type(e).__name__, "msg": str(e)})
                continue
            rep = {"ok": True, "type": type(v).__name__, "repr": repr(v)}
            if v is None or isinstance(v, (bool, int, float, str)):
                rep["value"] = v
            if cmd["cmd"] == "test":
                att = cmd["attendu"]
                rep["same"] = (type(v) is type(att)) and v == att
            repondre(rep)


# =============================================================================== le banc d'essai (serveur)
class Travailleur:
    """Un processus Python séparé qui exécute le code de l'élève."""

    def __init__(self, chemin):
        self.chemin = chemin
        self.proc = None
        self.erreur_chargement = None
        self.definies = []

    def demarrer(self):
        self.arreter()
        self.proc = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--travailleur", self.chemin],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                     universal_newlines=True, encoding="utf-8", bufsize=1)
        premiere = self._lire(10.0)
        if not premiere or not premiere.get("pret"):
            self.erreur_chargement = "le processus de calcul n'a pas démarré"
            self.definies = []
            return
        self.erreur_chargement = premiere.get("erreur_chargement")
        self.definies = premiere.get("definies", [])

    def arreter(self):
        p, self.proc = self.proc, None
        if p is not None:
            try:
                p.kill()
                p.wait(timeout=2)
            except Exception:   # noqa
                pass

    def _lire(self, delai):
        resultat = []

        def lire():
            try:
                resultat.append(self.proc.stdout.readline())
            except Exception:   # noqa
                resultat.append("")
        t = threading.Thread(target=lire, daemon=True)
        t.start()
        t.join(delai)
        if t.is_alive() or not resultat or not resultat[0]:
            return None
        try:
            return json.loads(resultat[0])
        except ValueError:
            return None

    def envoyer(self, cmd, delai=DELAI_APPEL):
        """Renvoie la réponse, ou {'ok': False, 'err': 'Timeout', ...} (et redémarre) si l'appel est trop long."""
        if self.proc is None or self.proc.poll() is not None:
            self.demarrer()
        try:
            self.proc.stdin.write(json.dumps(cmd) + "\n")
            self.proc.stdin.flush()
        except (OSError, ValueError):
            return {"ok": False, "err": "Erreur", "msg": "le processus de calcul s'est arrêté"}
        rep = self._lire(delai)
        if rep is None:
            self.demarrer()
            return {"ok": False, "err": "Timeout", "msg": "trop long (boucle infinie ?)"}
        return rep


def cible(args):
    return ", ".join(repr(a) for a in args)


class Banc:
    def __init__(self, chemin, prof=False):
        self.prof = prof
        self.arret = False
        self.chemin = "@demo" if prof else chemin
        self.nom_fichier = "solutions (mode professeur)" if prof else os.path.basename(chemin)
        self.verrou = threading.RLock()
        self.travailleur = Travailleur(self.chemin)
        self.version = 0
        self.etat = {}
        self.mtime = None
        self.echec = set()
        self.analyser()

    def _mtime(self):
        if self.prof:
            return 0
        try:
            return os.path.getmtime(self.chemin)
        except OSError:
            return None

    def surveiller(self):
        while not self.arret:
            time.sleep(0.6)
            try:
                m = self._mtime()
                if m != self.mtime:
                    self.analyser()
            except Exception:   # noqa
                pass

    # ------------------------------------------------------------------ analyse
    def analyser(self):
        with self.verrou:
            self.mtime = self._mtime()
            if not self.prof and self.mtime is None:
                self.etat = {"fichier": self.nom_fichier, "heure": time.strftime("%H:%M:%S"),
                             "erreur_chargement": "fichier introuvable : placez mes_fonctions.py à côté de telephone.py",
                             "fonctions": {}, "cartes": []}
                self.echec = set(ORDRE)
                self.version += 1
                return
            self.travailleur.chemin = self.chemin
            self.travailleur.demarrer()
            definies = set(self.travailleur.definies)
            echec = []
            fonctions = {}
            for nom in ORDRE:
                self.travailleur.envoyer({"cmd": "override", "noms": list(echec)})
                tests, tout_ok, raison = [], True, None
                if nom not in definies:
                    tout_ok, raison = False, "la fonction %s n'est pas définie (ou son nom est incorrect)" % nom
                else:
                    for args, att in TESTS[nom]:
                        appel = "%s(%s)" % (nom, cible(args))
                        rep = self.travailleur.envoyer({"cmd": "test", "fn": nom, "args": list(args), "attendu": att})
                        t = {"appel": appel, "attendu": repr(att)}
                        if not rep.get("ok"):
                            t.update({"ok": False, "obtenu": "erreur : %s" % (rep.get("msg") or rep.get("err"))})
                            if tout_ok:
                                raison = self._raison_erreur(nom, rep)
                            tout_ok = False
                        else:
                            t["obtenu"] = rep.get("repr")
                            t["ok"] = bool(rep.get("same"))
                            if not t["ok"] and tout_ok:
                                raison = self._raison_valeur(nom, rep, att, appel)
                            tout_ok = tout_ok and t["ok"]
                        tests.append(t)
                        if rep.get("err") == "Timeout":
                            break
                if not tout_ok:
                    echec.append(nom)
                fonctions[nom] = {"sig": SIGNATURES[nom], "statut": "eleve" if tout_ok else "demo",
                                  "tests": tests, "raison": raison, "definie": nom in definies}
            self.travailleur.envoyer({"cmd": "override", "noms": list(echec)})
            self.echec = set(echec)
            cartes = []
            for cid, titre, noms in CARTES:
                n_ok = sum(1 for n in noms if fonctions[n]["statut"] == "eleve")
                cartes.append({"id": cid, "titre": titre, "fonctions": noms, "ok": n_ok, "total": len(noms),
                               "statut": "ok" if n_ok == len(noms) else ("partiel" if n_ok else "demo")})
            self.etat = {"fichier": self.nom_fichier, "heure": time.strftime("%H:%M:%S"),
                         "erreur_chargement": self.travailleur.erreur_chargement, "fonctions": fonctions,
                         "cartes": cartes, "prof": self.prof,
                         "defi_debloque": self.prof or all(c["statut"] == "ok" for c in cartes[1:4])}
            self.version += 1

    @staticmethod
    def _raison_erreur(nom, rep):
        err, msg = rep.get("err"), rep.get("msg") or ""
        if err == "Timeout":
            return "trop long : une boucle ne s'arrête jamais ?"
        if err == "NameError":
            return "un nom n'existe pas : %s" % msg
        if err == "TypeError" and ("argument" in msg or "positional" in msg):
            return "nombre d'arguments incorrect : la fonction doit s'appeler %s" % SIGNATURES[nom]
        if err == "ZeroDivisionError":
            return "division par zéro"
        return "%s : %s" % (err, msg)

    @staticmethod
    def _raison_valeur(nom, rep, att, appel):
        if rep.get("type") == "NoneType":
            return "votre fonction renvoie None : il manque un « return » ? (print affiche, return renvoie). Si elle contient encore « pass », remplacez-le par votre code."
        if rep.get("type") != type(att).__name__:
            return "mauvais type : attendu %s, obtenu %s (%s)" % (type(att).__name__, rep.get("type"), rep.get("repr"))
        return "%s devrait renvoyer %r, mais renvoie %s" % (appel, att, rep.get("repr"))

    # ------------------------------------------------------------------ calculs de l'interface
    def appel(self, fn, *args):
        with self.verrou:
            rep = self.travailleur.envoyer({"cmd": "call", "fn": fn, "args": list(args)})
        return rep.get("value") if rep.get("ok") else None

    def source(self, fn):
        return "eleve" if self.etat.get("fonctions", {}).get(fn, {}).get("statut") == "eleve" else "demo"

    def calcul(self, p):
        pct, s1, s2, conso = p["pct"], p["s1"], p["s2"], p["conso"]
        charge = "oui" if p["charge"] else "non"
        return {"barres1": self.appel("barres_wifi", s1), "barres2": self.appel("barres_wifi", s2),
                "connexion": self.appel("meilleur_point", s1, s2), "etat": self.appel("etat_batterie", pct, charge),
                "peut": self.appel("peut_envoyer", pct, s1),
                "autonomie": self.appel("autonomie", pct, conso) if conso > 0 and pct > 0 else "0 h 0 min",
                "sources": {n: self.source(n) for n in ORDRE}}

    def jour(self, pct, conso):
        sortie = []
        for h in range(25):
            p = self.appel("simuler", pct, conso, h)
            if p is None:
                p = 0
            sg = SIGNAL_JOUR[h]
            sortie.append({"h": h, "pct": p, "signal": sg, "etat": self.appel("etat_batterie", p, "non"),
                           "barres": self.appel("barres_wifi", sg), "peut": self.appel("peut_envoyer", p, sg)})
        return sortie

    def duel(self, pa, sa, pb, sb):
        return {"resultat": self.appel("message_possible", pa, sa, pb, sb), "peut_a": self.appel("peut_envoyer", pa, sa),
                "barres_a": self.appel("barres_wifi", sa), "barres_b": self.appel("barres_wifi", sb),
                "etat_a": self.appel("etat_batterie", pa, "non"), "etat_b": self.appel("etat_batterie", pb, "non")}

    def brancher(self, pct):
        return self.appel("recharger", pct)


# =============================================================================== HTTP
def fabrique(banc):
    class Gestionnaire(BaseHTTPRequestHandler):
        timeout = 15

        def log_message(self, *a):
            pass

        def _json(self, obj):
            data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            url = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(url.query).items()}

            def entier(nom, defaut):
                try:
                    return int(float(q.get(nom, defaut)))
                except ValueError:
                    return defaut
            try:
                if url.path in ("/", "/index.html"):
                    data = PAGE_HTML.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                elif url.path == "/api/etat":
                    self._json({"version": banc.version, **banc.etat})
                elif url.path == "/api/calcul":
                    self._json(banc.calcul({"pct": entier("pct", 50), "s1": entier("s1", 80), "s2": entier("s2", 40),
                                            "conso": entier("conso", 6), "charge": q.get("charge") == "1"}))
                elif url.path == "/api/jour":
                    self._json(banc.jour(entier("pct", 100), entier("conso", 6)))
                elif url.path == "/api/duel":
                    self._json(banc.duel(entier("pa", 50), entier("sa", 80), entier("pb", 50), entier("sb", 80)))
                elif url.path == "/api/brancher":
                    self._json({"pct": banc.brancher(entier("pct", 50))})
                else:
                    self.send_error(404)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError):
                pass   # le navigateur a fermé la page pendant la réponse : sans importance
            except Exception as e:   # noqa
                try:
                    self.send_error(500)
                except Exception:   # noqa
                    pass
                print("Erreur interne (%s : %s)" % (type(e).__name__, e))
    return Gestionnaire


class Serveur(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        exc = sys.exc_info()[1]
        if isinstance(exc, (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError)):
            return   # connexion coupée par le navigateur : on ne montre pas de trace
        super().handle_error(request, client_address)


# =============================================================================== mode texte
def dessiner_texte(banc):
    c = banc.calcul({"pct": 62, "s1": 80, "s2": 40, "conso": 6, "charge": False})
    b = c["barres1"] or 0
    barres = "".join("▂▄▆█"[i] if i < b else "·" for i in range(4))
    etat = c["etat"] or "?"
    remplis = int(round(62 / 10))
    batterie = "[" + "█" * remplis + " " * (10 - remplis) + "] 62 %"
    def ligne(texte):
        return "│ " + texte.ljust(26) + " │"
    lignes = ["┌" + "─" * 28 + "┐",
              ligne("Wi-Fi %s  %s" % (barres, c["connexion"] or "?")),
              ligne("Batterie %s" % batterie),
              ligne("État : %s" % etat),
              ligne("Autonomie : %s" % (c["autonomie"] or "?")),
              ligne("Envoyer : %s" % ("possible" if c["peut"] else "impossible")),
              "└" + "─" * 28 + "┘"]
    return "\n".join(lignes)


def mode_texte(banc):
    precedente = None
    print("Mode texte : Ctrl+C pour arrêter. Modifiez et enregistrez votre fichier : l'écran se met à jour.\n")
    try:
        while True:
            if banc.version != precedente:
                precedente = banc.version
                print("\n== %s (%s)" % (banc.etat.get("fichier"), banc.etat.get("heure")))
                if banc.etat.get("erreur_chargement"):
                    print("!! %s" % banc.etat["erreur_chargement"])
                for cid, titre, noms in CARTES:
                    print(titre)
                    for n in noms:
                        f = banc.etat["fonctions"][n]
                        marque = "✓ votre fonction" if f["statut"] == "eleve" else "· démo"
                        print("   %-34s %s%s" % (f["sig"], marque, ("   -> " + f["raison"]) if f["raison"] else ""))
                print()
                print(dessiner_texte(banc))
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nÀ bientôt !")


# =============================================================================== programme principal
def principal(argv):
    if "--travailleur" in argv:
        travailleur(argv[argv.index("--travailleur") + 1])
        return 0
    ici = os.path.dirname(os.path.abspath(__file__))
    fichier = os.path.join(ici, "mes_fonctions.py")
    port = 8765
    if "--fichier" in argv:
        fichier = os.path.abspath(argv[argv.index("--fichier") + 1])
    if "--port" in argv:
        port = int(argv[argv.index("--port") + 1])
    prof = PROF_PAR_DEFAUT
    banc = Banc(fichier, prof=prof)
    threading.Thread(target=banc.surveiller, daemon=True).start()
    if "--texte" in argv:
        mode_texte(banc)
        banc.travailleur.arreter()
        return 0
    try:
        serveur = Serveur(("127.0.0.1", port), fabrique(banc))
    except OSError:
        print("Le port %d est déjà utilisé : lancez  python3 telephone.py --port %d" % (port, port + 1))
        return 1
    adresse = "http://127.0.0.1:%d" % port
    print("Le téléphone tourne sur %s" % adresse)
    print("Fichier surveillé : %s" % banc.nom_fichier)
    print("Ctrl+C pour arrêter.")
    if "--no-browser" not in argv:
        try:
            threading.Timer(0.6, lambda: webbrowser.open(adresse)).start()
        except Exception:   # noqa
            pass
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nÀ bientôt !")
    finally:
        banc.arret = True
        banc.travailleur.arreter()
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
