"""Component generation system for individual website components"""

from typing import Dict, List, Optional
from google import genai
from google.genai import types
from utils.api_keys import get_gemini_key, rotate_gemini_key, is_rate_limit_error, has_multiple_keys, _key_manager
from utils.bootstrap_docs import get_or_upload_bootstrap_docs
from utils.prompts import get_component_prompt


def generate_component(component_name: str, component_purpose: str, form_data: Dict,
                      image_urls: List[str], logo_url: str, theme_color: str,
                      font_name: str, business_category: str, business_sub_category: str,
                      gemini_client: genai.Client, bootstrap_files: List,
                      component_design_info: Optional[Dict] = None,
                      image_prompts_info: Optional[Dict] = None) -> Optional[str]:
    """
    Generate a single component using LLM
    
    Args:
        component_name: Name of the component (e.g., "Navigation", "Hero")
        component_purpose: Purpose/description of the component
        form_data: Form data dictionary
        image_urls: List of image URLs
        logo_url: Logo URL
        theme_color: Theme color hex code
        font_name: Font name
        business_category: Business category
        business_sub_category: Business subcategory
        gemini_client: Gemini client instance
        bootstrap_files: List of Bootstrap doc file URIs
        
    Returns:
        Generated HTML code for the component or None if failed
    """
    try:
        print(f"[LOG] Generating component: {component_name}...")
        
        # Get component prompt
        component_prompt = get_component_prompt(
            component_name=component_name,
            component_purpose=component_purpose,
            form_data=form_data,
            image_urls=image_urls,
            logo_url=logo_url,
            theme_color=theme_color,
            font_name=font_name,
            business_category=business_category,
            business_sub_category=business_sub_category,
            component_design_info=component_design_info,
            image_prompts_info=image_prompts_info
        )
        
        # Build contents list
        contents = [component_prompt]
        
        # Add Bootstrap docs if available
        if bootstrap_files:
            for file_uri, mime_type in bootstrap_files:
                contents.append(types.Part.from_uri(file_uri=file_uri, mime_type=mime_type))
        
        # Generate component
        response = gemini_client.models.generate_content(
            model="gemini-2.0-flash-exp",
            contents=contents,
            config=types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=16000
            )
        )
        
        if not response.candidates or not response.candidates[0].content:
            print(f"[WARN] No response for component {component_name}")
            return None
        
        # Extract text from response
        parts = response.candidates[0].content.parts
        if not parts:
            print(f"[WARN] Empty response for component {component_name}")
            return None
        
        component_code = parts[0].text.strip() if hasattr(parts[0], 'text') else str(parts[0])
        
        # Clean up markdown code blocks if present
        if '```html' in component_code:
            component_code = component_code.split('```html')[1].split('```')[0].strip()
        elif '```' in component_code:
            component_code = component_code.split('```')[1].split('```')[0].strip()
        
        print(f"[LOG] ✓ Successfully generated component: {component_name}")
        return component_code
        
    except Exception as e:
        print(f"[ERROR] Failed to generate component {component_name}: {e}")
        import traceback
        traceback.print_exc()
        return None


