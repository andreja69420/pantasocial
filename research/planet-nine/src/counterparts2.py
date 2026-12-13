import sys; sys.path.insert(0,'.')
from viz import viz
pos={'IRAS F02211-4844':(35.74075,-48.5125),'AKARI J0220440-491247':(35.18379,-49.2135)}
cats=[('II/156A/main','IRAS FSC',90),('II/125/main','IRAS PSC',90),('II/298/fis','AKARI BSC',90),
      ('II/328/allwise','AllWISE',30),('VII/233/xsc','2MASS XSC',60),('VII/259/6dfgs','6dFGS',60),
      ('II/371/des_dr2','DES DR2',20),('I/355/gaiadr3','Gaia DR3',20)]
for n,(ra,de) in pos.items():
    print('='*25,n)
    for cat,lab,r in cats:
        try: res=viz(cat,ra,de,r)
        except Exception as e: print(lab,'ERR',e); continue
        if not res: print(f'  {lab}: none within {r}"'); continue
        h,d=res
        print(f'  {lab}: {len(d)} within {r}"  cols={h[:40]}')
        for row in d[:5]: print('     ',row[:40])
