(function () {
  'use strict';

  const API_BASE = '';
  const chatMessages = document.getElementById('chat-messages');
  const chatInput = document.getElementById('chat-input');
  const chatSend = document.getElementById('chat-send');
  const chatEmpty = document.getElementById('chat-empty');
  const libraryStatus = document.getElementById('library-status');
  const banner = document.getElementById('banner');
  const loading = document.getElementById('loading');

  const conversationHistory = [];

  function showBanner(message, type) {
    banner.textContent = message;
    banner.className = `banner banner-${type} visible`;
    if (type !== 'error') {
      setTimeout(() => { banner.className = 'banner'; }, 5000);
    }
  }

  function showLoading(show, text) {
    if (show) {
      loading.querySelector('span').textContent = text || 'Processing...';
      loading.classList.add('visible');
    } else {
      loading.classList.remove('visible');
    }
  }

  async function fetchJSON(url, options) {
    const response = await fetch(`${API_BASE}${url}`, options);
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(data.detail || `Request failed (${response.status})`);
    }
    return response.json();
  }

  async function loadLibrary() {
    try {
      const docs = await fetchJSON('/documents/');
      if (docs.length === 0) {
        libraryStatus.innerHTML = '<span>The library is empty. An administrator must upload PDFs first.</span>';
        chatInput.disabled = true;
        chatSend.disabled = true;
        return;
      }

      let html = `<table class="library-table">
        <thead><tr><th>Document</th><th>Uploaded</th><th>Size</th></tr></thead><tbody>`;
      docs.forEach(doc => {
        const sizeKB = (doc.size_bytes / 1024).toFixed(0);
        const date = doc.uploaded_at.split('T')[0];
        html += `<tr><td>${escapeHtml(doc.document_name)}</td><td>${date}</td><td>${sizeKB} KB</td></tr>`;
      });
      html += '</tbody></table>';
      libraryStatus.innerHTML = html;

      chatInput.disabled = false;
      chatSend.disabled = false;
      chatEmpty.textContent = 'Ask a question about the shared PDF library.';
    } catch (err) {
      libraryStatus.innerHTML = '<span>Could not load the library.</span>';
      showBanner(err.message, 'error');
    }
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML;
  }

  function addMessage(role, content, sources, isError) {
    chatEmpty.style.display = 'none';

    const msgDiv = document.createElement('div');
    msgDiv.className = `chat-message ${isError ? 'error' : role}`;

    const contentP = document.createElement('div');
    contentP.textContent = content;
    msgDiv.appendChild(contentP);

    if (sources && sources.length > 0) {
      const sourcesDiv = document.createElement('div');
      sourcesDiv.className = 'chat-sources';

      sources.forEach(source => {
        const sourceEl = document.createElement('div');
        sourceEl.className = 'chat-source';
        sourceEl.innerHTML = `
          <div class="chat-source-header">${escapeHtml(source.document_name)} &middot; Page ${source.page_number}</div>
          <div class="chat-source-quote">${escapeHtml(source.quote)}</div>
          <div class="chat-source-score">Similarity: ${source.score.toFixed(3)}</div>
        `;
        sourceEl.addEventListener('click', () => {
          sourceEl.classList.toggle('expanded');
        });
        sourcesDiv.appendChild(sourceEl);
      });

      msgDiv.appendChild(sourcesDiv);
    }

    chatMessages.appendChild(msgDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  async function sendMessage() {
    const question = chatInput.value.trim();
    if (!question) return;

    chatInput.value = '';
    addMessage('user', question);
    conversationHistory.push({ role: 'user', content: question });

    chatInput.disabled = true;
    chatSend.disabled = true;

    try {
      const result = await fetchJSON('/chat/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question: question,
          conversation_history: conversationHistory.slice(-6),
        }),
      });

      addMessage('assistant', result.answer, result.sources);
      conversationHistory.push({ role: 'assistant', content: result.answer });
    } catch (err) {
      addMessage('assistant', err.message, null, true);
    } finally {
      chatInput.disabled = false;
      chatSend.disabled = false;
      chatInput.focus();
    }
  }

  chatSend.addEventListener('click', sendMessage);
  chatInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  loadLibrary();
})();
