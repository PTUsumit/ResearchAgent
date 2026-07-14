<template>
  <div class="chat-container glass-panel mt-12 mb-12 p-6 animate-fade-in relative overflow-hidden">
    <!-- Subtle gradient decoration -->
    <div class="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-accent-blue to-accent-purple"></div>

    <h3 class="text-xl font-bold mb-6 flex items-center gap-2">
      <span class="text-2xl">💬</span> Ask Follow-up Questions
    </h3>
    
    <div class="chat-history mb-6 p-5 glass-panel-inner rounded overflow-y-auto custom-scrollbar" ref="chatBox">
      <div v-if="history.length === 0" class="empty-state text-center py-8 text-muted">
        <div class="text-4xl mb-3 opacity-50">🤖</div>
        <p>Ask anything about the retrieved papers above.</p>
        <p class="text-xs mt-2 opacity-75">e.g. "Which paper is easiest to implement?" or "Compare their datasets."</p>
      </div>
      
      <div 
        v-for="(msg, index) in history" 
        :key="index"
        class="message mb-5 p-4 rounded-lg shadow-sm"
        :class="msg.role === 'user' ? 'message-user ml-12' : 'message-ai mr-12'"
      >
        <div class="flex items-center gap-2 mb-2 font-semibold text-xs tracking-wide uppercase" :class="msg.role === 'user' ? 'text-accent-blue justify-end' : 'text-accent-cyan'">
          <span v-if="msg.role !== 'user'">AI Assistant</span>
          <span v-else>You</span>
        </div>
        <div class="text-sm leading-relaxed" v-html="formatMessage(msg.content)"></div>
      </div>
      
      <div v-if="isTyping" class="message message-ai mr-12 p-4 rounded-lg">
        <div class="typing-indicator flex gap-1">
          <span></span><span></span><span></span>
        </div>
      </div>
    </div>
    
    <form @submit.prevent="sendMessage" class="flex gap-3 relative">
      <input 
        type="text" 
        v-model="newMessage" 
        class="input-base flex-1" 
        placeholder="Type your question..." 
        :disabled="isTyping"
      />
      <button type="submit" class="btn btn-primary" :disabled="!newMessage.trim() || isTyping" style="padding-left: 2rem; padding-right: 2rem;">
        Send ↗
      </button>
    </form>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'

const props = defineProps({
  papers: {
    type: Array,
    required: true
  }
})

const history = ref([])
const newMessage = ref('')
const isTyping = ref(false)
const chatBox = ref(null)

const scrollToBottom = async () => {
  await nextTick()
  if (chatBox.value) {
    chatBox.value.scrollTop = chatBox.value.scrollHeight
  }
}

const sendMessage = async () => {
  if (!newMessage.value.trim() || isTyping.value) return
  
  const userText = newMessage.value.trim()
  newMessage.value = ''
  
  history.value.push({ role: 'user', content: userText })
  isTyping.value = true
  scrollToBottom()
  
  try {
    const res = await fetch('http://localhost:8000/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query: userText,
        papers: props.papers,
        history: history.value.slice(0, -1)
      })
    })
    
    const data = await res.json()
    if (data.answer) {
      history.value.push({ role: 'assistant', content: data.answer })
    } else {
      history.value.push({ role: 'assistant', content: 'Sorry, an error occurred: ' + (data.error || 'Unknown error') })
    }
  } catch (err) {
    history.value.push({ role: 'assistant', content: 'Connection failed.' })
  } finally {
    isTyping.value = false
    scrollToBottom()
  }
}

const formatMessage = (text) => {
  let formatted = text.replace(/\*\*(.*?)\*\*/g, '<strong class="text-accent-cyan">$1</strong>')
  return formatted.replace(/\n/g, '<br/>')
}
</script>

<style scoped>
.mt-12 { margin-top: 3rem; }
.mb-12 { margin-bottom: 3rem; }
.mb-6 { margin-bottom: 1.5rem; }
.mb-5 { margin-bottom: 1.25rem; }
.p-6 { padding: 1.5rem; }
.p-5 { padding: 1.25rem; }
.p-4 { padding: 1rem; }
.rounded-lg { border-radius: 1rem; }
.ml-12 { margin-left: 3rem; }
.mr-12 { margin-right: 3rem; }
.flex-1 { flex: 1; }
.relative { position: relative; }
.absolute { position: absolute; }
.top-0 { top: 0; }
.left-0 { left: 0; }
.right-0 { right: 0; }
.h-1 { height: 4px; }
.bg-gradient-to-r { background: var(--accent-gradient); }

.glass-panel-inner {
  background: rgba(0, 0, 0, 0.25);
  border: 1px solid var(--border-light);
  border-radius: var(--radius);
}

.chat-history { height: 350px; }

.custom-scrollbar::-webkit-scrollbar { width: 6px; }
.custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }

.message {
  line-height: 1.6;
}

.message-user {
  background: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.2);
  border-bottom-right-radius: 4px;
}

.message-ai {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--border-light);
  border-bottom-left-radius: 4px;
}

/* Typing animation */
.typing-indicator span {
  display: inline-block;
  width: 6px;
  height: 6px;
  background-color: var(--accent-cyan);
  border-radius: 50%;
  margin: 0 2px;
  animation: typing 1.4s infinite ease-in-out both;
}
.typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
.typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

@keyframes typing {
  0%, 80%, 100% { transform: scale(0); opacity: 0.5; }
  40% { transform: scale(1); opacity: 1; }
}
</style>
