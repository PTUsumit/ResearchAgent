<template>
  <div class="container min-h-screen relative">
    <!-- Ambient background glows -->
    <div class="ambient-glow glow-1"></div>
    <div class="ambient-glow glow-2"></div>

    <SearchBox 
      :is-searching="isSearching" 
      :has-searched="hasSearched"
      :current-status="currentStatus"
      @search="handleSearch"
      class="relative z-10"
    />
    
    <transition name="slide-fade">
      <div v-if="errorMsg" class="error-box mt-4 p-4 text-center glass-panel border-danger relative z-10">
        <span class="text-danger font-medium">⚠️ {{ errorMsg }}</span>
      </div>
    </transition>

    <div v-if="hasSearched && !isSearching && papers.length > 0" class="results-container mt-4 animate-fade-in relative z-10">
      <div class="filters flex justify-between items-center mb-8 glass-panel p-4" style="border-radius: 4rem;">
        <h2 class="text-xl font-bold ml-4">
          Results <span class="badge ml-2">{{ papers.length }}</span>
        </h2>
        
        <div class="flex gap-4 mr-2 items-center">
          <span class="text-sm text-muted uppercase font-semibold tracking-wider">Sort by</span>
          <select v-model="sortOrder" class="input-bare custom-select text-sm font-medium text-primary">
            <option value="relevance" class="bg-dark">Relevance</option>
            <option value="newest" class="bg-dark">Newest First</option>
            <option value="oldest" class="bg-dark">Oldest First</option>
          </select>
        </div>
      </div>

      <div class="paper-list">
        <PaperCard 
          v-for="paper in sortedPapers" 
          :key="paper.arxiv_url" 
          :paper="paper" 
        />
      </div>

      <FollowUpChat :papers="papers" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import SearchBox from './components/SearchBox.vue'
import PaperCard from './components/PaperCard.vue'
import FollowUpChat from './components/FollowUpChat.vue'

const isSearching = ref(false)
const hasSearched = ref(false)
const currentStatus = ref('')
const errorMsg = ref('')
const papers = ref([])
const sortOrder = ref('relevance')

const handleSearch = async (query) => {
  isSearching.value = true
  hasSearched.value = true
  currentStatus.value = 'Initializing AI Search Engine...'
  errorMsg.value = ''
  papers.value = []
  
  try {
    const response = await fetch('http://localhost:8000/api/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, max_results: 5 })
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder()

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      
      const chunk = decoder.decode(value, { stream: true })
      const lines = chunk.split('\n')
      
      let currentEvent = ''
      
      for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim()
        if (line.startsWith('event:')) {
          currentEvent = line.replace('event:', '').trim()
        } else if (line.startsWith('data:')) {
          const dataStr = line.replace('data:', '').trim()
          try {
            const data = JSON.parse(dataStr)
            
            if (currentEvent === 'status') {
              currentStatus.value = data.message
            } else if (currentEvent === 'error') {
              errorMsg.value = data.message
              isSearching.value = false
            } else if (currentEvent === 'result') {
              papers.value = data.papers
              isSearching.value = false
            }
          } catch (e) {
            console.error("Failed to parse SSE data:", dataStr)
          }
        }
      }
    }
  } catch (err) {
    errorMsg.value = "Failed to connect to the backend server. Is it running?"
    isSearching.value = false
  }
}

const sortedPapers = computed(() => {
  let sorted = [...papers.value]
  if (sortOrder.value === 'relevance') {
    sorted.sort((a, b) => (b.relevance_score || 0) - (a.relevance_score || 0))
  } else if (sortOrder.value === 'newest' || sortOrder.value === 'oldest') {
    sorted.sort((a, b) => {
      const dateA = new Date(a.published_date || 0)
      const dateB = new Date(b.published_date || 0)
      if (sortOrder.value === 'newest') return dateB - dateA
      return dateA - dateB
    })
  }
  return sorted
})
</script>

<style scoped>
.min-h-screen { min-height: 100vh; padding-bottom: 5rem; }
.relative { position: relative; }
.z-10 { z-index: 10; }

.ambient-glow {
  position: absolute;
  width: 600px;
  height: 600px;
  border-radius: 50%;
  filter: blur(100px);
  z-index: 0;
  opacity: 0.15;
  pointer-events: none;
}
.glow-1 {
  top: -100px;
  left: -200px;
  background: var(--accent-blue);
}
.glow-2 {
  top: 40%;
  right: -200px;
  background: var(--accent-purple);
}

.badge {
  background: var(--accent-gradient);
  color: white;
  padding: 0.1rem 0.6rem;
  border-radius: 1rem;
  font-size: 0.85rem;
  vertical-align: middle;
}

.border-danger { border-color: rgba(239, 68, 68, 0.4); background: rgba(239, 68, 68, 0.05); }
.text-danger { color: var(--danger); }

.input-bare {
  background: transparent;
  border: none;
  outline: none;
}
.custom-select {
  padding: 0.5rem 1rem;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 2rem;
  cursor: pointer;
  appearance: none;
}
.custom-select:hover { background: rgba(255, 255, 255, 0.1); }
.bg-dark { background-color: var(--bg-dark); }
.tracking-wider { letter-spacing: 0.05em; }

.slide-fade-enter-active { transition: all 0.4s ease; }
.slide-fade-leave-active { transition: all 0.3s cubic-bezier(1, 0.5, 0.8, 1); }
.slide-fade-enter-from, .slide-fade-leave-to {
  transform: translateY(-20px);
  opacity: 0;
}
</style>
