<script setup>
import { ref, onMounted, computed } from 'vue'
import { crmService } from '../services/api'

const notes = ref([])
const contacts = ref([])
const loading = ref(true)
const dialog = ref(false)
const viewDialog = ref(false)
const search = ref('')
const editedIndex = ref(-1)
const selectedNote = ref(null)
const filterContact = ref(null)
const sortBy = ref('recent')

const editedItem = ref({
  content: '',
  contact: null
})

const defaultItem = {
  content: '',
  contact: null
}

const sortOptions = [
  { title: 'Most Recent', value: 'recent' },
  { title: 'Oldest First', value: 'oldest' },
  { title: 'By Contact', value: 'contact' }
]

const filteredNotes = computed(() => {
  let filtered = [...notes.value]

  // Filter by contact
  if (filterContact.value) {
    filtered = filtered.filter(note => note.contact === filterContact.value)
  }

  // Filter by search
  if (search.value) {
    const searchLower = search.value.toLowerCase()
    filtered = filtered.filter(note =>
      note.content && note.content.toLowerCase().includes(searchLower) ||
      note.contact_name && note.contact_name.toLowerCase().includes(searchLower)
    )
  }

  // Sort
  if (sortBy.value === 'recent') {
    filtered.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
  } else if (sortBy.value === 'oldest') {
    filtered.sort((a, b) => new Date(a.created_at) - new Date(b.created_at))
  } else if (sortBy.value === 'contact') {
    filtered.sort((a, b) => (a.contact_name || '').localeCompare(b.contact_name || ''))
  }

  return filtered
})

const notesStats = computed(() => {
  return {
    total: notes.value.length,
    thisWeek: notes.value.filter(note => {
      const noteDate = new Date(note.created_at)
      const weekAgo = new Date()
      weekAgo.setDate(weekAgo.getDate() - 7)
      return noteDate >= weekAgo
    }).length,
    thisMonth: notes.value.filter(note => {
      const noteDate = new Date(note.created_at)
      const monthAgo = new Date()
      monthAgo.setMonth(monthAgo.getMonth() - 1)
      return noteDate >= monthAgo
    }).length
  }
})

onMounted(async () => {
  await Promise.all([loadNotes(), loadContacts()])
})

const loadNotes = async () => {
  loading.value = true
  try {
    notes.value = await crmService.getNotes()
  } catch (error) {
    console.error('Failed to load notes:', error)
  } finally {
    loading.value = false
  }
}

const loadContacts = async () => {
  try {
    contacts.value = await crmService.getContacts()
  } catch (error) {
    console.error('Failed to load contacts:', error)
  }
}

const editItem = (item) => {
  editedIndex.value = notes.value.indexOf(item)
  editedItem.value = Object.assign({}, item)
  dialog.value = true
}

const viewItem = (item) => {
  selectedNote.value = item
  viewDialog.value = true
}

const deleteItem = async (item) => {
  if (confirm('Are you sure you want to delete this note?')) {
    try {
      await crmService.deleteNote(item.id)
      await loadNotes()
    } catch (error) {
      console.error('Failed to delete note:', error)
    }
  }
}

const close = () => {
  dialog.value = false
  setTimeout(() => {
    editedItem.value = Object.assign({}, defaultItem)
    editedIndex.value = -1
  }, 300)
}

const closeViewDialog = () => {
  viewDialog.value = false
  selectedNote.value = null
}

const save = async () => {
  try {
    if (editedIndex.value > -1) {
      await crmService.updateNote(editedItem.value.id, editedItem.value)
    } else {
      await crmService.createNote(editedItem.value)
    }
    await loadNotes()
    close()
  } catch (error) {
    console.error('Failed to save note:', error)
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  const now = new Date()
  const diffTime = Math.abs(now - date)
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))

  if (diffDays === 0) {
    return 'Today'
  } else if (diffDays === 1) {
    return 'Yesterday'
  } else if (diffDays < 7) {
    return `${diffDays} days ago`
  } else {
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
  }
}

