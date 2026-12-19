"""Optional real Tk callback/animation smoke test; opens then closes a window.
Run: python -m peptide_dp.gui_smoke. Requires working desktop Tk and Pillow.
"""
import json,time
from pathlib import Path
import tkinter as tk
from . import gui

try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except (AttributeError,OSError):
    pass

def run():
    original=tk.Tk;errors=[];evidence={};captured={}
    gui.messagebox.showerror=lambda *args:errors.append(args)
    def factory():
        root=original();captured['root']=root;original_loop=root.mainloop
        def check():
            def walk(w):
                for c in w.winfo_children():yield c;yield from walk(c)
            widgets=list(walk(root));buttons={str(w.cget('text')):w for w in widgets if w.winfo_class()=='TButton'}
            combos=[w for w in widgets if w.winfo_class()=='TCombobox']
            algorithm=next(w for w in combos if tuple(w.cget('values'))==('clean','scored'))
            algorithm.set('scored');buttons['Run'].invoke()
            deadline=time.monotonic()+15
            def finished():
                output='\n'.join(w.get('1.0','end') for w in widgets if w.winfo_class()=='Text')
                if 'Synthetic candidate-set confidence:' not in output and time.monotonic()<deadline:
                    root.after(50,finished);return
                evidence['confidence_displayed']='Synthetic candidate-set confidence:' in output
                buttons['Next step'].invoke();buttons['Previous step'].invoke()
                # Repeated next-step clamps at the final cell; Play must stop there.
                for _ in range(200):buttons['Next step'].invoke()
                buttons['Play'].invoke();evidence['errors']=errors
                evidence['remaining_after_callbacks']=len(root.tk.call('after','info'))
                try:
                    from PIL import ImageGrab
                    root.attributes('-topmost',True);root.lift();root.focus_force();root.update()
                    time.sleep(.4)  # let the desktop compositor present this window
                    x,y=root.winfo_rootx(),root.winfo_rooty()
                    ImageGrab.grab(bbox=(x,y,x+root.winfo_width(),y+root.winfo_height())).save(Path(__file__).parent/'deliverables'/'gui_verified.png')
                    evidence['screenshot']='deliverables/gui_verified.png'
                except ImportError:evidence['screenshot']='Pillow unavailable'
                (Path(__file__).parent/'results'/'gui_verification.json').write_text(json.dumps(evidence,indent=2))
                print(evidence);root.after(200,root.destroy)
            root.after(100,finished)
        root.mainloop=lambda:(root.after(250,check),original_loop())
        return root
    gui.tk.Tk=factory
    try:gui.run_gui()
    finally:gui.tk.Tk=original
    assert not errors and evidence.get('confidence_displayed')

if __name__=='__main__':run()
