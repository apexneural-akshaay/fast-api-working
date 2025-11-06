"""Main Flask application for AI Website Builder"""

from flask import Flask, send_from_directory, request
from flask_cors import CORS
from dotenv import load_dotenv
import os
import logging

# Load environment variables
load_dotenv()

# Import routes
from routes.generate_code import generate_code_bp
from routes.generate_image import generate_image_bp

# Initialize Flask app with static folder configuration
app = Flask(__name__, static_folder='static', static_url_path='/static')

# Enable CORS for frontend (React dev server on port 5173)
CORS(app, resources={
    r"/*": {
        "origins": "*",  # Allow all origins
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    }
})

# Add request logging
@app.before_request
def log_request():
    """Log incoming requests"""
    if request.endpoint:
        print(f"[LOG] API Request: {request.method} {request.path}")
        if request.method == 'POST':
            content_type = request.content_type or ''
            # Only try to access request.json if Content-Type is JSON
            if 'application/json' in content_type:
                try:
                    if request.json:
                        data_preview = str(request.json)[:100] + "..." if len(str(request.json)) > 100 else str(request.json)
                        print(f"[LOG] Request Data (JSON): {data_preview}")
                except Exception:
                    pass  # Don't fail if JSON parsing fails
            elif 'multipart/form-data' in content_type:
                form_keys = list(request.form.keys()) if request.form else []
                file_keys = list(request.files.keys()) if request.files else []
                print(f"[LOG] Request Data (FormData): form_keys={form_keys}, file_keys={file_keys}")
            else:
                print(f"[LOG] Request Content-Type: {content_type}")

# Add security headers for embedding
@app.after_request
def add_headers(response):
    response.headers['Cross-Origin-Embedder-Policy'] = 'require-corp'
    response.headers['Cross-Origin-Opener-Policy'] = 'same-origin'
    response.headers['Cross-Origin-Resource-Policy'] = 'cross-origin'
    
    # Log response status
    if request.endpoint:
        print(f"[LOG] API Response: {request.method} {request.path} -> {response.status_code}")
    
    return response

# Register blueprints
app.register_blueprint(generate_code_bp)
app.register_blueprint(generate_image_bp)

# Serve static files (generated images) - Flask will handle this automatically
# But we add explicit route for better control and CORS
@app.route('/static/generated/<path:filename>', methods=['GET', 'OPTIONS'])
def serve_generated_image(filename):
    """Serve generated images with CORS headers"""
    import os
    from flask import make_response, abort, request
    
    # Handle OPTIONS preflight request
    if request.method == 'OPTIONS':
        response = make_response('', 200)
        response.headers['Access-Control-Allow-Origin'] = '*'
        response.headers['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
        response.headers['Cache-Control'] = 'public, max-age=300'
        response.headers['Content-Type'] = 'image/png'
        response.headers['Cross-Origin-Resource-Policy'] = 'cross-origin'
        response.headers['Cross-Origin-Embedder-Policy'] = 'require-corp'
        response.headers['Cross-Origin-Opener-Policy'] = 'same-origin'
        return response
    
    file_path = os.path.join('static', 'generated', filename)
    if not os.path.exists(file_path):
        print(f"[ERROR] Image file not found: {file_path}")
        abort(404)
    
    print(f"[LOG] Serving image: {file_path}")
    response = make_response(send_from_directory('static/generated', filename))
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Cache-Control'] = 'public, max-age=300'
    response.headers['Content-Type'] = 'image/png'
    return response

@app.route('/')
def index():
    """Health check endpoint"""
    return {
        "status": "running",
        "message": "AI Website Builder Backend API",
        "endpoints": {
            "/edit_component": "POST - Edit React component with AI",
            "/generate_image": "POST - Generate images with Gemini"
        }
    }

if __name__ == '__main__':
    print("=" * 60)
    print("Starting AI Website Builder Backend")
    print("=" * 60)
    print("Server: http://localhost:5000")
    print("Debug mode: ON")
    print("=" * 60)
    
    # Ensure directories exist
    os.makedirs('static/generated', exist_ok=True)
    
    # Run the app
    # Force default port 5000
    app.run(debug=True, host='0.0.0.0', port=5000)

