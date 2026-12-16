"""Local document/image preprocessing. No cloud conversion or model calls."""
from __future__ import annotations
import csv, hashlib, importlib.metadata, json, math, os, re, shutil, subprocess, sys, tempfile, time, uuid, zipfile
from dataclasses import dataclass, asdict
from pathlib import Path

VERSION = '2.0.0'
DOCS = {'.pdf','.docx','.pptx','.xlsx','.xls','.csv','.html','.htm','.json','.xml','.txt','.epub','.md'}
IMAGES = {'.png','.jpg','.jpeg','.webp','.bmp','.tif','.tiff','.gif'}
EXTS = DOCS | IMAGES
PROFILES = {'Economico': (768,82,False), 'Equilibrado': (1536,90,False), 'Alta precision': (2048,100,True)}
SKIP_DIRS = {'ai_context','markdown','__pycache__','.git','node_modules'}
FLAGS = getattr(subprocess,'CREATE_NO_WINDOW',0)

@dataclass(frozen=True)
class Options:
    profile: str = 'Equilibrado'
    ocr: bool = True
    chunks: bool = False
    chunk_size: int = 3000
    exact_tokens: bool = False
    dedup: bool = True
    recursive: bool = True
    zip_output: bool = False


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''): h.update(block)
    return h.hexdigest()


def linklike(p):
    return p.is_symlink() or getattr(os.path,'isjunction',lambda _:False)(p)


def inside(p, parent):
    try: return p.resolve().is_relative_to(parent.resolve())
    except OSError: return False


def safe_name(name, limit=65):
    value = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_',name).strip(' .')[:limit].rstrip(' .') or 'archivo'
    if value.split('.')[0].upper() in {'CON','PRN','AUX','NUL',*[f'COM{i}' for i in range(1,10)],*[f'LPT{i}' for i in range(1,10)]}: value = '_'+value
    return value


def collect(raw_paths, recursive, destination):
    result, ignored, seen = [], [], set()
    for raw in raw_paths:
        p = Path(raw).absolute()
        if linklike(p) or inside(p,destination) or any(part.lower() in (SKIP_DIRS - {'markdown'}) for part in p.parts):
            ignored.append(str(p)); continue
        def add(f, rel):
            if f.suffix.lower() not in EXTS or not f.is_file() or linklike(f) or inside(f,destination): return False
            key = os.path.normcase(str(f.resolve()))
            if key not in seen:
                seen.add(key); result.append((f, rel))
            return True
        if p.is_dir():
            before = len(result)
            for folder, dirs, names in os.walk(p,followlinks=False):
                dirs[:] = sorted(d for d in dirs if recursive and d.lower() not in SKIP_DIRS and not linklike(Path(folder)/d) and not inside(Path(folder)/d,destination))
                for name in sorted(names):
                    f = Path(folder)/name; add(f,Path(p.name)/f.relative_to(p))
            if len(result)==before: ignored.append(str(p))
        elif not add(p,Path(p.parent.name)/p.name): ignored.append(str(p))
    return result, ignored


def version(package):
    try: return importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError: return 'no disponible'


class Counter:
    def __init__(self, exact=False):
        self.encoding = None; self.warning = ''
        if exact:
            try:
                import tiktoken
                self.encoding = tiktoken.get_encoding('o200k_base')
            except Exception as e: self.warning = 'No se pudo cargar tiktoken; se usa estimacion aproximada: '+str(e)[:200]
        self.method = 'o200k_base' if self.encoding else 'estimacion (aprox. 1 token / 3.5 caracteres)'
    def count(self,text):
        if self.encoding: return len(self.encoding.encode_ordinary(text))
        return math.ceil(len(text)/3.5)


def split_text(text,counter,limit):
    """Preserve all characters; prefer line breaks; split unusually long lines safely."""
    if not text: return []
    chunks=[]; buf=''
    for line in text.splitlines(keepends=True):
        if buf and counter.count(buf+line)>limit:
            chunks.append(buf); buf=''
        while counter.count(line)>limit:
            lo,hi=1,len(line)
            while lo<hi:
                mid=(lo+hi+1)//2
                if counter.count(line[:mid])<=limit: lo=mid
                else: hi=mid-1
            chunks.append(line[:lo]); line=line[lo:]
        buf+=line
    if buf: chunks.append(buf)
    return chunks


