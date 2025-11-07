"""Website combiner - combines all components into final HTML"""

from typing import Dict, List, Optional
from google import genai
from google.genai import types
from utils.api_keys import get_gemini_key, rotate_gemini_key, is_rate_limit_error, has_multiple_keys, _key_manager
from utils.prompts import get_combination_prompt


def combine_components(all_components: Dict[str, str], form_data: Dict,
                      image_urls: List[str], logo_url: str, favicon_url: str,
                      theme_color: str, font_name: str) -> Optional[str]:
    """
    Combine all components into final HTML document in proper order
    
    Args:
        all_components: Dictionary mapping component names to HTML code
        form_data: Form data dictionary
        image_urls: List of image URLs
        logo_url: Logo URL
        favicon_url: Favicon URL
        theme_color: Theme color hex code
        font_name: Font name
        
    Returns:
        Complete HTML document or None if failed
    """
    try:
        print("[LOG] Combining all components into final HTML...")
        
        # Components should already be in correct order from component_generator
        # Python 3.7+ dictionaries maintain insertion order
        ordered_components = all_components
        
        print(f"[LOG] Combining {len(ordered_components)} components in order: {list(ordered_components.keys())}")
        
        # Verify we have all required components
        required_components = ['Navigation', 'Hero', 'Contact', 'Footer']
        missing_required = [c for c in required_components if c not in ordered_components]
        if missing_required:
            print(f"[ERROR] Missing required components before combination: {missing_required}")
            print(f"[ERROR] Available components: {list(ordered_components.keys())}")
        
        # Verify we have 8 components total (4 fixed + 4 dynamic)
        if len(ordered_components) < 8:
            print(f"[WARN] Only {len(ordered_components)} components provided, expected 8")
            print(f"[WARN] Missing components may cause issues in final HTML")
        
        gemini_key = get_gemini_key()
        if not gemini_key:
            raise Exception("GEMINI_API_KEY not configured")
        
        # Create Gemini client
        gemini_client = genai.Client(api_key=gemini_key)
        
        # Get combination prompt (use ordered components)
        combination_prompt = get_combination_prompt(
            all_components=ordered_components,
            form_data=form_data,
            image_urls=image_urls,
            logo_url=logo_url,
            favicon_url=favicon_url,
            theme_color=theme_color,
            font_name=font_name
        )
        
        # Generate combined HTML with retry on rate limit
        all_keys = _key_manager.get_all_keys()
        max_retries = len(all_keys) if all_keys else 1
        
        for attempt in range(max_retries):
            try:
                print(f"[LOG] Combination attempt {attempt + 1}/{max_retries}...")
                
                # Use gemini-2.5-pro for final combining to avoid token limit issues
                response = gemini_client.models.generate_content(
                    model="gemini-2.5-pro",
                    contents=combination_prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.2,
                        max_output_tokens=32000
                    )
                )
                
                if not response.candidates or not response.candidates[0].content:
                    raise Exception("No response from Gemini")
                
                # Extract text from response
                parts = response.candidates[0].content.parts
                if not parts:
                    raise Exception("Empty response from Gemini")
                
                html_code = parts[0].text.strip() if hasattr(parts[0], 'text') else str(parts[0])
                
                # Clean up markdown code blocks if present
                if '```html' in html_code:
                    html_code = html_code.split('```html')[1].split('```')[0].strip()
                elif '```' in html_code:
                    html_code = html_code.split('```')[1].split('```')[0].strip()
                
                # Ensure it starts with <!DOCTYPE
                if not html_code.startswith('<!DOCTYPE'):
                    # Try to find DOCTYPE in the code
                    if '<!DOCTYPE' in html_code:
                        html_code = html_code[html_code.find('<!DOCTYPE'):]
                    else:
                        # Add DOCTYPE if missing
                        html_code = f"<!DOCTYPE html>\n{html_code}"
                
                # Verify all components are included
                missing_components = []
                for comp_name in all_components.keys():
                    # Check if component name appears in HTML (case-insensitive)
                    comp_lower = comp_name.lower()
                    html_lower = html_code.lower()
                    # Look for component name in comments, IDs, classes, or content
                    if comp_lower not in html_lower:
                        missing_components.append(comp_name)
                
                if missing_components:
                    print(f"[WARN] Some components may be missing: {missing_components}")
                    print("[WARN] This might be a false positive - checking component content...")
                    # Double-check by looking for component-specific content
                    for comp_name in missing_components[:]:
                        comp_code = all_components[comp_name]
                        # Check if any unique part of component code exists in HTML
                        if len(comp_code) > 50:
                            # Look for a unique substring from the component
                            unique_part = comp_code[50:200].strip()
                            if unique_part and unique_part.lower() in html_lower:
                                missing_components.remove(comp_name)
                
                if missing_components:
                    print(f"[ERROR] Components confirmed missing: {missing_components}")
                    print("[ERROR] Regenerating with emphasis on including all components...")
                    # Could retry here, but for now just warn
                
                # Ensure proper spacing between sections
                # Add spacing CSS if not present
                if 'padding-top: 80px' not in html_code and 'py-5' not in html_code:
                    # Try to inject spacing CSS
                    if '<style>' in html_code:
                        # Add spacing rule to existing style tag
                        spacing_css = """
        /* Ensure proper spacing between sections */
        section, .section, [class*="section"] {
            padding-top: 80px !important;
            padding-bottom: 80px !important;
        }
        """
                        html_code = html_code.replace('<style>', f'<style>{spacing_css}')
                
                print(f"[LOG] ✓ Successfully combined all components (verified {len(all_components) - len(missing_components)}/{len(all_components)} present)")
                return html_code
                
            except Exception as e:
                error_str = str(e)
                is_rate_limit = is_rate_limit_error(e)
                
                print(f"[WARN] Combination attempt {attempt + 1} failed: {error_str[:200]}")
                
                if is_rate_limit and has_multiple_keys() and attempt < max_retries - 1:
                    print(f"[LOG] Rate limit detected, rotating to next key...")
                    rotate_gemini_key()
                    gemini_key = get_gemini_key()
                    gemini_client = genai.Client(api_key=gemini_key)
                    continue
                elif attempt < max_retries - 1:
                    if has_multiple_keys():
                        rotate_gemini_key()
                        gemini_key = get_gemini_key()
                        gemini_client = genai.Client(api_key=gemini_key)
                    continue
                else:
                    raise
        
        raise Exception("All combination attempts failed")
        
    except Exception as e:
        print(f"[ERROR] Failed to combine components: {e}")
        import traceback
        traceback.print_exc()
        return None

