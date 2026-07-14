<template>
  <div class="glass-panel paper-card animate-fade-in mb-6">
    <div class="card-content p-6 sm-p-8">
      <div class="header flex justify-between items-start gap-6">
        <div class="title-section">
          <h2 class="paper-title mb-4">{{ paper.title }}</h2>
          <div class="authors mb-4">
            <span class="text-secondary text-sm font-medium">{{ formattedAuthors }}</span>
          </div>
          <div class="meta flex flex-wrap gap-3 text-xs font-medium text-muted mb-2">
            <span class="meta-tag flex items-center gap-2">
              <span>📅</span> {{ cleanDate }}
            </span>
            <span class="meta-tag flex items-center gap-2" style="line-height: 1.4;">
              <span>🏷️</span> {{ formattedCategories }}
            </span>
          </div>
        </div>
        
        <div class="score-ring-container flex flex-col items-center justify-center ml-4">
          <div class="score-ring" :style="ringStyle">
            <span class="score-value" :class="scoreTextClass">{{ paper.relevance_score }}%</span>
          </div>
          <span class="text-xs text-muted mt-3 font-bold tracking-widest uppercase">Match</span>
        </div>
      </div>

      <div class="summary-section mt-8 p-6 glass-panel-inner rounded-xl">
        <h3 class="summary-title mb-4 flex items-center gap-2 font-bold tracking-wide">
          <span class="text-accent-blue text-lg">✨</span> AI SUMMARY
        </h3>
        <div class="text-sm text-primary markdown-body leading-relaxed" v-html="formattedSummary"></div>
      </div>

      <div class="abstract-section mt-6">
        <button @click="showAbstract = !showAbstract" class="abstract-toggle w-full flex justify-between items-center p-4 rounded-xl">
          <span class="font-semibold text-sm text-secondary tracking-wide uppercase">Read Abstract</span>
          <span class="toggle-icon text-muted font-bold text-lg" :class="{ 'rotated': showAbstract }">↓</span>
        </button>
        <transition name="slide-fade">
          <div v-if="showAbstract" class="abstract-content text-sm text-secondary p-5 mt-3 rounded-xl">
            {{ paper.abstract }}
          </div>
        </transition>
      </div>

      <div class="actions mt-8 flex flex-wrap gap-4">
        <a :href="paper.pdf_url" target="_blank" rel="noopener noreferrer" class="btn btn-primary text-sm flex-1">
          📄 Download PDF
        </a>
        <a :href="paper.arxiv_url" target="_blank" rel="noopener noreferrer" class="btn btn-outline text-sm flex-1">
          🔗 View on arXiv
        </a>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  paper: {
    type: Object,
    required: true
  }
})

const showAbstract = ref(false)

const formattedAuthors = computed(() => {
  return props.paper.authors.join(', ')
})

const cleanDate = computed(() => {
  let date = props.paper.published_date || ''
  return date.replace(/[\]\[]/g, '').trim()
})

const formattedCategories = computed(() => {
  return props.paper.categories.join(', ')
})

const score = computed(() => props.paper.relevance_score || 0)

const ringStyle = computed(() => {
  let color = 'var(--text-muted)'
  if (score.value >= 90) color = 'var(--success)'
  else if (score.value >= 75) color = 'var(--warning)'
  
  return {
    background: `conic-gradient(${color} ${score.value}%, rgba(255,255,255,0.05) 0)`
  }
})

const scoreTextClass = computed(() => {
  if (score.value >= 90) return 'text-success'
  if (score.value >= 75) return 'text-warning'
  return 'text-muted'
})

const formattedSummary = computed(() => {
  let summary = props.paper.ai_summary || ''
  summary = summary.replace(/\*\*(.*?)\*\*/g, '<strong class="text-accent-cyan">$1</strong>')
  
  // Ensure the first bullet gets caught if it doesn't start with a newline
  if (summary.trim().startsWith('- ')) {
    summary = '\n' + summary.trim()
  }
  
  // Convert - item to <li>item</li>
  summary = summary.replace(/\n\s*-\s*(.*?)(?=\n|$)/g, '<li>$1</li>')
  
  // Wrap contiguous <li> in <ul>
  summary = summary.replace(/(<li>.*?<\/li>\s*)+/gs, match => `<ul class="custom-list mt-3 mb-3">${match}</ul>`)
  
  return summary
})
</script>

<style scoped>
.paper-card { 
  position: relative; 
  overflow: hidden; 
  border-radius: 1.5rem;
}
.paper-card::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; height: 3px;
  background: var(--accent-gradient);
  opacity: 0.8;
}

.card-content {
  padding: 2rem;
}

.title-section { flex: 1; min-width: 0; }
.paper-title {
  font-size: 1.4rem;
  font-weight: 700;
  line-height: 1.4;
  color: var(--text-primary);
  word-wrap: break-word;
}

.meta-tag {
  background: rgba(255,255,255,0.05);
  padding: 0.4rem 0.8rem;
  border-radius: 2rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
  word-break: break-word;
}

.score-ring-container { 
  width: 90px; 
  flex-shrink: 0; 
}
.score-ring {
  width: 70px; height: 70px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  box-shadow: 0 4px 15px rgba(0,0,0,0.2);
}
.score-ring::before {
  content: '';
  position: absolute;
  inset: 4px;
  background: var(--bg-card);
  border-radius: 50%;
}
.score-value {
  position: relative;
  font-size: 1.15rem;
  font-weight: 700;
}
.text-success { color: var(--success); }
.text-warning { color: var(--warning); }

.glass-panel-inner {
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid var(--border-light);
  box-shadow: inset 0 2px 10px rgba(0,0,0,0.1);
}
.rounded-xl { border-radius: 1rem; }

.summary-title {
  color: var(--text-primary);
  letter-spacing: 0.05em;
}

.abstract-toggle {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--border-light);
  cursor: pointer;
  transition: all 0.3s ease;
}
.abstract-toggle:hover {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(255, 255, 255, 0.15);
}
.toggle-icon { transition: transform 0.4s cubic-bezier(0.4, 0, 0.2, 1); }
.toggle-icon.rotated { transform: rotate(-180deg); }

.abstract-content {
  background: rgba(0,0,0,0.2);
  border-left: 3px solid var(--accent-blue);
  line-height: 1.8;
}

/* Transitions */
.slide-fade-enter-active { transition: all 0.4s ease-out; }
.slide-fade-leave-active { transition: all 0.3s cubic-bezier(1, 0.5, 0.8, 1); }
.slide-fade-enter-from, .slide-fade-leave-to {
  transform: translateY(-10px);
  opacity: 0;
}

:deep(.custom-list) {
  padding-left: 1.5rem;
  list-style: none;
}
:deep(.custom-list li) {
  position: relative;
  margin-bottom: 0.75rem;
  line-height: 1.7;
}
:deep(.custom-list li::before) {
  content: '•';
  position: absolute;
  left: -1.25rem;
  color: var(--accent-blue);
  font-weight: bold;
}
:deep(.text-accent-cyan) { color: var(--accent-cyan); font-weight: 700; }
</style>
