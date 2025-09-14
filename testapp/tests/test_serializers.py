from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Todo
from testapp.serializers import TodoSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.todo_data = {'title': 'Grocery Shopping', 'done': False}
        self.todo = Todo.objects.create(title="Initial Todo", done=False)
        self.serializer = TodoSerializer(instance=self.todo, data=self.todo_data)

    def test_serializer_valid_data(self):
        serializer = TodoSerializer(data={'title': 'Valid Title', 'done': True})
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['title'], 'Valid Title')
        self.assertEqual(validated_data['done'], True)

        serializer = TodoSerializer(data={'title': 'Valid Title'})
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['title'], 'Valid Title')

    def test_serializer_invalid_data(self):
        serializer = TodoSerializer(data={'title': '', 'done': False})
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

        serializer = TodoSerializer(data={'title': '   ', 'done': False})
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_validate_title(self):
        serializer = TodoSerializer()
        with self.assertRaises(ValidationError) as context:
            serializer.validate_title("")
        self.assertEqual(str(context.exception), "['Todo title cannot be empty or whitespace-only.']")
        
        with self.assertRaises(ValidationError) as context:
            serializer.validate_title("   ")
        self.assertEqual(str(context.exception), "['Todo title cannot be empty or whitespace-only.']")

        valid_title = serializer.validate_title("Valid Title")
        self.assertEqual(valid_title, "Valid Title")