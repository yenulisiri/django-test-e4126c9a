from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Todo

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_model_creation(self):
        todo = Todo.objects.create(title="Grocery Shopping")
        self.assertEqual(todo.title, "Grocery Shopping")
        self.assertFalse(todo.done)

    def test_model_validation(self):
        todo = Todo(title="")
        with self.assertRaises(ValidationError) as context:
            todo.clean()
        self.assertEqual(str(context.exception), "['Todo title cannot be empty or whitespace-only.']")

        todo = Todo(title="   ")
        with self.assertRaises(ValidationError) as context:
            todo.clean()
        self.assertEqual(str(context.exception), "['Todo title cannot be empty or whitespace-only.']")


    def test_model_methods(self):
        todo = Todo.objects.create(title="Grocery Shopping")
        self.assertEqual(todo.get_title(), "Grocery Shopping")
        self.assertFalse(todo.is_done())

        todo.toggle()
        self.assertTrue(todo.is_done())
        todo.toggle()
        self.assertFalse(todo.is_done())