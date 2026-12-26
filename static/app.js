const $ = (id) => document.getElementById(id);
const chapterText = $('chapterText');
const chapterTitle = $('chapterTitle');
const languageSelect = $('language');
const toast = $('toast');
let activeQuiz = [];

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('show');
  window.clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => toast.classList.remove('show'), 3000);
}
function setMessage(id, message = '', kind = '') {
  const el = $(id);
  if (!el) return;
  el.textContent = message;
  el.className = `inline-message ${kind}`.trim();
}
function setBusy(button, busy, label = 'Working…') {
  if (busy) {
    button.dataset.originalText = button.innerHTML;
    button.disabled = true;
    button.textContent = label;
  } else {
    button.disabled = false;
    if (button.dataset.originalText) button.innerHTML = button.dataset.originalText;
  }
}
async function postJSON(url, payload) {
  const response = await fetch(url, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload)});
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status}).`);
  return data;
}
function chapterPayload() {
  return {title: chapterTitle.value.trim() || 'Untitled chapter', chapter_text: chapterText.value.trim(), language: languageSelect.value};
}

// Chapter upload: ordinary text PDFs/TXT use local extraction. Scanned PDFs use Sarvam Vision below.
chapterText.addEventListener('input', () => $('charCount').textContent = `${chapterText.value.length.toLocaleString()} / 24,000`);
$('chapterFile').addEventListener('change', async (event) => {
  const file = event.target.files?.[0]; if (!file) return;
  $('uploadHint').textContent = `Reading ${file.name}…`;
  const form = new FormData(); form.append('file', file);
  try {
    const response = await fetch('/api/extract', {method: 'POST', body: form});
    const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Could not read file.');
    setChapter(data.text, chapterTitle.value.trim() || file.name.replace(/\.[^.]+$/, ''));
    $('uploadHint').textContent = `${file.name} added`;
    setMessage('chapterMessage', 'Chapter text extracted.', 'success');
  } catch (error) { $('uploadHint').textContent = 'Text PDF or TXT · max 12 MB'; setMessage('chapterMessage', error.message); }
  finally { event.target.value = ''; }
});
function setChapter(text, title) {
  chapterText.value = text; chapterTitle.value = title;
  $('charCount').textContent = `${text.length.toLocaleString()} / 24,000`;
}

$('parseScanned').addEventListener('click', async () => {
  const file = $('scanFile').files?.[0];
  if (!file) { setMessage('chapterMessage', 'Choose a scanned PDF first.'); return; }
  const form = new FormData(); form.append('file', file);
  const lang = {'English':'en-IN','Hindi':'hi-IN','Punjabi':'pa-IN','Mandarin Chinese':'en-IN'}[languageSelect.value] || 'en-IN';
  form.append('language', lang);
  setBusy($('parseScanned'), true, 'Sarvam Vision is reading…');
  try {
    const response = await fetch('/api/document/parse', {method: 'POST', body: form});
    const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Document AI failed.');
    setChapter(data.text, chapterTitle.value.trim() || file.name.replace(/\.pdf$/i, ''));
    setMessage('chapterMessage', 'Sarvam Vision extracted the document text.', 'success');
  } catch (error) { setMessage('chapterMessage', error.message); }
  finally { setBusy($('parseScanned'), false); }
});

$('summarizeButton').addEventListener('click', async () => {
  const button = $('summarizeButton'); setMessage('chapterMessage'); setBusy(button, true, 'Summarizing…');
  try {
    const data = await postJSON('/api/summarize', chapterPayload());
    $('summaryText').textContent = data.summary; $('summaryEmpty').classList.add('hidden'); $('summaryOutput').classList.remove('hidden');
    setMessage('chapterMessage', data.language_note || 'Your chapter summary is ready.', 'success');
    $('summaryAudio').classList.add('hidden');
  } catch (error) { setMessage('chapterMessage', error.message); }
  finally { setBusy(button, false); }
});

$('askButton').addEventListener('click', async () => {
  const button = $('askButton'); const payload = chapterPayload(); payload.question = $('readerQuestion').value.trim();
  setMessage('askMessage'); setBusy(button, true, 'Thinking…');
  try {
    const data = await postJSON('/api/ask', payload);
    $('answerText').textContent = data.answer; $('answerBox').classList.remove('hidden');
    setMessage('askMessage', 'Answer generated from your supplied chapter.', 'success');
  } catch (error) { setMessage('askMessage', error.message); }
  finally { setBusy(button, false); }
});
$('readerQuestion').addEventListener('keydown', (event) => { if (event.key === 'Enter') $('askButton').click(); });
document.querySelectorAll('.suggestion').forEach(button => button.addEventListener('click', () => { $('readerQuestion').value = button.dataset.question || ''; $('readerQuestion').focus(); }));

$('quizButton').addEventListener('click', async () => {
  const button = $('quizButton'); const payload = chapterPayload(); payload.difficulty = $('difficulty').value;
  setMessage('quizMessage'); setBusy(button, true, 'Creating quiz…'); $('quizResult').classList.add('hidden');
  try {
    const data = await postJSON('/api/quiz', payload); activeQuiz = data.questions || []; renderQuiz(activeQuiz);
    $('quizResult').classList.remove('hidden'); $('quizScore').textContent = '';
  } catch (error) { setMessage('quizMessage', error.message); }
  finally { setBusy(button, false); }
});
function renderQuiz(questions) {
  $('quizCount').textContent = `${questions.length} questions`;
  const container = $('quizQuestions'); container.replaceChildren();
  questions.forEach((item, index) => {
    const card = document.createElement('div'); card.className = 'quiz-question';
    const heading = document.createElement('h4'); heading.textContent = `${index + 1}. ${item.question}`; card.appendChild(heading);
    Object.entries(item.options).forEach(([key, value]) => {
      const label = document.createElement('label'); label.className = 'quiz-option';
      const radio = document.createElement('input'); radio.type = 'radio'; radio.name = `question-${index}`; radio.value = key;
      const text = document.createElement('span'); text.textContent = `${key}. ${value}`; label.append(radio, text); card.appendChild(label);
    });
    const explanation = document.createElement('p'); explanation.className = 'quiz-explanation hidden'; explanation.dataset.explanation = 'true';
    explanation.textContent = `Correct answer: ${item.answer}. ${item.explanation}`; card.appendChild(explanation); container.appendChild(card);
  });
}
$('checkQuiz').addEventListener('click', () => {
  if (!activeQuiz.length) return; let score = 0;
  activeQuiz.forEach((item, index) => {
    const selected = document.querySelector(`input[name="question-${index}"]:checked`);
    if (selected && selected.value === item.answer) score++;
    document.querySelectorAll('.quiz-question')[index].querySelector('[data-explanation="true"]').classList.remove('hidden');
  });
  $('quizScore').textContent = `You scored ${score} out of ${activeQuiz.length}. Keep practising!`;
});
$('newQuiz').addEventListener('click', () => $('quizButton').click());

// Mayura translation. Mandarin is deliberately not sent to this API; it is not in the published language list.
$('translateButton').addEventListener('click', async () => {
  const text = $('translateText').value.trim(); setMessage('translateMessage');
  setBusy($('translateButton'), true, 'Translating…');
  try {
    const data = await postJSON('/api/translate', {text, source: $('translateSource').value, target: $('translateTarget').value});
    $('translateResult').textContent = data.translated_text; $('translateResult').classList.remove('hidden');
    setMessage('translateMessage', 'Translated with Mayura.', 'success');
  } catch (error) { setMessage('translateMessage', error.message); }
  finally { setBusy($('translateButton'), false); }
});
$('translateSummary').addEventListener('click', () => {
  const target = $('language').value === 'Punjabi' ? 'pa-IN' : 'hi-IN';
  $('translateText').value = $('summaryText').textContent.slice(0, 950);
  $('translateSource').value = 'en-IN'; $('translateTarget').value = target;
  $('translateButton').click(); document.querySelector('#voice').scrollIntoView({behavior: 'smooth'});
});

// Bulbul text-to-speech for supported languages.
$('speakSummary').addEventListener('click', async () => {
  const text = $('summaryText').textContent.trim(); setMessage('voiceMessage');
  setBusy($('speakSummary'), true, 'Creating audio…');
  try {
    const data = await postJSON('/api/speak', {text: text.slice(0, 2400), language: languageSelect.value});
    const audio = $('summaryAudio'); audio.src = `data:${data.mime_type};base64,${data.audio_base64}`; audio.classList.remove('hidden'); await audio.play();
    setMessage('voiceMessage', 'Audio generated with Bulbul v4 Flash.', 'success');
  } catch (error) { setMessage('voiceMessage', error.message); }
  finally { setBusy($('speakSummary'), false); }
});

// Saaras v4 audio transcription: use an uploaded short recording (up to 30 sec).
$('audioQuestion').addEventListener('change', async (event) => {
  const file = event.target.files?.[0]; if (!file) return;
  const form = new FormData(); form.append('audio', file); setMessage('askMessage', 'Transcribing voice question with Saaras…');
  try {
    const response = await fetch('/api/transcribe', {method: 'POST', body: form});
    const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Speech transcription failed.');
    $('readerQuestion').value = data.transcript || '';
    setMessage('askMessage', `Voice question transcribed (${data.language_code || 'language detected'}). Click Ask BookBuddy.`, 'success');
  } catch (error) { setMessage('askMessage', error.message); }
  finally { event.target.value = ''; }
});

// World book discovery. Results are metadata from public catalogues; access links are provider-controlled.
const savedKey = 'bookbuddy-saved-books-v1';
function savedBooks() { try { return JSON.parse(localStorage.getItem(savedKey) || '[]'); } catch (_) { return []; } }
function updateSavedCount() { $('savedCount').textContent = `${savedBooks().length} saved`; }
function toggleSaved(book) {
  let list = savedBooks();
  if (list.some(item => item.id === book.id)) list = list.filter(item => item.id !== book.id); else list.push(book);
  localStorage.setItem(savedKey, JSON.stringify(list)); updateSavedCount();
}
function bookCard(book) {
  const card = document.createElement('article'); card.className = 'book-card';
  const coverWrap = document.createElement('div'); coverWrap.className = 'book-cover';
  if (book.cover) { const img = document.createElement('img'); img.src = book.cover; img.alt = `Cover of ${book.title}`; img.loading = 'lazy'; img.onerror = () => img.remove(); coverWrap.appendChild(img); }
  else { const fallback = document.createElement('div'); fallback.className = 'cover-fallback'; fallback.textContent = 'BOOK'; coverWrap.appendChild(fallback); }
  const info = document.createElement('div'); info.className = 'book-info';
  const title = document.createElement('h3'); title.textContent = book.title;
  const author = document.createElement('p'); author.className = 'book-author'; author.textContent = book.author || 'Author not listed';
  const meta = document.createElement('p'); meta.className = 'book-meta'; meta.textContent = [book.year, book.source].filter(Boolean).join(' · ');
  const access = document.createElement('span'); access.className = `access-pill ${book.is_free_or_borrowable ? 'free' : 'catalog'}`; access.textContent = book.access;
  const actions = document.createElement('div'); actions.className = 'book-actions';
  const open = document.createElement('a'); open.className = 'button button-soft'; open.href = book.format_url || book.url; open.target = '_blank'; open.rel = 'noopener noreferrer'; open.textContent = book.format_url ? 'Read / download' : 'Open source';
  const save = document.createElement('button'); save.className = 'button button-outline';
  const isSaved = savedBooks().some(item => item.id === book.id); save.textContent = isSaved ? 'Saved ✓' : '＋ Save'; save.addEventListener('click', () => { toggleSaved(book); save.textContent = savedBooks().some(item => item.id === book.id) ? 'Saved ✓' : '＋ Save'; });
  actions.append(open, save); info.append(title, author, meta, access, actions); card.append(coverWrap, info); return card;
}
async function searchBooks() {
  const q = $('bookSearch').value.trim() || 'popular books'; const lang = $('bookLanguage').value; const free = $('freeOnly').checked;
  const status = $('libraryStatus'); const results = $('bookResults');
  status.textContent = 'Searching catalogues…'; results.innerHTML = '<div class="library-placeholder"><span>⌕</span><strong>Looking for books…</strong><p>Checking Open Library and Project Gutenberg.</p></div>';
  try {
    const params = new URLSearchParams({q, language: lang, free: String(free)});
    const response = await fetch(`/api/library/search?${params.toString()}`); const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Book search failed.');
    results.replaceChildren();
    if (!data.results?.length) {
      const empty = document.createElement('div'); empty.className = 'library-placeholder'; empty.innerHTML = '<span>✧</span><strong>No matching titles found.</strong><p>Try a broader title, author or language filter.</p>'; results.appendChild(empty);
    } else data.results.forEach(book => results.appendChild(bookCard(book)));
    status.textContent = `${data.results.length} results · ${data.notice}`;
    updateSavedCount();
  } catch (error) { status.textContent = error.message; results.replaceChildren(); }
}
$('searchBooks').addEventListener('click', searchBooks);
$('bookSearch').addEventListener('keydown', event => { if (event.key === 'Enter') searchBooks(); });
$('bookLanguage').addEventListener('change', searchBooks);
$('freeOnly').addEventListener('change', searchBooks);
updateSavedCount();

// Personal reading tracker is local to the current browser/device.
const STORAGE_KEY = 'bookbuddy-reading-progress-v2';
const todayKey = new Date().toLocaleDateString('en-CA');
function readProgress() { try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}'); } catch (_) { return {}; } }
function saveProgress(data) { localStorage.setItem(STORAGE_KEY, JSON.stringify(data)); }
function updateProgressUI() {
  const data = readProgress(); const mins = data.daily?.[todayKey] || 0; const books = data.booksFinished || 0;
  $('minutesRead').innerHTML = `${mins} <small>min</small>`; $('booksFinished').textContent = books;
  $('goalProgress').textContent = Math.min(mins, 20); $('goalBar').style.width = `${Math.min(mins / 20, 1) * 100}%`;
}
$('logSession').addEventListener('click', () => { const data = readProgress(); data.daily = data.daily || {}; data.daily[todayKey] = (data.daily[todayKey] || 0) + 10; saveProgress(data); updateProgressUI(); showToast('Added 10 reading minutes. Nice work!'); });
$('finishBook').addEventListener('click', () => { const data = readProgress(); data.booksFinished = (data.booksFinished || 0) + 1; saveProgress(data); updateProgressUI(); showToast('Book marked as finished. Well done!'); });
updateProgressUI();

async function checkAPIStatus() {
  const pill = $('apiStatus');
  try { const response = await fetch('/api/health'); const data = await response.json();
    if (data.status === 'ok' && data.api_key_configured) { pill.className = 'api-pill connected'; pill.innerHTML = '<i></i> Sarvam connected'; }
    else { pill.className = 'api-pill disconnected'; pill.innerHTML = '<i></i> API key missing'; }
  } catch (_) { pill.className = 'api-pill disconnected'; pill.innerHTML = '<i></i> Server unavailable'; }
}
checkAPIStatus();
