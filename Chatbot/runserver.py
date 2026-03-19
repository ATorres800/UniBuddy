# --- ARCHIVO DE EJECUCION PRINCIPAL: runserver.py ---
# Este archivo inicializa el servidor web y asegura la persistencia de datos.

from os import environ
from Chatbot import app, db # Se importa la instancia de Flask y SQLAlchemy

if __name__ == '__main__':
    # Configuracion del HOST y PORT mediante variables de entorno
    # Si no se especifican, se utiliza localhost y el puerto 5555 por defecto.
    HOST = environ.get('SERVER_HOST', 'localhost')
    try:
        PORT = int(environ.get('SERVER_PORT', '5555'))
    except ValueError:
        PORT = 5555
        
    # --- AUTOMATIZACION DE LA BASE DE DATOS ---
    # Se utiliza el contexto de la aplicacion para interactuar con SQL Server.
    with app.app_context():
        # El comando create_all() detecta si las tablas User y ChatHistory 
        # existen en la base de datos configurada en el .env.
        # Si no existen, las crea automaticamente segun los modelos definidos.
        db.create_all()
        
    # Inicio del servidor de desarrollo de Flask
    print(f"Servidor UniBuddy iniciado en http://{HOST}:{PORT}")
    app.run(HOST, PORT)