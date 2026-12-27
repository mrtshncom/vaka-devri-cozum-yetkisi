# -*- coding: utf-8 -*-
"""Sekil 1 (arastirma modeli) ve Sekil 2 (gecikme ve yetki tercillerine gore tahminler). Siyah, beyaz ve gri tonlar."""
import json, pathlib, sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.lines import Line2D
KOK = pathlib.Path(__file__).resolve().parent.parent; C = KOK/'cikti'
DIL = 'tr'
R = json.load(open(C/'sonuclar.json'))
plt.rcParams.update({'font.family': 'DejaVu Serif', 'font.size': 9})
T = dict(yol='Başvuru yolu\n(aracılı kanal, kurumlar\narası yönlendirme)', gec='Devir gecikmesi\n(log[1 + gün])', yet='Kurumsal telafi eğilimi\n(şirketin önceki yıl\ntelafi oranı)',
         arac='Araç değişkenler: federal\ntatil yakınlığı, kurum kuyruğu', y='Telafi olasılığı\n(parasal veya\nparasal olmayan)', y2='İkincil sonuçlar (özdeş\nyordayıcılar): parasal,\nparasal olmayan telafi,\nzamanında yanıt',
         kont='Kontroller ve sabitler (M1, M2, M2k ve M3): şirket-yıl, ürün-konu, eyalet, ay, haftanın günü, yaşlı tüketici ve asker etiketleri',
         a='Gecikme (gün)', b='Telafi olasılığı farkı (yüzde puan)', c='Kurumsal telafi eğilimi (tercil)', d='Doğrudan yola göre fark (yüzde puan)',
         l1='Ana bağ (H1, H2) ve aracılık', l2='Düzenleyici bağ (H3) ve araç değişken', l3='İkincil sonuçlara giden bağ',
         ar='Aracılı', ku='Kurumlar arası', kat=['1', '2-3', '4-7', '8+'], ter=['Düşük', 'Orta', 'Yüksek'], pa='(a) Devir gecikmesi (karşılaştırma: 0 gün)', pb='(b) Başvuru yolu farkı ve telafi eğilimi')
