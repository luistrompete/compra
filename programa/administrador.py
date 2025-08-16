import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from app import create_app, db
from app.models import Usuario, activar_usuario, desactivar_usuario, agregar_tokens, quitar_tokens, registrar_historial, ver_historial

app = create_app()

class AdminDashboard(tb.Window):
    def __init__(self):
        super().__init__(themename="superhero")
        self.title("Panel Administrador")
        self.geometry("1000x600")
        self.resizable(False, False)
        self.create_widgets()
        self.cargar_usuarios()
        self.actualizar_grafico()

    def create_widgets(self):
        self.tabControl = ttk.Notebook(self)
        self.tab_users = ttk.Frame(self.tabControl)
        self.tab_historial = ttk.Frame(self.tabControl)
        self.tab_grafico = ttk.Frame(self.tabControl)

        self.tabControl.add(self.tab_users, text='Usuarios')
        self.tabControl.add(self.tab_historial, text='Historial')
        self.tabControl.add(self.tab_grafico, text='Gráfico Tokens')
        self.tabControl.pack(expand=1, fill="both")

        # ---------------- TAB USUARIOS ----------------
        self.tree_usuarios = ttk.Treeview(self.tab_users, columns=("ID","Usuario","Email","Activo","Tokens"), show="headings")
        for col in ("ID","Usuario","Email","Activo","Tokens"):
            self.tree_usuarios.heading(col, text=col)
            self.tree_usuarios.column(col, width=150)
        self.tree_usuarios.pack(pady=20, fill=X)

        frame_botones = tb.Frame(self.tab_users)
        frame_botones.pack(pady=10)
        tb.Button(frame_botones, text="Agregar Tokens", bootstyle=SUCCESS, command=self.agregar_tokens_usuario).grid(row=0, column=0, padx=5)
        tb.Button(frame_botones, text="Quitar Tokens", bootstyle=DANGER, command=self.quitar_tokens_usuario).grid(row=0, column=1, padx=5)
        tb.Button(frame_botones, text="Activar Usuario", bootstyle=INFO, command=self.activar_usuario_seleccionado).grid(row=0, column=2, padx=5)
        tb.Button(frame_botones, text="Desactivar Usuario", bootstyle=SECONDARY, command=self.desactivar_usuario_seleccionado).grid(row=0, column=3, padx=5)

        # ---------------- TAB HISTORIAL ----------------
        self.tree_historial = ttk.Treeview(self.tab_historial, columns=("Fecha","UsuarioID","Info"), show="headings")
        for col in ("Fecha","UsuarioID","Info"):
            self.tree_historial.heading(col, text=col)
            self.tree_historial.column(col, width=300)
        self.tree_historial.pack(pady=20, fill=X)
        tb.Button(self.tab_historial, text="Ver Historial de Usuario", bootstyle=INFO, command=self.ver_historial_usuario).pack(pady=10)

        # ---------------- TAB GRAFICO ----------------
        self.fig = Figure(figsize=(8,4))
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.tab_grafico)
        self.canvas.get_tk_widget().pack(pady=20)

    # ---------------- FUNCIONES ----------------
    def cargar_usuarios(self):
        for i in self.tree_usuarios.get_children():
            self.tree_usuarios.delete(i)
        usuarios = Usuario.query.all()
        for u in usuarios:
            self.tree_usuarios.insert("", "end", values=(u.id, u.username, u.email, u.activo, u.tokens))
        self.actualizar_grafico()

    def obtener_usuario_seleccionado(self):
        try:
            item = self.tree_usuarios.selection()[0]
            user_id = int(self.tree_usuarios.item(item, "values")[0])
            return Usuario.query.get(user_id)
        except IndexError:
            messagebox.showerror("Error", "Seleccione un usuario")
            return None

    def agregar_tokens_usuario(self):
        user = self.obtener_usuario_seleccionado()
        if user:
            cantidad = simpledialog.askinteger("Agregar Tokens", f"Ingrese cantidad de tokens para {user.username}:")
            if cantidad is not None:
                agregar_tokens(user.id, cantidad)
                self.cargar_usuarios()

    def quitar_tokens_usuario(self):
        user = self.obtener_usuario_seleccionado()
        if user:
            cantidad = simpledialog.askinteger("Quitar Tokens", f"Ingrese cantidad de tokens a quitar a {user.username}:")
            if cantidad is not None:
                quitar_tokens(user.id, cantidad)
                self.cargar_usuarios()

    def activar_usuario_seleccionado(self):
        user = self.obtener_usuario_seleccionado()
        if user:
            activar_usuario(user.id)
            self.cargar_usuarios()

    def desactivar_usuario_seleccionado(self):
        user = self.obtener_usuario_seleccionado()
        if user:
            desactivar_usuario(user.id)
            self.cargar_usuarios()

    def ver_historial_usuario(self):
        user = self.obtener_usuario_seleccionado()
        if user:
            for i in self.tree_historial.get_children():
                self.tree_historial.delete(i)
            historial = ver_historial(user.id)
            for h in historial:
                self.tree_historial.insert("", "end", values=(h.fecha, user.id, h.info))

    def actualizar_grafico(self):
        self.ax.clear()
        usuarios = Usuario.query.all()
        nombres = [u.username for u in usuarios]
        tokens = [u.tokens for u in usuarios]
        self.ax.bar(nombres, tokens, color='skyblue')
        self.ax.set_title("Tokens por Usuario")
        self.ax.set_ylabel("Tokens")
        self.ax.set_xlabel("Usuario")
        self.ax.tick_params(axis='x', rotation=45)
        self.fig.tight_layout()
        self.canvas.draw()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        AdminDashboard().mainloop()

