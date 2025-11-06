"""Component planning system for website generation"""

import json
from typing import Dict, List, Optional
from google import genai
from google.genai import types
from utils.api_keys import get_gemini_key, rotate_gemini_key, is_rate_limit_error, has_multiple_keys, _key_manager


def get_planning_prompt(form_data: Dict) -> str:
    """Generate prompt for planning website components"""
    business_name = form_data.get('siteName', 'Business')
    business_category = form_data.get('businessCategory', '')
    business_sub_category = form_data.get('businessSubCategory', '')
    about_business = form_data.get('aboutBusiness', '')
    services_text = form_data.get('services', '')
    services_list = [s.strip() for s in services_text.split('\n') if s.strip()] if services_text else []
    theme_color = form_data.get('themeColor', '#4f46e5')
    
    return f"""You are an expert web developer planning a professional website structure.

BUSINESS INFORMATION:
- Business Name: {business_name}
- Industry Category: {business_category}
- Sub Category: {business_sub_category}
- About Business: {about_business}
- Services: {chr(10).join(f"  • {s}" for s in services_list) if services_list else "Not specified"}
- Theme Color: {theme_color}

YOUR TASK:
1. Analyze the business category "{business_category}" and subcategory "{business_sub_category}"
2. Decide on 4 dynamic components that would be most valuable for this specific industry
3. Assign UNIQUE, TRENDING design styles to each component (NO REPETITION):
   - Glassmorphism, Neumorphism, Brutalism, Minimalism, Gradient Mesh, Card-based, Split-screen, Asymmetric, Grid-based, Timeline, Masonry, Parallax, etc.
   - Each component MUST have a DIFFERENT trending style
   - Components should NOT look the same - each needs unique visual identity
4. Plan where images should be used (hero + 2 additional images)
5. Generate detailed image prompts for the 2 additional images (should be relevant to category/subcategory, NOT user text)
6. Specify image dimensions and how each image should be used in its component

COMPONENT STRUCTURE:
- Fixed Components (already decided):
  1. Navigation/Header - with logo
  2. Hero - with hero image
  3. Contact - with mailto form, address, location
  4. Footer - with social links, copyright

- Dynamic Components (YOU DECIDE 4):
  Based on {business_category} - {business_sub_category}, choose 4 components that make sense:
  Examples: Services, About, Features, Portfolio, Testimonials, Team, Process, Pricing, FAQ, Gallery, Menu, etc.
  These MUST be tailored to the specific industry combination.

IMAGE PLANNING:
- Hero Image: Already planned (rectangular, category/subcategory themed)
- Additional Image 1: Decide which component needs it and create prompt
- Additional Image 2: Decide which component needs it and create prompt
- Image prompts should focus on the INDUSTRY/CATEGORY, not specific business details
- Images should be visually relevant to {business_category} - {business_sub_category}

OUTPUT FORMAT (JSON only, no markdown):
{{
  "dynamic_components": [
    {{
      "name": "Component Name",
      "purpose": "What this component does for this business type",
      "order": 3,
      "design_style": "Unique trending design style (e.g., Glassmorphism, Neumorphism, Gradient Mesh, Card-based, Split-screen, Asymmetric, Grid-based, Timeline, Masonry, Parallax, Brutalism, Minimalism, etc.) - MUST be different from other components",
      "layout_type": "Layout description (e.g., 2-column, 3-column grid, full-width, centered, asymmetric, etc.)",
      "visual_features": "Specific visual features (e.g., rounded corners, shadows, gradients, borders, animations, etc.)",
      "needs_image": true/false,
      "image_placement": "description of where image goes in component",
      "image_dimensions": "Recommended image dimensions (e.g., 800x600, 1200x800, square, etc.)",
      "image_usage": "How the image should be used (background, side image, card image, overlay, etc.)"
    }},
    {{
      "name": "Component Name",
      "purpose": "What this component does",
      "order": 4,
      "design_style": "DIFFERENT trending style from component 3",
      "layout_type": "Layout description",
      "visual_features": "Specific visual features",
      "needs_image": true/false,
      "image_placement": "description",
      "image_dimensions": "Recommended dimensions",
      "image_usage": "How image should be used"
    }},
    {{
      "name": "Component Name",
      "purpose": "What this component does",
      "order": 5,
      "design_style": "DIFFERENT trending style from components 3 and 4",
      "layout_type": "Layout description",
      "visual_features": "Specific visual features",
      "needs_image": true/false,
      "image_placement": "description",
      "image_dimensions": "Recommended dimensions",
      "image_usage": "How image should be used"
    }},
    {{
      "name": "Component Name",
      "purpose": "What this component does",
      "order": 6,
      "design_style": "DIFFERENT trending style from components 3, 4, and 5",
      "layout_type": "Layout description",
      "visual_features": "Specific visual features",
      "needs_image": true/false,
      "image_placement": "description",
      "image_dimensions": "Recommended dimensions",
      "image_usage": "How image should be used"
    }}
  ],
  "image_plan": {{
    "hero_image": {{
      "purpose": "Hero section banner",
      "prompt": "Professional rectangular hero image for {business_category} - {business_sub_category} industry"
    }},
    "additional_image_1": {{
      "component": "Component Name that uses this",
      "purpose": "Why this image is needed",
      "prompt": "Detailed prompt for generating image relevant to {business_category} - {business_sub_category} category. Include: aspect ratio, dimensions, style (professional, modern, business-appropriate), color scheme matching theme, and how it relates to the component it will be used in. NOT user-specific text.",
      "dimensions": "Recommended dimensions (e.g., 1200x800, 800x600, square, etc.)",
      "aspect_ratio": "Aspect ratio (e.g., 16:9, 4:3, 1:1, etc.)",
      "style_notes": "Visual style notes for the image"
    }},
    "additional_image_2": {{
      "component": "Component Name that uses this",
      "purpose": "Why this image is needed",
      "prompt": "Detailed prompt for generating image relevant to {business_category} - {business_sub_category} category. Include: aspect ratio, dimensions, style (professional, modern, business-appropriate), color scheme matching theme, and how it relates to the component it will be used in. NOT user-specific text.",
      "dimensions": "Recommended dimensions (e.g., 1200x800, 800x600, square, etc.)",
      "aspect_ratio": "Aspect ratio (e.g., 16:9, 4:3, 1:1, etc.)",
      "style_notes": "Visual style notes for the image"
    }}
  }},
  "component_order": [1, 2, 3, 4, 5, 6, 7, 8],
  "notes": "Any specific considerations for {business_category} - {business_sub_category} website"
}}

CRITICAL REQUIREMENTS:
- Dynamic components MUST be different for different category/subcategory combinations
- Each component MUST have a UNIQUE trending design style (NO REPETITION)
- Components should NOT look the same - each needs unique visual identity, layout, and styling
- Image prompts should focus on industry/type, NOT specific business details
- Image prompts must include dimensions, aspect ratio, and style notes
- All components should use theme color {theme_color} in shades/variations
- Return ONLY valid JSON, no markdown, no explanations"""


