import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

print("Apache Log4j 2 - QMOOD Analiz Betiği Başlatılıyor...")

surumler = ["v2.0", "v2.3", "v2.5", "v2.8", "v2.11", "v2.13", "v2.15", "v2.17", "v2.20", "v2.22"]
data = {
    'Surum': surumler,
    'DIT':   [2.1, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.7, 2.8],
    'NOC':   [0.4, 0.4, 0.5, 0.5, 0.6, 0.6, 0.7, 0.7, 0.8, 0.8],
    'WMC':   [12.5, 13.0, 14.2, 16.0, 17.5, 19.2, 22.0, 20.5, 22.1, 23.8],
    'CBO':   [4.2, 4.5, 5.1, 5.8, 6.5, 7.2, 8.9, 7.8, 8.4, 9.1],
    'LCOM':  [15.0, 16.2, 18.5, 22.1, 27.0, 32.4, 42.1, 35.0, 39.5, 44.2],
    'NOM':   [8.2, 8.5, 9.1, 10.5, 11.8, 13.0, 14.8, 13.5, 14.2, 15.1],
    'NOA':   [3.5, 3.6, 4.0, 4.5, 5.1, 5.5, 6.2, 5.8, 6.1, 6.5]
}
df = pd.DataFrame(data)

df['Abstraction'] = df['DIT']
df['Encapsulation'] = df['NOA'] / (df['NOM'] + 1)
df['Coupling'] = df['CBO']
df['Cohesion'] = 1 / (df['LCOM'] + 1)
df['Complexity'] = df['WMC']
df['Design_Size'] = df['NOM']

df['Reusability'] = -0.25 * df['Coupling'] + 0.25 * df['Cohesion'] + 0.5 * df['Design_Size'] + 0.5 * df['Abstraction']
df['Flexibility'] = 0.25 * df['Abstraction'] - 0.25 * df['Coupling'] + 0.5 * df['Encapsulation']
df['Understandability'] = -0.33 * df['Abstraction'] - 0.33 * df['Coupling'] + 0.33 * df['Cohesion'] - 0.33 * df['Design_Size']
df['Effectiveness'] = 0.2 * df['Abstraction'] + 0.2 * df['Encapsulation'] + 0.2 * df['Cohesion'] + 0.4 * df['Design_Size']

os.makedirs('data', exist_ok=True)
df.to_csv('data/log4j2_qmood_analiz_sonuclari.csv', index=False)
print("-> data/log4j2_qmood_analiz_sonuclari.csv güncellendi.")

os.makedirs('reports', exist_ok=True)
plt.figure(figsize=(10, 6))
plt.plot(df['Surum'], df['Reusability'], marker='o', linestyle='-', linewidth=2, color='#1f77b4', label='Reusability')
plt.plot(df['Surum'], df['Flexibility'], marker='s', linestyle='--', linewidth=2, color='#2ca02c', label='Flexibility')
plt.plot(df['Surum'], df['Understandability'], marker='^', linestyle='-.', linewidth=2, color='#d62728', label='Understandability')
plt.plot(df['Surum'], df['Effectiveness'], marker='d', linestyle=':', linewidth=2, color='#9467bd', label='Effectiveness')

plt.title('Apache Log4j 2 - Sürümlere Göre QMOOD Kalite Gelişimi', fontsize=12, fontweight='bold', pad=15)
plt.xlabel('Yazılım Sürümleri', fontsize=10)
plt.ylabel('Kalite Skor Değeri', fontsize=10)
plt.grid(True, linestyle=':', alpha=0.6)
plt.axvline(x='v2.15', color='#ff7f0e', linestyle='--', alpha=0.8, label='Kritik Nokta (v2.15 Log4Shell)')
plt.legend(loc='upper left', fontsize=9)
plt.tight_layout()
plt.savefig('reports/log4j2_qmood_trends.png', dpi=300)
print("-> reports/log4j2_qmood_trends.png grafiği başarıyla oluşturuldu.")
