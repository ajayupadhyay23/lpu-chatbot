/**
 * static/chat.js
 * ==============
 * Client-Side Dialogue Controller for LPU Helpdesk 3D.
 * 
 * Features:
 * - Dynamic message rendering with Markdown & bullet parsing
 * - Typing indicator simulation (3 bouncing dots)
 * - 3D Tilt perspective physics on hover
 * - Interactive quick-action suggestion chips
 * - Session tracking & thumbs up/down rating submission
 * - Enter-to-send and auto-scroll ergonomics
 */

(function () {
  'use strict';

  const chatBody = document.getElementById('chat-body');
  const chatInput = document.getElementById('chat-input');
  const sendBtn = document.getElementById('send-btn');
  const typingIndicator = document.getElementById('typing-indicator');
  const resetBtn = document.getElementById('reset-btn');
  const welcomeCard = document.getElementById('welcome-card');

  // Session ID stored in localStorage or generated
  let sessionId = localStorage.getItem('lpu_chat_session_id');
  if (!sessionId) {
    sessionId = 'sess_' + Math.random().toString(36).substring(2, 11);
    localStorage.setItem('lpu_chat_session_id', sessionId);
  }

  // Helper to format current timestamp (e.g. 10:45 AM)
  function getCurrentTime() {
    const now = new Date();
    return now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  // Parse markdown bold and newlines into safe HTML
  function formatMarkdown(text) {
    if (!text) return '';
    let formatted = text
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');

    // Bold **text**
    formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Italic *text*
    formatted = formatted.replace(/\*(.*?)\*/g, '<em>$1</em>');
    // Links [title](url)
    formatted = formatted.replace(/\[(.*?)\]\((https?:\/\/.*?)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
    // Bullet points
    formatted = formatted.replace(/•\s*(.*?)(?=(\n|$))/g, '<div style="margin-left:12px;margin-top:3px;">• $1</div>');
    // Newlines
    formatted = formatted.replace(/\n/g, '<br>');

    return formatted;
  }

  // Auto-scroll chat to latest message
  function scrollToBottom() {
    chatBody.scrollTop = chatBody.scrollHeight;
  }

  // Append user message bubble
  function appendUserMessage(text) {
    const row = document.createElement('div');
    row.className = 'message-row user-row';

    row.innerHTML = `
      <div class="avatar user-avatar">You</div>
      <div class="message-bubble user-bubble">
        <div>${text.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</div>
        <div class="message-meta">${getCurrentTime()}</div>
      </div>
    `;

    chatBody.appendChild(row);
    scrollToBottom();
  }

  // Append bot message bubble with quick chips & feedback
  function appendBotMessage(data) {
    const row = document.createElement('div');
    row.className = 'message-row bot-row';

    const formattedContent = formatMarkdown(data.response);
    const logId = data.log_id;

    let feedbackHtml = '';
    if (logId) {
      feedbackHtml = `
        <div class="feedback-actions" data-log-id="${logId}">
          <button class="feedback-btn up-btn" title="Helpful answer">👍 Helpful</button>
          <button class="feedback-btn down-btn" title="Not helpful">👎 Needs Improvement</button>
        </div>
      `;
    }

    row.innerHTML = `
      <div class="avatar bot-avatar">LPU</div>
      <div class="message-bubble bot-bubble">
        <div>${formattedContent}</div>
        <div class="message-meta">
          <span>${getCurrentTime()}</span>
          <span>• ${data.intent || 'Answer'}</span>
        </div>
        ${feedbackHtml}
      </div>
    `;

    chatBody.appendChild(row);

    // If chips provided, render interactive quick buttons
    if (data.chips && data.chips.length > 0) {
      const chipsContainer = document.createElement('div');
      chipsContainer.className = 'chips-container';

      data.chips.forEach(chipText => {
        const btn = document.createElement('button');
        btn.className = 'chip-btn';
        btn.textContent = chipText;
        apply3DTilt(btn);

        btn.addEventListener('click', () => {
          sendUserMessage(chipText);
        });

        chipsContainer.appendChild(btn);
      });

      chatBody.appendChild(chipsContainer);
    }

    scrollToBottom();
    attachFeedbackListeners();
  }

  // 3D Tilt perspective effect on chips
  function apply3DTilt(element) {
    element.addEventListener('mousemove', (e) => {
      const rect = element.getBoundingClientRect();
      const x = e.clientX - rect.left - rect.width / 2;
      const y = e.clientY - rect.top - rect.height / 2;
      const rotateX = -(y / rect.height) * 16;
      const rotateY = (x / rect.width) * 16;
      element.style.transform = `perspective(500px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale(1.05)`;
    });

    element.addEventListener('mouseleave', () => {
      element.style.transform = 'perspective(500px) rotateX(0deg) rotateY(0deg) scale(1)';
    });
  }

  // Send message to server
  async function sendUserMessage(text) {
    const message = text ? text.trim() : chatInput.value.trim();
    if (!message) return;

    // Clear input
    chatInput.value = '';

    // If welcome card is visible, hide it smoothly
    if (welcomeCard) {
      welcomeCard.style.display = 'none';
    }

    appendUserMessage(message);

    // Show typing dots
    typingIndicator.style.display = 'flex';
    scrollToBottom();

    try {
      const response = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: message,
          session_id: sessionId
        })
      });

      const data = await response.json();
      typingIndicator.style.display = 'none';
      appendBotMessage(data);
    } catch (err) {
      typingIndicator.style.display = 'none';
      appendBotMessage({
        response: '⚠️ Unable to connect to the LPU server. Please make sure the Flask backend is running.',
        chips: ['Try Again', 'Contact Helpline'],
        intent: 'error'
      });
      console.error(err);
    }
  }

  // Attach thumbs up/down listeners
  function attachFeedbackListeners() {
    document.querySelectorAll('.feedback-actions').forEach(container => {
      if (container.dataset.bound) return;
      container.dataset.bound = 'true';

      const logId = container.dataset.logId;
      const upBtn = container.querySelector('.up-btn');
      const downBtn = container.querySelector('.down-btn');

      if (upBtn) {
        upBtn.addEventListener('click', async () => {
          await submitFeedback(logId, 'up');
          upBtn.classList.add('active-up');
          downBtn.classList.remove('active-down');
        });
      }

      if (downBtn) {
        downBtn.addEventListener('click', async () => {
          await submitFeedback(logId, 'down');
          downBtn.classList.add('active-down');
          upBtn.classList.remove('active-up');
        });
      }
    });
  }

  async function submitFeedback(logId, rating) {
    try {
      await fetch('/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ log_id: logId, rating: rating })
      });
    } catch (e) {
      console.warn('Feedback submit error:', e);
    }
  }

  // Event Listeners
  sendBtn.addEventListener('click', () => sendUserMessage());

  chatInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendUserMessage();
    }
  });

  if (resetBtn) {
    resetBtn.addEventListener('click', async () => {
      try {
        await fetch(`/reset?session_id=${sessionId}`);
      } catch (e) {}

      // Clear chat body except typing indicator
      chatBody.innerHTML = '';
      chatBody.appendChild(typingIndicator);

      // Re-render fresh greeting
      appendBotMessage({
        response: 'Dialogue memory has been reset. What would you like to know about LPU admissions, courses, or campus life?',
        chips: ['Programmes Offered', 'Fees', 'Hostel', 'Scholarships', 'LPUNEST', 'Contact'],
        intent: 'reset'
      });
    });
  }

  // Online Admission Form Modal Logic
  const openFormBtn = document.getElementById('open-form-btn');
  const formModal = document.getElementById('form-modal');
  const closeModalBtn = document.getElementById('close-modal-btn');
  const admissionForm = document.getElementById('online-admission-form');
  const formResult = document.getElementById('form-result');
  const submitFormBtn = document.getElementById('submit-form-btn');

  if (openFormBtn && formModal) {
    openFormBtn.addEventListener('click', () => {
      formModal.style.display = 'flex';
      if (formResult) formResult.style.display = 'none';
    });
  }

  if (closeModalBtn && formModal) {
    closeModalBtn.addEventListener('click', () => {
      formModal.style.display = 'none';
    });
  }

  // Close modal when clicking outside
  window.addEventListener('click', (e) => {
    if (e.target === formModal) {
      formModal.style.display = 'none';
    }
  });

  if (admissionForm) {
    admissionForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      submitFormBtn.disabled = true;
      submitFormBtn.textContent = '⏳ Processing Application...';

      const formData = {
        name: document.getElementById('form-name').value.trim(),
        email: document.getElementById('form-email').value.trim(),
        phone: document.getElementById('form-phone').value.trim(),
        programme: document.getElementById('form-programme').value,
        category: document.getElementById('form-category').value,
        percentage: parseFloat(document.getElementById('form-percentage').value) || 0,
        hostel_preference: document.getElementById('form-hostel').value
      };

      try {
        const resp = await fetch('/api/submit_form', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(formData)
        });
        const res = await resp.json();

        submitFormBtn.disabled = false;
        submitFormBtn.textContent = '🚀 Submit Application Online';

        if (res.status === 'success') {
          formResult.style.display = 'block';
          formResult.innerHTML = `
            <div style="font-size:1.05rem; font-weight:700; color:#4ade80; margin-bottom:6px;">🎉 Application Registered!</div>
            <div><strong>Application ID:</strong> <span style="color:#ffb366; font-size:1rem;">${res.app_number}</span></div>
            <div><strong>Candidate:</strong> ${res.name}</div>
            <div><strong>Programme:</strong> ${res.programme}</div>
            <div><strong>Qualifying Marks:</strong> ${res.percentage}%</div>
            <div><strong>Scholarship Status:</strong> <span style="color:#4ade80;">${res.scholarship_awarded}</span></div>
            <div><strong>Accommodation:</strong> ${res.hostel_preference}</div>
            <div style="margin-top:10px; font-size:0.75rem; color:#94a3b8;">A confirmation email has been logged. Next step: Upload documents at <a href="https://admission.lpu.in" target="_blank" style="color:#38bdf8;">admission.lpu.in</a>.</div>
          `;

          // Also inject directly into chat as completed turn
          setTimeout(() => {
            formModal.style.display = 'none';
            appendUserMessage(`I submitted my online application form for ${res.programme} (Marks: ${res.percentage}%).`);
            appendBotMessage({
              response: `Congratulations **${res.name}**! Your online provisional application has been registered with ID **${res.app_number}**.\n\n• **Selected Course:** ${res.programme}\n• **Eligible Scholarship:** ${res.scholarship_awarded}\n• **Hostel / Day Scholar Preference:** ${res.hostel_preference}\n\nOur admission counselor will reach out to you at **${formData.phone}** / **${formData.email}**. You can also complete document uploads at [admission.lpu.in](https://admission.lpu.in).`,
              chips: ["Admission Deadlines", "Hostel Fees", "Documents Required", "Contact Helpline"],
              intent: "online_form_submission"
            });
          }, 1800);
        }
      } catch (err) {
        submitFormBtn.disabled = false;
        submitFormBtn.textContent = '🚀 Submit Application Online';
        formResult.style.display = 'block';
        formResult.innerHTML = `<span style="color:#ef4444;">Error submitting application. Please ensure backend is running.</span>`;
      }
    });
  }

  // Apply tilt to initial chips in welcome card
  document.querySelectorAll('.welcome-card .chip-btn').forEach(btn => {
    apply3DTilt(btn);
    btn.addEventListener('click', () => {
      sendUserMessage(btn.textContent);
    });
  });

  // Focus input on load
  chatInput.focus();
})();
