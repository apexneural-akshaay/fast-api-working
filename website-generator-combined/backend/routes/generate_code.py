"""Route for AI-powered HTML code generation"""

from flask import Blueprint, request, jsonify
import os
import json
from google import genai
from google.genai import types
from datetime import datetime
from utils.prompts import get_code_edit_prompt
from utils.constants import DEFAULT_COMPONENT
from utils.api_keys import get_gemini_key, rotate_gemini_key, is_rate_limit_error, has_multiple_keys, _key_manager
from utils.bootstrap_docs import get_or_upload_bootstrap_docs
from utils.wordpress_publisher import WordPressPublisher

generate_code_bp = Blueprint('generate_code', __name__)

@generate_code_bp.route('/edit_component', methods=['POST'])
def edit_component():
    """
    Edit the React component based on user instruction
    Input: { "prompt": "user instruction", "currentCode": "current JSX code" }
    Output: { "code": "updated JSX code" }
    """
    try:
        data = request.json
        user_prompt = data.get('prompt', '')
        current_code = data.get('currentCode', DEFAULT_COMPONENT)
        available_images = data.get('availableImages', [])
        
        print(f"[LOG] Received user edit prompt: {user_prompt}")
        print(f"[LOG] Available images: {len(available_images)}")
        
        if not user_prompt:
            return jsonify({"error": "Prompt is required"}), 400
        
        # Use Gemini LLM for code editing
        gemini_key = get_gemini_key()
        if not gemini_key:
            return jsonify({"error": "GEMINI_API_KEY not configured"}), 500

        print("[LOG] Calling Gemini LLM for code editing...")
        
        # Create Gemini client
        gemini_client = genai.Client(api_key=gemini_key)
        
        # Get user prompt
        user_prompt_text = get_code_edit_prompt(user_prompt, current_code, available_images)
        
        # System message for code editing
        system_message = "You are an expert web developer. Edit the provided code based on user instructions. Return only the updated code, no explanations."
        
        full_prompt = f"{system_message}\n\n{user_prompt_text}"
        
        # Generate code with Gemini
        response = gemini_client.models.generate_content(
            model="gemini-2.0-flash-exp",
            contents=full_prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=4096
            )
        )
        
        if not response.candidates or not response.candidates[0].content:
            return jsonify({"error": "Failed to generate code: No response from Gemini"}), 500
        
        # Extract text from response
        parts = response.candidates[0].content.parts
        if not parts:
            return jsonify({"error": "Failed to generate code: Empty response from Gemini"}), 500
        
        generated_code = parts[0].text.strip() if hasattr(parts[0], 'text') else str(parts[0])
        
        # Clean up markdown code blocks if present
        if generated_code.startswith('```'):
            # Remove markdown code fences
            lines = generated_code.split('\n')
            # Remove first line (```jsx or similar)
            lines = lines[1:]
            # Remove last line (```)
            if lines and lines[-1].strip() == '```':
                lines = lines[:-1]
            generated_code = '\n'.join(lines)
        
        print("[LOG] AI returned HTML website successfully")
        
        return jsonify({
            "code": generated_code.strip(),
            "success": True
        })
        
    except Exception as e:
        print(f"[ERROR] Error in edit_component: {str(e)}")
        return jsonify({
            "error": str(e),
            "success": False
        }), 500

