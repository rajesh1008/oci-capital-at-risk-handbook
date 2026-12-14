"""Runs trusted teaching code cells. No frontend or external kernel needed."""
import os,json
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
for file in sorted(Path('.').glob('*.ipynb')):
    env={'__name__':'__main__'}
    print(file)
    for cell in json.loads(file.read_text())['cells']:
        if cell['cell_type']=='code':
            print('cell',cell['id'])
            exec(compile(''.join(cell['source']),str(file),'exec'),env)
    print('PASS',file)
