import tkinter as tk
from tkinter import ttk, messagebox
import requests

class PrestamosFrame(tk.Frame):
    def __init__(self, parent, api_base_url, get_token_func, user_role, current_user):
        super().__init__(parent, bg="#1e1e2e")
        self.parent = parent
        self.api_base_url = api_base_url
        self.get_token_func = get_token_func
        self.user_role = user_role
        self.current_user = current_user
        
        self.selected_loan_id = None
        self.all_loans = []
        
        self.init_ui()
        self.load_loans()
        
    def init_ui(self):
        self.pack_propagate(False)
        
        # Contenedor con márgenes
        self.container = tk.Frame(self, bg="#1e1e2e", padx=15, pady=15)
        self.container.pack(fill="both", expand=True)
        
        # Cabecera
        header = tk.Frame(self.container, bg="#1e1e2e")
        header.pack(fill="x", pady=(0, 15))
        
        title_text = "Control Global de Préstamos Activos" if self.user_role == 'bibliotecario' else "Mis Préstamos Activos"
        lbl_title = tk.Label(header, text=title_text, font=("Segoe UI", 13, "bold"), bg="#1e1e2e", fg="#bd93f9")
        lbl_title.pack(side="left")
        
        btn_reload = tk.Button(header, text="🔄 Actualizar", font=("Segoe UI", 9, "bold"), bg="#252538", fg="#ffffff", activebackground="#3b3b4f", activeforeground="#ffffff", bd=0, cursor="hand2", command=self.load_loans, padx=10)
        btn_reload.pack(side="right", ipady=4)
        
        # Información contextual
        self.lbl_info = tk.Label(self.container, text="Cargando información...", font=("Segoe UI", 10, "italic"), bg="#1e1e2e", fg="#a0a0c0")
        self.lbl_info.pack(anchor="w", pady=(0, 10))
        
        # Tabla de Préstamos (Treeview)
        table_container = tk.Frame(self.container, bg="#252538")
        table_container.pack(fill="both", expand=True)
        
        # Definir columnas dinámicas basadas en rol
        if self.user_role == 'bibliotecario':
            self.columns = ("id", "libro", "usuario", "fecha")
        else:
            self.columns = ("id", "libro", "fecha")
            
        self.tree = ttk.Treeview(table_container, columns=self.columns, show="headings", style="Treeview")
        
        self.tree.heading("id", text="ID Préstamo")
        self.tree.heading("libro", text="Título del Libro")
        self.tree.heading("fecha", text="Fecha de Alquiler")
        
        self.tree.column("id", width=80, anchor="center")
        self.tree.column("libro", width=350, anchor="center")
        self.tree.column("fecha", width=180, anchor="center")
        
        if self.user_role == 'bibliotecario':
            self.tree.heading("usuario", text="Lector")
            self.tree.column("usuario", width=150, anchor="center")
            
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree.bind("<<TreeviewSelect>>", self.on_select_loan)
        
        # Botón de Devolución
        btn_text = "↩️ Registrar Devolución del Préstamo" if self.user_role == 'bibliotecario' else "↩️ Devolver Libro Seleccionado"
        self.btn_return = tk.Button(self.container, text=btn_text, font=("Segoe UI", 11, "bold"), bg="#bd93f9", fg="#1e1e2e", activebackground="#a77bf3", activeforeground="#1e1e2e", bd=0, cursor="hand2", command=self.return_loan)
        self.btn_return.pack(fill="x", ipady=8, pady=(15, 0))
        self.btn_return.config(state="disabled")

    def get_auth_headers(self):
        token = self.get_token_func()
        return {"Authorization": f"Bearer {token}"} if token else {}

    def load_loans(self):
        try:
            res = requests.get(f"{self.api_base_url}/prestamos", headers=self.get_auth_headers(), timeout=5)
            if res.status_code == 200:
                self.all_loans = res.json()
                self.filter_and_populate()
            else:
                messagebox.showerror("Error", "No se pudieron cargar los préstamos activos.")
        except Exception as e:
            messagebox.showerror("Error de Red", str(e))

    def filter_and_populate(self):
        # Limpiar
        for i in self.tree.get_children():
            self.tree.delete(i)
            
        # Filtrar si el usuario no es bibliotecario (solo ver sus propios préstamos)
        if self.user_role != 'bibliotecario':
            my_username = self.current_user.get("username")
            filtered_loans = [l for l in self.all_loans if l.get("usuario") == my_username]
            info_text = f"Tienes {len(filtered_loans)} libros en préstamo actualmente."
        else:
            filtered_loans = self.all_loans
            info_text = f"Hay {len(filtered_loans)} préstamos activos en todo el sistema."
            
        self.lbl_info.config(text=info_text)
        
        for loan in filtered_loans:
            if self.user_role == 'bibliotecario':
                self.tree.insert("", "end", values=(
                    loan.get("id"),
                    loan.get("libro"),
                    loan.get("usuario"),
                    loan.get("prestamo_fecha")
                ))
            else:
                self.tree.insert("", "end", values=(
                    loan.get("id"),
                    loan.get("libro"),
                    loan.get("prestamo_fecha")
                ))
                
        self.btn_return.config(state="disabled")
        self.selected_loan_id = None

    def on_select_loan(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return
            
        values = self.tree.item(selected[0], "values")
        self.selected_loan_id = int(values[0])
        self.btn_return.config(state="normal")

    def return_loan(self):
        if not self.selected_loan_id:
            return
            
        confirm = messagebox.askyesno("Confirmar Devolución", "¿Estás seguro de que deseas registrar la devolución de este libro?")
        if not confirm:
            return
            
        try:
            res = requests.put(f"{self.api_base_url}/prestamos/{self.selected_loan_id}/devolver", headers=self.get_auth_headers(), timeout=5)
            if res.status_code == 200:
                messagebox.showinfo("Éxito", "¡Libro devuelto con éxito!")
                self.load_loans()
                
                # Avisar a la ventana principal para actualizar también la pestaña de catálogo
                top = self.winfo_toplevel()
                if hasattr(top, 'refresh_catalog'):
                    top.refresh_catalog()
            else:
                err = res.json().get("error", "Error al procesar la devolución.")
                messagebox.showerror("Error", err)
        except Exception as e:
            messagebox.showerror("Error de Red", str(e))
