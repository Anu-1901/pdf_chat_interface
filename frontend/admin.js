(function () {
  'use strict';

  const API_BASE = '';

  const loginSection = document.getElementById('login-section');
  const adminSection = document.getElementById('admin-section');
  const logoutBtn = document.getElementById('logout-btn');

  const loginForm = document.getElementById('login-form');
  const loginUsername = document.getElementById('login-username');
  const loginPassword = document.getElementById('login-password');
  const loginBanner = document.getElementById('login-banner');

  const adminBanner = document.getElementById('admin-banner');
  const fileInput = document.getElementById('file-input');
  const uploadZone = document.getElementById('upload-zone');
  const fileList = document.getElementById('file-list');
  const uploadBtn = document.getElementById('upload-btn');
  const clearFilesBtn = document.getElementById('clear-files-btn');
  const libraryStatus = document.getElementById('admin-library-status');

  const chatMessages = document.getElementById('admin-chat-messages');
  const chatInput = document.getElementById('admin-chat-input');
  const chatSend = document.getElementById('admin-chat-send');
  const chatEmpty = document.getElementById('admin-chat-empty');
  const loading = document.getElementById('loading');

  let selectedFiles = [];
  const conversationHistory = [];

  function getToken() {
    return sessionStorage.getItem('admin_token');
  }

  function getUsername() {
    return sessionStorage.getItem('admin_username') || '';
  }

  function setSession(token, username) {
    sessionStorage.setItem('admin_token', token);
    sessionStorage.setItem('admin_username', username);
  }

  function clearSession() {
    sessionStorage.removeItem('admin_token');
    sessionStorage.removeItem('admin_username');
  }

  function showBanner(el, message, type) {
    el.textContent = message;
    el.className = 'banner banner-' + type + ' visible';
    if (type !== 'error') {
      setTimeout(function () { el.className = 'banner'; }, 5000);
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

  function escapeHtml(text) {
    var div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML;
  }

  async function fetchJSON(url, options) {
    var opts = options || {};
    var token = getToken();
    if (token) {
      opts.headers = Object.assign({}, opts.headers || {}, {
        'Authorization': 'Bearer ' + token
      });
    }
    var response = await fetch(API_BASE + url, opts);
    if (response.status === 401) {
      clearSession();
      showLoginView();
      showBanner(loginBanner, 'Session expired. Please log in again.', 'error');
      throw new Error('Session expired');
    }
    if (!response.ok) {
      var data = await response.json().catch(function () { return {}; });
      throw new Error(data.detail || 'Request failed (' + response.status + ')');
    }
    return response.json();
  }

  async function fetchWithAuth(url, options) {
    var opts = options || {};
    var token = getToken();
    if (token) {
      opts.headers = Object.assign({}, opts.headers || {}, {
        'Authorization': 'Bearer ' + token
      });
    }
    var response = await fetch(API_BASE + url, opts);
    if (response.status === 401) {
      clearSession();
      showLoginView();
      showBanner(loginBanner, 'Session expired. Please log in again.', 'error');
      throw new Error('Session expired');
    }
    return response;
  }

  function showLoginView() {
    loginSection.classList.remove('hidden');
    adminSection.classList.add('hidden');
    logoutBtn.classList.add('hidden');
    loginPassword.value = '';
    loginBanner.className = 'banner';
  }

  function showAdminView() {
    loginSection.classList.add('hidden');
    adminSection.classList.remove('hidden');
    logoutBtn.classList.remove('hidden');
    logoutBtn.textContent = 'Logout (' + escapeHtml(getUsername()) + ')';
    loadLibrary();
  }

  async function checkSession() {
    var token = getToken();
    if (!token) {
      showLoginView();
      return;
    }
    try {
      await fetchJSON('/documents/');
      showAdminView();
    } catch (_err) {
      showLoginView();
    }
  }

  loginForm.addEventListener('submit', async function (e) {
    e.preventDefault();
    var username = loginUsername.value.trim();
    var password = loginPassword.value;

    if (!username) {
      showBanner(loginBanner, 'Enter a username.', 'error');
      return;
    }

    showLoading(true, 'Logging in...');
    try {
      var result = await fetch(API_BASE + '/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: username, password: password }),
      });
      if (!result.ok) {
        var data = await result.json().catch(function () { return {}; });
        throw new Error(data.detail || 'Login failed.');
      }
      var body = await result.json();
      setSession(body.access_token, body.username);
      showAdminView();
    } catch (err) {
      showBanner(loginBanner, err.message, 'error');
    } finally {
      showLoading(false);
    }
  });

  logoutBtn.addEventListener('click', function () {
    clearSession();
    selectedFiles = [];
    conversationHistory.length = 0;
    renderFileList();
    chatMessages.innerHTML = '<div class="empty-state" id="admin-chat-empty">Upload documents and start asking questions.</div>';
    showLoginView();
  });

  async function loadLibrary() {
    try {
      var docs = await fetchJSON('/documents/');
      if (docs.length === 0) {
        libraryStatus.innerHTML = '<span class="empty-state">No documents yet. Upload PDFs above.</span>';
        chatInput.disabled = true;
        chatSend.disabled = true;
        return;
      }

      var html = '<table class="library-table">' +
        '<thead><tr><th>Document</th><th>Uploaded</th><th>Size</th><th></th></tr></thead><tbody>';
      docs.forEach(function (doc) {
        var sizeKB = (doc.size_bytes / 1024).toFixed(0);
        var date = doc.uploaded_at.split('T')[0];
        html += '<tr>' +
          '<td>' + escapeHtml(doc.document_name) + '</td>' +
          '<td>' + date + '</td>' +
          '<td>' + sizeKB + ' KB</td>' +
          '<td><button class="btn btn-danger btn-sm delete-doc" data-id="' + escapeHtml(doc.document_id) + '" data-name="' + escapeHtml(doc.document_name) + '">Delete</button></td>' +
          '</tr>';
      });
      html += '</tbody></table>';
      libraryStatus.innerHTML = html;

      libraryStatus.querySelectorAll('.delete-doc').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var docId = btn.getAttribute('data-id');
          var docName = btn.getAttribute('data-name');
          deleteDocument(docId, docName);
        });
      });

      chatInput.disabled = false;
      chatSend.disabled = false;
    } catch (err) {
      if (err.message !== 'Session expired') {
        libraryStatus.innerHTML = '<span class="empty-state">Could not load the library.</span>';
        showBanner(adminBanner, err.message, 'error');
      }
    }
  }

  async function deleteDocument(docId, docName) {
    if (!confirm('Delete "' + docName + '"? This cannot be undone.')) return;
    showLoading(true, 'Deleting...');
    try {
      var response = await fetchWithAuth('/documents/' + encodeURIComponent(docId), {
        method: 'DELETE',
      });
      if (!response.ok) {
        var data = await response.json().catch(function () { return {}; });
        throw new Error(data.detail || 'Delete failed.');
      }
      showBanner(adminBanner, '"' + docName + '" deleted.', 'success');
      loadLibrary();
    } catch (err) {
      if (err.message !== 'Session expired') {
        showBanner(adminBanner, err.message, 'error');
      }
    } finally {
      showLoading(false);
    }
  }

  fileInput.addEventListener('change', function () {
    var files = Array.from(fileInput.files || []);
    files.forEach(function (file) {
      if (selectedFiles.length >= 10) return;
      if (!file.name.toLowerCase().endsWith('.pdf')) return;
      var isDuplicate = selectedFiles.some(function (f) { return f.name === file.name && f.size === file.size; });
      if (!isDuplicate) {
        selectedFiles.push(file);
      }
    });
    fileInput.value = '';
    renderFileList();
  });

  uploadZone.addEventListener('dragover', function (e) {
    e.preventDefault();
    uploadZone.style.borderColor = 'var(--blue)';
    uploadZone.style.background = '#f0f4f8';
  });

  uploadZone.addEventListener('dragleave', function () {
    uploadZone.style.borderColor = '';
    uploadZone.style.background = '';
  });

  uploadZone.addEventListener('drop', function (e) {
    e.preventDefault();
    uploadZone.style.borderColor = '';
    uploadZone.style.background = '';
    var files = Array.from(e.dataTransfer.files || []);
    files.forEach(function (file) {
      if (selectedFiles.length >= 10) return;
      if (!file.name.toLowerCase().endsWith('.pdf')) return;
      var isDuplicate = selectedFiles.some(function (f) { return f.name === file.name && f.size === file.size; });
      if (!isDuplicate) {
        selectedFiles.push(file);
      }
    });
    renderFileList();
  });

  function renderFileList() {
    if (selectedFiles.length === 0) {
      fileList.innerHTML = '';
      uploadBtn.disabled = true;
      clearFilesBtn.disabled = true;
      return;
    }

    var html = '';
    selectedFiles.forEach(function (file, idx) {
      var sizeKB = (file.size / 1024).toFixed(0);
      html += '<div class="file-item">' +
        '<span class="file-item-name">' + escapeHtml(file.name) + ' (' + sizeKB + ' KB)</span>' +
        '<button class="file-item-remove" data-index="' + idx + '" aria-label="Remove ' + escapeHtml(file.name) + '">&times;</button>' +
        '</div>';
    });
    fileList.innerHTML = html;

    fileList.querySelectorAll('.file-item-remove').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var index = parseInt(btn.getAttribute('data-index'), 10);
        selectedFiles.splice(index, 1);
        renderFileList();
      });
    });

    uploadBtn.disabled = false;
    clearFilesBtn.disabled = false;
  }

  clearFilesBtn.addEventListener('click', function () {
    selectedFiles = [];
    renderFileList();
  });

  uploadBtn.addEventListener('click', async function () {
    if (selectedFiles.length === 0) return;

    showLoading(true, 'Uploading and processing PDFs...');
    try {
      var formData = new FormData();
      selectedFiles.forEach(function (file) {
        formData.append('files', file);
      });

      var response = await fetchWithAuth('/documents/', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        var errData = await response.json().catch(function () { return {}; });
        throw new Error(errData.detail || 'Upload failed.');
      }

      var result = await response.json();
      var msgs = [];
      if (result.uploaded && result.uploaded.length > 0) {
        msgs.push(result.uploaded.length + ' document(s) uploaded.');
      }
      if (result.duplicates > 0) {
        msgs.push(result.duplicates + ' duplicate(s) skipped.');
      }
      if (result.errors && result.errors.length > 0) {
        msgs.push('Errors: ' + result.errors.join('; '));
      }

      showBanner(adminBanner, msgs.join(' '), result.errors && result.errors.length > 0 ? 'error' : 'success');

      selectedFiles = [];
      renderFileList();
      loadLibrary();
    } catch (err) {
      if (err.message !== 'Session expired') {
        showBanner(adminBanner, err.message, 'error');
      }
    } finally {
      showLoading(false);
    }
  });

  function addMessage(role, content, sources, isError) {
    var emptyEl = document.getElementById('admin-chat-empty');
    if (emptyEl) emptyEl.style.display = 'none';

    var msgDiv = document.createElement('div');
    msgDiv.className = 'chat-message ' + (isError ? 'error' : role);

    var contentP = document.createElement('div');
    contentP.textContent = content;
    msgDiv.appendChild(contentP);

    if (sources && sources.length > 0) {
      var sourcesDiv = document.createElement('div');
      sourcesDiv.className = 'chat-sources';

      sources.forEach(function (source) {
        var sourceEl = document.createElement('div');
        sourceEl.className = 'chat-source';
        sourceEl.innerHTML =
          '<div class="chat-source-header">' + escapeHtml(source.document_name) + ' &middot; Page ' + source.page_number + '</div>' +
          '<div class="chat-source-quote">' + escapeHtml(source.quote) + '</div>' +
          '<div class="chat-source-score">Similarity: ' + source.score.toFixed(3) + '</div>';
        sourceEl.addEventListener('click', function () {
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
    var question = chatInput.value.trim();
    if (!question) return;

    chatInput.value = '';
    addMessage('user', question);
    conversationHistory.push({ role: 'user', content: question });

    chatInput.disabled = true;
    chatSend.disabled = true;

    try {
      var result = await fetchJSON('/chat/', {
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
      if (err.message !== 'Session expired') {
        addMessage('assistant', err.message, null, true);
      }
    } finally {
      chatInput.disabled = false;
      chatSend.disabled = false;
      chatInput.focus();
    }
  }

  chatSend.addEventListener('click', sendMessage);
  chatInput.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  checkSession();
})();
