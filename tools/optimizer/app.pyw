"""Windows desktop UI for AI Context Optimizer."""
import os, sys, threading, queue, subprocess
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import core

BG='#f0f4f8'; INK='#142b42'; MUTED='#526778'; BLUE='#1663b8'; WHITE='#ffffff'

class App:
    def __init__(self,root,dnd):
        self.root=root; self.dnd=dnd; self.events=queue.Queue(); self.cancel=threading.Event(); self.busy=False; self.rows={}; self.report=None; self.last_root=None; self.controls=[]
        root.title('AI Context Optimizer | Procesamiento local'); root.geometry('1050x760'); root.minsize(800,670); root.configure(bg=BG); root.protocol('WM_DELETE_WINDOW',self.close)
        style=ttk.Style(root); style.theme_use('clam')
        style.configure('TButton',font=('Segoe UI',10),padding=(8,5)); style.configure('TCheckbutton',font=('Segoe UI',10),background=BG,foreground=INK); style.configure('TLabel',background=BG,foreground=INK,font=('Segoe UI',10)); style.configure('TCombobox',padding=3); style.configure('Treeview',rowheight=28,font=('Segoe UI',10),background=WHITE,fieldbackground=WHITE,foreground=INK); style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'),background='#e1e9f1',foreground=INK); style.configure('Horizontal.TProgressbar',background=BLUE,troughcolor='#dbe5ef')
        top=tk.Frame(root,bg=BG); top.pack(fill='x',padx=22,pady=(14,7))
        tk.Label(top,text='AI Context Optimizer',font=('Segoe UI',23,'bold'),bg=BG,fg=INK).pack(side='left')
        tk.Label(top,text='V2  ·  LOCAL  /  SIN API',font=('Segoe UI',10,'bold'),bg=BG,fg=BLUE).pack(side='right')
        zone=tk.Frame(root,bg='#e2efff',highlightbackground='#86b3e6',highlightthickness=2,cursor='hand2'); zone.pack(fill='x',padx=22,pady=(2,10))
        title=tk.Label(zone,text='Arrastrá archivos o carpetas acá' if dnd else 'Elegí archivos o carpetas',font=('Segoe UI',15,'bold'),bg='#e2efff',fg=BLUE,cursor='hand2'); title.pack(pady=(12,2))
        subtitle=tk.Label(zone,text='PDF, Word, Excel, Markdown, imágenes y más · comienza automáticamente',font=('Segoe UI',10),bg='#e2efff',fg=MUTED,cursor='hand2'); subtitle.pack(pady=(0,12))
        for w in (zone,title,subtitle):
            w.bind('<Button-1>',lambda e:self.pick_files())
            if dnd: w.drop_target_register('DND_Files'); w.dnd_bind('<<Drop>>',self.drop)
        buttons=tk.Frame(root,bg=BG); buttons.pack(fill='x',padx=22)
        self.add_button(buttons,'Elegir archivos',self.pick_files).pack(side='left',padx=(0,8))
        self.add_button(buttons,'Elegir carpeta',self.pick_folder).pack(side='left',padx=(0,8))
        self.add_button(buttons,'Cambiar destino',self.choose_destination).pack(side='left',padx=(0,8))
        self.add_button(buttons,'Destino automático',self.reset_destination).pack(side='left')
        self.stop_btn=ttk.Button(buttons,text='Detener después del actual',command=self.stop,state='disabled'); self.stop_btn.pack(side='right')
        self.destination=None; self.dest_label=tk.StringVar(value='Destino: AI_Context dentro de la primera carpeta seleccionada (o junto al primer archivo).')
        tk.Label(root,textvariable=self.dest_label,bg=BG,fg=MUTED,font=('Segoe UI',9),anchor='w',wraplength=960,justify='left').pack(fill='x',padx=22,pady=(5,8))
        opt=tk.Frame(root,bg=BG); opt.pack(fill='x',padx=22)
        self.profile=tk.StringVar(value='Equilibrado'); self.ocr=tk.BooleanVar(value=True); self.recursive=tk.BooleanVar(value=True); self.dedup=tk.BooleanVar(value=True); self.chunks=tk.BooleanVar(value=False); self.exact=tk.BooleanVar(value=False); self.zip=tk.BooleanVar(value=False); self.chunk_size=tk.StringVar(value='3000'); self.query=tk.StringVar()
        ttk.Label(opt,text='Perfil de imagen').grid(row=0,column=0,sticky='w',padx=(0,10))
        profile=ttk.Combobox(opt,textvariable=self.profile,values=tuple(core.PROFILES),state='readonly',width=17); profile.grid(row=0,column=1,sticky='w',padx=(0,12)); self.controls.append((profile,'readonly'))
        ttk.Label(opt,text='Fragmentos: límite de tokens').grid(row=0,column=2,sticky='w',padx=(0,6))
        size=ttk.Combobox(opt,textvariable=self.chunk_size,values=('1000','2000','3000','5000','8000'),width=8,state='readonly'); size.grid(row=0,column=3,sticky='w'); self.controls.append((size,'readonly'))
        self.add_check(opt,'OCR local (Tesseract)',self.ocr,1,0,2); self.add_check(opt,'Incluir subcarpetas',self.recursive,1,2,2); self.add_check(opt,'Omitir duplicados idénticos',self.dedup,1,4,2)
        self.add_check(opt,'Crear fragmentos de texto',self.chunks,2,0,2); self.add_check(opt,'Tokens con tiktoken*',self.exact,2,2,2); self.add_check(opt,'Crear ZIP de salida',self.zip,2,4,2)
        ttk.Label(opt,text='Selección de contexto (opcional):').grid(row=3,column=0,columnspan=2,sticky='w',pady=(5,1))
        entry=ttk.Entry(opt,textvariable=self.query); entry.grid(row=3,column=2,columnspan=4,sticky='ew',pady=(5,1)); self.controls.append((entry,'normal')); opt.columnconfigure(5,weight=1)
        tk.Label(root,text='Separá palabras o frases con comas. *tiktoken puede descargar su vocabulario al activarlo por primera vez.',font=('Segoe UI',9),bg=BG,fg=MUTED,anchor='w').pack(fill='x',padx=22,pady=(4,8))
        table=tk.Frame(root,bg=BG); table.pack(fill='both',expand=True,padx=22)
        self.tree=ttk.Treeview(table,columns=('name','status','bytes','tokens','detail'),show='headings',selectmode='browse')
        for col,label,width,anchor in [('name','Archivo',255,'w'),('status','Estado',110,'w'),('bytes','Original → salida',165,'center'),('tokens','Tokens texto',100,'e'),('detail','Detalle / resultado',315,'w')]:
            self.tree.heading(col,text=label); self.tree.column(col,width=width,minwidth=65,anchor=anchor,stretch=col in ('name','detail'))
        for tag,color in [('ok','#186a43'),('warn','#986008'),('error','#ad263b'),('dup','#536782')]: self.tree.tag_configure(tag,foreground=color)
        sb=ttk.Scrollbar(table,orient='vertical',command=self.tree.yview); sb.pack(side='right',fill='y'); self.tree.configure(yscrollcommand=sb.set); self.tree.pack(fill='both',expand=True)
        self.tree.bind('<Double-1>',self.details)
        if dnd: self.tree.drop_target_register('DND_Files'); self.tree.dnd_bind('<<Drop>>',self.drop)
        bottom=tk.Frame(root,bg=BG); bottom.pack(fill='x',padx=22,pady=(10,14))
        self.progress=ttk.Progressbar(bottom,mode='determinate'); self.progress.pack(fill='x')
        self.status=tk.StringVar(value='Listo. Los originales no se modifican.' if dnd else 'Listo. Arrastre no disponible; usá los botones.')
        tk.Label(bottom,textvariable=self.status,bg=BG,fg=INK,font=('Segoe UI',10),anchor='w',justify='left',wraplength=970).pack(fill='x',pady=(7,4))
        actions=tk.Frame(bottom,bg=BG); actions.pack(fill='x')
        self.out_btn=ttk.Button(actions,text='Abrir salida',command=lambda:self.open(self.last_root),state='disabled'); self.out_btn.pack(side='left',padx=(0,7))
        self.rep_btn=ttk.Button(actions,text='Abrir informe',command=lambda:self.open(self.report),state='disabled'); self.rep_btn.pack(side='left',padx=(0,7))
        self.file_btn=ttk.Button(actions,text='Abrir resultado seleccionado',command=self.open_selected,state='disabled'); self.file_btn.pack(side='left')
        self.tree.bind('<<TreeviewSelect>>',lambda e:self.update_selected())
        ttk.Button(actions,text='Ayuda / OCR',command=self.help).pack(side='right')
        root.after(80,self.poll)
    def add_button(self,parent,text,command):
        b=ttk.Button(parent,text=text,command=command); self.controls.append((b,'normal')); return b
    def add_check(self,parent,text,var,row,col,span):
        w=ttk.Checkbutton(parent,text=text,variable=var); w.grid(row=row,column=col,columnspan=span,sticky='w',pady=2,padx=(0,9)); self.controls.append((w,'normal'))
    def help(self): self.open(Path(__file__).resolve().parent/'LEEME.txt')
    def choose_destination(self):
        p=filedialog.askdirectory(title='Elegir carpeta base (se crea AI_Context dentro)')
        if p: self.destination=Path(p)/'AI_Context'; self.dest_label.set('Destino: '+str(self.destination))
    def reset_destination(self):
        self.destination=None; self.dest_label.set('Destino: AI_Context dentro de la primera carpeta seleccionada (o junto al primer archivo).')
    def drop(self,e):
        if self.busy: return 'refuse_drop'
        self.start(self.root.tk.splitlist(e.data)); return 'copy'
    def pick_files(self):
        if self.busy:return
        p=filedialog.askopenfilenames(title='Elegir archivos',filetypes=[('Formatos compatibles',' '.join('*'+e for e in sorted(core.EXTS))),('Todos','*.*')]);
        if p:self.start(p)
    def pick_folder(self):
        if self.busy:return
        p=filedialog.askdirectory(title='Elegir carpeta');
        if p:self.start([p])
    def start(self,paths):
        if self.busy or not paths:return
        first=Path(paths[0]).absolute(); root=(self.destination or ((first if first.is_dir() else first.parent)/'AI_Context')).absolute()
        if core.linklike(root): messagebox.showerror('Destino','La carpeta de salida no puede ser un enlace o junction.'); return
        opts=core.Options(profile=self.profile.get(),ocr=self.ocr.get(),chunks=self.chunks.get(),chunk_size=int(self.chunk_size.get()),exact_tokens=self.exact.get(),dedup=self.dedup.get(),recursive=self.recursive.get(),zip_output=self.zip.get())
        query=self.query.get(); self.busy=True; self.cancel.clear(); self.rows={}; self.report=None; self.last_root=root
        for item in self.tree.get_children(): self.tree.delete(item)
        for w,_ in self.controls:w.configure(state='disabled')
        for w in (self.out_btn,self.rep_btn,self.file_btn):w.configure(state='disabled')
        self.stop_btn.configure(state='normal'); self.progress.configure(value=0,maximum=1); self.status.set('Buscando archivos…'); self.dest_label.set('Destino de este lote: '+str(root))
        def worker():
            try:self.events.put(('done',core.execute(tuple(paths),root,opts,lambda *e:self.events.put(e),self.cancel,query)))
            except Exception as e:self.events.put(('fatal',str(e)))
        threading.Thread(target=worker,daemon=True).start()
    def poll(self):
        try:
            for _ in range(150):
                kind,*args=self.events.get_nowait()
                if kind=='ready':
                    files,ignored=args; self.progress.configure(maximum=max(1,len(files)))
                    for i,(p,relative) in enumerate(files):self.tree.insert('','end',iid=str(i),values=(relative.as_posix(),'Pendiente','','',''))
                    self.status.set(f'{len(files)} archivos encontrados · {len(ignored)} entradas omitidas')
                elif kind=='notice':self.status.set(args[0])
                elif kind=='running':
                    i,name=args; self.tree.set(str(i),'status','Procesando'); self.tree.see(str(i)); self.status.set('Procesando: '+name)
                elif kind=='result':
                    i,row=args; key=str(i); self.rows[key]=row; r=row['result']
                    if r:
                        tag='dup' if row['duplicate'] else ('warn' if r['warnings'] else 'ok'); state='Duplicado' if row['duplicate'] else r['state']; sizes=core.human_bytes(r['source_bytes'])+' → '+core.human_bytes(r['output_bytes']); tokens=str(r['tokens']) if r['tokens'] is not None else '—'; detail=' | '.join(r['warnings']) or str(r['folder']);
                        if r.get('original_dimensions') and not r['warnings']: detail=' × '.join(map(str,r['original_dimensions']))+' → '+' × '.join(map(str,r['output_dimensions']))+' px'
                    else:tag='error'; state='Error'; sizes=tokens='—'; detail=row['error']
                    for col,v in [('status',state),('bytes',sizes),('tokens',tokens),('detail',detail.replace('\n',' ')[:250])]:self.tree.set(key,col,v)
                    self.tree.item(key,tags=(tag,)); self.progress.configure(value=i+1)
                elif kind=='done':
                    result=args[0]
                    if result:
                        self.report=result['report']; self.status.set(f"Listo: {result['processed']} correctos ({result['warnings']} con avisos) · {result['errors']} errores · {result['duplicates']} duplicados · {result['pending']} cancelados · {result['tokens']:,} tokens de texto ({result['method']})."+(' ZIP creado.' if result['zip'] else ''))
                        for key in self.tree.get_children():
                            if self.tree.set(key,'status')=='Pendiente':self.tree.set(key,'status','Cancelado')
                        if result['token_warning']:messagebox.showwarning('Contador',result['token_warning'])
                    else:self.status.set('No se encontraron archivos compatibles. Revisá la carpeta seleccionada.')
                    self.finish()
                elif kind=='fatal':self.status.set('Error general: '+args[0]); self.finish(); messagebox.showerror('Error',args[0])
        except queue.Empty:pass
        self.root.after(80,self.poll)
    def finish(self):
        self.busy=False
        for w,state in self.controls:w.configure(state=state)
        self.stop_btn.configure(state='disabled')
        if self.last_root and self.last_root.exists():self.out_btn.configure(state='normal')
        if self.report:self.rep_btn.configure(state='normal')
        self.update_selected()
    def update_selected(self):
        selected=self.tree.selection(); row=self.rows.get(selected[0]) if selected else None
        self.file_btn.configure(state='normal' if row and row['result'] and not self.busy else 'disabled')
    def open_selected(self):
        selected=self.tree.selection(); row=self.rows.get(selected[0]) if selected else None
        if row and row['result']:self.open(row['result']['folder'])
    def details(self,e):
        row=self.rows.get(self.tree.identify_row(e.y));
        if not row:return
        if not row['result']:messagebox.showerror('Error',row['error']); return
        r=row['result']; messagebox.showinfo('Resultado',row['source']+'\n\n'+str(r['folder'])+'\n\n'+('\n'.join(r['warnings']) or 'Sin avisos.')+'\n\n'+r['token_method'])
    def open(self,p):
        if not p:return
        try:
            if os.name=='nt':os.startfile(str(p))
            elif sys.platform=='darwin':subprocess.Popen(['open',str(p)])
            else:subprocess.Popen(['xdg-open',str(p)])
        except OSError as e:messagebox.showerror('No se pudo abrir',str(e))
    def stop(self):self.cancel.set(); self.stop_btn.configure(state='disabled'); self.status.set('Se detendrá después del archivo actual…')
    def close(self):
        if self.busy:
            if messagebox.askyesno('Procesamiento activo','¿Detener después del archivo actual? La ventana queda abierta hasta que finalice.'):self.stop()
            return
        self.root.destroy()

def main():
    try:
        from tkinterdnd2 import TkinterDnD
        root=TkinterDnD.Tk(); dnd=True
    except (ImportError,RuntimeError,tk.TclError):root=tk.Tk(); dnd=False
    App(root,dnd); root.mainloop()

if __name__=='__main__':main()
