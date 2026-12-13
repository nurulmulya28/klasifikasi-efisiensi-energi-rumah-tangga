"""Antarmuka Gradio: Sistem Cerdas Klasifikasi Efisiensi Energi Rumah Tangga.
Alur: input pengguna -> model ML (probabilitas kelas) -> forward chaining + Certainty Factor -> rekomendasi.
Berkas yang dibutuhkan di folder yang sama: model_hgb.pkl, model_ebm.pkl, rules.json
(semuanya dihasilkan oleh notebook ProjekUAS_Efisiensi_Energi.ipynb, Sel 7 dan Sel 9).
"""
import json
import os

import gradio as gr
import joblib
import numpy as np
import pandas as pd

# ---------- Muat model dan basis aturan ----------
with open('rules.json', encoding='utf-8') as f:
    KB = json.load(f)
RULES, AMBANG, TEKS, FITUR = KB['rules'], KB['ambang'], KB['teks_rekomendasi'], KB['fitur']
LABEL = {int(k): v for k, v in KB['label_map'].items()}

MODEL_FILE = {
    'Explainable Boosting Machine': 'model_ebm.pkl',
    'HistGradientBoosting': 'model_hgb.pkl',
}
MODELS = {nama: joblib.load(berkas) for nama, berkas in MODEL_FILE.items() if os.path.exists(berkas)}
assert MODELS, 'Tidak ada berkas model (.pkl) di folder ini.'


# ---------- Mesin inferensi: forward chaining + certainty factor (sama dengan notebook Sel 8A) ----------
def gabung_cf(cf1, cf2):
    return cf1 + cf2 * (1 - cf1)


def nilai_syarat(syarat, wm, x):
    if syarat[0] == 'FAKTA':
        return wm.get(syarat[1], 0.0)
    nama, op, batas = syarat
    v = x[nama]
    benar = {'>=': v >= batas, '>': v > batas, '<=': v <= batas, '<': v < batas, '==': v == batas}[op]
    return 1.0 if benar else 0.0


def forward_chaining(x, kelas_pred, prob_pred):
    wm = {'Pred_' + kelas_pred: float(prob_pred)}      # prediksi model menjadi fakta berCF
    sudah, jejak = set(), []
    berubah = True
    while berubah:
        berubah = False
        for r in RULES:
            if r['id'] in sudah:
                continue
            cfs = [nilai_syarat(s, wm, x) for s in r['if']]
            if min(cfs) >= AMBANG:
                cf_baru = r['cf'] * min(cfs)
                lama = wm.get(r['then'])
                wm[r['then']] = cf_baru if lama is None else gabung_cf(lama, cf_baru)
                sudah.add(r['id'])
                jejak.append({'Aturan': r['id'], 'Siklus': 1 if r['tipe'] == 'FA' else 2, 'Keterangan': r['ket'],
                              'CF syarat': round(min(cfs), 2), 'CF pakar': r['cf'], 'CF aturan': round(cf_baru, 2)})
                berubah = True
    rekomendasi = sorted([(f, c) for f, c in wm.items() if f.startswith('Rek_')], key=lambda t: -t[1])
    return rekomendasi, jejak


