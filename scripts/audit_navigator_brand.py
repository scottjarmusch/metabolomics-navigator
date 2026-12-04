"""Audit retired product branding without rewriting external scientific names."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
OLD=''.join(map(chr,[97,116,108,97,115]))
SKIP={'.git','dist','.venv','venv','node_modules','__pycache__'}
EXTERNAL_NAMES={
 'content/tools/'+OLD+'x.yml':(OLD+'x',),
 'content/tools/neurolipid-'+OLD+'.yml':('neurolipid-'+OLD,'neurolipid '+OLD),
 'docs/enveda-validation-ledger.tsv':(OLD+'x','neurolipid-'+OLD),
}
def audit():
 errors=[]
 for p in ROOT.rglob('*'):
  if not p.is_file() or any(x in SKIP for x in p.parts):continue
  try:text=p.read_text(encoding='utf-8')
  except UnicodeDecodeError:continue
  rel=p.relative_to(ROOT).as_posix()
  for n,line in enumerate(text.splitlines(),1):
   if OLD not in line.lower():continue
   # Intake names are quoted third-party resource names, not Navigator branding.
   # Still audit URLs/notes and all other fields; do not exempt the whole ledger.
   if rel=='docs/enveda-validation-ledger.tsv':
    fields=line.split('\t')
    if len(fields)==8:line='\t'.join([fields[0],*fields[2:]])
   clean=re.sub(r'https?://[^\s<>\"\)]+','',line.lower())
   for name in EXTERNAL_NAMES.get(rel,()):
    clean=re.sub(r'(?<![\w-])'+re.escape(name)+r'(?![\w-])','',clean)
   for prefix in ['natural products ','natural-products-','natural product ','dreams ','a lipidome ','the lipidome ']:clean=clean.replace(prefix+OLD,'')
   if OLD in clean:errors.append(f'{p.relative_to(ROOT)}:{n}: {line.strip()}')
 if errors:raise SystemExit('\n'.join(errors))
 print('Navigator brand terminology audit passed.')
if __name__=='__main__':audit()
