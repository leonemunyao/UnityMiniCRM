from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth.models import User
from .models import Contact, Note


class NoteTests(TestCase):
    def setUp(self):
        """Set up test data before each test method"""
        self.user = User.objects.create_user(
            "testuser", "test@email.com", "testpass123"
        )
        self.other_user = User.objects.create_user(
            "otheruser", "other@email.com", "otherpass123"
        )

        self.contact = Contact.objects.create(
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            created_by=self.user,
        )

        self.note = Note.objects.create(
            content="Initial test note",
            contact=self.contact,
            created_by=self.user,
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_create_note_success(self):
        """Test creating a note with valid data"""
        data = {
            "content": "This is a new note about the client meeting",
            "contact": self.contact.id,
        }
        response = self.client.post("/api/notes/", data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Note.objects.count(), 2)
        self.assertEqual(response.data["content"], data["content"])
        self.assertEqual(response.data["contact"], self.contact.id)
        self.assertEqual(response.data["created_by"], self.user.id)

    def test_create_note_missing_content(self):
        """Test creating a note without content field"""
        data = {"contact": self.contact.id}
        response = self.client.post("/api/notes/", data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("content", response.data)

    def test_create_note_missing_contact(self):
        """Test creating a note without contact field"""
        data = {"content": "Note without contact"}
        response = self.client.post("/api/notes/", data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("contact", response.data)

    def test_list_notes(self):
        """Test retrieving list of notes"""
        # Create additional notes
        Note.objects.create(
            content="Second note", contact=self.contact, created_by=self.user
        )
        Note.objects.create(
            content="Third note", contact=self.contact, created_by=self.user
        )

        response = self.client.get("/api/notes/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)

    def test_retrieve_single_note(self):
        """Test retrieving a specific note by ID"""
        response = self.client.get(f"/api/notes/{self.note.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["content"], "Initial test note")
        self.assertEqual(response.data["contact"], self.contact.id)

    def test_update_note(self):
        """Test updating an existing note"""
        updated_data = {
            "content": "Updated note content",
            "contact": self.contact.id,
        }
        response = self.client.put(
            f"/api/notes/{self.note.id}/", updated_data, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.note.refresh_from_db()
        self.assertEqual(self.note.content, "Updated note content")

    def test_delete_note(self):
        """Test deleting a note"""
        note_id = self.note.id
        response = self.client.delete(f"/api/notes/{note_id}/")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Note.objects.filter(id=note_id).exists())

    def test_unauthorized_access(self):
        """Test accessing notes without authentication"""
        self.client.force_authenticate(user=None)

        response = self.client.get("/api/notes/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        response = self.client.post(
            "/api/notes/", {"content": "Test", "contact": self.contact.id}
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