def run(args,timeout=300):
    return subprocess.run([str(x) for x in args],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout,creationflags=FLAGS,env={**os.environ,'PYTHONIOENCODING':'utf-8'})


class OCR:
    def __init__(self,enabled):
        self.exe=None; self.lang=''; self.warning=''; self.signature='off'
        if not enabled: return
        candidates=[shutil.which('tesseract'),str(Path(os.environ.get('ProgramFiles',r'C:\Program Files'))/'Tesseract-OCR'/'tesseract.exe'),str(Path(os.environ.get('LOCALAPPDATA',''))/'Programs'/'Tesseract-OCR'/'tesseract.exe')]
        self.exe=next((x for x in candidates if x and Path(x).is_file()),None)
        if not self.exe:
            self.warning='OCR no disponible: instala Tesseract (ver LEEME).'; self.signature='missing'; return
        try:
            r=run([self.exe,'--list-langs'],15)
            if r.returncode: raise RuntimeError(r.stderr)
            langs=set(r.stdout.splitlines())
            self.lang='+'.join(x for x in ('spa','eng') if x in langs)
            if not self.lang: raise RuntimeError('No se encontro spa ni eng.')
            if 'spa' not in langs: self.warning='OCR solo en ingles: falta el idioma spa.'
            ver=run([self.exe,'--version'],15).stdout.splitlines()[0]
            self.signature=ver+' '+self.lang
        except Exception as e:
            self.exe=None; self.signature='missing'; self.warning='OCR no disponible: '+str(e)[:200]
    def read(self,path):
        if not self.exe: raise RuntimeError(self.warning or 'OCR desactivado')
        r=run([self.exe,path,'stdout','-l',self.lang],120)
        if r.returncode: raise RuntimeError((r.stderr or 'Error de Tesseract')[-800:])
        return r.stdout.strip()


def convert_document(path,stage):
    if path.suffix.lower()=='.md':
        return path.read_text(encoding='utf-8-sig')
    exe=Path(sys.executable)
    if exe.name.lower()=='pythonw.exe': exe=exe.with_name('python.exe')
    tmp=stage/'_convert.md'
    try:
        p=run([exe,'-m','markitdown',path.resolve(),'-o',tmp])
        if p.returncode or not tmp.is_file(): raise RuntimeError((p.stderr or p.stdout or 'MarkItDown no produjo un archivo')[-1500:])
        return tmp.read_text(encoding='utf-8-sig')
    finally: tmp.unlink(missing_ok=True)


def pdf_scan(path,stage,ocr,notify):
    """Detect pages with little selectable text; render only these for OCR."""
    warnings=[]; pieces=[]; native=[]; sparse=0
    try: import pymupdf as fitz
    except ImportError: return '', '', ['PyMuPDF no disponible: no se pudo detectar paginas escaneadas.'],None
    try:
        with fitz.open(path) as doc:
            if doc.needs_pass: raise RuntimeError('PDF protegido por contrasena.')
            for i,page in enumerate(doc,1):
                text=page.get_text().strip()
                if text: native.append(f'## Pagina {i}\n\n{text}')
                if len(re.sub(r'\s','',text))>=25: continue
                sparse+=1
                if not ocr.exe: continue
                notify(f'OCR pagina {i}/{len(doc)}: {path.name}')
                temp=stage/'_ocr_page.png'
                try:
                    scale=min(200/72,math.sqrt(20_000_000/max(1,page.rect.width*page.rect.height)))
                    page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False).save(str(temp))
                    extracted=ocr.read(temp)
                    if extracted: pieces.append(f'## Pagina {i} (OCR local; revisar)\n\n{extracted}')
                    else: warnings.append(f'OCR sin texto en pagina {i}.')
                except Exception as e: warnings.append(f'OCR pagina {i}: {e}')
                finally: temp.unlink(missing_ok=True)
    except Exception as e: warnings.append('Revision PDF: '+str(e))
    if sparse and not ocr.exe: warnings.append(f'{sparse} pagina(s) con poco texto seleccionable. '+(ocr.warning or 'OCR desactivado.'))
    if sparse and ocr.exe and ocr.warning: warnings.append(ocr.warning)
    return '\n\n'.join(pieces), '\n\n'.join(native), warnings,sparse


