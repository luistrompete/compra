import tkinter as tk
from tkinter import ttk
import threading
import subprocess
import sys
import os
from app import create_app, db
from app.models import Usuario, activar_usuario, desactivar_usuario, agregar_tokens, quitar_tokens

app = create_app()
servidor_thread = None
servidor_proceso = None

def iniciar_servidor():
    global servidor_thread, servidor_proceso
    if servidor_thread is None or not servidor_thread.is_alive():
        def run():
            global servidor_proceso
            python_exe = sys.executable
            servidor_proceso = subprocess.Popen([python_exe, "wsgi.py"])
        servidor_thread = threading.Thread(target=run, daemon=True)
        servidor_thread.start()
        print("[INFO] Servidor Flask iniciado en hilo separado")

def detener_servidor():
    global servidor_proceso
    if servidor_proceso:
        servidor_proceso.terminate()
        servidor_proceso = None
        print("[INFO] Servidor detenido")

class AdminApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Administrador de Usuarios y Tokens")
        self.geometry("800x400")

        ttk.Button(self, text="Iniciar Servidor", command=iniciar_servidor).pack(pady=5)
        ttk.Button(self, text="Detener Servidor", command=detener_servidor).pack(pady=5)

        self.tree = ttk.Treeview(self, columns=("ID", "Usuario", "Activo", "Tokens"), show="headings")
        for col in ("ID", "Usuario", "Activo", "Tokens"):
            self.tree.heading(col, text=col)
        self.tree.pack(expand=True, fill="both", pady=10)

        botones_frame = tk.Frame(self)
        botones_frame.pack(pady=5)
        ttk.Button(botones_frame, text="Activar Usuario", command=self.activar_seleccion).pack(side="left", padx=5)
        ttk.Button(botones_frame, text="Desactivar Usuario", command=self.desactivar_seleccion).pack(side="left", padx=5)
        ttk.Button(botones_frame, text="Agregar Tokens", command=self.agregar_tokens_ui).pack(side="left", padx=5)
        ttk.Button(botones_frame, text="Quitar Tokens", command=self.quitar_tokens_ui).pack(side="left", padx=5)
        ttk.Button(botones_frame, text="Actualizar Lista", command=self.actualizar_lista).pack(side="left", padx=5)

        with app.app_context():
            self.actualizar_lista()

    def actualizar_lista(self):
        with app.app_context():
            for i in self.tree.get_children():
                self.tree.delete(i)
            for u in Usuario.query.all():
                self.tree.insert("", "end", values=(u.id, u.username, u.activo, u.tokens))

    def activar_seleccion(self):
        with app.app_context():
            seleccion = self.tree.selection()
            for item in seleccion:
                activar_usuario(int(self.tree.item(item)["values"][0]))
            self.actualizar_lista()

    def desactivar_seleccion(self):
        with app.app_context():
            seleccion = self.tree.selection()
            for item in seleccion:
                desactivar_usuario(int(self.tree.item(item)["values"][0]))
            self.actualizar_lista()

    def agregar_tokens_ui(self):
        cantidad = 10
        with app.app_context():
            seleccion = self.tree.selection()
            for item in seleccion:
                agregar_tokens(int(self.tree.item(item)["values"][0]), cantidad)
            self.actualizar_lista()

    def quitar_tokens_ui(self):
        cantidad = 10
        with app.app_context():
            seleccion = self.tree.selection()
            for item in seleccion:
                quitar_tokens(int(self.tree.item(item)["values"][0]), cantidad)
            self.actualizar_lista()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app_gui = AdminApp()
    app_gui.mainloop()

