from django.test import SimpleTestCase, TestCase
from djangorestframework_camel_case.render import CamelCaseJSONRenderer

from reads.models import BuddyRead, Checkpoint, Participant, Reaction
from reads.serializers import BuddyReadSerializer, CommentSerializer, ReactionSerializer


def buddy_read_data(**overrides):
    data = {
        "name": "Leemos Dune",
        "book_id": "book-1",
        "checkpoints": [
            {"title": "Parte 1", "position": 100},
            {"title": "Parte 2", "position": 250},
        ],
    }
    data.update(overrides)
    return data


class BuddyReadValidationTests(SimpleTestCase):
    def test_valid_data(self):
        serializer = BuddyReadSerializer(data=buddy_read_data())
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_name_is_required(self):
        data = buddy_read_data()
        del data["name"]
        serializer = BuddyReadSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)

    def test_checkpoints_cannot_be_empty(self):
        serializer = BuddyReadSerializer(data=buddy_read_data(checkpoints=[]))
        self.assertFalse(serializer.is_valid())
        self.assertIn("checkpoints", serializer.errors)

    def test_checkpoint_positions_must_be_unique(self):
        checkpoints = [{"title": "A", "position": 100}, {"title": "B", "position": 100}]
        serializer = BuddyReadSerializer(data=buddy_read_data(checkpoints=checkpoints))
        self.assertFalse(serializer.is_valid())
        self.assertIn("checkpoints", serializer.errors)

    def test_checkpoint_position_cannot_be_negative(self):
        checkpoints = [{"title": "A", "position": -1}]
        serializer = BuddyReadSerializer(data=buddy_read_data(checkpoints=checkpoints))
        self.assertFalse(serializer.is_valid())
        self.assertIn("checkpoints", serializer.errors)

    def test_checkpoints_are_sorted_by_position(self):
        checkpoints = [{"title": "Parte 2", "position": 250}, {"title": "Parte 1", "position": 100}]
        serializer = BuddyReadSerializer(data=buddy_read_data(checkpoints=checkpoints))
        self.assertTrue(serializer.is_valid(), serializer.errors)
        positions = [checkpoint["position"] for checkpoint in serializer.validated_data["checkpoints"]]
        self.assertEqual(positions, [100, 250])

    def test_read_only_fields_sent_by_client_are_ignored(self):
        data = buddy_read_data(status="closed", invite_code="HACK", participants=[{"user_id": "x"}])
        serializer = BuddyReadSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        for field in ("status", "invite_code", "participants"):
            self.assertNotIn(field, serializer.validated_data)


class CommentValidationTests(SimpleTestCase):
    def test_content_cannot_be_blank(self):
        serializer = CommentSerializer(data={"content": ""})
        self.assertFalse(serializer.is_valid())
        self.assertIn("content", serializer.errors)

    def test_read_only_fields_sent_by_client_are_ignored(self):
        serializer = CommentSerializer(data={"content": "Hola", "user_id": "hacker", "buddy_read": "x"})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(dict(serializer.validated_data), {"content": "Hola"})


class ReactionValidationTests(SimpleTestCase):
    def test_emoji_must_be_one_of_the_choices(self):
        serializer = ReactionSerializer(data={"emoji": "not-an-emoji"})
        self.assertFalse(serializer.is_valid())
        self.assertIn("emoji", serializer.errors)

    def test_valid_emoji(self):
        serializer = ReactionSerializer(data={"emoji": Reaction.Emoji.LIKE})
        self.assertTrue(serializer.is_valid(), serializer.errors)


class SerializerPersistenceTests(TestCase):
    def test_create_buddy_read_with_checkpoints_and_server_fields(self):
        serializer = BuddyReadSerializer(data=buddy_read_data())
        self.assertTrue(serializer.is_valid(), serializer.errors)

        buddy_read = serializer.save(
            invite_code="X7K2",
            participants=[Participant(user_id="u1", role=Participant.Role.CREATOR)],
        )

        saved = BuddyRead.objects.get(pk=buddy_read.pk)
        self.assertEqual(saved.status, BuddyRead.Status.ACTIVE)
        self.assertEqual(saved.invite_code, "X7K2")
        self.assertEqual([p.user_id for p in saved.participants], ["u1"])
        self.assertEqual([c.title for c in saved.checkpoints], ["Parte 1", "Parte 2"])
        self.assertTrue(all(c.id for c in saved.checkpoints))

    def test_comment_output_is_json_serializable(self):
        buddy_read = BuddyRead.objects.create(
            name="Dune",
            book_id="book-1",
            invite_code="ABCD",
            participants=[Participant(user_id="u1", role=Participant.Role.CREATOR)],
            checkpoints=[Checkpoint(title="Parte 1", position=100)],
        )
        serializer = CommentSerializer(data={"content": "¡Qué capítulo!"})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        comment = serializer.save(
            buddy_read=buddy_read,
            checkpoint_id=buddy_read.checkpoints[0].id,
            user_id="u1",
        )

        output = CommentSerializer(comment).data
        CamelCaseJSONRenderer().render(output)  # falla si queda algún ObjectId sin convertir
        self.assertEqual(output["buddy_read"], str(buddy_read.pk))
        self.assertEqual(output["checkpoint_id"], str(buddy_read.checkpoints[0].id))
