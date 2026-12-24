from bson import ObjectId
from django.db import models
from django.utils import timezone
from django_mongodb_backend.fields import EmbeddedModelArrayField, ObjectIdField
from django_mongodb_backend.indexes import EmbeddedFieldIndex
from django_mongodb_backend.models import EmbeddedModel


class Reaction(EmbeddedModel):
    """Reacción de un participante a un comentario."""

    class Emoji(models.TextChoices):
        LIKE = "like", "👍"
        LOVE = "love", "❤️"
        LAUGH = "laugh", "😂"
        SHOCKED = "shocked", "😱"
        SAD = "sad", "😢"
        MIND_BLOWN = "mind_blown", "🤯"

    user_id = models.CharField(max_length=255)
    emoji = models.CharField(max_length=16, choices=Emoji.choices)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.get_emoji_display()} by {self.user_id}"


class Comment(models.Model):
    """Comentario de un usuario en un checkpoint."""

    buddy_read = models.ForeignKey("BuddyRead", on_delete=models.CASCADE)
    checkpoint_id = ObjectIdField()
    user_id = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    edited_at = models.DateTimeField(null=True, blank=True)
    reactions = EmbeddedModelArrayField(Reaction, blank=True, default=list)

    class Meta:
        db_table = "comments"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["buddy_read", "checkpoint_id", "created_at"]),
        ]

    def __str__(self):
        preview = self.content if len(self.content) <= 30 else f"{self.content[:30]}..."
        return f"Comment by {self.user_id} on checkpoint {self.checkpoint_id}: {preview}"


class Participant(EmbeddedModel):
    """Participante de una buddy read."""

    class Role(models.TextChoices):
        INVITED = "invited", "Invited"
        CREATOR = "creator", "Creator"

    user_id = models.CharField(max_length=255)
    role = models.CharField(choices=Role.choices, max_length=16)
    current_position = models.PositiveIntegerField(default=0)
    joined_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Participant {self.user_id} ({self.role})"


class Checkpoint(EmbeddedModel):
    """Punto de control en una buddy read."""

    id = ObjectIdField(primary_key=True, default=ObjectId, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    position = models.PositiveIntegerField()

    def __str__(self):
        return f"Checkpoint {self.title} at position {self.position}"


class BuddyRead(models.Model):
    """Una buddy read."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        CLOSED = "closed", "Closed"

    name = models.CharField(max_length=255)
    book_id = models.CharField(max_length=255)
    status = models.CharField(choices=Status.choices, max_length=16, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    invite_code = models.CharField(max_length=16, unique=True)
    participants = EmbeddedModelArrayField(Participant, default=list)
    checkpoints = EmbeddedModelArrayField(Checkpoint, default=list)

    class Meta:
        db_table = "buddy_reads"
        ordering = ["-created_at"]
        indexes = [
            EmbeddedFieldIndex(fields=["participants.user_id"]),
        ]

    def __str__(self):
        return f"BuddyRead {self.name} ({self.status}) for book {self.book_id}"