from matplotlib.ticker import FuncFormatter
VIRGUL = FuncFormatter(lambda v, _: (f'{v:.1f}' if abs(v-round(v)) > 1e-9 else f'{v:.0f}').replace('.', ',').replace('-', '−'))
# Sekil 1
fig, ax = plt.subplots(figsize=(7.2, 3.9), dpi=300); ax.set_xlim(0, 10); ax.set_ylim(0, 6.4); ax.axis('off')
def kutu(x, y, w, h, s, fc='white', lw=1.0, ls='-'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.05', fc=fc, ec='black', lw=lw, ls=ls)); ax.text(x+w/2, y+h/2, s, ha='center', va='center', fontsize=7.6)
kutu(0.15, 4.0, 2.5, 1.25, T['yol']); kutu(0.15, 1.75, 2.5, 1.0, T['gec']); kutu(0.15, 0.45, 2.5, 0.85, T['arac'], fc='#f2f2f2', ls='--')
kutu(3.8, 5.0, 2.6, 1.15, T['yet'], fc='#e6e6e6')
kutu(7.25, 2.85, 2.6, 1.35, T['y'], lw=1.6); kutu(7.25, 0.55, 2.6, 1.6, T['y2'], fc='#f2f2f2')
ar = dict(arrowstyle='->', color='black', lw=1.1)
ax.annotate('', xy=(7.25, 3.75), xytext=(2.7, 4.6), arrowprops=ar); ax.text(3.3, 4.05, 'H1a, H1b (−)', fontsize=7.6)
ax.annotate('', xy=(7.25, 3.2), xytext=(2.7, 2.25), arrowprops=ar); ax.text(3.3, 2.72, 'H2 (−)', fontsize=7.6)
ax.annotate('', xy=(1.4, 2.8), xytext=(1.4, 3.95), arrowprops=dict(arrowstyle='->', color='black', lw=0.9)); ax.text(1.5, 3.3, 'aracılık', fontsize=7)
KES = (0, (3.2, 2.2))   # kisa oklarda da ayirt edilen kesikli cizgi
ax.annotate('', xy=(1.4, 1.75), xytext=(1.4, 1.35), arrowprops=dict(arrowstyle='->', color='black', lw=0.9, ls=KES)); ax.text(1.5, 1.5, 'AS2', fontsize=7)
kes = dict(arrowstyle='->', color='black', lw=1.1, ls=KES)
ax.annotate('', xy=(5.0, 4.2), xytext=(5.0, 5.0), arrowprops=kes); ax.text(3.5, 4.62, 'H3a, H3b (−)', fontsize=7.6)
ax.annotate('', xy=(6.3, 2.95), xytext=(6.3, 5.0), arrowprops=kes); ax.text(6.38, 3.3, 'H3c (−)', fontsize=7.6)
nok = dict(arrowstyle='->', color='gray', lw=0.8, ls=':')   # ikincil sonuclar iki yordayicidan da beslenir
ax.annotate('', xy=(7.25, 1.6), xytext=(2.7, 4.2), arrowprops=nok); ax.annotate('', xy=(7.25, 1.15), xytext=(2.7, 2.0), arrowprops=nok)
ax.legend(handles=[Line2D([], [], color='black', lw=1.1, ls='-', label=T['l1']), Line2D([], [], color='black', lw=1.1, ls=KES, label=T['l2']),
                   Line2D([], [], color='gray', lw=0.8, ls=':', label=T['l3'])],
          loc='upper right', bbox_to_anchor=(1.0, 1.0), fontsize=6.6, frameon=False, handlelength=2.6, borderaxespad=0.2)
ax.text(5.0, 0.12, T['kont'], ha='center', va='center', fontsize=6.6, style='italic')
plt.tight_layout(); plt.savefig(C/f'sekil1_model_{DIL}.png', dpi=300, facecolor='white'); plt.close()
# Sekil 2
M = R['modeller']; fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), dpi=300)
ks = ['g1', 'g2_3', 'g4_7', 'g8p']; b = [M['M2k'][k]['b']*100 for k in ks]; lo = [M['M2k'][k]['ci'][0]*100 for k in ks]; hi = [M['M2k'][k]['ci'][1]*100 for k in ks]
x = range(4); axs[0].errorbar(x, b, yerr=[[bb-l for bb, l in zip(b, lo)], [h-bb for bb, h in zip(b, hi)]], fmt='o', color='black', capsize=3, ms=4)
axs[0].axhline(0, color='gray', lw=0.8, ls='--'); axs[0].set_xticks(list(x)); axs[0].set_xticklabels(T['kat']); axs[0].set_xlabel(T['a']); axs[0].set_ylabel(T['b']); axs[0].set_title(T['pa'], fontsize=8.5)
terc = ['Düşük', 'Orta', 'Yüksek']
for j, (v, mk, fc, lab) in enumerate([('aracili', 'o', 'black', T['ar']), ('kurumlar', 's', 'white', T['ku'])]):
    bb = [M['terc'][t][v]['b']*100 for t in terc]; l = [M['terc'][t][v]['ci'][0]*100 for t in terc]; h = [M['terc'][t][v]['ci'][1]*100 for t in terc]
    xx = [i+(-0.1 if j == 0 else 0.1) for i in range(3)]
    axs[1].errorbar(xx, bb, yerr=[[a-c for a, c in zip(bb, l)], [c-a for a, c in zip(bb, h)]], fmt=mk, mfc=fc, mec='black', color='black', capsize=3, ms=4, label=lab)
axs[1].axhline(0, color='gray', lw=0.8, ls='--'); axs[1].set_xticks(range(3)); axs[1].set_xticklabels(T['ter']); axs[1].set_xlabel(T['c']); axs[1].set_ylabel(T['d']); axs[1].legend(frameon=False, fontsize=7.5); axs[1].set_title(T['pb'], fontsize=8.5)
for a in axs: a.spines[['top', 'right']].set_visible(False); a.yaxis.set_major_formatter(VIRGUL)
plt.tight_layout(); plt.savefig(C/f'sekil2_tahmin_{DIL}.png', dpi=300, facecolor='white'); plt.close(); print('ok')
