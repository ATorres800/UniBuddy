# --- CONFIGURACION DEL PAQUETE: __init__.py ---
# Este archivo inicializa la aplicacion Flask y configura la conexion a SQL Server.

import os
import urllib
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

# 1. CARGA DE VARIABLES DE ENTORNO
# Se extraen las credenciales del archivo .env para proteger la seguridad del proyecto.
load_dotenv()

app = Flask(__name__)

# Clave secreta necesaria para el manejo de sesiones (session['user_id'])
app.secret_key = os.getenv('SECRET_KEY', 'clave_secreta_para_el_midterm')

# 2. CONFIGURACION DE SQL SERVER (CONEXION SEGURA)
# Se obtienen los nombres del servidor y la base de datos desde el entorno.
server = os.getenv('DB_SERVER')
database = os.getenv('DB_NAME')

# Construccion de la cadena de conexion compatible con ODBC Driver 17.
# Se utiliza 'Trusted_Connection=yes' para usar la autenticacion de Windows.
connection_string = (
    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"Trusted_Connection=yes;"
)

# Codificacion de la cadena para que sea un formato de URL valido para SQLAlchemy
params = urllib.parse.quote_plus(connection_string)
app.config['SQLALCHEMY_DATABASE_URI'] = f"mssql+pyodbc:///?odbc_connect={params}"

# Desactiva el rastreo de modificaciones para mejorar el rendimiento del servidor
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 3. INICIALIZACION DEL ORM
# db sera el objeto encargado de realizar las consultas SQL de forma automatica.
db = SQLAlchemy(app)

# 4. IMPORTACION DE RUTAS
# Se importa al final para evitar errores de importacion circular.
from Chatbot import views