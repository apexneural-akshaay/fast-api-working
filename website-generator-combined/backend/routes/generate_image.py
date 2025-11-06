"""Route for Gemini image generation"""

from flask import Blueprint, request, jsonify
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
import os
from datetime import datetime

generate_image_bp = Blueprint('generate_image', __name__)

@generate_image_bp.route('/generate_image', methods=['POST'])
def generate_image():
    """
    Generate images using Google Gemini (gemini-2.0-flash-exp-image-generation)
    Input: { "prompt": "image description" }
    Output: { "images": ["url1", "url2", ...] }
    """
    try:
        data = request.json
        prompt = data.get('prompt', '')
        
        print(f"[LOG] Received image generation prompt: {prompt}")
        
        if not prompt:
            return jsonify({"error": "Prompt is required"}), 400
        
        # Initialize Gemini client
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            return jsonify({"error": "GEMINI_API_KEY not configured"}), 500
        
        client = genai.Client(api_key=api_key)
        
        print("[LOG] Calling Gemini Image API (generate_content)...")
        
        # Generate mixed content (text + images)
        response = client.models.generate_content(
            model="gemini-2.0-flash-exp-image-generation",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=['Text', 'Image']
            )
        )
        
        # Save images and collect URLs
        image_urls = []
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs('static/generated', exist_ok=True)

        # Iterate over parts and save any images
        parts = []
        try:
            parts = response.candidates[0].content.parts
        except Exception:
            parts = []

        img_idx = 0
        for part in parts:
            inline = getattr(part, 'inline_data', None)
            if inline and getattr(inline, 'data', None):
                try:
                    img_bytes = inline.data
                    image = Image.open(BytesIO(img_bytes))
                    filename = f"image_{timestamp}_{img_idx}.png"
                    image_path = f"static/generated/{filename}"
                    image.save(image_path)
                    image_urls.append(f"/static/generated/{filename}")
                    img_idx += 1
                except Exception as save_err:
                    print(f"[WARN] Failed saving one image: {save_err}")

        print(f"[LOG] {len(image_urls)} images generated successfully")
        
        return jsonify({
            "images": image_urls,
            "success": True
        })
        
    except Exception as e:
        print(f"[ERROR] Error in generate_image: {str(e)}")
        return jsonify({
            "error": str(e),
            "success": False
        }), 500

