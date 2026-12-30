from dataclasses import dataclass
from functools import lru_cache

from django.conf import settings
from space_client import SpaceClientFactory
from space_client.errors import SpaceError

from reads.exceptions import SpaceUnavailableException

TIMEOUT_MILLISECONDS = 2000

# Códigos de SPACE para eval = false en caso de fallo de configuración
CONFIGURATION_ERRORS = ("SERVICE_NOT_FOUND", "SERVICE_DISABLED", "FLAG_NOT_FOUND")


@dataclass(frozen=True)
class Evaluation:
    allowed: bool
    used: dict
    limit: dict
    consumption_id: str | None  # Solo si se ha consumido algo, para revert


@lru_cache(maxsize=1)
def _sdk():
    """Cliente del SDK, abre un WebSocket con SPACE."""
    return SpaceClientFactory.connect(settings.SPACE_URL, settings.SPACE_API_KEY, TIMEOUT_MILLISECONDS)


class SpaceClient:

    @staticmethod
    def _feature_id(name):
        return f"{settings.SPACE_SERVICE.lower()}-{name}"

    @staticmethod
    def _check_configuration():
        if not settings.SPACE_URL or not settings.SPACE_API_KEY or not settings.SPACE_SERVICE:
            raise SpaceUnavailableException()

    @staticmethod
    def evaluate(user_id, feature, consume=None) -> Evaluation:
        """Evalúa una feature. Si se pasa consume, consume."""
        SpaceClient._check_configuration()

        is_consumed = consume is not None
        expected_consumption = (
            {SpaceClient._feature_id(name): amount for name, amount in consume.items()}
            if is_consumed
            else None
        )

        try:
            result = _sdk().features.evaluate(
                user_id,
                SpaceClient._feature_id(feature),
                expected_consumption,
                server=is_consumed,
            )

        # TypeError: el SDK (1.1.0) falla al leer used/limit a null, que es lo que SPACE responde
        # con SERVICE_DISABLED y SERVICE_NOT_FOUND.
        # TODO: Quitarlo cuando lo arreglen.
        except (SpaceError, TypeError) as e:
            raise SpaceUnavailableException() from e

        if result.error and result.error.code in CONFIGURATION_ERRORS:
            raise SpaceUnavailableException()

        return Evaluation(
            allowed=result.eval,
            used=result.used or {},
            limit=result.limit or {},
            consumption_id=result.consumption_id,
        )

    @staticmethod
    def revert(user_id, feature, consumption_id):
        """Deshace un consumo."""
        SpaceClient._check_configuration()
        try:
            _sdk().features.revert_consumption(user_id, SpaceClient._feature_id(feature), consumption_id)
        except SpaceError as e:
            raise SpaceUnavailableException() from e

    @staticmethod
    def change_usage(user_id, limit, delta):
        """Suma delta al uso de un límite"""

        # TODO: Comprobar si SPACE admite delta negativo

        SpaceClient._check_configuration()
        try:
            _sdk().contracts.update_contract_usage_levels(
                user_id, settings.SPACE_SERVICE.lower(), {limit: delta}
            )
        except SpaceError as e:
            raise SpaceUnavailableException() from e
