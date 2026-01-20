import tkinter as tk
import os, json, random
from tkinter import ttk, messagebox, scrolledtext, filedialog
from datetime import datetime
from app_logic import HealthCalculator, RecommendationEngine, DataStorage, PDFGenerator

# ============== UI HELPER CLASSES ==============
# ============== UI HELPER CLASSES ==============
class RoundedBase(tk.Canvas):
    def __init__(self, parent, width, height, corner_radius, padding=0, color="white", bg_color="white"):
        tk.Canvas.__init__(self, parent, borderwidth=0, relief="flat", highlightthickness=0, bg=bg_color)
        self.width, self.height, self.padding, self.color = width, height, padding, color
        self.corner_radius = min(corner_radius, width/2, height/2)
        self.configure(width=width + (2*padding), height=height + (2*padding))
        self._draw()

    def _draw(self):
        self.delete("all")
        self._round_rect(self.padding, self.padding, self.width+self.padding, self.height+self.padding, self.corner_radius, fill=self.color, outline=self.color)

    def _round_rect(self, x1, y1, x2, y2, r=25, **kwargs):
        pts = [x1+r, y1, x1+r, y1, x2-r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y1+r, x2, y2-r, x2, y2-r, x2, y2, x2-r, y2, x2-r, y2, x1+r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y2-r, x1, y1+r, x1, y1+r, x1, y1]
        return self.create_polygon(pts, **kwargs, smooth=True)

class RoundedButton(RoundedBase):
    def __init__(self, parent, width, height, corner_radius, padding=0, color="#6C63FF", fg="white", text="", command=None, bg="white"):
        super().__init__(parent, width, height, corner_radius, padding, color, bg)
        self.command, self.text, self.fg = command, text, fg
        self.create_text((width/2)+padding, (height/2)+padding, text=text, fill=fg, font=('Segoe UI', 10, 'bold'))
        for e, f in [("<ButtonPress-1>", self._on_press), ("<ButtonRelease-1>", self._on_release)]: self.bind(e, f)

    def _on_press(self, e): self.configure(relief="sunken"); self.command() if self.command else None
    def _on_release(self, e): self.configure(relief="flat")

class RoundedFrame(RoundedBase):
    def __init__(self, parent, width, height, corner_radius, bg_color, color="white", padding=0):
        super().__init__(parent, width, height, corner_radius, padding, color, bg_color)

