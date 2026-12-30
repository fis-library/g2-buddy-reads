"""Nombres de nuestras features y límites en el pricing de SPHERE."""

# TODO: confirmar con el pricing final (lo están cambiando y subiendo ahora).

# Crear una buddy read: se evalúa la feature y se consume el límite de activas creadas.
CREATE_BUDDY_READ = "buddyReads.createBuddyRead"
MAX_ACTIVE_CREATED = "buddyReads.maxActiveCreated"

# Unirse a una buddy read: se evalúa la feature y se consume el límite de activas a las que te unes.
JOIN_BUDDY_READ = "buddyReads.joinBuddyRead"
MAX_ACTIVE_JOINED = "buddyReads.maxActiveJoined"

# Participantes por buddy read: se lee el límite del creador y se compara con los de Mongo (no se consume).
MAX_PARTICIPANTS = "buddyReads.maxParticipants"

# Historial de buddy reads cerradas.
HISTORY = "buddyReads.history"

# Personalización de checkpoints (la avanzada depende de la básica).
BASIC_CHECKPOINT_CUSTOMIZATION = "buddyReads.basicCheckpointCustomization"
ADVANCED_CHECKPOINT_CUSTOMIZATION = "buddyReads.advancedCheckpointCustomization"
