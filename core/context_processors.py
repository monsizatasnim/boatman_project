def language_processor(request):
    language = request.session.get('language', 'bn')
    return {
        'current_language': language,
        'is_bengali': language == 'bn',
    }
