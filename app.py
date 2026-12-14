import json
import queue
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from inspector import inspect


def main():
    root = tk.Tk()
    root.title('KENI Video Inspector')
    root.geometry('780x560')
    root.minsize(480, 360)
    root.configure(bg='#131820')
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('TFrame', background='#131820')
    style.configure('TLabel', background='#131820', foreground='#e4ebf5')
    style.configure('TCheckbutton', background='#131820', foreground='#e4ebf5')
    frame = ttk.Frame(root, padding=20)
    frame.pack(fill='both', expand=True)
    ttk.Label(frame, text='KENI Video Inspector', font=('Segoe UI', 20, 'bold')).pack(anchor='w')
    ttk.Label(frame, text='Offline • Read-only • Video and audio diagnostics').pack(anchor='w', pady=(4, 16))
    decode = tk.BooleanVar(value=False)
    ttk.Checkbutton(frame, text='Deep decode check (may take several minutes)', variable=decode).pack(anchor='w')
    controls = ttk.Frame(frame)
    controls.pack(fill='x', pady=10)
    status = tk.StringVar(value='Choose a video to begin.')
    ttk.Label(frame, textvariable=status, wraplength=650).pack(anchor='w')
    output = tk.Text(frame, bg='#1e2632', fg='#e4ebf5', insertbackground='white', relief='flat', wrap='word', padx=10, pady=10)
    output.pack(fill='both', expand=True, pady=(10, 0))
    output.config(state='disabled')
    results = queue.Queue()
    latest = None

    def worker(path, deep):
        try: results.put((inspect(path, deep), None))
        except Exception as exc: results.put((None, str(exc)))

    def choose():
        path = filedialog.askopenfilename(title='Choose video', filetypes=[('Video files', '*.mp4 *.mov *.mkv *.avi *.webm *.m4v'), ('All files', '*')])
        if not path: return
        choose_button.config(state='disabled')
        save_button.config(state='disabled')
        status.set('Analyzing…')
        threading.Thread(target=worker, args=(path, decode.get()), daemon=True).start()

    def save():
        if latest is None: return
        path = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON report', '*.json')])
        if path:
            try:
                with open(path, 'w', encoding='utf-8') as file: json.dump(latest, file, indent=2, ensure_ascii=False)
            except OSError as exc: messagebox.showerror('Save failed', str(exc))

    def poll():
        nonlocal latest
        try: report, error = results.get_nowait()
        except queue.Empty: pass
        else:
            latest = report
            output.config(state='normal')
            output.delete('1.0', 'end')
            output.insert('1.0', error or json.dumps(report, indent=2, ensure_ascii=False))
            output.config(state='disabled')
            status.set('Analysis failed.' if error else 'Analysis complete.')
            choose_button.config(state='normal')
            save_button.config(state='disabled' if error else 'normal')
        root.after(150, poll)

    choose_button = ttk.Button(controls, text='Open video', command=choose)
    choose_button.pack(side='left')
    save_button = ttk.Button(controls, text='Save JSON report', command=save, state='disabled')
    save_button.pack(side='left', padx=8)
    root.after(150, poll)
    root.mainloop()


if __name__ == '__main__': main()