def plan_website_components(form_data: Dict) -> Dict:
    """
    Plan website components using LLM
    
    Returns:
        Dict with:
        - dynamic_components: List of 4 dynamic components
        - image_plan: Hero + 2 additional image prompts
        - component_order: Order of all 8 components
    """
    try:
        gemini_key = get_gemini_key()
        if not gemini_key:
            raise Exception("GEMINI_API_KEY not configured")
        
        print("[LOG] Planning website components...")
        
        # Create Gemini client
        gemini_client = genai.Client(api_key=gemini_key)
        
        # Get planning prompt
        planning_prompt = get_planning_prompt(form_data)
        
        # Generate plan with retry on rate limit
        all_keys = _key_manager.get_all_keys()
        max_retries = len(all_keys) if all_keys else 1
        
        for attempt in range(max_retries):
            try:
                print(f"[LOG] Planning attempt {attempt + 1}/{max_retries}...")
                
                response = gemini_client.models.generate_content(
                    model="gemini-2.0-flash-exp",
                    contents=planning_prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.7,
                        max_output_tokens=4000
                    )
                )
                
                if not response.candidates or not response.candidates[0].content:
                    raise Exception("No response from Gemini")
                
                # Extract text from response
                parts = response.candidates[0].content.parts
                if not parts:
                    raise Exception("Empty response from Gemini")
                
                plan_text = parts[0].text.strip() if hasattr(parts[0], 'text') else str(parts[0])
                
                # Clean up markdown code blocks if present
                if '```json' in plan_text:
                    plan_text = plan_text.split('```json')[1].split('```')[0].strip()
                elif '```' in plan_text:
                    plan_text = plan_text.split('```')[1].split('```')[0].strip()
                
                # Parse JSON
                plan_data = json.loads(plan_text)
                
                # Validate structure
                if 'dynamic_components' not in plan_data:
                    raise Exception("Invalid plan: missing dynamic_components")
                if len(plan_data['dynamic_components']) != 4:
                    raise Exception(f"Invalid plan: expected 4 dynamic components, got {len(plan_data['dynamic_components'])}")
                if 'image_plan' not in plan_data:
                    raise Exception("Invalid plan: missing image_plan")
                
                print(f"[LOG] Successfully planned {len(plan_data['dynamic_components'])} dynamic components")
                print(f"[LOG] Components: {[c['name'] for c in plan_data['dynamic_components']]}")
                
                return plan_data
                
            except Exception as e:
                error_str = str(e)
                is_rate_limit = is_rate_limit_error(e)
                
                print(f"[WARN] Planning attempt {attempt + 1} failed: {error_str[:200]}")
                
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
        
        raise Exception("All planning attempts failed")
        
    except json.JSONDecodeError as e:
        print(f"[ERROR] Failed to parse planning JSON: {e}")
        # Return fallback plan
        return get_fallback_plan(form_data)
    except Exception as e:
        print(f"[ERROR] Planning failed: {e}")
        # Return fallback plan
        return get_fallback_plan(form_data)


