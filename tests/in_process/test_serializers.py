import pytest
from djangorestframework_camel_case.render import CamelCaseJSONRenderer

from reads.models import BuddyRead, Checkpoint, Participant, Reaction
from reads.serializers import BuddyReadSerializer, CommentSerializer, ReactionSerializer


@pytest.fixture
def test_buddy_read(request):
    data = {
        "name": "Leemos Dune",
        "book_id": "book-1",
        "checkpoints": [
            {"title": "Parte 1", "position": 100},
            {"title": "Parte 2", "position": 250},
        ],
    }
    data.update(request.param)
    return data


class TestBuddyReadSerializer:
    @pytest.mark.parametrize('test_buddy_read', [{}], indirect = True)
    def test_valid_data(self, test_buddy_read):
        serializer = BuddyReadSerializer(data=test_buddy_read)
        assert serializer.is_valid() == True
        assert serializer.errors is not None

    @pytest.mark.parametrize('test_buddy_read', [{}], indirect = True)
    def test_name_is_required(self, test_buddy_read):
        data = test_buddy_read
        del data["name"]
        serializer = BuddyReadSerializer(data=data)
        
        assert serializer.is_valid() == False
        assert "name" in serializer.errors

    @pytest.mark.parametrize(
        'test_buddy_read',
        [{'checkpoints': []}, {'checkpoints': [{"title": "A", "position": 100}, {"title": "B", "position": 100}]}],
        indirect = True
    )
    def test_invalid_checkpoints(self, test_buddy_read):
        serializer = BuddyReadSerializer(data=test_buddy_read)
        assert serializer.is_valid() == False
        assert "checkpoints" in serializer.errors

    @pytest.mark.parametrize(
        'test_buddy_read',
        [{'checkpoints': [{"title": "Parte 2", "position": 250}, {"title": "Parte 1", "position": 100}]}],
        indirect = True
    )
    def test_checkpoints_are_sorted_by_position(self, test_buddy_read):
        serializer = BuddyReadSerializer(data=test_buddy_read)
        assert serializer.is_valid() == True
        assert serializer.errors is not None

        positions = [checkpoint["position"] for checkpoint in serializer.validated_data["checkpoints"]]
        assert positions == [100, 250]

    @pytest.mark.parametrize(
        'test_buddy_read',
        [{'status': 'closed', 'invite_code': 'HACK', 'participants': [{"user_id": "x"}]}],
        indirect = True
    )
    def test_read_only_fields_sent_by_client_are_ignored(self, test_buddy_read):
        data = test_buddy_read
        serializer = BuddyReadSerializer(data=data)
        assert serializer.is_valid() == True
        assert serializer.errors is not None
        
        for field in ("status", "invite_code", "participants"):
            assert field not in serializer.validated_data


class TestCommentSerializer:
    def test_content_cannot_be_blank(self):
        serializer = CommentSerializer(data={"content": ""})
        assert serializer.is_valid() == False
        assert "content" in serializer.errors

    def test_read_only_fields_sent_by_client_are_ignored(self):
        serializer = CommentSerializer(data={"content": "Hola", "user_id": "hacker", "buddy_read": "x"})
        assert serializer.is_valid() == True
        assert serializer.errors is not None
        assert dict(serializer.validated_data) == {"content": "Hola"}


class TestReactionSerializer:
    def test_emoji_must_be_one_of_the_choices(self):
        serializer = ReactionSerializer(data={"emoji": "not-an-emoji"})
        assert serializer.is_valid() == False
        assert "emoji" in serializer.errors

    def test_valid_emoji(self):
        serializer = ReactionSerializer(data={"emoji": Reaction.Emoji.LIKE})
        assert serializer.is_valid() == True
        assert serializer.errors is not None


class TestSerializerPersistence:
    @pytest.mark.django_db
    @pytest.mark.parametrize('test_buddy_read', [{}], indirect = True)
    def test_create_buddy_read_with_checkpoints_and_server_fields(self, test_buddy_read):
        serializer = BuddyReadSerializer(data=test_buddy_read)
        assert serializer.is_valid() == True
        assert serializer.errors is not None

        buddy_read = serializer.save(
            invite_code="X7K2",
            participants=[Participant(user_id="u1", role=Participant.Role.CREATOR)],
        )

        saved = BuddyRead.objects.get(pk=buddy_read.pk)
        assert saved.status == BuddyRead.Status.ACTIVE
        assert saved.invite_code =="X7K2"
        assert [p.user_id for p in saved.participants] == ["u1"]
        assert [c.title for c in saved.checkpoints] == ["Parte 1", "Parte 2"]
        assert all(c.id for c in saved.checkpoints) == True

    @pytest.mark.django_db
    def test_comment_output_is_json_serializable(self):
        buddy_read = BuddyRead.objects.create(
            name="Dune",
            book_id="book-1",
            invite_code="ABCD",
            participants=[Participant(user_id="u1", role=Participant.Role.CREATOR)],
            checkpoints=[Checkpoint(title="Parte 1", position=100)],
        )

        serializer = CommentSerializer(data={"content": "¡Qué capítulo!"})
        assert serializer.is_valid() == True
        assert serializer.errors is not None

        comment = serializer.save(
            buddy_read=buddy_read,
            checkpoint_id=buddy_read.checkpoints[0].id,
            user_id="u1",
        )
        output = CommentSerializer(comment).data
        CamelCaseJSONRenderer().render(output)  # falla si queda algún ObjectId sin convertir
        
        assert output["buddy_read"] == str(buddy_read.pk)
        assert output["checkpoint_id"] == str(buddy_read.checkpoints[0].id)
