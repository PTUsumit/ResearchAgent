<template>
  <div class="search-container flex flex-col items-center">
    <div class="search-wrapper w-full max-w-3xl">
      <h1 class="hero-title text-center mb-2">
        <span class="bg-clip-text text-transparent" style="background-image: var(--accent-gradient)">AI Research Assistant</span>
      </h1>
      <p class="text-center text-secondary mb-8">Discover and synthesize academic knowledge instantly.</p>
      
      <form @submit.prevent="submitSearch" class="search-form flex gap-2 p-2 glass-panel" style="border-radius: 4rem;">
        <input 
          type="text" 
          v-model="query" 
          class="input-bare flex-1" 
          placeholder="e.g. Recent papers on multimodal LLMs for robotics" 
          :disabled="isSearching"
        />
        <button type="submit" class="btn btn-primary search-btn" :disabled="!query.trim() || isSearching">
          {{ isSearching ? 'Searching...' : 'Search' }}
        </button>
      </form>
      
      <div v-if="!isSearching && !hasSearched" class="examples mt-8 animate-fade-in">
        <p class="text-sm text-muted text-center mb-4 uppercase tracking-wider font-semibold">Try these examples</p>
        <div class="flex gap-3 flex-wrap justify-center">
          <button 
            v-for="example in examples" 
            :key="example" 
            @click="setExample(example)"
            class="example-badge"
          >
            {{ example }}
          </button>
        </div>
      </div>
      
      <div v-if="isSearching" class="status-container mt-8 p-6 glass-panel text-center status-pulse animate-fade-in" style="border-radius: var(--radius-lg);">
        <div class="spinner mb-4"></div>
        <p class="text-lg font-medium text-primary">{{ currentStatus }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  isSearching: Boolean,
  hasSearched: Boolean,
  currentStatus: String
})

const emit = defineEmits(['search'])

const query = ref('')

const examples = [
  "Diffusion models for MRI segmentation",
  "Multimodal LLMs for robotics",
  "Transformer architectures for time series"
]

const setExample = (text) => {
  query.value = text
}

const submitSearch = () => {
  if (query.value.trim()) {
    emit('search', query.value.trim())
  }
}
</script>

<style scoped>
.search-container { padding: 4rem 0 2rem; }
.w-full { width: 100%; }
.max-w-3xl { max-width: 52rem; }
.mb-2 { margin-bottom: 0.5rem; }
.mb-4 { margin-bottom: 1rem; }
.mb-8 { margin-bottom: 2rem; }
.mt-8 { margin-top: 2rem; }
.flex-1 { flex: 1; }
.flex-wrap { flex-wrap: wrap; }
.tracking-wider { letter-spacing: 0.05em; }
.uppercase { text-transform: uppercase; }

.hero-title {
  font-size: 3.5rem;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.02em;
}

.search-form {
  background: rgba(17, 24, 39, 0.7);
  box-shadow: 0 10px 40px -10px rgba(0, 0, 0, 0.5), 0 0 20px rgba(59, 130, 246, 0.1);
}

.input-bare {
  background: transparent;
  border: none;
  color: var(--text-primary);
  font-family: var(--font-family);
  font-size: 1.1rem;
  padding: 0.5rem 1.5rem;
  outline: none;
}
.input-bare::placeholder { color: var(--text-muted); }

.search-btn {
  border-radius: 3rem;
  padding: 0.75rem 2rem;
  font-size: 1rem;
}

.example-badge {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--border-light);
  color: var(--text-secondary);
  padding: 0.5rem 1rem;
  border-radius: 2rem;
  font-size: 0.85rem;
  cursor: pointer;
  transition: all var(--transition);
  font-family: var(--font-family);
}
.example-badge:hover {
  background: rgba(255, 255, 255, 0.08);
  color: var(--text-primary);
  border-color: rgba(255, 255, 255, 0.2);
  transform: translateY(-2px);
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid rgba(59, 130, 246, 0.2);
  border-top-color: var(--accent-blue);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