# ============== LOGIN WINDOW ==============
# ============== LOGIN WINDOW ==============
class LoginWindow:
    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success
        self.root.title("Welcome Back")
        self.root.geometry("900x600")
        self.root.configure(bg='white')
        
        # Data User (Simpel JSON)
        # Fix: Use absolute path to ensure file is found regardless of CWD
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.users_file = os.path.join(base_dir, 'users.json')
        self.load_users()
        
        self.is_register_mode = False
        self.setup_ui()
        
    def load_users(self):
        if not os.path.exists(self.users_file):
            with open(self.users_file, 'w') as f:
                json.dump({'admin': 'admin'}, f)
        
        try:
            with open(self.users_file, 'r') as f:
                self.users = json.load(f)
        except:
            self.users = {}
            
    def save_users(self):
        with open(self.users_file, 'w') as f:
            json.dump(self.users, f)

    def setup_ui(self):
        # Split Layout: Left (Art) & Right (Form)
        
        # --- LEFT SIDE (Art) ---
        # Update color to Indigo #6366F1
        left_frame = tk.Frame(self.root, bg='#6366F1', width=450)
        left_frame.pack(side='left', fill='both')
        left_frame.pack_propagate(False)
        
        tk.Label(left_frame, text="CALORA", font=('Segoe UI', 32, 'bold'), 
                bg='#6366F1', fg='white').pack(pady=(150, 10))
        
        tk.Label(left_frame, text="Your Daily Health Companion", font=('Segoe UI', 14), 
                bg='#6366F1', fg='#E0E0E0').pack()
                
        tk.Label(left_frame, text="●  Track BMI\n●  Monitor Calories\n●  Get Recommendations", 
                font=('Segoe UI', 12), justify='left', bg='#6366F1', fg='#E0E0E0').pack(pady=40)

        # --- RIGHT SIDE (Form) ---
        self.right_frame = tk.Frame(self.root, bg='white', width=450)
        self.right_frame.pack(side='right', fill='both', expand=True)
        
        self.render_form()
        
    def render_form(self):
        # Clear existing
        for w in self.right_frame.winfo_children(): w.destroy()
        
        container = tk.Frame(self.right_frame, bg='white', padx=40)
        container.place(relx=0.5, rely=0.5, anchor='center', width=350)
        
        # Title
        t_text = "Create Account" if self.is_register_mode else "Login Account"
        tk.Label(container, text=t_text, font=('Segoe UI', 24, 'bold'), bg='white', fg='#333').pack(anchor='w', pady=(0, 20))
        
        # Inputs
        self.user_entry = self._add_entry(container, "Username")
        self.pass_entry = self._add_entry(container, "Password", show='•', pady_lbl=(15,0))
        if self.is_register_mode:
            self.confirm_pass_entry = self._add_entry(container, "Confirm Password", show='•', pady_lbl=(15,0))
        
        # Button
        b_text, cmd = ("SIGN UP", self.do_register) if self.is_register_mode else ("LOGIN", self.do_login)
        RoundedButton(container, width=270, height=45, corner_radius=22, color='#6366F1', fg='white', text=b_text, command=cmd, bg='white').pack(pady=30)
        
        # Link
        lf = tk.Frame(container, bg='white'); lf.pack()
        t1, t2 = ("Already have an account? ", "Login here") if self.is_register_mode else ("Don't have an account? ", "Sign Up")
        tk.Label(lf, text=t1, bg='white', fg='#888').pack(side='left')
        lbl = tk.Label(lf, text=t2, bg='white', fg='#6366F1', cursor='hand2', font=('Segoe UI', 10, 'bold'))
        lbl.bind("<Button-1>", lambda e: self.toggle_mode()); lbl.pack(side='left')

    def _add_entry(self, parent, label, show=None, pady_lbl=(0,0)):
        tk.Label(parent, text=label, font=('Segoe UI', 10, 'bold'), bg='white', fg='#475569').pack(anchor='w', pady=pady_lbl)
        e = tk.Entry(parent, font=('Segoe UI', 12), bd=0, bg='#F1F5F9', fg='#1E293B', show=show)
        e.pack(fill='x', pady=5, ipady=8)
        return e

    def toggle_mode(self):
        self.is_register_mode = not self.is_register_mode
        self.render_form()

    def do_login(self):
        u = self.user_entry.get().strip()
        p = self.pass_entry.get().strip()
        
        if u in self.users and self.users[u] == p:
            self.root.destroy()
            self.on_success()
        else:
            messagebox.showerror("Login Gagal", "Username atau Password salah!")
            
    def do_register(self):
        u = self.user_entry.get().strip()
        p = self.pass_entry.get().strip()
        pc = self.confirm_pass_entry.get().strip()
        
        if not u or not p:
            messagebox.showwarning("Info", "Isi Username dan Password!")
            return
            
        if p != pc:
            messagebox.showerror("Error", "Konfirmasi password tidak cocok!")
            return
            
        if u in self.users:
            messagebox.showerror("Error", "Username sudah terdaftar!")
        else:
            self.users[u] = p
            self.save_users()
            messagebox.showinfo("Sukses", "Akun berhasil dibuat! Silakan login.")
            self.toggle_mode() # Switch back to login

