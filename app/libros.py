import tkinter as tk
from tkinter import ttk, messagebox
import requests

class LibrosFrame(tk.Frame):
    def __init__(self, parent, api_base_url, get_token_func, user_role, on_loan_created_callback=None):
        super().__init__(parent, bg="#1e1e2e")
        self.parent = parent
        self.api_base_url = api_base_url
        self.get_token_func = get_token_func
        self.user_role = user_role
        self.on_loan_created_callback = on_loan_created_callback
        
        self.selected_book_id = None
        self.all_books = []
        
        self.init_ui()
        self.load_books()
        
    def init_ui(self):
        # Distribución Grid: Izquierda (Catálogo) / Derecha (CRUD si es bibliotecario)
        self.grid_columnconfigure(0, weight=3)
        if self.user_role == 'bibliotecario':
            self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # ---------------------------------------------
        # SECCIÓN IZQUIERDA: CATÁLOGO Y BÚSQUEDA
        # ---------------------------------------------
        self.left_panel = tk.Frame(self, bg="#1e1e2e", padx=15, pady=15)
        self.left_panel.grid(row=0, column=0, sticky="nsew")
        
        # Barra superior de Búsqueda
        search_bar = tk.Frame(self.left_panel, bg="#1e1e2e")
        search_bar.pack(fill="x", pady=(0, 15))
        
        lbl_search = tk.Label(search_bar, text="Buscar Libro:", font=("Segoe UI", 10, "bold"), bg="#1e1e2e", fg="#ffffff")
        lbl_search.pack(side="left", padx=(0, 10))
        
        self.ent_search = tk.Entry(search_bar, font=("Segoe UI", 10), bg="#252538", fg="#ffffff", bd=0, insertbackground="white", highlightthickness=1, highlightbackground="#3b3b4f", highlightcolor="#bd93f9")
        self.ent_search.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 10))
        self.ent_search.bind("<KeyRelease>", self.filter_books)
        
        btn_reload = tk.Button(search_bar, text="🔄 Recargar", font=("Segoe UI", 9, "bold"), bg="#252538", fg="#ffffff", activebackground="#3b3b4f", activeforeground="#ffffff", bd=0, cursor="hand2", command=self.load_books, padx=10)
        btn_reload.pack(side="left", ipady=4)
        
        # Tabla de Libros (Treeview)
        # Configurar estilos de la tabla
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#252538", foreground="#ffffff", fieldbackground="#252538", borderwidth=0, font=("Segoe UI", 10), rowheight=28)
        style.configure("Treeview.Heading", background="#35354e", foreground="#bd93f9", font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Treeview", background=[("selected", "#3b3b5c")], foreground=[("selected", "#ffffff")])
        
        table_container = tk.Frame(self.left_panel, bg="#252538")
        table_container.pack(fill="both", expand=True)
        
        columns = ("id", "titulo", "autor", "anio", "disponible")
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", style="Treeview")
        
        self.tree.heading("id", text="ID")
        self.tree.heading("titulo", text="Título")
        self.tree.heading("autor", text="Autor")
        self.tree.heading("anio", text="Año")
        self.tree.heading("disponible", text="Disponibilidad")
        
        self.tree.column("id", width=40, anchor="center")
        self.tree.column("titulo", width=220, anchor="w")
        self.tree.column("autor", width=160, anchor="w")
        self.tree.column("anio", width=60, anchor="center")
        self.tree.column("disponible", width=100, anchor="center")
        
        # Scrollbar para la tabla
        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.tree.bind("<<TreeviewSelect>>", self.on_select_book)
        
        # Botón de Alquiler para lectores o usuarios normales
        if self.user_role != 'bibliotecario':
            self.btn_rent = tk.Button(self.left_panel, text="📚 Solicitar Préstamo (Alquilar Libro Seleccionado)", font=("Segoe UI", 11, "bold"), bg="#50fa7b", fg="#1e1e2e", activebackground="#40ca62", activeforeground="#1e1e2e", bd=0, cursor="hand2", command=self.rent_selected_book)
            self.btn_rent.pack(fill="x", ipady=8, pady=(15, 0))
            
        # ---------------------------------------------
        # SECCIÓN DERECHA: CRUD (ADMINISTRACIÓN)
        # ---------------------------------------------
        if self.user_role == 'bibliotecario':
            self.right_panel = tk.Frame(self, bg="#252538", padx=15, pady=15, highlightthickness=1, highlightbackground="#3b3b4f")
            self.right_panel.grid(row=0, column=1, sticky="nsew")
            
            # Título de Administración
            lbl_crud_title = tk.Label(self.right_panel, text="Gestión de Inventario", font=("Segoe UI", 13, "bold"), bg="#252538", fg="#bd93f9")
            lbl_crud_title.pack(anchor="w", pady=(0, 20))
            
            # Formulario
            lbl_btitulo = tk.Label(self.right_panel, text="TÍTULO DEL LIBRO", font=("Segoe UI", 9, "bold"), bg="#252538", fg="#a0a0c0")
            lbl_btitulo.pack(anchor="w", pady=(5, 2))
            self.ent_btitulo = tk.Entry(self.right_panel, font=("Segoe UI", 10), bg="#1e1e2e", fg="#ffffff", bd=0, insertbackground="white", highlightthickness=1, highlightbackground="#3b3b4f", highlightcolor="#bd93f9")
            self.ent_btitulo.pack(fill="x", ipady=5, pady=(0, 15))
            
            lbl_bautor = tk.Label(self.right_panel, text="AUTOR", font=("Segoe UI", 9, "bold"), bg="#252538", fg="#a0a0c0")
            lbl_bautor.pack(anchor="w", pady=(5, 2))
            self.ent_bautor = tk.Entry(self.right_panel, font=("Segoe UI", 10), bg="#1e1e2e", fg="#ffffff", bd=0, insertbackground="white", highlightthickness=1, highlightbackground="#3b3b4f", highlightcolor="#bd93f9")
            self.ent_bautor.pack(fill="x", ipady=5, pady=(0, 15))
            
            lbl_banio = tk.Label(self.right_panel, text="AÑO DE EDICIÓN", font=("Segoe UI", 9, "bold"), bg="#252538", fg="#a0a0c0")
            lbl_banio.pack(anchor="w", pady=(5, 2))
            self.ent_banio = tk.Entry(self.right_panel, font=("Segoe UI", 10), bg="#1e1e2e", fg="#ffffff", bd=0, insertbackground="white", highlightthickness=1, highlightbackground="#3b3b4f", highlightcolor="#bd93f9")
            self.ent_banio.pack(fill="x", ipady=5, pady=(0, 15))
            
            # Checkbox Disponible
            self.disponible_var = tk.BooleanVar(value=True)
            self.chk_disponible = tk.Checkbutton(self.right_panel, text="Marcar como Disponible", variable=self.disponible_var, font=("Segoe UI", 10), bg="#252538", fg="#ffffff", selectcolor="#1e1e2e", activebackground="#252538", activeforeground="#ffffff")
            self.chk_disponible.pack(anchor="w", pady=(0, 20))
            
            # Botonera CRUD
            self.btn_add = tk.Button(self.right_panel, text="➕ Añadir Nuevo Libro", font=("Segoe UI", 10, "bold"), bg="#50fa7b", fg="#1e1e2e", activebackground="#40ca62", activeforeground="#1e1e2e", bd=0, cursor="hand2", command=self.add_book)
            self.btn_add.pack(fill="x", ipady=6, pady=5)
            
            self.btn_edit = tk.Button(self.right_panel, text="💾 Guardar Cambios (Editar)", font=("Segoe UI", 10, "bold"), bg="#ffb86c", fg="#1e1e2e", activebackground="#e09e53", activeforeground="#1e1e2e", bd=0, cursor="hand2", command=self.edit_book, state="disabled")
            self.btn_edit.pack(fill="x", ipady=6, pady=5)
            
            self.btn_delete = tk.Button(self.right_panel, text="🗑️ Eliminar Libro Seleccionado", font=("Segoe UI", 10, "bold"), bg="#ff5555", fg="#ffffff", activebackground="#e04545", activeforeground="#ffffff", bd=0, cursor="hand2", command=self.delete_book, state="disabled")
            self.btn_delete.pack(fill="x", ipady=6, pady=5)
            
            btn_clear = tk.Button(self.right_panel, text="🧹 Limpiar Formulario", font=("Segoe UI", 10), bg="#252538", fg="#a0a0c0", activebackground="#3b3b4f", activeforeground="#ffffff", bd=0, cursor="hand2", command=self.clear_form)
            btn_clear.pack(fill="x", ipady=6, pady=(15, 0))

    def load_books(self):
        try:
            response = requests.get(f"{self.api_base_url}/libros", timeout=5)
            if response.status_code == 200:
                self.all_books = response.json()
                self.populate_table(self.all_books)
            else:
                messagebox.showerror("Error", "No se pudo cargar el listado de libros.")
        except Exception as e:
            messagebox.showerror("Error de Red", f"Error de comunicación con el servidor backend: {str(e)}")

    def populate_table(self, books):
        # Limpiar tabla
        for i in self.tree.get_children():
            self.tree.delete(i)
            
        for book in books:
            disp_text = "✅ Disponible" if book.get("disponible") else "❌ Alquilado"
            self.tree.insert("", "end", values=(
                book.get("id"),
                book.get("titulo"),
                book.get("autor"),
                book.get("anio"),
                disp_text
            ))
            
    def filter_books(self, event=None):
        query = self.ent_search.get().lower().strip()
        if not query:
            self.populate_table(self.all_books)
            return
            
        filtered = [b for b in self.all_books if query in b.get("titulo", "").lower() or query in b.get("autor", "").lower()]
        self.populate_table(filtered)

    def on_select_book(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return
            
        values = self.tree.item(selected[0], "values")
        self.selected_book_id = int(values[0])
        
        if self.user_role == 'bibliotecario':
            # Rellenar formulario derecho
            book = next((b for b in self.all_books if b.get("id") == self.selected_book_id), None)
            if book:
                self.ent_btitulo.delete(0, tk.END)
                self.ent_btitulo.insert(0, book.get("titulo"))
                self.ent_bautor.delete(0, tk.END)
                self.ent_bautor.insert(0, book.get("autor"))
                self.ent_banio.delete(0, tk.END)
                self.ent_banio.insert(0, book.get("anio"))
                self.disponible_var.set(bool(book.get("disponible")))
                
                # Habilitar botones de acción
                self.btn_edit.config(state="normal")
                self.btn_delete.config(state="normal")

    def clear_form(self):
        self.selected_book_id = None
        if self.user_role == 'bibliotecario':
            self.ent_btitulo.delete(0, tk.END)
            self.ent_bautor.delete(0, tk.END)
            self.ent_banio.delete(0, tk.END)
            self.disponible_var.set(True)
            
            # Deshabilitar botones de edición
            self.btn_edit.config(state="disabled")
            self.btn_delete.config(state="disabled")
            
        self.tree.selection_remove(self.tree.selection())

    def get_auth_headers(self):
        token = self.get_token_func()
        return {"Authorization": f"Bearer {token}"} if token else {}

    # ---------------------------------------------
    # OPERACIONES CRUD (SOLO BIBLIOTECARIO)
    # ---------------------------------------------
    def add_book(self):
        titulo = self.ent_btitulo.get().strip()
        autor = self.ent_bautor.get().strip()
        anio = self.ent_banio.get().strip()
        disponible = self.disponible_var.get()
        
        if not titulo or not autor or not anio:
            messagebox.showerror("Error", "Todos los campos son obligatorios para añadir un libro.")
            return
            
        try:
            payload = {
                "titulo": titulo,
                "autor": autor,
                "anio": int(anio),
                "disponible": disponible
            }
            res = requests.post(f"{self.api_base_url}/libros", json=payload, headers=self.get_auth_headers(), timeout=5)
            if res.status_code == 201:
                messagebox.showinfo("Éxito", f"Libro '{titulo}' añadido con éxito.")
                self.clear_form()
                self.load_books()
            else:
                err = res.json().get("error", "Error al crear el libro.")
                messagebox.showerror("Error", err)
        except ValueError:
            messagebox.showerror("Error", "El año debe ser un número entero válido.")
        except Exception as e:
            messagebox.showerror("Error de Red", str(e))

    def edit_book(self):
        if not self.selected_book_id:
            return
            
        titulo = self.ent_btitulo.get().strip()
        autor = self.ent_bautor.get().strip()
        anio = self.ent_banio.get().strip()
        disponible = self.disponible_var.get()
        
        if not titulo or not autor or not anio:
            messagebox.showerror("Error", "Todos los campos son obligatorios.")
            return
            
        try:
            payload = {
                "titulo": titulo,
                "autor": autor,
                "anio": int(anio),
                "disponible": disponible
            }
            res = requests.put(f"{self.api_base_url}/libros/{self.selected_book_id}", json=payload, headers=self.get_auth_headers(), timeout=5)
            if res.status_code == 200:
                messagebox.showinfo("Éxito", "Libro editado correctamente.")
                self.clear_form()
                self.load_books()
            else:
                err = res.json().get("error", "Error al editar el libro.")
                messagebox.showerror("Error", err)
        except ValueError:
            messagebox.showerror("Error", "El año debe ser un número entero válido.")
        except Exception as e:
            messagebox.showerror("Error de Red", str(e))

    def delete_book(self):
        if not self.selected_book_id:
            return
            
        confirm = messagebox.askyesno("Confirmar", "¿Estás seguro de que deseas eliminar permanentemente el libro seleccionado?")
        if not confirm:
            return
            
        try:
            res = requests.delete(f"{self.api_base_url}/libros/{self.selected_book_id}", headers=self.get_auth_headers(), timeout=5)
            if res.status_code == 200:
                messagebox.showinfo("Éxito", "Libro eliminado correctamente.")
                self.clear_form()
                self.load_books()
            else:
                err = res.json().get("error", "Error al eliminar el libro.")
                messagebox.showerror("Error", err)
        except Exception as e:
            messagebox.showerror("Error de Red", str(e))

    # ---------------------------------------------
    # OPERACIÓN PRESTAMO (SOLO LECTOR)
    # ---------------------------------------------
    def rent_selected_book(self):
        if not self.selected_book_id:
            messagebox.showwarning("Atención", "Por favor, selecciona un libro de la tabla primero.")
            return
            
        book = next((b for b in self.all_books if b.get("id") == self.selected_book_id), None)
        if not book:
            return
            
        if not book.get("disponible"):
            messagebox.showerror("No Disponible", "Este libro ya se encuentra alquilado actualmente.")
            return
            
        confirm = messagebox.askyesno("Confirmar Alquiler", f"¿Deseas solicitar el préstamo de '{book.get('titulo')}'?")
        if not confirm:
            return
            
        try:
            payload = {"libro_id": self.selected_book_id}
            res = requests.post(f"{self.api_base_url}/prestamos", json=payload, headers=self.get_auth_headers(), timeout=5)
            
            if res.status_code == 201:
                messagebox.showinfo("Éxito", f"¡Préstamo concedido!\nDisfruta de la lectura de '{book.get('titulo')}'.")
                self.load_books()
                
                # Avisar al controlador principal para actualizar la pestaña de préstamos
                if self.on_loan_created_callback:
                    self.on_loan_created_callback()
            else:
                err = res.json().get("error", "Error al procesar el préstamo.")
                messagebox.showerror("Error de Préstamo", err)
        except Exception as e:
            messagebox.showerror("Error de Red", str(e))
