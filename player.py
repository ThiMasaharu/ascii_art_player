import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import yt_dlp

# Paleta de caracteres ASCII ordenada do mais escuro para o mais claro
ASCII_CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

class AsciiVideoPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("ASCII Art Video Player")
        self.root.geometry("500x350")
        self.root.configure(bg="#2b2b2b")
        
        # Variáveis de controle
        self.source_var = tk.StringVar(value="webcam")
        self.youtube_url_var = tk.StringVar()
        self.is_playing = False
        self.play_thread = None
        self.terminal_window = None

        self._setup_styles()
        self._build_gui()

    def _setup_styles(self):
        """Configura um tema escuro e moderno para o Tkinter"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configurações de cores e fontes
        style.configure("TFrame", background="#2b2b2b")
        style.configure("TLabel", background="#2b2b2b", foreground="#ffffff", font=("Segoe UI", 11))
        style.configure("TRadiobutton", background="#2b2b2b", foreground="#ffffff", font=("Segoe UI", 10))
        style.configure("TEntry", fieldbackground="#3c3c3c", foreground="#ffffff", borderwidth=0)
        
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), background="#007acc", foreground="white")
        style.map("Accent.TButton", background=[("active", "#005999")])
        
        style.configure("Danger.TButton", font=("Segoe UI", 10, "bold"), background="#cc3300", foreground="white")
        style.map("Danger.TButton", background=[("active", "#992600")])

    def _build_gui(self):
        """Constrói a interface de usuário"""
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(expand=True, fill=tk.BOTH)

        # Título
        title_lbl = ttk.Label(main_frame, text="Conversor de Vídeo para ASCII", font=("Segoe UI", 16, "bold"))
        title_lbl.pack(pady=(0, 20))

        # Opções de Fonte
        source_frame = ttk.Frame(main_frame)
        source_frame.pack(fill=tk.X, pady=5)
        
        ttk.Radiobutton(source_frame, text="Webcam", variable=self.source_var, value="webcam", command=self._toggle_url_entry).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Radiobutton(source_frame, text="YouTube", variable=self.source_var, value="youtube", command=self._toggle_url_entry).pack(side=tk.LEFT)

        # Entrada do YouTube
        self.url_frame = ttk.Frame(main_frame)
        ttk.Label(self.url_frame, text="URL do Vídeo:").pack(anchor=tk.W)
        self.url_entry = ttk.Entry(self.url_frame, textvariable=self.youtube_url_var, width=50)
        self.url_entry.pack(fill=tk.X, pady=5)
        # Ocultar o frame de URL inicialmente
        self._toggle_url_entry()

        # Botões
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=30)

        self.btn_start = ttk.Button(btn_frame, text="▶ Iniciar Arte", style="Accent.TButton", command=self.start_art)
        self.btn_start.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))

        self.btn_cancel = ttk.Button(btn_frame, text="⏹ Cancelar Arte", style="Danger.TButton", command=self.stop_art, state=tk.DISABLED)
        self.btn_cancel.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

        btn_close = ttk.Button(btn_frame, text="✖ Fechar", command=self.root.quit)
        btn_close.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(5, 0))

    def _toggle_url_entry(self):
        if self.source_var.get() == "youtube":
            self.url_frame.pack(fill=tk.X, pady=15, after=self.root.winfo_children()[0].winfo_children()[1])
        else:
            self.url_frame.pack_forget()

    def get_youtube_stream_url(self, url):
        """Extrai a URL direta do stream usando yt-dlp."""
        ydl_opts = {
            'format': 'best[height<=480]', # 480p para poupar CPU
            'quiet': True,
            'no_warnings': True
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info.get('url', None)
        except Exception as e:
            messagebox.showerror("Erro no YouTube", f"Não foi possível extrair o vídeo:\n{e}")
            return None

    def create_terminal_window(self):
        """Cria uma nova janela simulando um terminal clássico."""
        if self.terminal_window is not None and tk.Toplevel.winfo_exists(self.terminal_window):
            self.terminal_window.destroy()

        self.terminal_window = tk.Toplevel(self.root)
        self.terminal_window.title("ASCII Terminal")
        self.terminal_window.configure(bg="black")
        
        # Label é muito mais rápido que Text widget para atualizar 30x por segundo sem piscar
        self.ascii_label = tk.Label(
            self.terminal_window, 
            bg="black", 
            fg="#727e72",
            font=("Consolas", 6), # Fonte monoespaçada pequena
            justify=tk.LEFT,
            padx=10,
            pady=10
        )
        self.ascii_label.pack(expand=True, fill=tk.BOTH)
        
        # Se a janela do terminal for fechada pelo [X]
        self.terminal_window.protocol("WM_DELETE_WINDOW", self.stop_art)

    def process_video(self, source_path):
        """Loop principal de conversão de vídeo para ASCII."""
        cap = cv2.VideoCapture(source_path)
        
        if not cap.isOpened():
            messagebox.showerror("Erro de Vídeo", "Não foi possível abrir a fonte de vídeo.")
            self.stop_art()
            return

        # Obter FPS para sincronizar o vídeo em tempo real
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps == 0 or np.isnan(fps):
            fps = 30
        frame_delay = 1.0 / fps

        # Configurações da grelha de texto
        NEW_WIDTH = 120 # Largura em caracteres da arte final
        
        while self.is_playing:
            start_time = time.time()
            ret, frame = cap.read()
            
            if not ret:
                break # Fim do vídeo
                
            # 1. Converter para Tons de Cinza
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # 2. Corrigir Aspect Ratio
            height, width = gray_frame.shape
            aspect_ratio = height / width
            # Multiplicamos por 0.5 pois um caractere monoespaçado é ~2x mais alto que largo
            new_height = int(NEW_WIDTH * aspect_ratio * 0.5) 
            
            # 3. Redimensionar imagem
            resized_frame = cv2.resize(gray_frame, (NEW_WIDTH, new_height))
            
            # 4. Mapear Pixels para Caracteres ASCII
            # Normalizamos o valor do pixel (0-255) para o índice do array de caracteres (0-69)
            indices = (resized_frame / 255.0 * (len(ASCII_CHARS) - 1)).astype(np.int8)
            
            # Construir a string final (uma lista de strings por linha, unida por \n)
            ascii_frame = "\n".join("".join(ASCII_CHARS[pixel] for pixel in row) for row in indices)
            
            # Atualizar GUI de forma thread-safe
            if self.is_playing and self.terminal_window.winfo_exists():
                # Usa 'after' para passar a atualização para a thread principal do Tkinter
                self.ascii_label.after(0, self.ascii_label.config, {'text': ascii_frame})
            
            # 5. Manter o tempo real do vídeo
            elapsed = time.time() - start_time
            time_to_sleep = frame_delay - elapsed
            if time_to_sleep > 0:
                time.sleep(time_to_sleep)

        cap.release()
        if self.is_playing: # Se saiu do loop porque o vídeo acabou
            self.stop_art()

    def start_art(self):
        source_type = self.source_var.get()
        source_path = 0 # Default para Webcam

        if source_type == "youtube":
            url = self.youtube_url_var.get().strip()
            if not url:
                messagebox.showwarning("Aviso", "Por favor, insira uma URL do YouTube.")
                return
            
            # Extrair a URL na thread principal trava a UI.
            self.btn_start.config(text="Carregando...", state=tk.DISABLED)
            self.root.update()
            
            stream_url = self.get_youtube_stream_url(url)
            if not stream_url:
                self.btn_start.config(text="▶ Iniciar Arte", state=tk.NORMAL)
                return
            source_path = stream_url

        self.is_playing = True
        self.btn_start.config(text="▶ Iniciar Arte", state=tk.DISABLED)
        self.btn_cancel.config(state=tk.NORMAL)
        
        self.create_terminal_window()
        
        # Inicia a thread de processamento para não congelar a GUI
        self.play_thread = threading.Thread(target=self.process_video, args=(source_path,), daemon=True)
        self.play_thread.start()

    def stop_art(self):
        self.is_playing = False
        
        if self.terminal_window is not None and tk.Toplevel.winfo_exists(self.terminal_window):
            self.terminal_window.destroy()
            
        self.btn_start.config(text="▶ Iniciar Arte", state=tk.NORMAL)
        self.btn_cancel.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = AsciiVideoPlayer(root)
    root.mainloop()