# ---------- Fungsi yang dipanggil antarmuka ----------
def diagnosis(nama_model, suhu, kelembapan, luas, penghuni, terbarukan, hvac, lampu, jam, akhir_pekan):
    x = {'Temperature': float(suhu), 'Humidity': float(kelembapan), 'SquareFootage': float(luas),
         'Occupancy': int(penghuni), 'RenewableEnergy': float(terbarukan), 'HVAC': int(hvac),
         'Lighting': int(lampu), 'Hour': int(jam), 'IsWeekend': int(akhir_pekan)}
    model = MODELS[nama_model]
    prob = model.predict_proba(pd.DataFrame([x])[FITUR])[0]
    urut = [LABEL[int(c)] for c in model.classes_]
    kelas = urut[int(np.argmax(prob))]
    rekomendasi, jejak = forward_chaining(x, kelas, float(np.max(prob)))

    probabilitas = {k: float(p) for k, p in zip(urut, prob)}
    ikon = {'Efisien': '🟢', 'Sedang': '🟡', 'Boros': '🔴'}[kelas]
    ringkasan = f'## {ikon} Prediksi: **{kelas}**\nKeyakinan model: **{np.max(prob) * 100:.1f}%** ({nama_model})\n\n### Rekomendasi (CF tertinggi dahulu)\n'
    ringkasan += '\n'.join(f'- **{c * 100:.0f}%**: {TEKS[f]}' for f, c in rekomendasi) if rekomendasi else '- Tidak ada rekomendasi.'
    tabel = pd.DataFrame(jejak)
    return probabilitas, ringkasan, tabel


CONTOH = [
    ['Explainable Boosting Machine', 29.5, 40, 1200, 8, 5, True, True, 14, False],   # suhu tinggi, AC menyala, penghuni banyak
    ['Explainable Boosting Machine', 21.0, 50, 1500, 1, 12, False, False, 9, True],  # suhu rendah, AC mati
    ['Explainable Boosting Machine', 21.5, 45, 1700, 3, 22, True, True, 20, False],  # suhu rendah tetapi AC menyala
]

with gr.Blocks(title='Klasifikasi Efisiensi Energi Rumah Tangga') as demo:
    gr.Markdown(
        '# Sistem Cerdas Klasifikasi Efisiensi Energi Rumah Tangga\n'
        'Model Machine Learning memprediksi tingkat efisiensi (Efisien, Sedang, Boros). '
        'Hasilnya diproses mesin aturan **forward chaining + Certainty Factor** menjadi rekomendasi tindakan.')
    with gr.Row():
        with gr.Column():
            model_dd = gr.Dropdown(list(MODELS), value=list(MODELS)[0], label='Model')
            suhu = gr.Slider(20, 30, value=25, step=0.1, label='Suhu ruangan (°C)')
            lembap = gr.Slider(30, 60, value=45, step=0.5, label='Kelembapan (%)')
            luas = gr.Slider(1000, 2000, value=1500, step=10, label='Luas rumah (sq ft)')
            penghuni = gr.Slider(0, 9, value=4, step=1, label='Jumlah penghuni')
            terbarukan = gr.Slider(0, 30, value=10, step=0.5, label='Energi terbarukan (satuan dataset)')
            jam = gr.Slider(0, 23, value=12, step=1, label='Jam (0 sampai 23)')
            with gr.Row():
                hvac = gr.Checkbox(label='AC / HVAC menyala')
                lampu = gr.Checkbox(label='Lampu menyala')
                weekend = gr.Checkbox(label='Akhir pekan')
            tombol = gr.Button('Analisis', variant='primary')
        with gr.Column():
            label_out = gr.Label(label='Probabilitas tiap kelas', num_top_classes=3)
            ringkas_out = gr.Markdown()
            jejak_out = gr.Dataframe(label='Jejak aturan yang menyala (forward chaining)', wrap=True)
    masukan = [model_dd, suhu, lembap, luas, penghuni, terbarukan, hvac, lampu, jam, weekend]
    tombol.click(diagnosis, masukan, [label_out, ringkas_out, jejak_out])
    gr.Examples(CONTOH, masukan, [label_out, ringkas_out, jejak_out], fn=diagnosis, cache_examples=False,
                label='Contoh kasus (A: suhu tinggi dan AC menyala, B: suhu rendah dan AC mati, C: suhu rendah tetapi AC menyala)')
    gr.Markdown('*Catatan: data bersifat sintetis dan nilai CF pakar adalah asumsi awal. Hasil ini alat bantu, bukan keputusan akhir.*')

if __name__ == '__main__':
    demo.launch()