def get_fallback_plan(form_data: Dict) -> Dict:
    """Fallback plan if LLM planning fails"""
    business_category = form_data.get('businessCategory', 'Business')
    business_sub_category = form_data.get('businessSubCategory', 'Services')
    
    return {
        "dynamic_components": [
            {
                "name": "Services",
                "purpose": "Showcase business services",
                "order": 3,
                "needs_image": True,
                "image_placement": "Background or side image"
            },
            {
                "name": "About",
                "purpose": "About the business",
                "order": 4,
                "needs_image": False,
                "image_placement": ""
            },
            {
                "name": "Features",
                "purpose": "Key features or benefits",
                "order": 5,
                "needs_image": True,
                "image_placement": "Feature illustration"
            },
            {
                "name": "Testimonials",
                "purpose": "Customer testimonials",
                "order": 6,
                "needs_image": False,
                "image_placement": ""
            }
        ],
        "image_plan": {
            "hero_image": {
                "purpose": "Hero section banner",
                "prompt": f"Professional rectangular hero image for {business_category} - {business_sub_category} industry"
            },
            "additional_image_1": {
                "component": "Services",
                "purpose": "Services section illustration",
                "prompt": f"Professional business image representing {business_category} - {business_sub_category} services"
            },
            "additional_image_2": {
                "component": "Features",
                "purpose": "Features section illustration",
                "prompt": f"Professional business image representing {business_category} - {business_sub_category} features"
            }
        },
        "component_order": [1, 2, 3, 4, 5, 6, 7, 8],
        "notes": f"Fallback plan for {business_category} - {business_sub_category}"
    }

