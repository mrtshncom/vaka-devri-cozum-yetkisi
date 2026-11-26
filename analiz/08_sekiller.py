# -*- coding: utf-8 -*-
"""Sekil 1 (arastirma modeli) ve Sekil 2 (gecikme ve yetki tercillerine gore tahminler). Siyah, beyaz ve gri tonlar."""
import json, pathlib, sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
KOK = pathlib.Path(__file__).resolve().parent.parent; C = KOK/'cikti'
DIL = 'tr'
R = json.load(open(C/'sonuclar.json'))
plt.rcParams.update({'font.family': 'DejaVu Serif', 'font.size': 9})
T = dict(yol='Vaka devri yolu\n(aracılı, kurumlar arası\nyönlendirme)', gec='Devir gecikmesi\n(log[1+gün])', yet='Çözüm yetkisi eğilimi\n(şirketin önceki yıl\ntelafi oranı)',
         y='Telafi olasılığı\n(parasal veya\nparasal olmayan)', y2='İkincil sonuçlar:\nparasal telafi,\nzamanında yanıt', kont='Kontroller ve sabitler: şirket, ürün × konu, eyalet, ay, haftanın günü,\nyaşlı tüketici ve asker etiketleri',
         a='Gecikme (gün)', b='Telafi olasılığı farkı (yüzde puan)', c='Şirketin çözüm yetkisi eğilimi (tercil)', d='Doğrudan yola göre fark (yüzde puan)',
         ar='Aracılı', ku='Kurumlar arası', kat=['1', '2-3', '4-7', '8+'], ter=['Düşük', 'Orta', 'Yüksek'], pa='(a) Devir gecikmesi (karşılaştırma: 0 gün)', pb='(b) Devir yolu farkı ve yetki eğilimi')
from matplotlib.ticker import FuncFormatter
VIRGUL = FuncFormatter(lambda v, _: (f'{v:.1f}' if abs(v-round(v)) > 1e-9 else f'{v:.0f}').replace('.', ',').replace('-', '−'))
# Sekil 1
fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=300); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis('off')
def kutu(x, y, w, h, s, fc='white', lw=1.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.05', fc=fc, ec='black', lw=lw)); ax.text(x+w/2, y+h/2, s, ha='center', va='center', fontsize=8)
kutu(0.2, 3.7, 2.6, 1.3, T['yol']); kutu(0.2, 1.6, 2.6, 1.3, T['gec']); kutu(3.9, 4.6, 2.6, 1.2, T['yet'], fc='#e6e6e6')
kutu(7.2, 2.6, 2.6, 1.4, T['y'], lw=1.6); kutu(7.2, 0.7, 2.6, 1.2, T['y2'], fc='#f2f2f2')
ar = dict(arrowstyle='->', color='black', lw=1.1)
ax.annotate('', xy=(7.2, 3.5), xytext=(2.85, 4.35), arrowprops=ar); ax.text(3.25, 3.72, 'H1a, H1b (−)', fontsize=8)
ax.annotate('', xy=(7.2, 3.0), xytext=(2.85, 2.25), arrowprops=ar); ax.text(3.25, 2.55, 'H2 (−)', fontsize=8)
kes = dict(arrowstyle='->', color='black', lw=1.1, ls='--')
ax.annotate('', xy=(5.0, 3.93), xytext=(5.0, 4.6), arrowprops=kes); ax.text(3.55, 4.25, 'H3a, H3b (−)', fontsize=8)
ax.annotate('', xy=(6.2, 2.83), xytext=(6.2, 4.6), arrowprops=kes); ax.text(6.28, 3.15, 'H3c (−)', fontsize=8)
ax.annotate('', xy=(8.5, 1.9), xytext=(8.5, 2.6), arrowprops=dict(arrowstyle='-', color='gray', lw=0.8, ls=':'))
ax.text(5.0, 0.25, T['kont'], ha='center', va='center', fontsize=7, style='italic')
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