def image_process(path,stage,options,ocr,notify):
    from PIL import Image,ImageOps
    warnings=[]; text=''; info={}
    with Image.open(path) as source:
        if getattr(source,'n_frames',1)>1: warnings.append('Imagen de varios cuadros/paginas: solo se proceso el primero.')
        im=ImageOps.exif_transpose(source)
        info['original_dimensions']=list(im.size)
        if im.mode not in ('RGB','RGBA'): im=im.convert('RGBA' if 'transparency' in im.info or 'A' in im.mode else 'RGB')
        if options.ocr:
            if ocr.exe:
                notify(f'OCR imagen: {path.name}')
                tmp=stage/'_ocr.png'
                try:
                    if im.mode=='RGBA':
                        bg=Image.new('RGB',im.size,'white'); bg.paste(im,mask=im.getchannel('A')); bg.save(tmp)
                    else: im.save(tmp)
                    text=ocr.read(tmp)
                    if not text: warnings.append('OCR no detecto texto.')
                except Exception as e: warnings.append('OCR imagen: '+str(e))
                finally: tmp.unlink(missing_ok=True)
                if ocr.warning: warnings.append(ocr.warning)
            else: warnings.append(ocr.warning)
        side,quality,lossless=PROFILES[options.profile]
        im.thumbnail((side,side),Image.Resampling.LANCZOS)
        info['output_dimensions']=list(im.size)
        # Do not propagate EXIF or other source metadata.
        im.save(stage/'imagen.webp',format='WEBP',quality=quality,lossless=lossless,method=4,exif=b'')
    return text,warnings,info


def cache_key(path,digest,options,ocr,counter):
    settings={'version':VERSION,'profile':options.profile,'ocr':ocr.signature,'ocr_enabled':options.ocr,'chunks':options.chunks,'chunk_size':options.chunk_size,'tokens':counter.method,'markitdown':version('markitdown'),'pillow':version('Pillow'),'pymupdf':version('PyMuPDF')}
    return hashlib.sha256(json.dumps([os.path.normcase(str(path.resolve())),digest,settings],sort_keys=True).encode()).hexdigest()[:20]