@generate_code_bp.route('/create_website', methods=['POST', 'OPTIONS'])
def create_website():
    """
    Create a complete professional website from form data
    Generates 1 hero image, saves uploaded logo/favicon, 
    then asks Claude to generate a complete trending HTML website directly in one go
    Input: FormData with all business information
    Output: { "code": "complete HTML code", "images": ["image urls"], "success": true }
    """
    # Handle preflight OPTIONS request
    if request.method == 'OPTIONS':
        response = jsonify({})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST, OPTIONS')
        return response
    
    try:
        from werkzeug.utils import secure_filename
        
        # Debug: Log all request info
        print(f"[LOG] Content-Type: {request.content_type}")
        print(f"[LOG] Content-Length: {request.content_length}")
        print(f"[LOG] Request method: {request.method}")
        print(f"[LOG] Request headers: {dict(request.headers)}")
        print(f"[LOG] Has form data: {bool(request.form)}")
        print(f"[LOG] Has files: {bool(request.files)}")
        
        # Try to access form data - Flask should parse it automatically
        # If form is empty, check if it's a parsing issue
        form_dict = dict(request.form) if request.form else {}
        files_dict = dict(request.files) if request.files else {}
        
        print(f"[LOG] Form keys: {list(form_dict.keys())}")
        print(f"[LOG] File keys: {list(files_dict.keys())}")
        print(f"[LOG] Form values: {form_dict}")
        
        # If no form data and no files, check content type
        if not form_dict and not files_dict:
            content_type = request.content_type or ''
            print(f"[ERROR] No form data or files received")
            print(f"[ERROR] Content-Type header: {content_type}")
            
            # If content type doesn't include multipart, return 415
            if content_type and 'multipart/form-data' not in content_type:
                return jsonify({
                    "error": f"Invalid content type: {content_type}. Expected multipart/form-data",
                    "received_content_type": content_type,
                    "hint": "Make sure axios is sending FormData without manually setting Content-Type header"
                }), 415
            else:
                # Content type is correct but no data
                return jsonify({
                    "error": "No form data received. Make sure all fields are filled.",
                    "content_type": content_type
                }), 400
        
        # Extract form data
        form_data = {
            'siteName': request.form.get('siteName', ''),
            'businessSize': request.form.get('businessSize', 'Small'),
            'themeColor': request.form.get('themeColor', '#4f46e5'),
            'fontName': request.form.get('fontName', 'Inter'),
            'businessCategory': request.form.get('businessCategory', ''),
            'businessSubCategory': request.form.get('businessSubCategory', ''),
            'businessAddress': request.form.get('businessAddress', ''),
            'email': request.form.get('email', ''),
            'phone': request.form.get('phone', ''),
            'facebook': request.form.get('facebook', ''),
            'instagram': request.form.get('instagram', ''),
            'linkedin': request.form.get('linkedin', ''),
            'twitter': request.form.get('twitter', ''),
            'services': request.form.get('services', ''),
            'extraPrompt': request.form.get('extraPrompt', ''),
            'aboutBusiness': request.form.get('aboutBusiness', '')
        }
        
        print(f"[LOG] Received form data: {form_data}")
        
        # Validate required fields
        if not form_data['siteName']:
            return jsonify({"error": "Site name is required"}), 400
        if not form_data['businessCategory']:
            return jsonify({"error": "Business Category is required"}), 400
        if not form_data['businessSubCategory']:
            return jsonify({"error": "Business Sub Category is required"}), 400
        
        # Step 1: Save uploaded logo and favicon
        logo_url = None
        favicon_url = None
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        os.makedirs('static/generated', exist_ok=True)
        
        if 'logoImage' in request.files:
            logo_file = request.files['logoImage']
            if logo_file and logo_file.filename:
                filename = secure_filename(f"logo_{timestamp}_{logo_file.filename}")
                filepath = f"static/generated/{filename}"
                logo_file.save(filepath)
                logo_url = f"/static/generated/{filename}"
                print(f"[LOG] Logo saved: {logo_url}")
        
        if 'faviconImage' in request.files:
            favicon_file = request.files['faviconImage']
            if favicon_file and favicon_file.filename:
                filename = secure_filename(f"favicon_{timestamp}_{favicon_file.filename}")
                filepath = f"static/generated/{filename}"
                favicon_file.save(filepath)
                favicon_url = f"/static/generated/{filename}"
                print(f"[LOG] Favicon saved: {favicon_url}")
        
        # Step 2: Plan website components
        from utils.component_planner import plan_website_components
        
        print("[LOG] Step 2: Planning website components...")
        plan_data = plan_website_components(form_data)
        
        if not plan_data:
            return jsonify({
                "error": "Failed to plan website components",
                "success": False
            }), 500
        
        print(f"[LOG] Planning complete: {len(plan_data.get('dynamic_components', []))} dynamic components")
        
        # Step 3: Generate 3 images (hero + 2 additional based on planning)
        gemini_key = get_gemini_key()
        if not gemini_key:
            return jsonify({"error": "GEMINI_API_KEY not configured"}), 500
        
        print("[LOG] Step 3: Generating 3 images (hero + 2 additional)...")
        
        image_urls = []
        
        from PIL import Image
        from io import BytesIO
        
        business_category = form_data.get('businessCategory', '')
        business_sub_category = form_data.get('businessSubCategory', '')
        theme_color = form_data.get('themeColor', '#4f46e5')
        
        # Get image prompts from plan
        image_plan = plan_data.get('image_plan', {})
        hero_prompt = image_plan.get('hero_image', {}).get('prompt', 
            f"""Generate 1 professional, high-quality RECTANGULAR hero banner image that visually represents the business category "{business_category}" and subcategory "{business_sub_category}".

CRITICAL REQUIREMENTS:
- FIXED SIZE: 1920x600 pixels (16:5 aspect ratio) - RECTANGULAR hero banner
- Focus on the BUSINESS CATEGORY and SUBCATEGORY, NOT specific services or company details
- Visual representation should be about the industry/field itself
- Ultra-professional, premium business quality
- Modern, sleek, and visually stunning
- Clean composition with space for text overlay
- Theme color: {theme_color}
- Industry-specific imagery for {business_category} - {business_sub_category} category""")
        
        additional_image_1_prompt = image_plan.get('additional_image_1', {}).get('prompt', 
            f"Professional business image representing {business_category} - {business_sub_category} category")
        additional_image_2_prompt = image_plan.get('additional_image_2', {}).get('prompt',
            f"Professional business image representing {business_category} - {business_sub_category} category")
        
        # Generate all 3 images
        image_prompts = [
            ("hero", hero_prompt),
            ("additional_1", additional_image_1_prompt),
            ("additional_2", additional_image_2_prompt)
        ]
        
        all_keys = _key_manager.get_all_keys()
        max_retries = len(all_keys) if all_keys else 1
        
        for img_type, img_prompt in image_prompts:
            img_generated = False
            
            print(f"[LOG] Generating {img_type} image...")
            
            for attempt in range(max_retries):
                try:
                    gemini_key = get_gemini_key()
                    if not gemini_key:
                        break
                    
                    print(f"[LOG] Attempt {attempt + 1}/{max_retries} for {img_type}...")
                    gemini_client = genai.Client(api_key=gemini_key)
                    
                    img_response = gemini_client.models.generate_content(
                        model="gemini-2.0-flash-exp-image-generation",
                        contents=img_prompt,
                        config=types.GenerateContentConfig(
                            response_modalities=['Text', 'Image']
                        )
                    )
                    
                    parts = img_response.candidates[0].content.parts if img_response.candidates else []
                    for part in parts:
                        inline = getattr(part, 'inline_data', None)
                        if inline and getattr(inline, 'data', None):
                            try:
                                img_bytes = inline.data
                                image = Image.open(BytesIO(img_bytes))
                                # Use proper filename based on image type
                                if img_type == "hero":
                                    filename = f"hero_{timestamp}_0.png"
                                elif img_type == "additional_1":
                                    filename = f"additional_{timestamp}_1.png"
                                elif img_type == "additional_2":
                                    filename = f"additional_{timestamp}_2.png"
                                else:
                                    filename = f"{img_type}_{timestamp}_{len(image_urls)}.png"
                                image_path = f"static/generated/{filename}"
                                image.save(image_path)
                                image_urls.append(f"/static/generated/{filename}")
                                print(f"[LOG] {img_type} image generated successfully: {filename}")
                                img_generated = True
                                break
                            except Exception as save_err:
                                print(f"[WARN] Failed saving {img_type} image: {save_err}")
                    
                    if img_generated:
                        break
                        
                except Exception as e:
                    error_str = str(e)
                    is_rate_limit = is_rate_limit_error(e)
                    
                    print(f"[WARN] {img_type} attempt {attempt + 1} failed: {error_str[:200]}")
                    
                    if is_rate_limit and has_multiple_keys() and attempt < max_retries - 1:
                        rotate_gemini_key()
                        continue
                    elif has_multiple_keys() and attempt < max_retries - 1:
                        rotate_gemini_key()
                        continue
                    else:
                        break
            
            if not img_generated:
                print(f"[WARN] Failed to generate {img_type} image, continuing with available images...")
        
        print(f"[LOG] Generated {len(image_urls)} image(s) successfully")
        
        # Ensure we have at least 1 image (hero)
        if len(image_urls) < 1:
            return jsonify({
                "error": f"No images generated. Please check your API keys or try again later.",
                "success": False
            }), 500
        
        # Step 4: Generate 8 components
        print("[LOG] Step 4: Generating 8 components...")
        
        from utils.component_generator import generate_all_components
        
        theme_color = form_data.get('themeColor', '#4f46e5')
        font_name = form_data.get('fontName', 'Inter')
        
        # Get image plan from planning
        image_prompts_info = plan_data.get('image_plan', {})
        
        all_components = generate_all_components(
            plan_data=plan_data,
            form_data=form_data,
            image_urls=image_urls,
            logo_url=logo_url if logo_url else '',
            favicon_url=favicon_url if favicon_url else '',
            theme_color=theme_color,
            font_name=font_name,
            business_category=business_category,
            business_sub_category=business_sub_category,
            image_prompts_info=image_prompts_info
        )
        
        if not all_components or len(all_components) < 4:
            return jsonify({
                "error": f"Failed to generate components. Only {len(all_components)} components generated.",
                "success": False
            }), 500
        
        print(f"[LOG] Successfully generated {len(all_components)} components")
        
        # Step 5: Combine all components into final HTML
        print("[LOG] Step 5: Combining all components into final HTML...")
        
        from utils.website_combiner import combine_components
        
        try:
            generated_code = combine_components(
                all_components=all_components,
                form_data=form_data,
                image_urls=image_urls,
                logo_url=logo_url if logo_url else '',
                favicon_url=favicon_url if favicon_url else '',
                theme_color=theme_color,
                font_name=font_name
            )
            
            if not generated_code:
                return jsonify({
                    "error": "Failed to combine components into final HTML",
                    "success": False
                }), 500
            
            # Validate HTML structure
            if not generated_code or len(generated_code.strip()) < 100:
                raise Exception("Generated code is too short or empty. Please try again.")
            
            # Ensure basic HTML structure exists
            if '<html' not in generated_code.lower() or '<body' not in generated_code.lower():
                raise Exception("Generated code is missing required HTML structure (html, body tags)")
            
            # Ensure Bootstrap CSS is included
            if 'bootstrap' not in generated_code.lower() or 'cdn.jsdelivr.net/npm/bootstrap' not in generated_code.lower():
                print("[WARN] Bootstrap CSS not found in generated code, adding it...")
                bootstrap_css = '<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">\n'
                bootstrap_js = '<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>\n'
                if '</head>' in generated_code:
                    generated_code = generated_code.replace('</head>', bootstrap_css + '</head>')
                elif '<head>' in generated_code:
                    generated_code = generated_code.replace('<head>', '<head>\n' + bootstrap_css)
                if '</body>' in generated_code:
                    generated_code = generated_code.replace('</body>', bootstrap_js + '</body>')
                elif '<body>' in generated_code:
                    generated_code = generated_code.replace('<body>', '<body>\n' + bootstrap_js)
            
            print("[LOG] Website generated successfully with component-based approach")
            print(f"[LOG] Generated code length: {len(generated_code)} characters")
            print(f"[LOG] Generated images count: {len(image_urls)}")
            print(f"[LOG] Generated components count: {len(all_components)}")
            
            return jsonify({
                "code": generated_code.strip(),
                "images": image_urls,
                "success": True
            })
                
        except Exception as e:
            print(f"[ERROR] Failed to combine components: {e}")
            import traceback
            traceback.print_exc()
            return jsonify({
                "error": f"Failed to generate website: {str(e)}",
                "success": False
            }), 500
        
    except Exception as e:
        print(f"[ERROR] Error in create_website: {str(e)}")
        return jsonify({
            "error": str(e),
            "success": False
        }), 500

