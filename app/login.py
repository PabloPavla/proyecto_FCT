import tkinter as tk
from tkinter import ttk, messagebox
import requests

class LoginFrame(tk.Frame):
    def __init__(self, parent, api_base_url, on_success_callback):
        super().__init__(parent, bg="#1e1e2e")
        self.parent = parent
        self.api_base_url = api_base_url
        self.on_success_callback = on_success_callback
        
        self.is_register_mode = False
        
        # Crear estructura de componentes
        self.init_ui()
        
    def init_ui(self):
        # Contenedor central (Card)
        self.card = tk.Frame(self, bg="#252538", bd=0, highlightthickness=1, highlightbackground="#3b3b4f")
        self.card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=440)
        
        # Título
        self.lbl_title = tk.Label(self.card, text="BIBLIOTECA", font=("Segoe UI", 20, "bold"), bg="#252538", fg="#bd93f9")
        self.lbl_title.pack(pady=(35, 5))
        
        self.lbl_subtitle = tk.Label(self.card, text="Sistema de Gestión Inteligente", font=("Segoe UI", 10), bg="#252538", fg="#a0a0c0")
        self.lbl_subtitle.pack(pady=(0, 25))
        
        # Campo: Usuario
        lbl_user = tk.Label(self.card, text="NOMBRE DE USUARIO", font=("Segoe UI", 9, "bold"), bg="#252538", fg="#a0a0c0")
        lbl_user.pack(anchor="w", padx=35, pady=(5, 2))
        
        self.ent_username = tk.Entry(self.card, font=("Segoe UI", 11), bg="#1e1e2e", fg="#ffffff", bd=0, insertbackground="white", highlightthickness=1, highlightbackground="#3b3b4f", highlightcolor="#bd93f9")
        self.ent_username.pack(fill="x", padx=35, ipady=6, pady=(0, 15))
        
        # Campo: Contraseña
        lbl_pass = tk.Label(self.card, text="CONTRASEÑA", font=("Segoe UI", 9, "bold"), bg="#252538", fg="#a0a0c0")
        lbl_pass.pack(anchor="w", padx=35, pady=(5, 2))
        
        self.ent_password = tk.Entry(self.card, show="*", font=("Segoe UI", 11), bg="#1e1e2e", fg="#ffffff", bd=0, insertbackground="white", highlightthickness=1, highlightbackground="#3b3b4f", highlightcolor="#bd93f9")
        self.ent_password.pack(fill="x", padx=35, ipady=6, pady=(0, 15))
        
        # Botón de Acción Principal (Login / Register)
        self.btn_submit = tk.Button(self.card, text="Iniciar Sesión", font=("Segoe UI", 11, "bold"), bg="#bd93f9", fg="#1e1e2e", activebackground="#a77bf3", activeforeground="#1e1e2e", bd=0, cursor="hand2", command=self.handle_submit)
        self.btn_submit.pack(fill="x", padx=35, ipady=8, pady=(20, 15))
        
        # Botón secundario para alternar modo
        self.btn_toggle = tk.Button(self.card, text="¿No tienes cuenta? Registrate aquí", font=("Segoe UI", 9, "underline"), bg="#252538", fg="#a0a0c0", activebackground="#252538", activeforeground="#bd93f9", bd=0, cursor="hand2", command=self.toggle_mode)
        self.btn_toggle.pack(pady=5)

    def toggle_mode(self):
        self.is_register_mode = not self.is_register_mode
        
        # Limpiar campos
        self.ent_username.delete(0, tk.END)
        self.ent_password.delete(0, tk.END)
        
        if self.is_register_mode:
            self.lbl_title.config(text="REGISTRO")
            self.btn_submit.config(text="Crear Cuenta", bg="#50fa7b", activebackground="#40ca62")
            self.btn_toggle.config(text="¿Ya tienes cuenta? Inicia sesión")
            
            # Reorganizar: ocultar botones y re-colocar botones
            self.btn_submit.pack_forget()
            self.btn_toggle.pack_forget()
            self.btn_submit.pack(fill="x", padx=35, ipady=8, pady=(10, 15))
            self.btn_toggle.pack(pady=5)
            self.card.place(height=440)
        else:
            self.lbl_title.config(text="BIBLIOTECA")
            self.btn_submit.config(text="Iniciar Sesión", bg="#bd93f9", activebackground="#a77bf3")
            self.btn_toggle.config(text="¿No tienes cuenta? Registrate aquí")
            self.card.place(height=440)

    def handle_submit(self):
        username = self.ent_username.get().strip()
        password = self.ent_password.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Por favor introduce todos los campos.")
            return
            
        if self.is_register_mode:
            self.register(username, password)
        else:
            self.login(username, password)
            
    def login(self, username, password):
        try:
            payload = {"username": username, "password": password}
            response = requests.post(f"{self.api_base_url}/login", json=payload, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                token = data.get("token")
                user = data.get("user")
                
                # Callback al cargador principal
                self.on_success_callback(token, user)
            else:
                err_msg = response.json().get("error", "Error desconocido al iniciar sesión.")
                messagebox.showerror("Error de Autenticación", err_msg)
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Error de Conexión", "No se pudo conectar con el servidor backend en PHP.\nAsegúrate de que está corriendo en localhost:8000.")
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error inesperado: {str(e)}")

    def register(self, username, password):
        try:
            payload = {"username": username, "password": password, "role": "lector"}
            response = requests.post(f"{self.api_base_url}/register", json=payload, timeout=5)
            
            if response.status_code == 201:
                data = response.json()
                messagebox.showinfo("Éxito", f"¡Cuenta '{username}' creada con éxito!\nIniciando sesión automáticamente...")
                
                # Al registrarse la API devuelve un token inicial, hacemos login directo
                token = data.get("token")
                user = data.get("user")
                self.on_success_callback(token, user)
            else:
                err_msg = response.json().get("error", "Error desconocido al registrarse.")
                messagebox.showerror("Error de Registro", err_msg)
        except requests.exceptions.ConnectionError:
            messagebox.showerror("Error de Conexión", "No se pudo conectar con el servidor backend en PHP.")
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error inesperado: {str(e)}")