const formatDateTime = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleString('en-US', { 
    month: 'short', 
    day: 'numeric', 
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const getContactInitials = (contactName) => {
  if (!contactName) return '?'
  const names = contactName.split(' ')
  if (names.length >= 2) {
    return (names[0][0] + names[1][0]).toUpperCase()
  }
  return contactName.substring(0, 2).toUpperCase()
}

const getContactColor = (index) => {
  const colors = ['#001f3f', '#0074D9', '#39CCCC', '#2ECC40', '#FF851B', '#B10DC9', '#F012BE', '#85144b']
  return colors[index % colors.length]
}

const truncateContent = (content, maxLength = 150) => {
  if (!content) return ''
  if (content.length <= maxLength) return content
  return content.substring(0, maxLength) + '...'
}
</script>

<template>
  <v-container fluid class="pa-6">
    <v-row>
      <v-col cols="12">
        <div class="d-flex justify-space-between align-center mb-6 flex-wrap gap-3">
          <div>
            <h1 class="text-h3 font-weight-bold text-navy mb-2">Contact Notes</h1>
            <p class="text-h6 text-grey-darken-1">Track interactions and important information</p>
          </div>
          <v-btn color="primary" size="large" prepend-icon="mdi-note-plus" @click="dialog = true" elevation="2">
            Add Note
          </v-btn>
        </div>
      </v-col>
    </v-row>

    <!-- Stats Cards -->
    <v-row>
      <v-col cols="12" sm="4">
        <v-card elevation="2" class="stat-card">
          <v-card-text class="pa-4">
            <div class="d-flex align-center">
              <v-avatar color="primary" size="48" class="mr-3">
                <v-icon color="white">mdi-note-multiple</v-icon>
              </v-avatar>
              <div>
                <div class="text-h4 font-weight-bold text-navy">{{ notesStats.total }}</div>
                <div class="text-caption text-grey-darken-1">Total Notes</div>
              </div>
            </div>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col cols="12" sm="4">
        <v-card elevation="2" class="stat-card">
          <v-card-text class="pa-4">
            <div class="d-flex align-center">
              <v-avatar color="success" size="48" class="mr-3">
                <v-icon color="white">mdi-calendar-week</v-icon>
              </v-avatar>
              <div>
                <div class="text-h4 font-weight-bold text-navy">{{ notesStats.thisWeek }}</div>
                <div class="text-caption text-grey-darken-1">This Week</div>
              </div>
            </div>
          </v-card-text>
        </v-card>
      </v-col>
      <v-col cols="12" sm="4">
        <v-card elevation="2" class="stat-card">
          <v-card-text class="pa-4">
            <div class="d-flex align-center">
              <v-avatar color="info" size="48" class="mr-3">
                <v-icon color="white">mdi-calendar-month</v-icon>
              </v-avatar>
              <div>
                <div class="text-h4 font-weight-bold text-navy">{{ notesStats.thisMonth }}</div>
                <div class="text-caption text-grey-darken-1">This Month</div>
              </div>
            </div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <!-- Filters and Search -->
    <v-row>
      <v-col cols="12">
        <v-card elevation="2" class="mb-4">
          <v-card-text class="pa-4">
            <div class="d-flex align-center gap-3 flex-wrap">
              <v-text-field
                v-model="search"
                prepend-inner-icon="mdi-magnify"
                label="Search notes..."
                variant="outlined"
                density="compact"
                hide-details
                clearable
                class="flex-grow-1"
                style="max-width: 400px;"
              ></v-text-field>
              <v-select
                v-model="filterContact"
                :items="contacts"
                item-title="full_name"
                item-value="id"
                label="Filter by Contact"
                variant="outlined"
                density="compact"
                hide-details
                clearable
                prepend-inner-icon="mdi-account-filter"
                style="max-width: 250px;"
              ></v-select>
              <v-select
                v-model="sortBy"
                :items="sortOptions"
                label="Sort by"
                variant="outlined"
                density="compact"
                hide-details
                prepend-inner-icon="mdi-sort"
                style="max-width: 200px;"
              ></v-select>
            </div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <!-- Loading -->
    <v-row v-if="loading">
      <v-col cols="12" class="text-center py-12">
        <v-progress-circular indeterminate color="primary" size="64"></v-progress-circular>
      </v-col>
    </v-row>

    <!-- Notes List -->
    <v-row v-else>
      <v-col v-for="(note, index) in filteredNotes" :key="note.id" cols="12" md="6" lg="4">
        <v-card elevation="3" class="note-card h-100" hover>
          <v-card-text class="pa-4">
            <!-- Header -->
            <div class="d-flex align-center mb-3">
              <v-avatar :color="getContactColor(index)" size="40" class="mr-3">
                <span class="text-caption font-weight-bold text-white">
                  {{ getContactInitials(note.contact_name) }}
                </span>
              </v-avatar>
              <div class="flex-grow-1">
                <div class="font-weight-bold text-body-1">{{ note.contact_name || 'Unknown Contact' }}</div>
                <div class="text-caption text-grey-darken-1">{{ formatDate(note.created_at) }}</div>
              </div>
              <v-menu>
                <template v-slot:activator="{ props }">
                  <v-btn icon="mdi-dots-vertical" size="small" variant="text" v-bind="props"></v-btn>
                </template>
                <v-list>
                  <v-list-item @click="viewItem(note)">
                    <template v-slot:prepend>
                      <v-icon>mdi-eye</v-icon>
                    </template>
                    <v-list-item-title>View</v-list-item-title>
                  </v-list-item>
                  <v-list-item @click="editItem(note)">
                    <template v-slot:prepend>
                      <v-icon>mdi-pencil</v-icon>
                    </template>
                    <v-list-item-title>Edit</v-list-item-title>
                  </v-list-item>
                  <v-list-item @click="deleteItem(note)" class="text-error">
                    <template v-slot:prepend>
                      <v-icon color="error">mdi-delete</v-icon>
                    </template>
                    <v-list-item-title>Delete</v-list-item-title>
                  </v-list-item>
                </v-list>
              </v-menu>
            </div>

            <v-divider class="my-3"></v-divider>

            <!-- Content -->
            <div class="note-content">
              <p class="text-body-2 mb-0">{{ truncateContent(note.content) }}</p>
            </div>

            <!-- Footer -->
            <div class="d-flex align-center justify-space-between mt-4">
              <v-chip size="small" variant="tonal" color="primary" prepend-icon="mdi-account-circle">
                {{ note.created_by_name || 'Unknown' }}
              </v-chip>
              <v-btn 
                size="small" 
                variant="text" 
                color="primary" 
                @click="viewItem(note)"
                append-icon="mdi-arrow-right"
              >
                Read More
              </v-btn>
            </div>
          </v-card-text>
        </v-card>
      </v-col>

      <!-- Empty State -->
      <v-col v-if="filteredNotes.length === 0" cols="12">
        <v-card elevation="2" class="pa-12">
          <div class="text-center">
            <v-icon size="64" color="grey-lighten-1" class="mb-4">mdi-note-text-outline</v-icon>
            <h3 class="text-h5 mb-2 text-grey-darken-1">No notes found</h3>
            <p class="text-body-2 text-grey mb-4">
              {{ search || filterContact ? 'Try adjusting your filters' : 'Get started by adding your first note' }}
            </p>
            <v-btn v-if="!search && !filterContact" color="primary" @click="dialog = true" prepend-icon="mdi-note-plus">
              Add Note
            </v-btn>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Add/Edit Dialog -->
    <v-dialog v-model="dialog" max-width="700px" persistent>
      <v-card>
        <v-card-title class="pa-4 bg-grey-lighten-4">
          <div class="d-flex align-center">
            <v-icon class="mr-2" color="primary">
              {{ editedIndex === -1 ? 'mdi-note-plus' : 'mdi-note-edit' }}
            </v-icon>
            <span class="text-h6 font-weight-bold">{{ editedIndex === -1 ? 'New Note' : 'Edit Note' }}</span>
          </div>
        </v-card-title>
        <v-divider></v-divider>
        <v-card-text class="pa-6">
          <v-container>
            <v-row>
              <v-col cols="12">
                <v-select
                  v-model="editedItem.contact"
                  :items="contacts"
                  item-title="full_name"
                  item-value="id"
                  label="Contact *"
                  variant="outlined"
                  color="primary"
                  prepend-inner-icon="mdi-account"
                  required
                  hint="Select the contact this note is about"
                  persistent-hint
                ></v-select>
              </v-col>
              <v-col cols="12">
                <v-textarea
                  v-model="editedItem.content"
                  label="Note Content *"
                  variant="outlined"
                  color="primary"
                  prepend-inner-icon="mdi-note-text"
                  rows="8"
                  required
                  counter
                  hint="Document calls, meetings, or any important information"
                  persistent-hint
                ></v-textarea>
              </v-col>
            </v-row>
          </v-container>
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions class="pa-4">
          <v-spacer></v-spacer>
          <v-btn color="grey" variant="text" @click="close" size="large">Cancel</v-btn>
          <v-btn 
            color="primary" 
            variant="flat" 
            @click="save" 
            size="large" 
            prepend-icon="mdi-content-save"
            :disabled="!editedItem.contact || !editedItem.content"
          >
            Save Note
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- View Dialog -->
    <v-dialog v-model="viewDialog" max-width="700px">
      <v-card v-if="selectedNote">
        <v-card-title class="pa-4 bg-primary">
          <div class="d-flex align-center">
            <v-avatar :color="getContactColor(0)" size="40" class="mr-3">
              <span class="text-caption font-weight-bold text-white">
                {{ getContactInitials(selectedNote.contact_name) }}
              </span>
            </v-avatar>
            <div class="flex-grow-1">
              <div class="text-h6 font-weight-bold text-white">{{ selectedNote.contact_name }}</div>
              <div class="text-caption text-white opacity-80">{{ formatDateTime(selectedNote.created_at) }}</div>
            </div>
            <v-btn icon="mdi-close" size="small" variant="text" color="white" @click="closeViewDialog"></v-btn>
          </div>
        </v-card-title>
        <v-divider></v-divider>
        <v-card-text class="pa-6">
          <div class="note-full-content">
            <p class="text-body-1 mb-4" style="white-space: pre-wrap;">{{ selectedNote.content }}</p>
          </div>
          <v-divider class="my-4"></v-divider>
          <div class="d-flex align-center justify-space-between">
            <div>
              <v-chip size="small" variant="tonal" color="primary" prepend-icon="mdi-account-circle" class="mr-2">
                Created by: {{ selectedNote.created_by_name || 'Unknown' }}
              </v-chip>
              <v-chip v-if="selectedNote.updated_at !== selectedNote.created_at" size="small" variant="tonal" color="info" prepend-icon="mdi-update">
                Updated: {{ formatDate(selectedNote.updated_at) }}
              </v-chip>
            </div>
          </div>
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions class="pa-4">
          <v-spacer></v-spacer>
          <v-btn color="error" variant="text" @click="deleteItem(selectedNote); closeViewDialog()" prepend-icon="mdi-delete">
            Delete
          </v-btn>
          <v-btn color="primary" variant="flat" @click="editItem(selectedNote); closeViewDialog()" prepend-icon="mdi-pencil">
            Edit Note
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<style scoped>
.note-card {
  transition: all 0.3s ease;
  border-left: 4px solid transparent;
}

.note-card:hover {
  transform: translateY(-4px);
  border-left-color: #0074D9;
}

.note-content {
  min-height: 100px;
  max-height: 150px;
  overflow: hidden;
}

.note-full-content {
  min-height: 200px;
}

.stat-card {
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1) !important;
}

.text-navy {
  color: #001f3f;
}

.bg-primary {
  background-color: #001f3f !important;
}
</style>
