# --- MODELO DE DATOS: models.py ---
# Define la estructura de las tablas en Microsoft SQL Server utilizando SQLAlchemy ORM.

from Chatbot import db

class User(db.Model):
    """
    Representa a un estudiante en el sistema UniBuddy.
    Almacena el perfil, preferencias academicas y un resumen de su progreso.
    """
    __tablename__ = 'User'
    
    # Identificador unico para cada usuario (Llave Primaria)
    id = db.Column(db.Integer, primary_key=True)
    
    # Nombre del estudiante (debe ser unico para la identificacion)
    username = db.Column(db.String(50), unique=True, nullable=False)
    
    # Informacion de contexto capturada mediante lenguaje natural
    programa_academico = db.Column(db.String(100))
    clases_actuales = db.Column(db.Text)
    
    # Memoria a largo plazo: resumen generado por la IA de conversaciones previas
    summary = db.Column(db.Text)
    
    # Relacion de Uno a Muchos: Un usuario puede tener multiples mensajes en su historial
    messages = db.relationship('ChatHistory', backref='author', lazy=True)

class ChatHistory(db.Model):
    """
    Almacena el historial de mensajes individuales de la conversacion.
    Permite que el chatbot mantenga el contexto de la sesion actual.
    """
    __tablename__ = 'ChatHistory'
    
    # Identificador unico del mensaje
    id = db.Column(db.Integer, primary_key=True)
    
    # Define si el mensaje proviene del 'user' o del 'model' (IA)
    role = db.Column(db.String(20), nullable=False)
    
    # El texto completo del mensaje enviado o recibido
    content = db.Column(db.Text, nullable=False)
    
    # Llave Foranea (FK) que vincula este mensaje con un usuario especifico
    user_id = db.Column(db.Integer, db.ForeignKey('User.id'), nullable=False)