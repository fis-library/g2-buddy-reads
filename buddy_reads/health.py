"""Endpoints de salud para Docker y el CD"""
from django.http import JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def health(request):
    """Endpoint que comprueba si el proceso está vivo y responde a peticiones HTTP"""
    return JsonResponse({"status": "ok"})