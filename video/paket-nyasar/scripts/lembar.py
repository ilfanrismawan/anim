"""Lembar kontak: python lembar.py <keluaran.png> <kolom> t1,t2,...  (dari qa/still)"""
import sys,pathlib
from PIL import Image
q=pathlib.Path(__file__).resolve().parents[1]/'qa';o,k,T=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(',')
f=[q/'still'/f'{float(t):06.2f}.png' for t in T];n=-(-len(f)//k);im=Image.new('RGB',(k*330,n*587))
for i,p in enumerate(f): im.paste(Image.open(p).convert('RGB').resize((324,576)),(i%k*330,i//k*587))
im.save(q/o)
