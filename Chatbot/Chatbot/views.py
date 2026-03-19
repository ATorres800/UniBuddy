# --- LOGICA DE CONTROL Y RUTAS: views.py ---
# Este archivo gestiona la comunicacion entre el usuario, SQL Server y la API de Gemini.
# -*- coding: utf-8 -*-
import os
import re
from flask import render_template, request, jsonify, session
from Chatbot import app, db
from models import User, ChatHistory
import google.generativeai as genai

# 1. CONFIGURACION DE LA INTELIGENCIA ARTIFICIAL (GEMINI)
# Se utiliza la clave de API configurada en el archivo .env por seguridad.
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Ajustes de generacion para mantener respuestas creativas pero precisas
generation_config = {
    "temperature": 0.7,
    "top_p": 0.95,
    "max_output_tokens": 1024,
}

# El SYSTEM_PROMPT define la personalidad y los limites del asistente.
SYSTEM_PROMPT = (
    "Eres un Asistente Academico de nivel universitario profesional. "
    "Tu proposito es ayudar con tareas, explicar conceptos y guiar al estudiante. "
    "Usa el perfil del usuario (carrera y clases) para dar respuestas personalizadas. "
    "IMPORTANTE: Tienes acceso a una base de datos con el historial."
)

# Inicializacion del modelo Gemma 3 4B
model = genai.GenerativeModel(
    model_name="models/gemma-3-4b-it",
    generation_config=generation_config
)

# --- RUTAS DE NAVEGACION ---

@app.route('/')
@app.route('/home')
def home():
    # Carga la interfaz principal definida en el frontend
    return render_template('index.html', title='Asistente Academico')

@app.route('/get_start', methods=['GET'])
def get_start():
    # Reinicia la sesion para permitir un nuevo flujo de identificacion
    session.pop('user_id', None)
    return jsonify({'response': "Hola. Soy tu Asistente Academico. Antes de empezar, dime: Con quien tengo el gusto de hablar?"})

# --- RUTA PRINCIPAL DE CHAT (MANEJO DE LOGICA Y PERSISTENCIA) ---

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        mensaje_prefijo = ""

        # 1. VALIDACION DE ENTRADA Y SEGURIDAD
        if not user_message or not re.search(r'[a-zA-Z0-9]', user_message):
            return jsonify({'response': "Por favor, escribe un mensaje valido."})
        
        if len(user_message) > 500:
             return jsonify({"response": "Error: El mensaje es demasiado largo."}), 400

        # 2. IDENTIFICACION DE USUARIO (PERSISTENCIA EN SQL SERVER)
        usuario = None
        user_id_in_session = session.get('user_id')
        
        if user_id_in_session:
            usuario = User.query.get(user_id_in_session)

        # Uso de Expresiones Regulares (Regex) para detectar nombres en el chat
        match_nombre = re.search(r"(?:soy|me llamo|mi nombre es|saludos soy)\s+([a-zA-Z]+)", user_message.lower())
        
        if match_nombre:
            nombre = match_nombre.group(1).capitalize()
            # Se busca si el usuario ya existe en SQL Server para recuperar su perfil
            usuario_existente = User.query.filter_by(username=nombre).first()
            
            if not usuario_existente:
                usuario = User(username=nombre)
                db.session.add(usuario)
                db.session.commit()
                mensaje_prefijo = f"Mucho gusto, {nombre}! Un placer conocer a un futuro profesional. "
            else:
                usuario = usuario_existente
                mensaje_prefijo = f"Hola de nuevo, {nombre}! Que bueno verte. "
            
            session['user_id'] = usuario.id

        if not usuario:
            return jsonify({'response': "Hola, Para ayudarte mejor, por favor dime primero tu nombre (ej: Soy Juan)."})

        # 3. EXTRACCION DE DATOS ACADEMICOS (NLP BASICO CON REGEX)
        # Se detecta la carrera y materias mencionadas para enriquecer el perfil en la DB
        prog_match = re.search(r"(?:estudio|carrera|programa|estudiante de)\s+(?:de|es)?\s*([a-zA-Z\s]+)", user_message.lower())
        if prog_match:
            carrera_detectada = prog_match.group(1).strip().capitalize()
            usuario.programa_academico = carrera_detectada
            db.session.commit()

        # 4. GESTION DE MEMORIA (RESUMEN AUTOMATICO)
        # Cada 4 mensajes, el sistema genera un resumen para optimizar el contexto de la IA
        num_mensajes = ChatHistory.query.filter_by(user_id=usuario.id).count()
        texto_resumen_visible = ""
        
        if num_mensajes > 0 and num_mensajes % 4 == 0:
            past_for_summary = ChatHistory.query.filter_by(user_id=usuario.id).order_by(ChatHistory.id.desc()).limit(10).all()
            texto_h = " ".join([m.content for m in reversed(past_for_summary)])
            resumen_prompt = f"Resume los temas clave tratados recientemente: {texto_h}"
            res_ia = model.generate_content(resumen_prompt)
            usuario.summary = res_ia.text
            db.session.commit()
            texto_resumen_visible = f"\n\n--- RESUMEN DE SESION ---\n{usuario.summary}"

        # 5. CONSTRUCCION DEL PROMPT CONTEXTUALIZADO
        # Se combina el perfil del usuario, el resumen previo y el historial de la DB
        history_formatted = [
            {"role": "user", "parts": [{"text": SYSTEM_PROMPT + f" [PERFIL: {usuario.username}] [RESUMEN: {usuario.summary or 'N/A'}]"}]},
            {"role": "model", "parts": [{"text": "Listo."}]}
        ]

       # 6. GENERACION Y ALMACENAMIENTO DE RESPUESTA
        chat_session = model.start_chat(history=history_formatted)
        response = chat_session.send_message(user_message)
        bot_text = response.text.strip()
        
        if mensaje_prefijo:
            bot_text = f"{mensaje_prefijo}\n\n{bot_text}"
        if texto_resumen_visible:
            bot_text = f"{bot_text}{texto_resumen_visible}"
            
        # Se guardan ambos mensajes en la tabla ChatHistory (Persistencia Real)
        db.session.add(ChatHistory(role='user', content=user_message, user_id=usuario.id))
        db.session.add(ChatHistory(role='model', content=bot_text, user_id=usuario.id))
        db.session.commit()

        return jsonify({'response': bot_text, 'usuario_actual': usuario.username})

    except Exception as e:
        db.session.rollback() # Revierte cambios en la DB en caso de error
        print(f"Error detectado: {e}")
        return jsonify({'response': "Error interno del servidor."}), 500