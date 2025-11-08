"""
Context processor for theme management.
"""

def theme(request):
    """
    Add theme preference to template context.
    """
    # Get theme from session or default to 'light'
    theme_pref = request.session.get('theme', 'light')
    return {
        'theme': theme_pref,
        'is_dark': theme_pref == 'dark',
    }