def process_one(path,relative,digest,root,options,ocr,counter,notify,converter=convert_document):
    key=cache_key(path,digest,options,ocr,counter)
    # Mirror folders when feasible, but keep long Windows paths short.
    group='__'.join(safe_name(x,24) for x in relative.parts[:-1])[-48:] or 'archivos'
    target=root/'archivos'/group/(safe_name(path.name,40)+'_'+key)
    if len(str(target/'fragmentos'/'parte_000001.md'))>235:
        target=root/'archivos'/key
    meta_path=target/'resultado.json'
    if meta_path.is_file():
        try:
            meta=json.loads(meta_path.read_text(encoding='utf-8'))
            if meta.get('key')==key and meta['files'] and all(not Path(f).is_absolute() and '..' not in Path(f).parts and inside(target/f,target) and (target/f).is_file() and sha(target/f)==meta['hashes'][f] for f in meta['files']):
                return dict(meta,folder=target,state='Reutilizado')
        except (OSError,ValueError,KeyError,TypeError): pass
    target.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='.tmp-',dir=target.parent))
    warnings=[]; info={}; text=''; original_tokens=None
    try:
        if path.suffix.lower() in IMAGES:
            text,warnings,info=image_process(path,stage,options,ocr,notify)
            if text: text='# Texto extraido por OCR local (revisar)\n\n'+text+'\n'
        else:
            err=None
            try: text=converter(path,stage)
            except Exception as e: err=str(e)
            if path.suffix.lower()=='.pdf':
                extracted,native,notes,sparse=pdf_scan(path,stage,ocr,notify)
                warnings.extend(notes); info['sparse_pdf_pages']=sparse
                if (err or not text.strip()) and native.strip():
                    text=native; warnings.append('MarkItDown no produjo texto util; se uso texto nativo de PyMuPDF: '+(err or 'salida vacia')[:350]); err=None
                if extracted:
                    text=(text+'\n\n# Anexo: texto recuperado mediante OCR\n\n' if text.strip() else '')+extracted+'\n'
                    if err: warnings.append('MarkItDown fallo; solo se recupero OCR: '+err[:350]); err=None
            if err: raise RuntimeError(err)
            if not text.strip(): raise RuntimeError('No se obtuvo texto util. '+ ' '.join(warnings))
            if path.suffix.lower() in {'.md','.txt','.csv','.json','.xml','.html','.htm'}:
                try: original_tokens=counter.count(path.read_text(encoding='utf-8-sig'))
                except (UnicodeError,OSError): pass
        if text.strip():
            (stage/'contenido.md').write_text(text,encoding='utf-8')
            if options.chunks and counter.count(text)>options.chunk_size:
                (stage/'fragmentos').mkdir()
                for i,part in enumerate(split_text(text,counter,options.chunk_size),1):
                    (stage/'fragmentos'/f'parte_{i:06d}.md').write_text(part,encoding='utf-8')
        files=sorted(p.relative_to(stage).as_posix() for p in stage.rglob('*') if p.is_file())
        if not files: raise RuntimeError('No se produjeron archivos.')
        primary=[f for f in files if not f.startswith('fragmentos/')]
        meta={'key':key,'files':files,'hashes':{f:sha(stage/f) for f in files},'warnings':warnings,'source_bytes':path.stat().st_size,'output_bytes':sum((stage/f).stat().st_size for f in primary),'image_bytes':(stage/'imagen.webp').stat().st_size if (stage/'imagen.webp').exists() else None,'tokens':counter.count(text) if text.strip() else None,'original_tokens':original_tokens,'token_method':counter.method,**info}
        if sha(path)!=digest: raise RuntimeError('El original cambio durante el procesamiento; reintenta.')
        (stage/'resultado.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
        # Never overwrite existing outputs, even if cache was manually edited.
        if target.exists(): target=target.with_name(target.name+'_'+uuid.uuid4().hex[:8])
        stage.rename(target)
        return dict(meta,folder=target,state='Con avisos' if warnings else 'Procesado')
    finally:
        if stage.exists(): shutil.rmtree(stage,ignore_errors=True)


def human_bytes(n):
    if n is None: return '—'
    return f'{n/1024/1024:.2f} MB' if n>=1024*1024 else f'{n/1024:.1f} KB'


def row_record(path,relative,result=None,error='',duplicate=False):
    return {'source':str(path),'relative':relative.as_posix(),'result':result,'error':error,'duplicate':duplicate}


def escape_md(s): return str(s).replace('|','\\|').replace('\n',' ').replace('\r',' ')


def excel_safe(v):
    # Prevent spreadsheet formulas in filenames and diagnostic text.
    if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')): return "'"+v
    return v


def write_report(root,rows,ignored,options,counter,ocr,cancelled,query=''):
    root.mkdir(parents=True,exist_ok=True)
    report=root/'informes'/(time.strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:6]); report.mkdir(parents=True)
    unique={}; fields=['archivo','estado','bytes_original','bytes_salida_principal','tokens_original_textual','tokens_markdown','metodo_tokens','dimensiones_originales','dimensiones_salida','salidas','avisos']
    csv_rows=[]; lines=['# Indice de contexto','',f'- Metodo de tokens: {counter.method}. No incluye tokens visuales ni sobrecarga del modelo.', '- Los bytes no equivalen a tokens. Los fragmentos son copias alternativas del Markdown completo; no enviar ambos.', '- OCR y conversion pueden perder estructura, numeros o contenido visual. Revisar documentos sensibles.', '- El ZIP contiene salidas principales e informes, no originales ni fragmentos. No esta cifrado. Para ahorrar contexto, envia solo seleccion.md cuando corresponda, no el ZIP completo.',f'- Cancelado: {"si" if cancelled else "no"}. Entradas omitidas: {len(ignored)}.','']
    if ocr.warning and options.ocr: lines.extend(['Aviso OCR: '+ocr.warning,''])
    if counter.warning: lines.extend([counter.warning,''])
    lines+=['| Archivo | Estado | Tokens texto | Salida |','|---|---|---:|---|']
    for row in rows:
        r=row['result']; name=row['relative']; error=row['error']
        if not r:
            state='Error'; lines.append(f'| {escape_md(name)} | Error | — | {escape_md(error)} |'); csv_rows.append([name,state,'','','','','','','','',error]); continue
        state='Duplicado' if row['duplicate'] else r['state']; folder=r['folder']; outputs=[(folder/f).relative_to(root).as_posix() for f in r['files']]; unique[str(folder)]=r
        lines.append(f'| {escape_md(name)} | {state} | {r["tokens"] if r["tokens"] is not None else "—"} | {escape_md(", ".join(outputs))} |')
        csv_rows.append([name,state,r['source_bytes'],r['output_bytes'],r['original_tokens'],r['tokens'],r['token_method'],r.get('original_dimensions'),r.get('output_dimensions'),'; '.join(outputs),' | '.join(r['warnings'])])
    lines+=['','## Avisos por archivo','']
    for row in rows:
        if row['result'] and row['result']['warnings']: lines.append(f'- {escape_md(row["relative"])}: '+escape_md(' | '.join(row['result']['warnings'])))
    lines+=['','## Totales de salidas unicas','',f'- {len(unique)} grupos de salida.',f'- {sum(r["tokens"] or 0 for r in unique.values())} tokens de texto (no visuales).',f'- {sum(r["output_bytes"] for r in unique.values())} bytes de salidas principales (sin fragmentos).']
    index=report/'indice.md'; index.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    csvpath=report/'informe.csv'
    with csvpath.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';'); w.writerow(fields); w.writerows([[excel_safe(x) for x in row] for row in csv_rows])
    selection=None
    if query.strip():
        terms=[x.casefold().strip() for x in query.split(',') if x.strip()]; selected=['# Seleccion literal de contexto','', 'Coincidencias por cualquiera de las expresiones (sin busqueda semantica). Se incluye una linea anterior y posterior.','']; matches=0
        for r in unique.values():
            p=r['folder']/'contenido.md'
            if not p.is_file(): continue
            src=p.read_text(encoding='utf-8').splitlines(); ids=set()
            for i,line in enumerate(src):
                if any(t in line.casefold() for t in terms): ids.update(range(max(0,i-1),min(len(src),i+2))); matches+=1
            if ids:
                selected.extend(['## '+r['folder'].relative_to(root).as_posix(),'']); prev=-2
                for i in sorted(ids):
                    if i>prev+1: selected.append('\n…\n')
                    selected.append(f'{i+1}: {src[i]}'); prev=i
                selected.append('')
        selected.extend(['',f'Coincidencias de linea: {matches}.']); selection=report/'seleccion.md'; selection.write_text('\n'.join(selected),encoding='utf-8')
    bundle=None
    if options.zip_output:
        bundle=report/'contexto.zip'
        with zipfile.ZipFile(bundle,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for p in [index,csvpath]+([selection] if selection else []): z.write(p,p.name)
            for r in unique.values():
                for f in r['files']:
                    p=r['folder']/f
                    # ZIP includes the main Markdown, not alternative fragments.
                    if not f.startswith('fragmentos/'): z.write(p,p.relative_to(root).as_posix())
    return report,bundle,sum(r['tokens'] or 0 for r in unique.values()),len(unique)


def execute(paths,root,options,emit,cancel,query='',converter=convert_document):
    files,ignored=collect(paths,options.recursive,root)
    emit('ready',files,ignored)
    if not files: return None
    root.mkdir(parents=True,exist_ok=True)
    emit('notice','Preparando OCR y contador de tokens…')
    counter=Counter(options.exact_tokens); ocr=OCR(options.ocr)
    rows=[]; seen={}
    for i,(p,relative) in enumerate(files):
        if cancel.is_set(): break
        emit('running',i,p.name)
        try:
            digest=sha(p); dupkey=(p.suffix.lower(),digest)
            duplicate=options.dedup and dupkey in seen
            if duplicate: r=seen[dupkey]
            else:
                r=process_one(p,relative,digest,root,options,ocr,counter,lambda s:emit('notice',s),converter)
                if options.dedup: seen[dupkey]=r
            row=row_record(p,relative,r,duplicate=duplicate)
        except Exception as e: row=row_record(p,relative,error=str(e))
        rows.append(row); emit('result',i,row)
    report,bundle,tokens,groups=write_report(root,rows,ignored,options,counter,ocr,len(rows)<len(files),query)
    return {'report':report,'zip':bundle,'tokens':tokens,'groups':groups,'processed':sum(bool(x['result']) for x in rows),'errors':sum(not x['result'] for x in rows),'duplicates':sum(x['duplicate'] for x in rows),'warnings':sum(bool(x['result'] and x['result']['warnings']) for x in rows),'pending':len(files)-len(rows),'ignored':len(ignored),'method':counter.method,'token_warning':counter.warning}
