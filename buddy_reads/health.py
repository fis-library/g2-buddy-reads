"""Endpoints de salud para Docker y el CD"""
import pymongo
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from pymongo.errors import PyMongoError

READY_TIMEOUT_SECONDS = 2


@require_GET
def health(request):
    """Endpoint que comprueba si el proceso está vivo y responde a peticiones HTTP"""
    return JsonResponse({"status": "ok"})


@require_GET
def ready(request):
    """Endpoint que comprueba si el micro puede atender peticiones: si conecta con MongoDB"""
    try:
        with pymongo.timeout(READY_TIMEOUT_SECONDS):
            connection.database.command("ping")
    except PyMongoError:
        return JsonResponse({"status": "unavailable", "database": "error"}, status=503)
    return JsonResponse({"status": "ok", "database": "ok"})