@generate_code_bp.route('/publish-to-wordpress', methods=['POST', 'OPTIONS'])
def publish_to_wordpress():
    """
    Publish generated HTML website to WordPress
    Input: { "title": "Website Title", "htmlContent": "<full HTML>", "images": [{"url": "...", "filename": "..."}] }
    Output: { "success": true, "postUrl": "https://wordpress.apexneural.cloud/post-slug", "postId": 123 }
    """
    # Handle preflight OPTIONS request
    if request.method == 'OPTIONS':
        response = jsonify({})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST, OPTIONS')
        return response
    
    try:
        data = request.json
        title = data.get('title', '')
        html_content = data.get('htmlContent', '')
        images = data.get('images', [])
        
        if not title:
            return jsonify({"error": "Title is required"}), 400
        if not html_content:
            return jsonify({"error": "HTML content is required"}), 400
        
        # Get WordPress credentials from environment
        # Using the credentials provided by user
        wp_url = os.getenv('WP_URL', 'https://wordpress.apexneural.cloud')
        wp_username = os.getenv('WP_USERNAME', 'admin')
        wp_password = os.getenv('WP_PASSWORD', 'PMPsX0IR4tx88cr2d8fW')
        # Default to False (Basic Auth with Application Password) for external API access
        # Cookie auth only works reliably within WordPress context
        use_cookie_auth = os.getenv('WP_USE_COOKIE_AUTH', 'false').lower() == 'true'
        
        # Note: The password should be an Application Password (not regular password)
        # Create one at: https://wordpress.apexneural.cloud/wp-admin/user-edit.php?user_id=1
        # Or: wp-admin -> Users -> Edit User -> Application Passwords
        
        if not wp_url or not wp_username or not wp_password:
            return jsonify({
                "error": "WordPress credentials not configured. Please add WP_URL, WP_USERNAME, and WP_PASSWORD to .env file."
            }), 500
        
        print(f"[LOG] Publishing to WordPress: {title}")
        print(f"[LOG] WordPress URL: {wp_url}")
        print(f"[LOG] WordPress Username: {wp_username}")
        print(f"[LOG] Authentication method: {'Cookie-based' if use_cookie_auth else 'Basic Auth (Application Password)'}")
        print(f"[LOG] Images to upload: {len(images)}")
        
        # Initialize WordPress publisher
        publisher = WordPressPublisher(wp_url, wp_username, wp_password, use_cookie_auth=use_cookie_auth)
        
        # Test connection first
        print("[LOG] Testing WordPress API connection...")
        connection_test = publisher.test_connection()
        if not connection_test.get('success'):
            error_msg = connection_test.get('message', 'Authentication failed')
            print(f"[ERROR] WordPress authentication failed: {error_msg}")
            
            # Provide helpful error message with suggestions
            if not use_cookie_auth:
                error_response = f"WordPress authentication failed: {error_msg}\n\n"
                error_response += "SOLUTION: Create an Application Password:\n"
                error_response += f"1. Go to: {wp_url}/wp-admin/user-edit.php?user_id=1 (or Users -> Edit User)\n"
                error_response += "2. Scroll to 'Application Passwords' section\n"
                error_response += "3. Create a new Application Password\n"
                error_response += "4. Copy the password and update WP_PASSWORD in .env file\n"
                error_response += "\nNote: Application Passwords are required for external REST API access (WordPress 5.6+)."
            else:
                error_response = f"WordPress cookie authentication failed: {error_msg}\n\n"
                error_response += "Cookie authentication may not work for external API access.\n"
                error_response += "SOLUTION: Use Application Password instead:\n"
                error_response += "1. Set WP_USE_COOKIE_AUTH=false in .env\n"
                error_response += f"2. Create Application Password at: {wp_url}/wp-admin/user-edit.php?user_id=1\n"
                error_response += "3. Update WP_PASSWORD with the Application Password"
            
            return jsonify({
                "error": error_response,
                "success": False
            }), 401
        else:
            print(f"[LOG] WordPress authentication successful: {connection_test.get('message')}")
        
        # Build backend base URL for resolving relative image paths
        backend_base_url = request.host_url.rstrip('/')
        if backend_base_url.startswith('http://'):
            backend_base_url = backend_base_url.replace('http://', 'https://', 1) if 'localhost' not in backend_base_url else backend_base_url
        
        # Upload images and build URL mapping
        image_url_mapping = {}
        
        # ALWAYS extract images from HTML content as well (in addition to provided images)
        # This ensures we catch ALL images, not just ones the frontend found
        print("[LOG] Extracting ALL images from HTML content...")
        import re
        
        # Extract from img tags
        img_pattern = r'<img[^>]+src=["\']([^"\']+)["\']'
        html_images = re.findall(img_pattern, html_content, re.IGNORECASE)
        
        # Extract from CSS url()
        css_pattern = r'url\(["\']?([^"\')]+)["\']?\)'
        css_images = re.findall(css_pattern, html_content, re.IGNORECASE)
        
        # Extract from srcset
        srcset_pattern = r'srcset=["\']([^"\']+)["\']'
        srcset_matches = re.findall(srcset_pattern, html_content, re.IGNORECASE)
        srcset_images = []
        for srcset in srcset_matches:
            # srcset format: "image1.jpg 1x, image2.jpg 2x"
            urls = [u.strip().split(' ')[0] for u in srcset.split(',')]
            srcset_images.extend(urls)
        
        # Combine all found images
        all_html_images = list(set(html_images + css_images + srcset_images))
        print(f"[LOG] Found {len(all_html_images)} unique images in HTML (img: {len(html_images)}, CSS: {len(css_images)}, srcset: {len(srcset_images)})")
        
        # Filter for local images (not data URIs, not external URLs)
        backend_url_check = backend_base_url.rstrip('/')
        local_images = []
        for url in all_html_images:
            # Skip data URIs
            if url.startswith('data:'):
                continue
            # Include relative paths
            if url.startswith('/static/') or url.startswith('../static/') or '/static/' in url:
                local_images.append(url)
                continue
            # Include absolute URLs that are our backend
            if url.startswith('http'):
                if '127.0.0.1' in url or 'localhost' in url or backend_url_check in url:
                    local_images.append(url)
                    continue
            # Include any image file extensions
            if re.search(r'\.(png|jpg|jpeg|gif|webp|svg)(\?|$)', url, re.IGNORECASE):
                local_images.append(url)
        
        print(f"[LOG] Filtered to {len(local_images)} local images to upload")
        
        # Merge with provided images (avoid duplicates)
        provided_urls = {img.get('url', '') for img in images if img.get('url')}
        html_image_list = [{'url': url, 'filename': url.split('/').pop().split('?')[0]} for url in local_images]
        
        # Combine, avoiding duplicates
        combined_images = []
        seen_urls = set()
        
        # Add provided images first
        for img in images:
            url = img.get('url', '')
            if url and url not in seen_urls:
                combined_images.append(img)
                seen_urls.add(url)
        
        # Add HTML-extracted images
        for img in html_image_list:
            url = img.get('url', '')
            # Normalize URL for comparison
            normalized = url.replace('../', '/')
            if normalized not in seen_urls and url not in seen_urls:
                combined_images.append(img)
                seen_urls.add(url)
                seen_urls.add(normalized)
        
        images = combined_images
        print(f"[LOG] Total images to process: {len(images)} (provided: {len(provided_urls)}, HTML-extracted: {len(local_images)}, combined: {len(images)})")
        
        for idx, image_info in enumerate(images, 1):
            image_url = image_info.get('url', '')
            filename = image_info.get('filename', '')
            
            if not image_url:
                print(f"[WARN] Image {idx}/{len(images)}: No URL provided, skipping")
                continue
            
            print(f"[LOG] [{idx}/{len(images)}] Processing image: {image_url}")
            if filename:
                print(f"[LOG]         Filename: {filename}")
            
            # Normalize the image URL - handle all variations
            normalized_url = image_url
            
            # If it's a backend URL, extract the path part for mapping
            original_path = None
            if backend_base_url and backend_base_url in image_url:
                original_path = image_url.replace(backend_base_url, '')
                if not original_path.startswith('/'):
                    original_path = '/' + original_path
                print(f"[LOG]         Extracted path: {original_path}")
            
            # Also get relative variations
            relative_path = None
            if image_url.startswith('/static/'):
                relative_path = image_url
            elif '../static/' in image_url:
                relative_path = image_url.replace('../', '/')
            
            try:
                # Upload image to WordPress
                wp_media = publisher.upload_image_from_url(image_url, backend_base_url)
                
                if wp_media:
                    # WordPress media object can have different URL fields
                    wp_image_url = None
                    if 'source_url' in wp_media:
                        wp_image_url = wp_media['source_url']
                    elif 'url' in wp_media:
                        wp_image_url = wp_media['url']
                    elif 'guid' in wp_media:
                        if isinstance(wp_media['guid'], dict) and 'rendered' in wp_media['guid']:
                            wp_image_url = wp_media['guid']['rendered']
                        elif isinstance(wp_media['guid'], str):
                            wp_image_url = wp_media['guid']
                    
                    if wp_image_url:
                        # Map the original URL
                        image_url_mapping[image_url] = wp_image_url
                        print(f"[LOG] ✓ Mapped: {image_url} -> {wp_image_url}")
                        
                        # Map path variations
                        if original_path and original_path != image_url:
                            image_url_mapping[original_path] = wp_image_url
                            print(f"[LOG] ✓ Mapped path: {original_path} -> {wp_image_url}")
                        
                        if relative_path and relative_path != image_url and relative_path not in image_url_mapping:
                            image_url_mapping[relative_path] = wp_image_url
                            print(f"[LOG] ✓ Mapped relative: {relative_path} -> {wp_image_url}")
                        
                        # Extract path from full URL for additional mappings
                        if image_url.startswith('http'):
                            try:
                                # Get path after domain
                                url_parts = image_url.split('://', 1)[1].split('/', 1)
                                if len(url_parts) > 1:
                                    url_path = '/' + url_parts[1]
                                    if url_path != image_url and url_path not in image_url_mapping:
                                        image_url_mapping[url_path] = wp_image_url
                                        print(f"[LOG] ✓ Mapped URL path: {url_path} -> {wp_image_url}")
                            except:
                                pass
                        
                        media_id = wp_media.get('id', 'N/A')
                        print(f"[LOG] ✓ Image uploaded successfully - Media ID: {media_id}")
                    else:
                        print(f"[WARN] ✗ Image uploaded but no URL found in response")
                        print(f"[WARN]   Response keys: {list(wp_media.keys()) if isinstance(wp_media, dict) else 'Not a dict'}")
                        print(f"[WARN]   Response: {str(wp_media)[:500]}")
                else:
                    print(f"[WARN] ✗ Failed to upload image: {image_url} - No response from WordPress")
            except Exception as e:
                print(f"[WARN] ✗ Error uploading image {image_url}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        print(f"[LOG] Successfully uploaded {len(image_url_mapping)} images")
        
        # Publish HTML website to WordPress
        print("[LOG] Publishing HTML content to WordPress...")
        result = publisher.publish_html_website(
            html_content=html_content,
            title=title,
            image_url_mapping=image_url_mapping,
            categories=[33],
            tags=[34],
            status="publish"
        )
        
        print(f"[LOG] Successfully published to WordPress: {result.get('postUrl')}")
        
        return jsonify({
            "success": True,
            "postUrl": result.get('postUrl'),
            "postId": result.get('postId'),
            "message": "Website published successfully to WordPress"
        })
        
    except Exception as e:
        print(f"[ERROR] Error publishing to WordPress: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "error": f"Failed to publish to WordPress: {str(e)}",
            "success": False
        }), 500