# ============== MAIN APP ==============
# ============== MAIN APP ==============
class HealthTrackerApp:
    def __init__(self, root, on_logout=None):
        self.root = root
        self.on_logout = on_logout
        self.root.title("✨ Calora- Modern Health Tracker")
        self.root.geometry("1480x850")
        self.root.configure(bg='#F8FAFC') # Clean slate background
        
        # MODERN GLASS/VIBRANT Code Palette
        self.colors = {
            'sidebar_bg': '#FFFFFF',
            'sidebar_fg': '#64748B',          # Slate 500
            'active_bg': '#6366F1',           # Indigo 500
            'active_fg': 'white',
            'hover_bg': '#F1F5F9',            # Slate 100
            'inactive_fg': '#64748B',
            'primary': '#6366F1',             # Indigo
            'secondary': '#10B981',           # Emerald
            'accent': '#F43F5E',              # Rose
            'bg_main': '#F8FAFC',             # Slate 50
            'text_main': '#1E293B',           # Slate 800
            'card_bg': '#FFFFFF',
            'green_theme': '#059669',         # Emerald 600
            'blue_theme': '#2563EB',          # Blue 600
        }
        
        # Styles
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Card.TFrame', background='white', relief='flat')
        style.configure('Sidebar.TFrame', background='white')
        
        self.calculator = HealthCalculator()
        self.recommender = RecommendationEngine()
        self.storage = DataStorage()
        self.pdf_generator = PDFGenerator()
        
        # Variables
        self.nama_var = tk.StringVar()
        self.umur_var = tk.StringVar()
        self.tinggi_var = tk.StringVar()
        self.berat_var = tk.StringVar()
        self.jenis_kelamin_var = tk.StringVar(value='Pria')
        self.aktivitas_var = tk.StringVar()
        self.target_var = tk.StringVar()
        self.chart_var = tk.StringVar(value='BMI')
        
        self.last_data = None
        self.last_makanan = None
        self.last_olahraga = None
        
        # UI State
        self.frames = {}
        self.nav_buttons = {}
        
        # Data Fakta Unik
        self.facts = [
            "Tidur kurang dari 7 jam bisa meningkatkan risiko obesitas.",
            "Dehidrasi ringan (1-2%) sudah bisa menurunkan konsentrasi otak.",
            "Jalan kaki 30 menit sehari mengurangi risiko depresi hingga 40%.",
            "Makan perlahan membantu otak menyadari rasa kenyang lebih cepat.",
            "Otot membakar kalori 3x lebih banyak daripada lemak saat istirahat.",
            "Gula tambahan adalah penyebab utama penuaan dini pada kulit.",
            "Minum air sebelum makan bisa membantu menurunkan berat badan."
        ]
        
        self.setup_modern_layout()
        self.show_view('home')
        
        # Show Guide on Startup
        self.root.after(500, self.show_startup_guide)
        
    def logout(self):
        if messagebox.askyesno("Logout", "Yakin ingin keluar?"):
            # Cancel timer to prevent errors
            if hasattr(self, 'fact_timer'):
                self.root.after_cancel(self.fact_timer)
            
            # Use callback if exists (wrapper handles destroy), otherwise destroy manually
            if self.on_logout: 
                self.on_logout()
            else:
                self.root.destroy()

    # --- UI HELPERS ---
    def add_label(self, parent, text, size=10, weight='normal', color='#1E293B', pady=0, anchor='w', bg_color='white'):
        tk.Label(parent, text=text, font=('Segoe UI', size, weight), bg=bg_color, fg=color).pack(anchor=anchor, pady=pady)
        return None

    def create_card(self, parent, pady=20, padx=20):
        c = tk.Frame(parent, bg='white', padx=padx, pady=pady)
        c.config(highlightbackground='#E2E8F0', highlightthickness=1)
        return c

    def create_btn(self, parent, text, cmd, bg='#6366F1', fg='white', pady=10, width=220):
        try: parent_bg = parent.cget('bg')
        except: parent_bg = 'white'
        btn = RoundedButton(parent, width=width, height=45, corner_radius=22, color=bg, fg=fg, text=text, command=cmd, bg=parent_bg)
        btn.pack(pady=pady)
        return btn


    def show_startup_guide(self):
        guide = tk.Toplevel(self.root)
        guide.title("Panduan Penggunaan - ")
        guide.overrideredirect(True) # Frameless
        guide.geometry("700x550")
        
        # Center the popup
        x = self.root.winfo_x() + (self.root.winfo_width()//2) - 350
        y = self.root.winfo_y() + (self.root.winfo_height()//2) - 275
        guide.geometry(f"700x550+{x}+{y}")
        
        # Main Container (Border)
        main_frame = tk.Frame(guide, bg='white', highlightbackground='#4318FF', highlightthickness=2)
        main_frame.pack(fill='both', expand=True)
        
        # --- Custom Header (Draggable) ---
        header = tk.Frame(main_frame, bg='#4318FF', height=60)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        # Drag Logic
        def start_move(event):
            guide.x = event.x
            guide.y = event.y
        def do_move(event):
            deltax = event.x - guide.x
            deltay = event.y - guide.y
            x = guide.winfo_x() + deltax
            y = guide.winfo_y() + deltay
            guide.geometry(f"+{x}+{y}")
            
        header.bind("<Button-1>", start_move)
        header.bind("<B1-Motion>", do_move)
        
        # Title
        tk.Label(header, text="Selamat Datang di CALORA", font=('Segoe UI', 14, 'bold'), 
                bg='#4318FF', fg='white').pack(expand=True)
        
        # --- Content ---
        content_frame = tk.Frame(main_frame, bg='white', padx=30, pady=20)
        content_frame.pack(fill='both', expand=True)
        
        tk.Label(content_frame, text="Panduan Singkat Penggunaan", font=('Segoe UI', 16, 'bold'), 
                bg='white', fg='#2B3674').pack(anchor='w', pady=(0, 10))
        
        text_area = scrolledtext.ScrolledText(content_frame, wrap=tk.WORD, font=('Segoe UI', 10), 
                                             bd=0, bg='#F4F7FE', padx=15, pady=15, height=12)
        text_area.pack(fill='both', expand=True)
        
        panduan_content = """
📊 DASHBOARD
1. Isi data diri (Nama, Umur, Tinggi, Berat) pada kolom kiri.
2. Klik tombol "HITUNG ANALISIS".
3. Hasil (BMI, Kalori, Rekomendasi Makanan/Olahraga) muncul di kanan.

Scroll ke bawah pada info hasil untuk melihat detail lengkap rekomendasi.

💡 INFO & TIPS
- Gunakan Kalkulator Berat Ideal untuk mengetahui target berat sehat Anda.
- Lihat tabel Panduan BMI untuk referensi risiko kesehatan.
"""
        text_area.insert(1.0, panduan_content)
        text_area.config(state='disabled')
        
        # --- Footer ---
        footer_frame = tk.Frame(main_frame, bg='white', pady=20)
        footer_frame.pack(fill='x')
        
        # Action Button (Pill Style)
        btn = tk.Button(footer_frame, text="MULAI SEKARANG", command=guide.destroy,
                 bg='#4318FF', fg='white', font=('Segoe UI', 11, 'bold'),
                 relief='flat', padx=40, pady=12, cursor='hand2', 
                 activebackground='#3311CC', activeforeground='white')
        btn.pack()

    def setup_modern_layout(self):
        # 1. Sidebar (Left)
        self.sidebar = tk.Frame(self.root, bg=self.colors['sidebar_bg'], width=280)
        self.sidebar.pack(side='left', fill='y'); self.sidebar.pack_propagate(False)
        
        # Logo Area
        logo_frame = tk.Frame(self.sidebar, bg=self.colors['sidebar_bg'], height=100)
        logo_frame.pack(fill='x')
        tk.Label(logo_frame, text="CALORA", font=('Poppins', 22, 'bold'), fg=self.colors['primary'], bg=self.colors['sidebar_bg']).pack(pady=40)
        
        # Navigation Items
        for txt, view in [("📊 Dashboard", 'home'), ("📜 Riwayat", 'riwayat'), ("💡 Info & Tips", 'edukasi')]:
            self.create_nav_button(txt, view)
            
        # Logout Button (Bottom)
        logout_btn = tk.Button(self.sidebar, text="🚪 Logout", command=self.logout,
                              font=('Segoe UI', 11, 'bold'), bg=self.colors['sidebar_bg'], fg=self.colors['accent'],
                              bd=0, anchor='w', padx=35, pady=12, cursor='hand2', activebackground=self.colors['sidebar_bg'], activeforeground=self.colors['accent'])
        logout_btn.pack(side='bottom', fill='x', pady=20)
        
        # 2. Main Content Area (Right)
        self.main_content = tk.Frame(self.root, bg=self.colors['bg_main'])
        self.main_content.pack(side='right', fill='both', expand=True, padx=30, pady=30)
        
        # Initialize Views
        self.create_home_view(); self.create_riwayat_view(); self.create_edukasi_view()

    def create_nav_button(self, text, view_name):
        container = tk.Frame(self.sidebar, bg=self.colors['sidebar_bg'], pady=5, padx=15)
        container.pack(fill='x')
        
        btn = tk.Button(container, text=text, command=lambda: self.show_view(view_name),
                       font=('Segoe UI', 11), bg=self.colors['sidebar_bg'], fg=self.colors['inactive_fg'], 
                       bd=0, anchor='w', padx=20, pady=12, cursor='hand2', activebackground=self.colors['sidebar_bg'], activeforeground='white')
        btn.pack(fill='x')
        
        btn.bind("<Enter>", lambda e: btn.config(bg=self.colors['hover_bg']) if self.current_view != view_name else None)
        btn.bind("<Leave>", lambda e: btn.config(bg=self.colors['sidebar_bg']) if self.current_view != view_name else None)
        self.nav_buttons[view_name] = btn

    def create_home_view(self):
        # Wrapper Loop for scrolling if needed, but here just main frame
        frame = tk.Frame(self.main_content, bg=self.colors['bg_main'])
        self.frames['home'] = frame
        
        # --- HEADER BANNER ---
        banner = tk.Frame(frame, bg=self.colors['primary'], height=80, padx=30)
        banner.pack(fill='x', pady=(0, 20))
        banner.pack_propagate(False)
        
        tk.Label(banner, text="Dashboard Kesehatan", font=('Segoe UI', 18, 'bold'), 
                bg=self.colors['primary'], fg='white').pack(side='left', pady=20)
                
        today = datetime.now().strftime("%A, %d %B %Y")
        tk.Label(banner, text=today, font=('Segoe UI', 10), 
                bg=self.colors['primary'], fg='white').pack(side='right', pady=25)

        # Content Container
        content = tk.Frame(frame, bg=self.colors['bg_main'])
        content.pack(fill='both', expand=True)
        
        content.grid_columnconfigure(0, weight=4) # Input (Left)
        content.grid_columnconfigure(1, weight=5) # Result (Right)
        content.grid_rowconfigure(0, weight=1)
        
        # --- LEFT CARD: Input ---
        input_card = self.create_card(content, 20, 20)
        input_card.grid(row=0, column=0, sticky='nsew', padx=(0, 20))
        
        self.add_label(input_card, "Data Diri", 16, 'bold', self.colors['text_main'], (0, 10))
        
        form_frame = tk.Frame(input_card, bg='white')
        form_frame.pack(fill='x')
        
        self.create_input(form_frame, "Nama Lengkap", self.nama_var)
        self.create_input(form_frame, "Umur (tahun)", self.umur_var)
        self.create_input(form_frame, "Tinggi (cm)", self.tinggi_var)
        self.create_input(form_frame, "Berat (kg)", self.berat_var)
        
        # Gender
        self.add_label(form_frame, "Jenis Kelamin", 9, 'bold', '#8F9BBA', (5, 2))
        gender_frame = tk.Frame(form_frame, bg='white')
        gender_frame.pack(anchor='w', pady=2)
        tk.Radiobutton(gender_frame, text="Pria", variable=self.jenis_kelamin_var, value='Pria',
                      bg='white', font=('Segoe UI', 10)).pack(side='left', padx=(0, 15))
        tk.Radiobutton(gender_frame, text="Wanita", variable=self.jenis_kelamin_var, value='Wanita',
                      bg='white', font=('Segoe UI', 10)).pack(side='left')

        # Dropdowns
        self.create_dropdown(form_frame, "Aktivitas Fisik", self.aktivitas_var, 
            ['Sangat Jarang (Tidak Olahraga)', 'Jarang (1-3x/minggu)', 
             'Sedang (3-5x/minggu)', 'Aktif (6-7x/minggu)', 'Sangat Aktif (Atlet)'])
             
        self.create_dropdown(form_frame, "Target Kesehatan", self.target_var,
            ['Turun Berat Badan', 'Maintenance', 'Naik Berat Badan'])

        # ACTION BUTTONS
        btn_frame = tk.Frame(form_frame, bg='white')
        btn_frame.pack(fill='x', pady=(15, 0))
        
        # Hitung Button
        tk.Button(btn_frame, text="HITUNG ANALISIS", command=self.hitung_semua,
                 bg='#4318FF', fg='white', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=15, pady=10, cursor='hand2').pack(side='left', fill='x', expand=True, padx=(0, 10))
                 
        # PDF Button
        tk.Button(btn_frame, text="EXPORT PDF", command=self.export_pdf,
                 bg='#EFF4FB', fg='#2B3674', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=15, pady=10, cursor='hand2').pack(side='right', fill='x', expand=True)

        # --- RIGHT CARD: Result ---
        result_card = self.create_card(content, 25, 25)
        result_card.grid(row=0, column=1, sticky='nsew')
        
        self.add_label(result_card, "Hasil Analisis & Rekomendasi", 16, 'bold', self.colors['text_main'], (0, 20))
                
        self.hasil_text = scrolledtext.ScrolledText(result_card, wrap=tk.WORD,
                                                    font=('Consolas', 10), bd=0, bg='#F4F7FE', padx=10, pady=10)
        self.hasil_text.pack(fill='both', expand=True)
        self.tampilkan_pesan_awal()

    def create_input(self, parent, label, var):
        tk.Label(parent, text=label, font=('Segoe UI', 9, 'bold'), 
                bg='white', fg='#475569').pack(anchor='w', pady=(5, 2))
        e = tk.Entry(parent, textvariable=var, font=('Segoe UI', 10), 
                    relief='flat', bg='#F8FAFC', fg=self.colors['text_main'])
        e.config(highlightthickness=1, highlightcolor=self.colors['primary'], highlightbackground='#CBD5E1')
        e.pack(fill='x', ipady=5)

    def create_dropdown(self, parent, label, var, values):
        tk.Label(parent, text=label, font=('Segoe UI', 9, 'bold'), 
                bg='white', fg='#475569').pack(anchor='w', pady=(5, 2))
        cb = ttk.Combobox(parent, textvariable=var, values=values, state='readonly', font=('Segoe UI', 10))
        cb.pack(fill='x', ipady=4)
        cb.current(0) if values else None

    def create_riwayat_view(self):
        frame = tk.Frame(self.main_content, bg=self.colors['bg_main'])
        self.frames['riwayat'] = frame
        
        card = self.create_card(frame, 30, 30)
        card.pack(fill='both', expand=True)
        
        self.add_label(card, "Riwayat Kesehatan", 20, 'bold', self.colors['text_main'], (0, 20))
        
        self.riwayat_text = scrolledtext.ScrolledText(card, wrap=tk.WORD, font=('Consolas', 10), 
                                                      bd=0, bg='#F4F7FE', padx=20, pady=20)
        self.riwayat_text.pack(fill='both', expand=True)

    def create_edukasi_view(self):
        frame = tk.Frame(self.main_content, bg=self.colors['bg_main'])
        self.frames['edukasi'] = frame
        
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)
        
        # --- Card 1: Ideal Weight Calculator (Green Theme) ---
        calc_card = self.create_card(frame, 25, 25)
        calc_card.grid(row=0, column=0, sticky='nsew', padx=(0, 20))
        
        self.add_label(calc_card, "Kalkulator Berat Ideal", 16, 'bold', self.colors['green_theme'], (0, 10))
        self.add_label(calc_card, "Cari tahu rentang berat badan sehatmu.", 10, 'normal', '#64748B', (0, 20))
                
        # Input
        self.add_label(calc_card, "Tinggi Badan (cm)", 10, 'bold', '#475569', (5, 5))
        self.calc_tinggi = tk.Entry(calc_card, font=('Segoe UI', 12), relief='flat', bg='#F0FDF4') # Light green bg
        self.calc_tinggi.config(highlightthickness=1, highlightbackground='#BBF7D0', highlightcolor=self.colors['green_theme'])
        self.calc_tinggi.pack(fill='x', ipady=5)
        
        self.create_btn(calc_card, "HITUNG RENTANG IDEAL", self.hitung_berat_ideal, self.colors['green_theme'], 'white', 20)
                  
        self.calc_result_lbl = tk.Label(calc_card, text="", font=('Segoe UI', 11, 'bold'), 
                                       bg='white', fg=self.colors['green_theme'])
        self.calc_result_lbl.pack(pady=10)
        
        # --- Card 2: BMI Reference (Clean Neutral) ---
        info_card = self.create_card(frame, 25, 25)
        info_card.grid(row=0, column=1, sticky='nsew')
        
        self.add_label(info_card, "Panduan BMI", 16, 'bold', self.colors['text_main'], (0, 20))
                
        # Simple Table
        columns = [("BMI", "Kategori", "Risiko Kesehatan"),
                   ("< 18.5", "Kurus", "Kekurangan Gizi & Imunitas"),
                   ("18.5 - 24.9", "Normal", "Rendah (Ideal)"),
                   ("25.0 - 29.9", "Gemuk", "Sedang"),
                   ("30.0 +", "Obesitas", "Tinggi (Diabetes/Jantung)")]
                   
        for i, row_data in enumerate(columns):
            row = tk.Frame(info_card, bg='white' if i > 0 else '#F8FAFC')
            row.pack(fill='x', pady=1 if i > 0 else (0, 10), ipady=5)
            f_style, c_text = (('Segoe UI', 10, 'bold'), self.colors['text_main']) if i == 0 else (('Segoe UI', 10), '#64748B')
            
            for j, (text, width) in enumerate(zip(row_data, [12, 10, 0])):
                tk.Label(row, text=text, width=width, anchor='w', bg=row['bg'], font=f_style, fg=c_text).pack(side='left', padx=10 if j==0 else 0, fill='x' if width==0 else None, expand=width==0)

        # --- Card 3: Smart Hydration Calculator (Blue Theme) ---
        hydro_card = self.create_card(frame, 25, 25)
        hydro_card.grid(row=1, column=0, sticky='nsew', padx=(0, 20))
        
        self.add_label(hydro_card, "💧 Smart Hydration Calc", 16, 'bold', self.colors['blue_theme'], (0, 10))
        self.add_label(hydro_card, "Hitung kebutuhan air minum harianmu.", 10, 'normal', '#64748B', (0, 15))
        
        # Inputs Hydro
        self.add_label(hydro_card, "Berat Badan (kg)", 10, 'bold', '#475569')
        self.hydro_berat = tk.Entry(hydro_card, font=('Segoe UI', 12), relief='flat', bg='#EFF6FF') # Light blue bg
        self.hydro_berat.config(highlightthickness=1, highlightbackground='#BFDBFE', highlightcolor=self.colors['blue_theme'])
        self.hydro_berat.pack(fill='x', pady=(0, 10), ipady=5)
        
        self.add_label(hydro_card, "Durasi Olahraga (menit)", 10, 'bold', '#475569')
        self.hydro_sport = tk.Entry(hydro_card, font=('Segoe UI', 12), relief='flat', bg='#EFF6FF')
        self.hydro_sport.config(highlightthickness=1, highlightbackground='#BFDBFE', highlightcolor=self.colors['blue_theme'])
        self.hydro_sport.insert(0, "0")
        self.hydro_sport.pack(fill='x', ipady=5)
        
        self.create_btn(hydro_card, "HITUNG KEBUTUHAN AIR", self.hitung_air, self.colors['blue_theme'], 'white', 8)
                  
        self.hydro_result = tk.Label(hydro_card, text="Hasil: - Liter", font=('Segoe UI', 12, 'bold'), bg='white', fg=self.colors['blue_theme'])
        self.hydro_result.pack()

        # --- Card 4: Did You Know? ---
        fact_card = tk.Frame(frame, bg=self.colors['accent'], padx=25, pady=25) # Keep original frame for custom bg
        fact_card.grid(row=1, column=1, sticky='nsew')
        
        self.add_label(fact_card, "🧠 Tahukah Anda?", 16, 'bold', 'white', (0, 20), bg_color=self.colors['accent'])
        
        self.fact_lbl = tk.Label(fact_card, text="Tips Kesehatan Harian", 
                                font=('Segoe UI', 14, 'italic'), bg=self.colors['accent'], fg='white', wraplength=350, justify='left')
        self.fact_lbl.pack(expand=True)
        
        # Load first fact
        self.next_fact() 

    def hitung_air(self):
        try:
            bb = float(self.hydro_berat.get())
            sport = float(self.hydro_sport.get())
            
            # Formula: 33ml per kg + 350ml per 30 mins sport
            water_need = (bb * 33) + ((sport / 30) * 350)
            liters = water_need / 1000
            glasses = round(water_need / 250)
            
            self.hydro_result.config(text=f"Butuh: {liters:.1f} Liter ({glasses} Gelas)")
        except:
            messagebox.showerror("Error", "Cek input angka kembali!")

    def next_fact(self):
        # 1. Reset timer if running (biar gak bentrok sama klik manual)
        if hasattr(self, 'fact_timer'):
            self.root.after_cancel(self.fact_timer)
            
        # 2. Change content
        f = random.choice(self.facts)
        self.fact_lbl.config(text=f'"{f}"')
        
        # 3. Schedule next slide (7 detik - pas, tidak terlalu cepat)
        self.fact_timer = self.root.after(7000, self.next_fact)

    def show_view(self, view_name):
        self.current_view = view_name # Track state
        
        # View Switching
        for frame in self.frames.values():
            frame.pack_forget()
            frame.grid_forget()
            
        if view_name in self.frames:
            self.frames[view_name].pack(fill='both', expand=True)
        
        # Sidebar Styling Update
        for name, btn in self.nav_buttons.items():
            if name == view_name:
                # Active State: White Pill
                btn.config(bg=self.colors['active_bg'], fg=self.colors['active_fg'], 
                          font=('Segoe UI', 11, 'bold'))
            else:
                # Inactive State: Dark Transparent
                btn.config(bg=self.colors['sidebar_bg'], fg=self.colors['inactive_fg'], 
                          font=('Segoe UI', 11))
                
        # Data Refresh
        if view_name == 'riwayat': self.refresh_riwayat()

        
    def hitung_berat_ideal(self):
        try:
            t = float(self.calc_tinggi.get()) / 100
            w_min = 18.5 * (t * t)
            w_max = 24.9 * (t * t)
            self.calc_result_lbl.config(text=f"Berat Ideal: {w_min:.1f} kg - {w_max:.1f} kg")
        except:
            messagebox.showerror("Error", "Masukkan tinggi badan yang valid (angka)!")

    # --- LOGIC METHODS (Reused) ---
    def validasi_input(self):
        if not self.nama_var.get().strip(): 
            messagebox.showerror("Error", "Nama harus diisi")
            return False
            
        checks = [
            (self.umur_var, int, 1, 120, "Umur"),
            (self.tinggi_var, float, 50, 250, "Tinggi"),
            (self.berat_var, float, 20, 300, "Berat")
        ]
        for var, caster, min_v, max_v, name in checks:
            try:
                if not (min_v <= caster(var.get()) <= max_v): raise ValueError
            except: 
                messagebox.showerror("Error", f"{name} harus angka {min_v}-{max_v}")
                return False
        return True

    def hitung_semua(self):
        if not self.validasi_input(): return
        
        # GetData
        data = {
            'nama': self.nama_var.get().strip(),
            'umur': int(self.umur_var.get()),
            'tinggi': float(self.tinggi_var.get()),
            'berat': float(self.berat_var.get()),
            'jenis_kelamin': self.jenis_kelamin_var.get(),
            'aktivitas': self.aktivitas_var.get(),
            'target': self.target_var.get()
        }
        
        # Calculate
        data['bmi'] = self.calculator.hitung_bmi(data['berat'], data['tinggi'])
        data['kategori'] = self.calculator.kategori_bmi(data['bmi'])
        data['bmr'] = self.calculator.hitung_bmr(data['berat'], data['tinggi'], data['umur'], data['jenis_kelamin'])
        data['tdee'] = self.calculator.hitung_tdee(data['bmr'], data['aktivitas'])
        data['kalori_rekomendasi'] = self.calculator.hitung_defisit_kalori(data['tdee'], data['target'])
        data['tanggal'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        makanan, olahraga = self.recommender.get_rekomendasi(data['kategori'])
        
        self.last_data, self.last_makanan, self.last_olahraga = data, makanan, olahraga
        
        # Display Result
        hasil = f"""
╔══════════════════════════════════════════════╗
║          HASIL ANALISIS KESEHATAN            ║
╚══════════════════════════════════════════════╝

👤 PROFIL: {data['nama']} | {data['umur']}th | {data['jenis_kelamin']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BMI: {data['bmi']} ({data['kategori']})
{'✅ Ideal' if data['kategori'] == 'Normal' else '⚠️ Perhatian'}

🔥 KALORI
BMR: {data['bmr']} | TDEE: {data['tdee']}
Target: {data['kalori_rekomendasi']} kal/hari

🍎 MAKANAN:
{chr(10).join(['• '+m for m in makanan.get('makanan', [])])}
Tips: {makanan.get('tips', '')}

🏃 OLAHRAGA:
{chr(10).join(['• '+o for o in olahraga])}
"""
        self.hasil_text.delete(1.0, tk.END)
        self.hasil_text.insert(1.0, hasil)
        
        if self.storage.simpan_data(data):
            messagebox.showinfo("Sukses", "Data berhasil dihitung dan disimpan!")

    def export_pdf(self):
        if not self.last_data:
            messagebox.showwarning("Peringatan", "Hitung data terlebih dahulu!")
            return
        fn = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if fn:
            if self.pdf_generator.generate_report(self.last_data, self.last_makanan, self.last_olahraga, fn):
                messagebox.showinfo("Sukses", "PDF Berhasil Disimpan!")

    def refresh_riwayat(self):
        self.riwayat_text.config(state='normal')
        self.riwayat_text.delete(1.0, tk.END)
        self.riwayat_text.insert(1.0, self.storage.baca_riwayat())
        self.riwayat_text.config(state='disabled')
        
    def tampilkan_pesan_awal(self):
        self.hasil_text.insert(1.0, "\nSilakan isi data diri di sebelah kiri dan klik 'HITUNG ANALISIS'.")

def main():
    import os
    # Main Execution Loop
    while True:
        # 1. Show Login
        logged_in = False
        def on_login_success():
            nonlocal logged_in
            logged_in = True
            
        root = tk.Tk()
        login = LoginWindow(root, on_login_success)
        root.mainloop()
        
        # 2. If Login Successful -> Show App
        if logged_in:
            app_root = tk.Tk()
            
            # Loop Control
            logout_requested = False
            def on_logout():
                nonlocal logout_requested
                logout_requested = True
                app_root.destroy()
                
            app = HealthTrackerApp(app_root, on_logout)
            app_root.mainloop()
            
            if not logout_requested:
                break # Exit if closed normally
        else:
            break # Exit if login closed without success

if __name__ == "__main__":
    main()