def generate_all_components(plan_data: Dict, form_data: Dict, image_urls: List[str],
                           logo_url: str, favicon_url: str, theme_color: str,
                           font_name: str, business_category: str, business_sub_category: str,
                           image_prompts_info: Optional[Dict] = None) -> Dict[str, str]:
    """
    Generate all 8 components (4 fixed + 4 dynamic) in proper order
    
    Returns:
        Dictionary mapping component names to their HTML code
    """
    components = {}
    
    try:
        gemini_key = get_gemini_key()
        if not gemini_key:
            raise Exception("GEMINI_API_KEY not configured")
        
        # Create Gemini client
        gemini_client = genai.Client(api_key=gemini_key)
        
        # Get Bootstrap docs
        bootstrap_files = get_or_upload_bootstrap_docs(gemini_client)
        if bootstrap_files:
            print(f"[LOG] Using {len(bootstrap_files)} Bootstrap documentation file(s)")
        
        # Fixed components with order
        fixed_components = [
            {
                "name": "Navigation",
                "purpose": "Fixed navigation bar with logo and navigation links",
                "order": 1
            },
            {
                "name": "Hero",
                "purpose": "Hero section with hero image, headline, and call-to-action",
                "order": 2
            },
            {
                "name": "Contact",
                "purpose": "Contact form with mailto: link (form onsubmit uses mailto:EMAIL with subject and body), address display, phone, email, and optional Google Maps embed for location",
                "order": 7
            },
            {
                "name": "Footer",
                "purpose": "Footer with social links, copyright, and company information",
                "order": 8
            }
        ]
        
        # Dynamic components from plan (should have orders 3, 4, 5, 6)
        dynamic_components = plan_data.get('dynamic_components', [])
        
        # Ensure dynamic components have proper order (3-6)
        for idx, comp in enumerate(dynamic_components):
            if 'order' not in comp or comp.get('order', 0) < 3:
                comp['order'] = 3 + idx
        
        # Combine all components and sort by order
        all_components_list = fixed_components + dynamic_components
        all_components_list.sort(key=lambda x: x.get('order', 999))
        
        # Get image prompts info from plan
        if not image_prompts_info:
            image_prompts_info = plan_data.get('image_plan', {})
        
        # Generate all components in order
        print(f"[LOG] Generating {len(all_components_list)} components in order...")
        for comp in all_components_list:
            comp_name = comp.get('name', 'Unknown')
            comp_purpose = comp.get('purpose', 'Component')
            comp_order = comp.get('order', 999)
            
            # Get design info for this component (if dynamic component)
            component_design_info = None
            if comp_name not in ['Navigation', 'Hero', 'Contact', 'Footer']:
                # Find matching component in dynamic_components
                for dyn_comp in dynamic_components:
                    if dyn_comp.get('name') == comp_name:
                        component_design_info = {
                            'design_style': dyn_comp.get('design_style', ''),
                            'layout_type': dyn_comp.get('layout_type', ''),
                            'visual_features': dyn_comp.get('visual_features', ''),
                            'image_dimensions': dyn_comp.get('image_dimensions', ''),
                            'image_usage': dyn_comp.get('image_usage', '')
                        }
                        break
            
            print(f"[LOG] Generating component {comp_order}: {comp_name}...")
            
            comp_code = generate_component(
                component_name=comp_name,
                component_purpose=comp_purpose,
                form_data=form_data,
                image_urls=image_urls,
                logo_url=logo_url,
                theme_color=theme_color,
                font_name=font_name,
                business_category=business_category,
                business_sub_category=business_sub_category,
                gemini_client=gemini_client,
                bootstrap_files=bootstrap_files,
                component_design_info=component_design_info,
                image_prompts_info=image_prompts_info
            )
            
            if comp_code:
                components[comp_name] = comp_code
                print(f"[LOG] ✓ Component {comp_order} ({comp_name}) generated successfully")
            else:
                print(f"[WARN] ✗ Failed to generate component {comp_order} ({comp_name}), skipping...")
        
        # Verify Contact and Footer are present
        if 'Contact' not in components:
            print("[ERROR] Contact component is missing! Regenerating...")
            # Try to regenerate Contact
            contact_comp = next((c for c in fixed_components if c.get('name') == 'Contact'), None)
            if contact_comp:
                contact_code = generate_component(
                    component_name='Contact',
                    component_purpose=contact_comp.get('purpose', 'Contact form with mailto: link'),
                    form_data=form_data,
                    image_urls=image_urls,
                    logo_url=logo_url,
                    theme_color=theme_color,
                    font_name=font_name,
                    business_category=business_category,
                    business_sub_category=business_sub_category,
                    gemini_client=gemini_client,
                    bootstrap_files=bootstrap_files,
                    component_design_info=None,
                    image_prompts_info=image_prompts_info
                )
                if contact_code:
                    components['Contact'] = contact_code
                    print("[LOG] ✓ Contact component regenerated successfully")
        
        if 'Footer' not in components:
            print("[ERROR] Footer component is missing! Regenerating...")
            # Try to regenerate Footer
            footer_comp = next((c for c in fixed_components if c.get('name') == 'Footer'), None)
            if footer_comp:
                footer_code = generate_component(
                    component_name='Footer',
                    component_purpose=footer_comp.get('purpose', 'Footer with social links, copyright, and company information'),
                    form_data=form_data,
                    image_urls=image_urls,
                    logo_url=logo_url,
                    theme_color=theme_color,
                    font_name=font_name,
                    business_category=business_category,
                    business_sub_category=business_sub_category,
                    gemini_client=gemini_client,
                    bootstrap_files=bootstrap_files,
                    component_design_info=None,
                    image_prompts_info=image_prompts_info
                )
                if footer_code:
                    components['Footer'] = footer_code
                    print("[LOG] ✓ Footer component regenerated successfully")
        
        print(f"[LOG] Successfully generated {len(components)}/{len(all_components_list)} components")
        print(f"[LOG] Components present: {list(components.keys())}")
        
        # Final verification
        required_components = ['Navigation', 'Hero', 'Contact', 'Footer']
        missing_required = [c for c in required_components if c not in components]
        if missing_required:
            print(f"[ERROR] Missing required components: {missing_required}")
        
        return components
        
    except Exception as e:
        print(f"[ERROR] Error generating components: {e}")
        import traceback
        traceback.print_exc()
        return components

