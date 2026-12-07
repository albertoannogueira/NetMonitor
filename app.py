import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from queue import Queue, Empty, Full
from threading import Event, Thread
from core import FIELDS, demo, decode, filtered, stats, export

class App:
    def __init__(self, root):
        self.root=root; root.title('NetMonitor | Análise de pacotes'); root.geometry('1100x680')
        self.rows=[]; self.q=Queue(5000); self.stop=Event(); self.worker=None; self.i=0; self.mode=''; self.running=False
        self.filter=tk.StringVar(value='TODOS'); self.status=tk.StringVar(value='Pronto'); self.summary=tk.StringVar()
        bar=ttk.Frame(root,padding=10); bar.pack(fill='x')
        for label,cmd in [('Demonstração',self.start_demo),('Captura real',self.start_real),('Parar',self.halt),('Exportar CSV',self.save)]: ttk.Button(bar,text=label,command=cmd).pack(side='left',padx=4)
        ttk.Label(bar,text='Interface:').pack(side='left',padx=5)
        self.iface=ttk.Combobox(bar,width=24,state='readonly'); self.iface.pack(side='left')
        try:
            from scapy.all import conf
            self.interfaces=list(conf.ifaces.values()); self.iface['values']=[x.description for x in self.interfaces]; self.iface.current(0)
        except Exception: self.interfaces=[]
        ttk.Label(root,textvariable=self.status,padding=8).pack(anchor='w')
        f=ttk.Frame(root); f.pack(fill='x',padx=10); ttk.Label(f,text='Protocolo:').pack(side='left')
        c=ttk.Combobox(f,textvariable=self.filter,values=['TODOS','TCP','UDP','ICMP','OUTROS'],state='readonly',width=12); c.pack(side='left'); c.bind('<<ComboboxSelected>>',lambda e:self.refresh())
        ttk.Label(f,textvariable=self.summary).pack(side='right')
        frame=ttk.Frame(root); frame.pack(fill='both',expand=True,padx=10,pady=8)
        self.tree=ttk.Treeview(frame,columns=FIELDS,show='headings'); scroll=ttk.Scrollbar(frame,command=self.tree.yview); self.tree.configure(yscrollcommand=scroll.set); scroll.pack(side='right',fill='y'); self.tree.pack(fill='both',expand=True)
        for k,w in zip(FIELDS,[85,90,200,200,100,100,80]): self.tree.heading(k,text=k.replace('_',' ').title()); self.tree.column(k,width=w,anchor='center')
        self.chart=tk.Canvas(root,height=150,bg='white',highlightthickness=0); self.chart.pack(fill='x',padx=10,pady=8)
        root.protocol('WM_DELETE_WINDOW',self.close); self.refresh(); root.after(200,self.tick)
    def begin(self,mode):
        if self.running or (self.worker and self.worker.is_alive()): messagebox.showinfo('NetMonitor','Pare a sessão e aguarde um instante.'); return False
        self.rows.clear(); self.q=Queue(5000); self.stop=Event(); self.i=0; self.mode=mode; self.running=True; self.status.set(mode+' em andamento'); self.refresh(); return True
    def start_demo(self): self.begin('SIMULAÇÃO')
    def start_real(self):
        if not self.interfaces or self.iface.current()<0: messagebox.showerror('Captura','Instale Scapy e Npcap e reinicie o programa.'); return
        if not self.begin('CAPTURA REAL'): return
        iface=self.interfaces[self.iface.current()]
        def capture():
            try:
                from scapy.all import sniff
                def receive(pkt):
                    row=decode(pkt)
                    if row:
                        try: self.q.put_nowait(row)
                        except Full: pass
                while not self.stop.is_set(): sniff(iface=iface,prn=receive,store=False,timeout=1)
            except Exception as e:
                self.q.put(('ERRO',str(e)))
        self.worker=Thread(target=capture,daemon=True); self.worker.start()
    def halt(self): self.running=False; self.stop.set(); self.status.set(self.mode+' — encerrada')
    def tick(self):
        changed=False
        if self.running and self.mode=='SIMULAÇÃO': self.rows.append(demo(self.i)); self.i+=1; changed=True
        for _ in range(500):
            try: r=self.q.get_nowait()
            except Empty: break
            if r[0]=='ERRO': self.halt(); messagebox.showerror('Captura',r[1]); continue
            self.rows.append(r); changed=True
        if changed: self.rows=self.rows[-5000:]; self.refresh()
        self.root.after(200,self.tick)
    def refresh(self):
        rows=filtered(self.rows,self.filter.get()); counts,total=stats(self.rows)
        self.summary.set(f'Retidos: {len(self.rows)} | Bytes: {total} | Filtrados: {len(rows)}')
        self.tree.delete(*self.tree.get_children())
        for r in reversed(rows[-300:]): self.tree.insert('', 'end',values=r)
        self.chart.delete('all'); maximum=max(counts.values(),default=1)
        for i,p in enumerate(['TCP','UDP','ICMP','OUTROS']):
            x=15+i*33; y=20+i*32; self.chart.create_text(10,y,anchor='w',text=p); self.chart.create_rectangle(90,y-9,90+650*counts[p]/maximum,y+9,fill='#2878a8',outline=''); self.chart.create_text(100+650*counts[p]/maximum,y,anchor='w',text=str(counts[p]))
    def save(self):
        path=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')],initialfile=self.mode.lower().replace(' ','_')+'.csv')
        if path:
            try: export(path,filtered(self.rows,self.filter.get())); messagebox.showinfo('Exportação','CSV salvo.')
            except OSError as e: messagebox.showerror('Exportação',str(e))
    def close(self): self.stop.set(); self.root.destroy()
if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()
