import tkinter as tk
from tkinter import ttk, messagebox
import requests
import sys
import os

# Añadir el directorio padre al path para imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from login import LoginFrame
from libros import LibrosFrame
from prestamos import PrestamosFrame

API_BASE_URL = "http://localhost:8000/api"

class BibliotecaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        # ----- Configuración de la ventana principal -----
        self.title("Sistema de Gestión de Biblioteca")
        self.geometry("1100x680")
        self.minsize(900, 580)
        self.configure(bg="#1e1e2e")
        
        # Icono (silenciamos errores si no existe)
        try:
            self.iconbitmap("icon.ico")
        except Exception:
            pass
        
        # ----- Estado de sesión -----
        self._token = None
        self._user = None
        
        # ----- Aplicar estilos globales ttk -----
        self._apply_global_styles()
        
        # ----- Iniciar con la pantalla de login -----
        self.current_frame = None
        self.show_login()
        
        # Centrar ventana en pantalla
        self.center_window()
    
    def center_window(self):
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")
    
    def _apply_global_styles(self):
        style = ttk.Style(self)
        style.theme_use("default")
        
        # Treeview (tablas)
        style.configure("Treeview",
            background="#252538",
            foreground="#ffffff",
            fieldbackground="#252538",
            borderwidth=0,
            font=("Segoe UI", 10),
            rowheight=28
        )
        style.configure("Treeview.Heading",
            background="#35354e",
            foreground="#bd93f9",
            font=("Segoe UI", 10, "bold"),
            borderwidth=0
        )
        style.map("Treeview",
            background=[("selected", "#44475a")],
            foreground=[("selected", "#ffffff")]
        )
        
        # Notebook / Pestañas
        style.configure("TNotebook", background="#1e1e2e", borderwidth=0)
        style.configure("TNotebook.Tab",
            background="#252538",
            foreground="#a0a0c0",
            font=("Segoe UI", 10, "bold"),
            padding=[14, 8]
        )
        style.map("TNotebook.Tab",
            background=[("selected", "#44475a")],
            foreground=[("selected", "#ffffff")]
        )
        
        # Scrollbar
        style.configure("Vertical.TScrollbar", background="#252538", troughcolor="#1e1e2e", borderwidth=0)
        style.configure("TCombobox", fieldbackground="#1e1e2e", background="#1e1e2e", foreground="#000000", selectbackground="#44475a", selectforeground="#000000")
    
    # =========================================================
    # Gestión de token / sesión
    # =========================================================
    def get_token(self):
        return self._token
    
    def show_login(self):
        self._clear_frame()
        self.resizable(False, False)
        self.geometry("420x520")
        self.center_window()
        
        self.current_frame = LoginFrame(self, API_BASE_URL, self.on_login_success)
        self.current_frame.pack(fill="both", expand=True)
        
    def on_login_success(self, token, user):
        self._token = token
        self._user = user
        role = user.get("role", "lector")
        
        self.resizable(True, True)
        
        if role == "bibliotecario":
            self.geometry("1200x720")
        else:
            self.geometry("1050x680")
        
        self.center_window()
        self.show_dashboard()
    
    def show_dashboard(self):
        self._clear_frame()
        role = self._user.get("role", "lector")
        
        # ----- BARRA SUPERIOR -----
        topbar = tk.Frame(self, bg="#16162a", pady=10, padx=20)
        topbar.pack(fill="x", side="top")
        
        # Logo / título
        tk.Label(topbar, text="📚 BIBLIOTECA", font=("Segoe UI", 14, "bold"), bg="#16162a", fg="#bd93f9").pack(side="left")
        
        # Información del usuario actual
        role_label = "Bibliotecario" if role == "bibliotecario" else "Lector"
        role_color = "#50fa7b" if role == "bibliotecario" else "#8be9fd"
        
        tk.Label(topbar, text=f"  Usuario: {self._user.get('username')}  |  Rol: {role_label}", font=("Segoe UI", 10), bg="#16162a", fg=role_color).pack(side="left", padx=20)
        
        # Botón de Cerrar Sesión
        btn_logout = tk.Button(topbar, text="⬅ Cerrar Sesión", font=("Segoe UI", 9, "bold"), bg="#ff5555", fg="#ffffff", activebackground="#e04545", activeforeground="#ffffff", bd=0, cursor="hand2", command=self.logout, padx=12)
        btn_logout.pack(side="right", ipady=4)
        
        # ----- NOTEBOOK DE PESTAÑAS -----
        self.notebook = ttk.Notebook(self, style="TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=0, pady=0)
        
        # ----- PESTAÑA: CATÁLOGO DE LIBROS -----
        self.libros_frame = LibrosFrame(
            self.notebook,
            API_BASE_URL,
            self.get_token,
            role,
            on_loan_created_callback=self._on_loan_event
        )
        self.notebook.add(self.libros_frame, text="  📚 Catálogo de Libros  ")
        
        # ----- PESTAÑA: PRÉSTAMOS -----
        self.prestamos_frame = PrestamosFrame(
            self.notebook,
            API_BASE_URL,
            self.get_token,
            role,
            self._user
        )
        self.notebook.add(self.prestamos_frame, text="  🔄 Préstamos Activos  ")
        
        # ----- PESTAÑA: USUARIOS (SOLO BIBLIOTECARIO) -----
        if role == "bibliotecario":
            self.usuarios_frame = self._build_usuarios_tab()
            self.notebook.add(self.usuarios_frame, text="  👥 Usuarios del Sistema  ")
        
        # Guardar referencia del notebook
        self.current_frame = self.notebook
    
    # =========================================================
    # Pestaña de Usuarios (Sólo Bibliotecario)
    # =========================================================
    def _build_usuarios_tab(self):
        frame = tk.Frame(self.notebook, bg="#1e1e2e", padx=15, pady=15)
        
        # Cabecera
        header = tk.Frame(frame, bg="#1e1e2e")
        header.pack(fill="x", pady=(0, 15))
        
        tk.Label(header, text="Gestión de Usuarios Registrados", font=("Segoe UI", 13, "bold"), bg="#1e1e2e", fg="#bd93f9").pack(side="left")
        
        btn_delete_user = tk.Button(header, text="🗑️ Eliminar usuario", font=("Segoe UI", 9, "bold"), bg="#ff5555", fg="#ffffff", activebackground="#ff4444", activeforeground="#ffffff", bd=0, cursor="hand2", padx=10, command=lambda: self._delete_user(users_tree))
        btn_delete_user.pack(side="right", ipady=4, padx=(0, 8))
        btn_reload = tk.Button(header, text="🔄 Actualizar", font=("Segoe UI", 9, "bold"), bg="#252538", fg="#ffffff", activebackground="#3b3b4f", activeforeground="#ffffff", bd=0, cursor="hand2", padx=10, command=lambda: self._load_users(users_tree))
        btn_reload.pack(side="right", ipady=4)
        
        # ----- Sección: Listado de usuarios -----
        table_container = tk.Frame(frame, bg="#252538")
        table_container.pack(fill="both", expand=True)
        
        cols = ("id", "username", "role")
        users_tree = ttk.Treeview(table_container, columns=cols, show="headings", style="Treeview")
        users_tree.heading("id", text="ID")
        users_tree.heading("username", text="Nombre de Usuario")
        users_tree.heading("role", text="Rol")
        users_tree.column("id", width=50, anchor="center")
        users_tree.column("username", width=300, anchor="w")
        users_tree.column("role", width=150, anchor="center")
        
        sb = ttk.Scrollbar(table_container, orient="vertical", command=users_tree.yview)
        users_tree.configure(yscrollcommand=sb.set)
        users_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        
        # ----- Formulario de creación de usuario -----
        form_frame = tk.Frame(frame, bg="#252538", padx=15, pady=12, highlightthickness=1, highlightbackground="#3b3b4f")
        form_frame.pack(fill="x", pady=(15, 0))
        
        tk.Label(form_frame, text="Añadir Nuevo Usuario", font=("Segoe UI", 11, "bold"), bg="#252538", fg="#bd93f9").pack(anchor="w", pady=(0, 10))
        
        row1 = tk.Frame(form_frame, bg="#252538")
        row1.pack(fill="x")
        
        # Username
        tk.Label(row1, text="Usuario:", font=("Segoe UI", 10, "bold"), bg="#252538", fg="#a0a0c0").pack(side="left")
        ent_uname = tk.Entry(row1, font=("Segoe UI", 10), bg="#1e1e2e", fg="#ffffff", bd=0, insertbackground="white", highlightthickness=1, highlightbackground="#3b3b4f", highlightcolor="#bd93f9", width=22)
        ent_uname.pack(side="left", ipady=5, padx=(8, 20))
        
        # Password
        tk.Label(row1, text="Contraseña:", font=("Segoe UI", 10, "bold"), bg="#252538", fg="#a0a0c0").pack(side="left")
        ent_pass = tk.Entry(row1, show="*", font=("Segoe UI", 10), bg="#1e1e2e", fg="#ffffff", bd=0, insertbackground="white", highlightthickness=1, highlightbackground="#3b3b4f", highlightcolor="#bd93f9", width=22)
        ent_pass.pack(side="left", ipady=5, padx=(8, 20))
        
        # Rol
        tk.Label(row1, text="Rol:", font=("Segoe UI", 10, "bold"), bg="#252538", fg="#a0a0c0").pack(side="left")
        role_var = tk.StringVar(value="lector")
        cmb_role = ttk.Combobox(row1, textvariable=role_var, values=["lector", "bibliotecario"], state="readonly", font=("Segoe UI", 10), width=14)
        cmb_role.pack(side="left", padx=(8, 20), ipady=2)
        
        # Botón Crear
        btn_create_user = tk.Button(row1, text="➕ Crear Usuario", font=("Segoe UI", 10, "bold"), bg="#50fa7b", fg="#1e1e2e", activebackground="#40ca62", activeforeground="#1e1e2e", bd=0, cursor="hand2", padx=10,
            command=lambda: self._create_user(ent_uname, ent_pass, role_var, users_tree)
        )
        btn_create_user.pack(side="left", ipady=5)
        
        # Cargar datos iniciales
        self._load_users(users_tree)
        
        return frame
    
    def _load_users(self, tree):
        try:
            headers = {"Authorization": f"Bearer {self._token}"}
            res = requests.get(f"{API_BASE_URL}/usuarios", headers=headers, timeout=5)
            if res.status_code == 200:
                users = res.json()
                for i in tree.get_children():
                    tree.delete(i)
                for u in users:
                    role_display = "👮 Bibliotecario" if u.get("role") == "bibliotecario" else "👤 Lector"
                    tree.insert("", "end", values=(u.get("id"), u.get("username"), role_display))
            else:
                messagebox.showerror("Error", "No se pudieron cargar los usuarios.")
        except Exception as e:
            messagebox.showerror("Error de Red", str(e))
    
    def _create_user(self, ent_uname, ent_pass, role_var, tree):
        username = ent_uname.get().strip()
        password = ent_pass.get().strip()
        role = role_var.get()
        
        if not username or not password:
            messagebox.showerror("Error", "El nombre de usuario y la contraseña son obligatorios.")
            return
            
        try:
            headers = {"Authorization": f"Bearer {self._token}"}
            payload = {"username": username, "password": password, "role": role}
            res = requests.post(f"{API_BASE_URL}/usuarios", json=payload, headers=headers, timeout=5)
            
            if res.status_code == 201:
                messagebox.showinfo("Éxito", f"Usuario '{username}' creado con éxito.")
                ent_uname.delete(0, tk.END)
                ent_pass.delete(0, tk.END)
                self._load_users(tree)
            else:
                err = res.json().get("error", "Error al crear el usuario.")
                messagebox.showerror("Error", err)
        except Exception as e:
            messagebox.showerror("Error de Red", str(e))

    def _delete_user(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Atención", "Selecciona un usuario para eliminar.")
            return

        values = tree.item(selected[0], "values")
        user_id = values[0]
        username = values[1]

        if username.lower() == 'admin':
            messagebox.showwarning("Atención", "El usuario admin no puede eliminarse.")
            return

        if messagebox.askyesno("Confirmar eliminación", f"¿Estás seguro de que deseas eliminar al usuario '{username}'?"):
            try:
                headers = {"Authorization": f"Bearer {self._token}"}
                res = requests.delete(f"{API_BASE_URL}/usuarios/{user_id}", headers=headers, timeout=5)
                if res.status_code == 200:
                    messagebox.showinfo("Éxito", f"Usuario '{username}' eliminado correctamente.")
                    self._load_users(tree)
                    self._on_loan_event()
                    self.refresh_catalog()
                else:
                    err = res.json().get("error", "Error al eliminar el usuario.")
                    messagebox.showerror("Error", err)
            except Exception as e:
                messagebox.showerror("Error de Red", str(e))

    # =========================================================
    # Callbacks y Helpers
    # =========================================================
    def _on_loan_event(self):
        """Actualiza la pestaña de préstamos cuando se crea un nuevo préstamo."""
        if hasattr(self, 'prestamos_frame'):
            self.prestamos_frame.load_loans()
    
    def refresh_catalog(self):
        """Recarga el catálogo de libros (útil tras devolver un libro)."""
        if hasattr(self, 'libros_frame'):
            self.libros_frame.load_books()
    
    def _clear_frame(self):
        for widget in self.winfo_children():
            widget.destroy()
        self.current_frame = None
    
    def logout(self):
        confirm = messagebox.askyesno("Cerrar Sesión", "¿Estás seguro de que deseas cerrar sesión?")
        if confirm:
            self._token = None
            self._user = None
            self.show_login()


def main():
    app = BibliotecaApp()
    app.mainloop()


if __name__ == "__main__":
    main()
