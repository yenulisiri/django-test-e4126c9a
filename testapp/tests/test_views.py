import json
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Todo

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        self.todo1 = Todo.objects.create(title="Initial Todo 1", done=False)
        self.todo2 = Todo.objects.create(title="Initial Todo 2", done=True)

    def test_get_endpoint(self):
        url = reverse('todo-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

        url = reverse('todo-detail', args=[self.todo1.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], self.todo1.title)

        url = reverse('todo-detail', args=[999])  # Non-existent ID
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_post_endpoint(self):
        url = reverse('todo-list')
        data = {'title': 'Grocery Shopping', 'done': False}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 3)
        self.assertEqual(Todo.objects.get(pk=response.data['id']).title, 'Grocery Shopping')
        self.assertFalse(Todo.objects.get(pk=response.data['id']).done)

        long_title = 'A' * 200
        data = {'title': long_title, 'done': False}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 4)
        self.assertEqual(Todo.objects.get(pk=response.data['id']).title, long_title)

        data = {'title': '', 'done': False}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 4)  # Ensure no new todo is created

        data = {'done': False}  # Missing title
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 4)  # Ensure no new todo is created

    def test_put_endpoint(self):
        url = reverse('todo-detail', args=[self.todo1.pk])
        data = {'title': 'Updated Title', 'done': True}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo1.refresh_from_db()
        self.assertEqual(self.todo1.title, 'Updated Title')
        self.assertTrue(self.todo1.done)

        url = reverse('todo-detail', args=[999]) # invalid ID
        data = {'title': 'Updated Title', 'done': True}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_endpoint(self):
        url = reverse('todo-detail', args=[self.todo1.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Todo.objects.filter(pk=self.todo1.pk).exists())

        url = reverse('todo-detail', args=[999]) # invalid ID
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch_endpoint(self):
        url = reverse('todo-toggle', args=[self.todo1.pk])
        response = self.client.patch(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo1.refresh_from_db()
        self.assertTrue(self.todo1.done)

        url = reverse('todo-toggle', args=[self.todo1.pk])
        response = self.client.patch(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo1.refresh_from_db()
        self.assertFalse(self.todo1.done)

        url = reverse('todo-toggle', args=[999]) # invalid ID
        response = self.client.patch(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)