"""Tkinter interface for loading, simulating, solving, and inspecting spectra."""
import json,re,tkinter as tk
import threading,queue
from .ml.inference import predict_confidence,predict_real_pilot_score
from pathlib import Path
from tkinter import ttk,filedialog,messagebox
from .dp_core import solve_clean,print_backtrack
from .dp_scored import solve_scored,default_score,short_edge_score,intensity_score
from .graph import build_graph
from .simulator import simulate_spectrum

DATA=Path(__file__).parent/'data'
SCORES={'Default':default_score,'Short edges':short_edge_score,'Intensity':intensity_score}

def run_gui():
    root=tk.Tk(); root.title('Peptide sequencing from tandem mass spectra'); root.geometry('1180x800')
    top=ttk.Frame(root,padding=8); top.pack(fill='x')
    ttk.Label(top,text='W').grid(row=0,column=0); w_var=tk.StringVar(value='307.0732'); ttk.Entry(top,textvariable=w_var,width=12).grid(row=0,column=1,padx=3)
    ttk.Label(top,text='Peaks (comma-separated)').grid(row=0,column=2); peaks_var=tk.StringVar(value='72.0371,175.0463'); ttk.Entry(top,textvariable=peaks_var,width=36).grid(row=0,column=3,padx=3)
    ttk.Label(top,text='delta').grid(row=0,column=4); delta_var=tk.StringVar(value='0.1'); ttk.Entry(top,textvariable=delta_var,width=7).grid(row=0,column=5)
    ttk.Label(top,text='Algorithm').grid(row=1,column=0); algo=tk.StringVar(value='clean'); ttk.Combobox(top,textvariable=algo,values=['clean','scored'],state='readonly',width=9).grid(row=1,column=1)
    ttk.Label(top,text='Score').grid(row=1,column=2); score_name=tk.StringVar(value='Default'); ttk.Combobox(top,textvariable=score_name,values=list(SCORES),state='readonly',width=16).grid(row=1,column=3,sticky='w')
    ttk.Label(top,text='Peptide to simulate').grid(row=2,column=0); peptide=tk.StringVar(value='ACD'); ttk.Entry(top,textvariable=peptide,width=12).grid(row=2,column=1)
    ttk.Label(top,text='Missing count').grid(row=2,column=2); missing_var=tk.StringVar(value='0'); ttk.Entry(top,textvariable=missing_var,width=6).grid(row=2,column=3,sticky='w')
    ttk.Label(top,text='Noise count').grid(row=2,column=3,padx=(95,0)); noise_var=tk.StringVar(value='0'); ttk.Entry(top,textvariable=noise_var,width=5).grid(row=2,column=4)
    cases=sorted(p.name for p in DATA.glob('*.json') if p.name not in ('real_pilot.json','real_metadata.json')); case_var=tk.StringVar(value='demo_clean.json' if 'demo_clean.json' in cases else (cases[0] if cases else ''))
    ttk.Label(top,text='Sample').grid(row=3,column=0); ttk.Combobox(top,textvariable=case_var,values=cases,state='readonly',width=18).grid(row=3,column=1,sticky='w')
    model_var=tk.StringVar(value='physical')
    ttk.Label(top,text='Mass convention').grid(row=3,column=2)
    ttk.Combobox(top,textvariable=model_var,values=['physical','approximate'],state='readonly',width=16).grid(row=3,column=3,sticky='w')
    confidence_model=tk.StringVar(value='Synthetic (default)')
    ttk.Label(top,text='Confidence model').grid(row=3,column=4)
    ttk.Combobox(top,textvariable=confidence_model,
                 values=['Synthetic (default)','Real pilot (experimental)'],
                 state='readonly',width=24).grid(row=3,column=5,sticky='w')
    status=tk.StringVar(value='Load a sample, paste masses, or simulate a peptide.')
    body=ttk.Panedwindow(root,orient='vertical'); body.pack(fill='both',expand=True,padx=8,pady=5)
    upper=ttk.Panedwindow(body,orient='horizontal'); lower=ttk.Panedwindow(body,orient='horizontal'); body.add(upper,weight=3); body.add(lower,weight=2)
    graph_canvas=tk.Canvas(upper,width=760,height=310,background='white'); upper.add(graph_canvas,weight=3)
    table_frame=ttk.Frame(upper); upper.add(table_frame,weight=2)
    table_text=tk.Text(table_frame,width=36,height=16,wrap='none',font=('Consolas',10)); table_text.pack(fill='both',expand=True)
    horizontal=ttk.Scrollbar(table_frame,orient='horizontal',command=table_text.xview);horizontal.pack(fill='x')
    table_text.configure(xscrollcommand=horizontal.set)
    output_frame=ttk.Frame(lower); lower.add(output_frame,weight=2)
    output=tk.Text(output_frame,height=12); output.pack(side='left',fill='both',expand=True)
    output_scroll=ttk.Scrollbar(output_frame,orient='vertical',command=output.yview)
    output_scroll.pack(side='right',fill='y'); output.configure(yscrollcommand=output_scroll.set)
    log_frame=ttk.Frame(lower); lower.add(log_frame,weight=3)
    log=tk.Text(log_frame,height=12); log.pack(side='left',fill='both',expand=True)
    log_scroll=ttk.Scrollbar(log_frame,orient='vertical',command=log.yview)
    log_scroll.pack(side='right',fill='y'); log.configure(yscrollcommand=log_scroll.set)
    controls=ttk.Frame(root,padding=8); controls.pack(fill='x')
    state={'spectrum':None,'result':None,'graph':None,'steps':[],'step':0,'cells':{},'busy':False,'timer':None}
    def load_sample():
        try:
            data=json.loads((DATA/case_var.get()).read_text(encoding='utf-8')); _populate(data)
        except Exception as exc: messagebox.showerror('Could not load sample',str(exc))
    def choose_file():
        name=filedialog.askopenfilename(filetypes=[('JSON files','*.json')])
        if name:
            try: _populate(json.loads(Path(name).read_text(encoding='utf-8')))
            except Exception as exc: messagebox.showerror('Could not load file',str(exc))
    def _populate(data):
        model_var.set(data.get('mass_model','approximate'))
        w_var.set(str(data['W'])); peaks_var.set(','.join(map(str,data['peaks']))); state['spectrum']=data; status.set(f"Loaded {len(data['peaks'])} peaks.")
    def simulate():
        try:
            count=int(missing_var.get())
            data=simulate_spectrum(peptide.get().strip().upper(),missing_count=count,noise_peaks=int(noise_var.get()),seed=252,mass_model=model_var.get())
            _populate(data); status.set(f"Simulated {data['truth']} with {len(data['peaks'])} observed peaks.")
        except Exception as exc: messagebox.showerror('Could not simulate',str(exc))
    def get_spectrum():
        if state['spectrum'] is not None and model_var.get()==state['spectrum'].get('mass_model','approximate') and w_var.get()==str(state['spectrum']['W']) and peaks_var.get()==','.join(map(str,state['spectrum']['peaks'])): return state['spectrum']
        try: return {'W':float(w_var.get()),'mass_model':model_var.get(),'peaks':[float(x.strip()) for x in peaks_var.get().split(',') if x.strip()]}
        except ValueError: raise ValueError('Enter numeric W and comma-separated peak masses') from None
    def run_solver():
        if state['busy']:return
        try:
            data=get_spectrum();d=float(delta_var.get());selected=algo.get();fn=SCORES[score_name.get()]
            # Validate before starting a background worker. Only the main thread touches Tk.
            build_graph(data,d)
            if state['timer'] is not None:root.after_cancel(state['timer']);state['timer']=None
            state['busy']=True;status.set('Computing DP...');messages=queue.Queue()
            def worker():
                try:messages.put((True,solve_clean(data,d) if selected=='clean' else solve_scored(data,d,fn)))
                except Exception as exc:messages.put((False,exc))
            def poll():
                try:ok,value=messages.get_nowait()
                except queue.Empty:root.after(40,poll);return
                state['busy']=False
                if not ok:messagebox.showerror('Could not solve spectrum',str(value));return
                graph=value['graph'];state.update(spectrum=data,result=value,graph=graph,steps=value['steps'],step=0)
                _show_result(selected,value,graph)
                if selected=='scored':
                    if confidence_model.get()=='Real pilot (experimental)':
                        confidence=predict_real_pilot_score(data,value,d)
                        if confidence['available']:
                            notice=f"Experimental real-pilot model score: {confidence['score']:.1%}\n"
                            notice+=f"Training examples: {confidence['training_rows']}; positive peptide groups: {confidence['positive_groups']}\n"
                            if confidence['cv_brier'] is not None:
                                notice+=f"Grouped CV Brier: {confidence['cv_brier']:.3f}; prevalence baseline: {confidence['prevalence_brier']:.3f}\n"
                            if confidence['in_sample']:
                                notice+='This scan was used for training; this score is in-sample.\n'
                            notice+=confidence['message']+'\n\n'
                        else:notice='Real-pilot model: '+confidence['message']+'\n\n'
                        output.insert('1.0',notice);output.see('1.0')
                    else:
                        confidence=predict_confidence(data,value,d)
                        if confidence['available']:
                            notice=f"Synthetic candidate-set confidence: {confidence['confidence']:.1%}\nModel: {confidence['model']} {confidence['version']}\n{confidence['scope']}\n\n"
                        else:notice='ML: '+confidence['message']+'\n\n'
                        output.insert('1.0',notice);output.see('1.0')
            threading.Thread(target=worker,daemon=True).start();root.after(40,poll)
        except Exception as exc:
            state['busy']=False;messagebox.showerror('Could not solve spectrum',str(exc))
    def _show_result(selected,result,graph):
        table=result['M'] if selected=='clean' else result['Q']
        table_text.delete('1.0','end'); state['cells']={}; table_text.tag_configure('active',background='#ffe38a')
        table_text.insert('end','     '+' '.join(f'{j:>5}' for j in range(len(table)))+'\n')
        for i,row in enumerate(table):
            table_text.insert('end',f'{i:>3}  ')
            for j,value in enumerate(row):
                start=table_text.index('end-1c'); table_text.insert('end',f'{value:5.2f}' if isinstance(value,float) else f'{value:5}'); end=table_text.index('end-1c'); state['cells'][(i,j)]=(start,end); table_text.insert('end',' ')
            table_text.insert('end','\n')
        found=', '.join(result['sequences']) or '(no candidate found)'; score=result.get('score')
        output.delete('1.0','end'); output.insert('end',f'Algorithm: {selected}\nCandidates: {found}\nScore: {score if score is not None else "n/a"}\n')
        output.insert('end',f"Candidate count: {len(result['sequences'])}; output truncated: {result.get('truncated',False)}\n")
        log.delete('1.0','end'); log.insert('end','\n'.join(result['steps'])+'\n\n'); log.insert('end','Backtracking:\n')
        if selected=='clean': log.insert('end','\n'.join(print_backtrack(graph,result['paths'])) or 'No path')
        else: log.insert('end','Path: '+' -> '.join(graph.names[n] for n in result['path']) if result['path'] else 'No path')
        _draw_graph(graph,result.get('paths',[result.get('path',[])])[0] if result.get('paths') else result.get('path',[]))
        status.set('Run complete. Use the step controls to review the DP log.')
    def _draw_graph(graph,path,active_edge=None):
        graph_canvas.delete('all'); width=max(graph_canvas.winfo_width(),740); y=160; left=30; right=width-25
        lo=min(graph.coords); hi=max(graph.coords); span=max(hi-lo,1)
        def xpos(node): return left+(graph.coords[node]-lo)/span*(right-left)
        graph_canvas.create_line(left,y,right,y,fill='#607080',width=2)
        path_edges=set(zip(path,path[1:]))
        for a,b in graph.edges():
            xa,xb=xpos(a),xpos(b); color='#1565c0' if (a,b)==active_edge else ('#d14a3b' if (a,b) in path_edges else '#b7c0ca')
            height=min(70,14+(xb-xa)*.18); graph_canvas.create_arc(xa,y-height,xb,y+height,start=0,extent=180,style='arc',outline=color,width=2 if color=='#d14a3b' else 1)
            if xb-xa>36 and ((a,b) in path_edges or (a,b)==active_edge): graph_canvas.create_text((xa+xb)/2,y-height-8,text='/'.join(graph.edge_labels(a,b)[:2]),font=('Arial',9),fill=color)
        for i,(coord,name,_,_) in enumerate(graph.nodes):
            x=xpos(i); graph_canvas.create_oval(x-4,y-4,x+4,y+4,fill='#1b5f8a',outline=''); graph_canvas.create_text(x,y+15,text=name,font=('Arial',8)); graph_canvas.create_text(x,y+30,text=f'{coord:.1f}',font=('Arial',7))
        graph_canvas.create_text(left,15,anchor='w',text='NC-spectrum graph: red arcs are on the selected path',font=('Arial',10,'bold'))
    def replay(offset):
        if state['result'] is None: return
        state['step']=max(0,min(len(state['steps'])-1,state['step']+offset)); line=state['steps'][state['step']] if state['steps'] else 'No DP steps'
        log.see(f'{state["step"]+1}.0'); status.set(line)
        for start,end in state['cells'].values(): table_text.tag_remove('active',start,end)
        match=re.search(r'(?:M|Q)\((\d+),\s*(\d+)\)',line)
        if match:
            cell=tuple(map(int,match.groups()))
            if cell in state['cells']: table_text.tag_add('active',*state['cells'][cell])
        edge=re.search(r'([xy]\d+)\s*[-Ã¢â€ â€™]+>\s*([xy]\d+)',line)
        if edge and edge.group(1) in state['graph'].lookup and edge.group(2) in state['graph'].lookup:
            graph=state['graph']; active=(graph.lookup[edge.group(1)],graph.lookup[edge.group(2)])
            path=state['result'].get('path',[])
            if not path and state['result'].get('paths'): path=state['result']['paths'][0]
            _draw_graph(graph,path,active)
    def play():
        if state['step']<len(state['steps'])-1:
            replay(1);state['timer']=root.after(450,play)
        else:state['timer']=None
    def run_all():
        rows=[]
        try:
            for case in cases:
                data=json.loads((DATA/case).read_text(encoding='utf-8'))
                result=solve_clean(data,float(delta_var.get())) if algo.get()=='clean' else solve_scored(data,float(delta_var.get()),SCORES[score_name.get()])
                found=', '.join(result['sequences']) or '-'; truth=data.get('truth',''); rows.append((case,truth,found,'yes' if truth in result['sequences'] else 'no'))
            message='Case                 Expected    Found                         Correct\n'+'\n'.join(f'{a:20} {b:10} {c:30} {d}' for a,b,c,d in rows)
            output.delete('1.0','end'); output.insert('end',message); status.set('Finished all sample cases.')
        except Exception as exc: messagebox.showerror('Could not run all cases',str(exc))
    for text,command in [('Open JSON...',choose_file),('Load sample',load_sample),('Simulate',simulate),('Run',run_solver),('Run all',run_all),('Previous step',lambda:replay(-1)),('Next step',lambda:replay(1)),('Play',play)]: ttk.Button(controls,text=text,command=command).pack(side='left',padx=3)
    ttk.Label(root,textvariable=status,relief='sunken',anchor='w').pack(fill='x',side='bottom')
    if cases: load_sample()
    root.mainloop()
