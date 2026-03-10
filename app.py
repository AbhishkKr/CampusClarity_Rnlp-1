from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sqlite3
import logging
import traceback
import re
import google.generativeai as genai
import random

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# API Key for Gemini AI (Use environment variables in production)
GENAI_API_KEY = "AIzaSyCpVBuf2LuQO7VnwuaLGUcVD8HvTEfDWjQ"
genai.configure(api_key=GENAI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# Function to initialize the database
def init_db():
    try:
        logger.info("Initializing database...")
        conn = sqlite3.connect('college_faq.db')
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS faqs
                    (id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    category TEXT NOT NULL)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS website_data
                    (id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL,
                    title TEXT,
                    content TEXT NOT NULL)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS users
                    (id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL)''')
        
        c.execute("INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)", 
                 ('student', 'password123'))
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully!")
    except Exception as e:
        logger.error("Error initializing database: %s\n%s", str(e), traceback.format_exc())
        raise

# Function to clean AI responses
def clean_response(response):
    response = re.sub(r'\*\*|\n+', ' ', response)
    response = re.sub(r'\s+', ' ', response).strip()
    return response

# Simple sentiment analysis (keyword-based for demo purposes)
def analyze_sentiment(message):
    positive_keywords = ['good', 'great', 'awesome', 'happy', 'excellent', 'wonderful', 'okay']
    negative_keywords = ['bad', 'terrible', 'awful', 'sad', 'poor', 'horrible']
    
    message_lower = message.lower()
    if any(keyword in message_lower for keyword in positive_keywords):
        return 'positive'
    elif any(keyword in message_lower for keyword in negative_keywords):
        return 'negative'
    else:
        return 'neutral'

# Simple entity extraction (keyword-based for demo purposes)
def extract_entities(message):
    nouns = []
    verbs = []
    
    message_lower = message.lower()
    if 'campus' in message_lower:
        nouns.append('campus')
    if 'facilities' in message_lower:
        nouns.append('facilities')
    if 'bba' in message_lower:
        nouns.append('bba')
    if 'bca' in message_lower:
        nouns.append('bca')
    if 'st joseph' in message_lower or 'st. joseph' in message_lower:
        nouns.append('st joseph’s university')
    if 'ask' in message_lower:
        verbs.append('ask')
    if 'help' in message_lower:
        verbs.append('help')
    if 'do' in message_lower:
        verbs.append('do')
    
    # For short messages, add a generic entity
    if len(message_lower) <= 5:
        nouns.append('short message')
        verbs.append('greet')
    
    return {'nouns': nouns, 'verbs': verbs}

@app.route('/')
def home():
    try:
        logger.info("Serving login page...")
        return render_template('login.html')
    except Exception as e:
        logger.error("Error serving login page: %s\n%s", str(e), traceback.format_exc())
        return "Error loading the login page", 500

@app.route('/chat')
def chat():
    try:
        logger.info("Serving chat page...")
        return render_template('index.html')
    except Exception as e:
        logger.error("Error serving chat page: %s\n%s", str(e), traceback.format_exc())
        return "Error loading the chat interface", 500

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        if not data or 'username' not in data or 'password' not in data:
            logger.error("Invalid login data: %s", data)
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400

        username = data['username']
        password = data['password']

        conn = sqlite3.connect('college_faq.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            logger.info("Login successful for user: %s", username)
            return jsonify({'success': True, 'redirect': '/chat'})
        else:
            logger.info("Login failed for user: %s", username)
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

    except Exception as e:
        logger.error("Error during login: %s\n%s", str(e), traceback.format_exc())
        return jsonify({'error': 'Internal server error', 'message': str(e)}), 500

@app.route('/ask', methods=['POST'])
def ask():
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            logger.error("Invalid request data: %s", data)
            return jsonify({'error': 'Invalid request data'}), 400

        user_message = data['message'].strip().lower()
        logger.info("Received question: %s", user_message)

        # Perform sentiment analysis and entity extraction
        sentiment = analyze_sentiment(user_message)
        entities = extract_entities(user_message)

        # Handle greetings with one assistance prompt at a time
        greetings = ['hii', 'hello', 'hey', 'hi', 'hey there', 'greetings']
        assistance_prompts = [
            "How can I help you today?",
            "What can I do for you?",
            "How may I be of service?",
            "Is there anything I can help with?",
            "How can I support you?",
            "What do you need assistance with?",
            "How may I lend a hand?",
            "What can I help you with today?",
            "How can I make your day easier?",
            "Let me know how I can assist you!"
        ]
        if user_message in greetings:
            logger.info("Greeting detected: %s", user_message)
            greeting_response = "Hello! Nice to hear from you!"
            selected_prompt = random.choice(assistance_prompts)  # Pick one prompt randomly
            response = f"{greeting_response} {selected_prompt}"
            return jsonify({
                'response': response,
                'sentiment': 'positive',
                'entities': entities
            })

        # Handle short or unclear messages with varied responses
        if len(user_message) <= 5:
            logger.info("Short message detected: %s", user_message)
            varied_responses = [
                "I'm not sure what you mean. Could you please provide more details or ask a specific question?",
                "Hmm, I didn’t catch that! Could you tell me more?",
                "Looks like a short one! What would you like to talk about?",
                "Oops, I need more context! Please elaborate.",
                "Hey there! Give me a bit more to work with, okay?"
            ]
            response = random.choice(varied_responses)
            return jsonify({
                'response': response,
                'sentiment': sentiment,
                'entities': entities
            })

        conn = sqlite3.connect('college_faq.db')
        c = conn.cursor()

        # Exact Match in FAQ Database
        c.execute("SELECT answer FROM faqs WHERE question = ?", (user_message,))
        db_result = c.fetchone()

        if db_result:
            conn.close()
            logger.info("Answer found in FAQ database.")
            return jsonify({'response': db_result[0], 'sentiment': sentiment, 'entities': entities})

        # Partial Match in FAQ Database
        c.execute("SELECT answer FROM faqs WHERE question LIKE ?", (f"%{user_message}%",))
        db_partial_result = c.fetchone()

        if db_partial_result:
            conn.close()
            logger.info("Partial answer found in FAQ database.")
            return jsonify({'response': db_partial_result[0], 'sentiment': sentiment, 'entities': entities})

        # Search in Website Data for Campus Information
        if "campus" in user_message or "st. joseph" in user_message:
            c.execute("SELECT content FROM website_data WHERE title LIKE ?", (f"%{user_message}%",))
            website_result = c.fetchone()
            conn.close()

            if website_result:
                logger.info("Campus-related information found in website data.")
                return jsonify({'response': website_result[0], 'sentiment': sentiment, 'entities': entities})

        conn.close()

        # Query Gemini AI if No Match is Found
        logger.info("No match found, querying Gemini AI...")
        if "campus" in user_message or "st. joseph" in user_message:
            ai_prompt = f"Provide detailed information about {user_message}. Include location, facilities, courses, notable faculty, and any unique features."
        else:
            ai_prompt = f"Provide a direct and clear answer without repeating the question: {user_message}"

        ai_response = model.generate_content(ai_prompt).text
        logger.debug("Raw AI Response: %s", ai_response)

        cleaned_response = clean_response(ai_response)
        return jsonify({'response': cleaned_response, 'sentiment': sentiment, 'entities': entities})

    except Exception as e:
        logger.error("Error processing request: %s\n%s", str(e), traceback.format_exc())
        return jsonify({'error': 'Internal server error', 'message': str(e)}), 500

@app.route('/test', methods=['GET'])
def test():
    return jsonify({'status': 'Server is running!'}), 200

if __name__ == '__main__':
    try:
        init_db()
        logger.info("Starting Flask server on port 8000...")
        app.run(host='0.0.0.0', port=8000, debug=True)
    except Exception as e:
        logger.error("Error starting the application: %s\n%s", str(e), traceback.format_exc())