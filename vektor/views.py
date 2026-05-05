from django.shortcuts import render
import plotly.graph_objects as go
import plotly.offline as opy
import numpy as np
from fractions import Fraction
import json

def latex_matriks(v):
    return f"\\begin{{pmatrix}} {v[0]:.2f} \\\\ {v[1]:.2f} \\\\ {v[2]:.2f} \\end{{pmatrix}}"

def ke_pecahan(angka):
    if abs(angka - round(angka)) < 0.0001:
        return str(int(round(angka)))
    try:
        pecahan = Fraction(angka).limit_denominator(1000)
        if pecahan.denominator == 1:
            return str(pecahan.numerator)
        return f"\\frac{{{pecahan.numerator}}}{{{pecahan.denominator}}}"
    except:
        return f"{angka:.2f}"

def kalkulator_vektor(request):
    context = {
        'x1': 3, 'y1': 4, 'z1': 2, 'x2': 1, 'y2': -2, 'z2': 3, 'skalar': 2,
        'grafik': '', 'pembahasan': {}, 'pembahasan_json': '{}'
    }

    if request.method == 'POST':
        x1 = float(request.POST.get('x1', 3))
        y1 = float(request.POST.get('y1', 4))
        z1 = float(request.POST.get('z1', 2))
        x2 = float(request.POST.get('x2', 1))
        y2 = float(request.POST.get('y2', -2))
        z2 = float(request.POST.get('z2', 3))
        skalar = float(request.POST.get('skalar', 2))

        v1 = np.array([x1, y1, z1])
        v2 = np.array([x2, y2, z2])

        jumlah = v1 + v2
        kurang = v1 - v2
        dot = np.dot(v1, v2)
        cross = np.cross(v1, v2)
        kali_skalar = skalar * v1
        panjang_v1 = np.linalg.norm(v1)
        panjang_v2 = np.linalg.norm(v2)

        cos_theta = dot / (panjang_v1 * panjang_v2) if panjang_v1 * panjang_v2!= 0 else 0
        sudut = np.degrees(np.arccos(np.clip(cos_theta, -1.0, 1.0)))
        proyeksi = (dot / np.dot(v2, v2)) * v2 if np.dot(v2, v2)!= 0 else np.array([0, 0, 0])
        vektor_satuan_a = v1 / panjang_v1 if panjang_v1!= 0 else np.array([0, 0, 0])

        # GANTI SEMUA $ JADI \( \) BIAR MATHJAX PASTI RENDER
        pembahasan = {
            'jumlah': f"$$ \\vec{{A}} + \\vec{{B}} = {latex_matriks(v1)} + {latex_matriks(v2)} = {latex_matriks(jumlah)} $$<br><b>Penjelasan:</b> Jumlahkan komponen seletak. Hasil: \\({ke_pecahan(jumlah[0])}, {ke_pecahan(jumlah[1])}, {ke_pecahan(jumlah[2])}\\)",
            'kurang': f"$$ \\vec{{A}} - \\vec{{B}} = {latex_matriks(v1)} - {latex_matriks(v2)} = {latex_matriks(kurang)} $$<br><b>Penjelasan:</b> Kurangkan komponen seletak. Hasil: \\({ke_pecahan(kurang[0])}, {ke_pecahan(kurang[1])}, {ke_pecahan(kurang[2])}\\)",
            'dot': f"$$ \\vec{{A}} \\cdot \\vec{{B}} = ({ke_pecahan(x1)})({ke_pecahan(x2)}) + ({ke_pecahan(y1)})({ke_pecahan(y2)}) + ({ke_pecahan(z1)})({ke_pecahan(z2)}) = {ke_pecahan(x1*x2)} + {ke_pecahan(y1*y2)} + {ke_pecahan(z1*z2)} = {ke_pecahan(dot)} $$<br><b>Penjelasan:</b> Kalikan komponen seletak lalu jumlahkan.",
            'cross': f"$$ \\vec{{A}} \\times \\vec{{B}} = \\begin{{vmatrix}} \\vec{{i}} & \\vec{{j}} & \\vec{{k}} \\\\ {ke_pecahan(x1)} & {ke_pecahan(y1)} & {ke_pecahan(z1)} \\\\ {ke_pecahan(x2)} & {ke_pecahan(y2)} & {ke_pecahan(z2)} \\end{{vmatrix}} = {latex_matriks(cross)} $$<br><b>Penjelasan:</b> Determinan. Hasil: \\({ke_pecahan(cross[0])}, {ke_pecahan(cross[1])}, {ke_pecahan(cross[2])}\\)",
            'skalar': f"$$ {ke_pecahan(skalar)} \\vec{{A}} = {ke_pecahan(skalar)} {latex_matriks(v1)} = {latex_matriks(kali_skalar)} $$<br><b>Penjelasan:</b> Kalikan skalar ke semua komponen. Hasil: \\({ke_pecahan(kali_skalar[0])}, {ke_pecahan(kali_skalar[1])}, {ke_pecahan(kali_skalar[2])}\\)",
            'panjang_a': f"$$ |\\vec{{A}}| = \\sqrt{{{ke_pecahan(x1)}^2 + {ke_pecahan(y1)}^2 + {ke_pecahan(z1)}^2}} = \\sqrt{{{ke_pecahan(x1**2 + y1**2 + z1**2)}}} = {panjang_v1:.2f} \\approx {ke_pecahan(panjang_v1)} $$",
            'panjang_b': f"$$ |\\vec{{B}}| = \\sqrt{{{ke_pecahan(x2)}^2 + {ke_pecahan(y2)}^2 + {ke_pecahan(z2)}^2}} = \\sqrt{{{ke_pecahan(x2**2 + y2**2 + z2**2)}}} = {panjang_v2:.2f} \\approx {ke_pecahan(panjang_v2)} $$",
            'sudut': f"$$ \\cos \\theta = \\frac{{\\vec{{A}} \\cdot \\vec{{B}}}}{{|\\vec{{A}}||\\vec{{B}}|}} = \\frac{{{ke_pecahan(dot)}}}{{{panjang_v1:.2f} \\times {panjang_v2:.2f}}} = {ke_pecahan(cos_theta)} $$<br>$$ \\theta = \\arccos({ke_pecahan(cos_theta)}) = {sudut:.2f}^\\circ $$",
            'proyeksi': f"$$ \\text{{Proy}} = \\frac{{\\vec{{A}} \\cdot \\vec{{B}}}}{{\\vec{{B}} \\cdot \\vec{{B}}}} \\vec{{B}} = \\frac{{{ke_pecahan(dot)}}}{{{ke_pecahan(np.dot(v2,v2))}}} {latex_matriks(v2)} = {latex_matriks(proyeksi)} $$<br>Hasil: \\({ke_pecahan(proyeksi[0])}, {ke_pecahan(proyeksi[1])}, {ke_pecahan(proyeksi[2])}\\)",
            'satuan': f"$$ \\hat{{A}} = \\frac{{\\vec{{A}}}}{{|\\vec{{A}}|}} = \\frac{{{latex_matriks(v1)}}}{{{panjang_v1:.2f}}} = {latex_matriks(vektor_satuan_a)} $$<br>Hasil: \\({ke_pecahan(vektor_satuan_a[0])}, {ke_pecahan(vektor_satuan_a[1])}, {ke_pecahan(vektor_satuan_a[2])}\\)"
        }

        fig = go.Figure()
        fig.add_trace(go.Scatter3d(x=[0, x1], y=[0, y1], z=[0, z1], mode='lines', name='Vektor A', line=dict(color='#e63946', width=8)))
        fig.add_trace(go.Cone(x=[x1], y=[y1], z=[z1], u=[x1], v=[y1], w=[z1], sizemode="absolute", sizeref=0.5, showscale=False, colorscale=[[0, '#e63946'], [1, '#e63946']]))
        fig.add_trace(go.Scatter3d(x=[0, x2], y=[0, y2], z=[0, z2], mode='lines', name='Vektor B', line=dict(color='#1d3557', width=8)))
        fig.add_trace(go.Cone(x=[x2], y=[y2], z=[z2], u=[x2], v=[y2], w=[z2], sizemode="absolute", sizeref=0.5, showscale=False, colorscale=[[0, '#1d3557'], [1, '#1d3557']]))
        fig.update_layout(title='Visualisasi Vektor 3D', scene=dict(xaxis_title='X', yaxis_title='Y', zaxis_title='Z', aspectmode='cube'), width=800, height=700)
        grafik = opy.plot(fig, auto_open=False, output_type='div', include_plotlyjs=False)

        context.update({
            'x1': x1, 'y1': y1, 'z1': z1, 'x2': x2, 'y2': y2, 'z2': z2, 'skalar': skalar,
            'hasil_jumlah_latex': latex_matriks(jumlah), 'hasil_kurang_latex': latex_matriks(kurang),
            'hasil_dot': ke_pecahan(dot), 'hasil_cross_latex': latex_matriks(cross),
            'hasil_kali_skalar_latex': latex_matriks(kali_skalar),
            'panjang_v1': ke_pecahan(panjang_v1), 'panjang_v2': ke_pecahan(panjang_v2),
            'sudut': f'{sudut:.2f}', 'proyeksi_latex': latex_matriks(proyeksi),
            'vektor_satuan_a_latex': latex_matriks(vektor_satuan_a),
            'grafik': grafik, 'pembahasan': pembahasan,
            'pembahasan_json': json.dumps(pembahasan)
        })

    return render(request, 'vektor/kalkulator.html', context)