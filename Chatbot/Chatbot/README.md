# UniBuddy - Asistente Academico Inteligente

**UniBuddy** es un chatbot educativo diseñado para ayudar a estudiantes con tareas, conceptos y organizacion academica. 
Utiliza la API de **Google Gemini** para generar respuestas y **Flask** con **SQL Server** para la gestion de perfiles y memoria de conversacion.

## Caracteristicas
* **Identificacion de Usuario**: Reconoce nombres y carreras para personalizar el trato de forma automatica.
* **Memoria de Sesion**: Genera resumenes de los temas tratados cada 4 mensajes para facilitar el estudio.
* **Interfaz de Usuario**: Diseño oscuro ("Dark Mode") optimizado para reducir la fatiga visual durante largas sesiones de estudio.

## Tecnologias Utilizadas
* **Backend**: Python 3.10+ / Flask.
* **Base de Datos**: Microsoft SQL Server (gestionada mediante SQLAlchemy).
* **IA**: Google Generative AI - Modelo: `models/gemma-3-4b-it`.
* **Frontend**: HTML5, CSS3 (Bootstrap) y JavaScript (Marked.js para renderizar Markdown).

## Requisitos Previos
1. Tener instalado **Microsoft SQL Server**.
2. Una **Google API Key** valida para acceder a Gemini.

## Instalacion y Uso
1. Clonar el repositorio.

2. Instalar las dependencias necesarias:
  ```bash
    pip install -r requirements.txt
    ```

3. Configurar las variables de entorno en un archivo `.env` en la raiz del proyecto:
    ```env
    GOOGLE_API_KEY=tu_llave_aqui
    DB_SERVER=nombre_de_tu_servidor
    DB_NAME=ChatbotDB
    SECRET_KEY=clave_secreta_para_sesiones
    ```

4. Ejecutar la aplicacion:
    ```bash
    python runserver.py
    ```

## Estructura del Proyecto
El sistema sigue un patron de diseño modular para facilitar el mantenimiento:

* **Chatbot/**: Paquete principal de la aplicacion.
    * **static/**: Archivos CSS y recursos visuales.
    * **templates/**: Plantillas HTML (index.html, layout.html).
    * **__init__.py**: Configuracion de Flask y conexion a SQL Server.
    * **views.py**: Logica de control, rutas y comunicacion con Gemini API.
* **models.py**: Definicion de tablas (User, ChatHistory) mediante SQLAlchemy.
* **runserver.py**: Punto de entrada para iniciar el servidor web.

## Notas de Implementacion
* **Persistencia**: Se utiliza SQLAlchemy ORM para mapear los objetos de Python directamente a tablas de SQL Server, garantizando que el historial de chat no se pierda al cerrar el navegador.
* **NLP Basico**: El sistema utiliza expresiones regulares (Regex) para detectar el nombre del estudiante y su carrera dentro del flujo natural de la conversacion, evitando formularios tediosos.
* **Seguridad**: Se implementa la carga de variables mediante `python-dotenv` para proteger las credenciales de la base de datos y la API Key de Google.

