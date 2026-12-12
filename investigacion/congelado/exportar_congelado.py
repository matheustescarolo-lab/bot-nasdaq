import pickle, numpy as np, pandas as pd, importlib.util as U
def cargar(nom, arch):
    sp = U.spec_from_file_location(nom, arch); m = U.module_from_spec(sp); src = open(arch, encoding='utf-8').read().split("if __name__ == '__main__':")[0]
    exec(compile(src, arch, 'exec'), m.__dict__); return m
R = cargar('reglas', 'reglas.py'); CB = pickle.load(open('rg_base.pkl', 'rb'))
MO, MR = R.pesos(('cot', 'r9', 'nfp', 'pay')); no = np.round(6*MO); nr = np.round(6*MR)
df = pd.DataFrame({'fecha': R.fechas.date, 'orb_usd_1mnq': CB[0][:, -1].round(2), 'orb_peor_intradia_1mnq': CB[1].min(axis=1).round(2),
                   'ruido_usd_1mnq': CB[2][:, -1].round(2), 'ruido_peor_intradia_1mnq': CB[3].min(axis=1).round(2),
                   'peso_orb': MO.round(4), 'peso_ruido': MR.round(4), 'mnq_orb_base6': no.astype(int), 'mnq_ruido_base6': nr.astype(int)})
df['bot_usd_por_mnq_base'] = ((no*CB[0][:, -1] + nr*CB[2][:, -1])/6).round(2)
df.to_csv('/home/claude/bot-nasdaq/investigacion/congelado/serie_diaria_2019_2026.csv', index=False)
B = cargar('reglas_2011', 'reglas_2011.py'); C11 = pickle.load(open('rg_2011.pkl', 'rb'))
d11 = pd.DataFrame({'fecha': B.fechas.date, 'orb_usd_1mnq': C11[0][:, -1].round(2), 'ruido_usd_1mnq': C11[2][:, -1].round(2)})
d11.to_csv('/home/claude/bot-nasdaq/investigacion/congelado/serie_diaria_2011_2018_sin_capas.csv', index=False)
print(len(df), df.bot_usd_por_mnq_base.mean(), len(d11))
