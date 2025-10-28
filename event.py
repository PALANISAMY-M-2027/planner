from flask import Flask, request, send_from_directory, Response
import threading
import os

app = Flask(__name__)
lock = threading.Lock()
participants = []

PARTICIPANTS_FILE = 'participants.txt'

@app.route('/', methods=['GET'])
def index():
    """Serve the static HTML form file in the repo root."""
    return send_from_directory('.', 'event_registeration.html')

@app.route('/register', methods=['POST'])
def register():
    """Handle form POST from the registration page.

    Expected form fields: name, email, date
    Appends a CSV line to participants.txt and keeps an in-memory list.
    Returns plain text response similar to the original Java server.
    """
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    date = request.form.get('date', '').strip()

    if not name or not email or not date:
        return Response('Missing required fields', status=400, mimetype='text/plain')

    entry = f"{name},{email},{date}"

    with lock:
        participants.append(entry)
        try:
            with open(PARTICIPANTS_FILE, 'a', encoding='utf-8') as f:
                f.write(entry + '\n')
        except Exception as e:
            # If file write fails, return 500 but keep the in-memory list updated
            return Response(f'Failed to save registration: {e}', status=500, mimetype='text/plain')

    return Response('Event Registered Successfully.', status=200, mimetype='text/plain')


if __name__ == '__main__':
    # Default port 8000 to match the original Java server
    port = int(os.environ.get('PORT', 8000))
    # For local development use debug=True; for production configure a proper WSGI server
    app.run(host='0.0.0.0', port=port, debug=True)
