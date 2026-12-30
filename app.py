import os
from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types

app = Flask(__name__)

# Initialize the Gemini Client
client = genai.Client()

@app.route('/')
def home():
    # Loads templates/index.html
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    data = request.get_json()
    mode = data.get('mode')
    topic = data.get('topic')

    if not topic:
        return jsonify({'error': 'No topic provided'}), 400

    prompts = {
        'explain': f"Explain the following concept clearly for a student, using simple language and one real-world analogy:\n\n{topic}",
        'summarize': f"Summarize the following study material into key bullet points:\n\n{topic}",
        'quiz': f"Create a short 3-question multiple-choice quiz based on this topic, and include the answer key at the very bottom:\n\n{topic}"
    }

    selected_prompt = prompts.get(mode, prompts['explain'])

    try:
        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=selected_prompt,
            config=types.GenerateContentConfig(
                system_instruction="You are LearnMate, a helpful and encouraging academic tutor. Format your responses cleanly using plain text and bullet points.",
                temperature=0.7,
            )
        )
        return jsonify({'reply': response.text})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    if not os.environ.get("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY environment variable not found!")
    app.run(debug=True)
