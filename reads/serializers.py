from rest_framework import serializers

from reads.models import BuddyRead, Checkpoint, Comment, Participant, Reaction


class ReactionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Reaction
        fields = ["user_id", "emoji", "created_at"]
        read_only_fields = ["user_id", "created_at"]


class CommentSerializer(serializers.ModelSerializer):

    id = serializers.CharField(read_only=True)
    buddy_read = serializers.CharField(source="buddy_read_id", read_only=True)
    checkpoint_id = serializers.CharField(read_only=True)
    reactions = ReactionSerializer(many=True, read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "buddy_read", "checkpoint_id", "user_id", "content",
                  "created_at", "edited_at", "reactions"]
        read_only_fields = ["id", "buddy_read", "checkpoint_id", "user_id",
                            "created_at", "edited_at"]


class ParticipantSerializer(serializers.ModelSerializer):

    class Meta:
        model = Participant
        fields = ["user_id", "role", "current_position", "joined_at"]
        read_only_fields = ["user_id", "role", "current_position", "joined_at"]


class CheckpointSerializer(serializers.ModelSerializer):

    id = serializers.CharField(read_only=True)

    class Meta:
        model = Checkpoint
        fields = ["id", "title", "description", "position"]
        read_only_fields = ["id"]


class BuddyReadSerializer(serializers.ModelSerializer):

    id = serializers.CharField(read_only=True)
    checkpoints = CheckpointSerializer(many=True, allow_empty=False)
    participants = ParticipantSerializer(many=True, read_only=True)

    class Meta:
        model = BuddyRead
        fields = ["id", "name", "book_id", "status", "invite_code",
                  "created_at", "closed_at", "participants", "checkpoints"]
        read_only_fields = ["id", "status", "invite_code", "created_at",
                            "closed_at", "participants"]

    def validate_checkpoints(self, value):
        positions = [checkpoint["position"] for checkpoint in value]
        if len(positions) != len(set(positions)):
            raise serializers.ValidationError("Checkpoints must have unique positions.")

        value = sorted(value, key=lambda x: x["position"])

        return value

    def create(self, validated_data):
        checkpoints_data = validated_data.pop("checkpoints")

        checkpoints = [Checkpoint(**data) for data in checkpoints_data]

        return BuddyRead.objects.create(**validated_data, checkpoints=checkpoints)