import csv, io, json, re, sys, urllib.request, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
URL='https://docs.google.com/spreadsheets/d/e/2PACX-1vRLYiPL1o-OkYjroAoab-CJ_V6hzlb-WQCXDNJpSHoQlRefI-MeUJZkckTkZFaS-AaaDCR03hawt6yW/pub?gid=1870458129&single=true&output=csv'
def stock(v):
    v=v.strip().replace('.','').replace(',','.')
    if not v: return None
    try:
        n=Decimal(v)
        return n if n.is_finite() else None
    except InvalidOperation: return None
with urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'LimpMix-Catalogo/1.0'}),timeout=45) as response:
    data=response.read(5_000_001)
if len(data)>5_000_000: raise ValueError('Fonte excede limite de tamanho')
reader=csv.DictReader(io.StringIO(data.decode('utf-8-sig')))
required={'CODIGO','DESCRIÇÃO','CATEGORIAS','LINK FOTO','SALDO'}
if not required.issubset(reader.fieldnames or []): raise ValueError('Colunas esperadas ausentes')
items=[]; seen=set()
for row in reader:
    code=row['CODIGO'].strip(); name=row['DESCRIÇÃO'].strip()
    if not code or not name or row['CATEGORIAS'].strip().upper() == 'ADMINISTRATIVO': continue
    if code in seen: raise ValueError('Código duplicado: '+code)
    seen.add(code); qty=stock(row['SALDO']); image=row['LINK FOTO'].strip()
    if image and not re.match(r'^https?://',image,re.I): image=''
    items.append(({'code':code,'name':name,'category':row['CATEGORIAS'].strip() or 'NAO IDENTIFICADO','image':image,'available':qty is not None and qty>0},qty))
if len(items)<100 or len(seen)<100: raise ValueError('Quantidade insuficiente; preservando última versão publicada')
ordered=sorted(items,key=lambda x:(x[1] is None,-x[1] if x[1] is not None else Decimal(0),x[0]['name'].casefold()))
for i,(item,_) in enumerate(ordered): item['stockRank']=i
items.sort(key=lambda x:x[0]['name'].casefold())
Path('produtos.json').write_text(json.dumps([x for x,_ in items],ensure_ascii=False,separators=(',',':')),encoding='utf-8')
Path('atualizacao.json').write_text(json.dumps({'atualizadoEm':datetime.datetime.now(datetime.timezone.utc).isoformat(),'produtos':len(items)},ensure_ascii=False),encoding='utf-8')
print(f'Validados {len(items)} produtos; disponíveis: {sum(x["available"] for x,_ in items)}')