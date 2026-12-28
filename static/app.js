const $ = (id) => document.getElementById(id);
const chapterText = $('chapterText');
const chapterTitle = $('chapterTitle');
const languageSelect = $('language');
const toast = $('toast');
let activeQuiz = [];
let quizSubmitted = false;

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

// Token Factory: select a Sarvam-hosted OpenAI-compatible model for a reading task.
$('factoryRun').addEventListener('click', async () => {
  const button = $('factoryRun');
  const prompt = $('factoryPrompt').value.trim();
  if (!prompt) { setMessage('factoryMessage', 'Write a task or question first.'); return; }
  setMessage('factoryMessage'); $('factoryResult').classList.add('hidden'); setBusy(button, true, 'Running model…');
  try {
    const data = await postJSON('/api/token-factory/chat', {...chapterPayload(), prompt, model: $('factoryModel').value});
    $('factoryAnswer').textContent = data.answer;
    $('factoryResult').classList.remove('hidden');
    const usage = data.usage?.total_tokens ? ` · ${data.usage.total_tokens} tokens` : '';
    setMessage('factoryMessage', `Completed with ${data.model}${usage}.`, 'success');
  } catch (error) { setMessage('factoryMessage', error.message); }
  finally { setBusy(button, false); }
});

// Prism returns typed answers and probabilities rather than generated prose.
$('prismRun').addEventListener('click', async () => {
  const button = $('prismRun'); setMessage('prismMessage'); $('prismResult').classList.add('hidden');
  setBusy(button, true, 'Evaluating passage…');
  try {
    const data = await postJSON('/api/prism/evaluate', chapterPayload());
    const answers = data.answers || {};
    const pct = value => `${(Number(value || 0) * 100).toFixed(1)}%`;
    const difficulty = answers.difficulty || {};
    const topic = answers.topic || {};
    const learning = answers.has_learning_value || {};
    const topicNames = {fiction:'Fiction', personal_growth:'Personal growth', science_technology:'Science & technology', history_society:'History & society', education:'Education', other:'Other / mixed'};
    const lines = [
      `Reading difficulty: ${difficulty.legend?.[String(Math.round(Number(difficulty.score || 0)))] || 'Not available'} (score ${Number(difficulty.score || 0).toFixed(2)}/4)`,
      `Main topic: ${topicNames[topic.choice] || topic.choice || 'Not available'} (${pct(topic.probabilities?.[topic.choice])} probability)`,
      `Contains a clear learning point: ${Number(learning.noul || 0) >= 0.5 ? 'Likely yes' : 'Likely no'} (${pct(learning.noul)} probability)`
    ];
    $('prismAnswer').textContent = lines.join('\n');
    $('prismResult').classList.remove('hidden');
    setMessage('prismMessage', 'Prism evaluation completed. Probabilities are estimates, not guarantees.', 'success');
  } catch (error) { setMessage('prismMessage', error.message); }
  finally { setBusy(button, false); }
});

// Cowork handoff: create a portable, grounded brief to paste into Sarvam Cowork.
$('coworkPrepare').addEventListener('click', () => {
  const payload = chapterPayload();
  if (payload.chapter_text.length < 40) { setMessage('coworkMessage', 'Add your reading material in the Reading Desk first.'); return; }
  const goal = $('coworkGoal').value.trim() || 'Create a useful study pack from the supplied chapter.';
  const brief = `BOOKBUDDY AI — COWORK TASK BRIEF\n\nTASK\n${goal}\n\nPROJECT CONTEXT\nBook title/chapter: ${payload.title}\nPreferred response language: ${payload.language}\n\nSOURCE MATERIAL\nUse only the chapter text below as the factual source. Do not invent quotations, events, characters or facts. Clearly label any inference and identify information missing from the source.\n\n${payload.chapter_text.slice(0, 24000)}\n\nQUALITY CHECK\nBefore finishing, verify that every factual claim is supported by the supplied source. Organise the result with clear headings and make it useful to a student.`;
  $('coworkBrief').value = brief;
  $('coworkBrief').classList.remove('hidden');
  $('coworkCopy').disabled = false;
  setMessage('coworkMessage', 'Task brief prepared. Copy it into your Sarvam Cowork chat.', 'success');
});
$('coworkCopy').addEventListener('click', async () => {
  try { await navigator.clipboard.writeText($('coworkBrief').value); setMessage('coworkMessage', 'Task brief copied. Paste it into Sarvam Cowork.', 'success'); }
  catch (_) { $('coworkBrief').focus(); $('coworkBrief').select(); setMessage('coworkMessage', 'Select and copy the task brief manually.'); }
});

// Content Studio Instant Voice Cloning (beta). Consent is required before upload.
$('cloneCreate').addEventListener('click', async () => {
  const file = $('cloneReferenceFile').files?.[0];
  if (!file) { setMessage('cloneMessage', 'Choose a short reference audio recording.'); return; }
  if (!$('cloneConsent').checked) { setMessage('cloneMessage', 'Confirm voice ownership or explicit permission before continuing.'); return; }
  const form = new FormData();
  form.append('file', file); form.append('name', $('cloneName').value.trim());
  form.append('language', $('cloneReferenceLanguage').value); form.append('consent', 'true');
  const button = $('cloneCreate'); setMessage('cloneMessage'); setBusy(button, true, 'Creating voice…');
  try {
    const response = await fetch('/api/voice-clone/create', {method:'POST', body:form});
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || `Request failed (${response.status}).`);
    $('cloneVoiceId').value = data.voice_id;
    setMessage('cloneMessage', `Voice created: ${data.voice_id}`, 'success');
  } catch (error) { setMessage('cloneMessage', error.message); }
  finally { setBusy(button, false); }
});
$('cloneSpeak').addEventListener('click', async () => {
  const button = $('cloneSpeak'); setMessage('cloneSpeakMessage'); $('cloneAudio').classList.add('hidden');
  setBusy(button, true, 'Generating narration…');
  try {
    const data = await postJSON('/api/voice-clone/speak', {voice_id:$('cloneVoiceId').value.trim(), text:$('cloneText').value.trim(), language_code:$('cloneOutputLanguage').value});
    $('cloneAudio').src = `data:${data.mime_type || 'audio/wav'};base64,${data.audio}`;
    $('cloneAudio').classList.remove('hidden');
    setMessage('cloneSpeakMessage', 'Your cloned narration is ready. Press play to listen.', 'success');
  } catch (error) { setMessage('cloneSpeakMessage', error.message); }
  finally { setBusy(button, false); }
});

// Chapter upload: ordinary text PDFs/TXT use local extraction. Scanned PDFs use Sarvam Vision below.
chapterText.addEventListener('input', () => $('charCount').textContent = `${chapterText.value.length.toLocaleString()} characters`);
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
  } catch (error) { $('uploadHint').textContent = 'Text PDF or TXT · up to 100 MB'; setMessage('chapterMessage', error.message); }
  finally { event.target.value = ''; }
});
function setChapter(text, title) {
  chapterText.value = text; chapterTitle.value = title;
  $('charCount').textContent = `${text.length.toLocaleString()} characters`;
}

$('parseScanned').addEventListener('click', async () => {
  const file = $('scanFile').files?.[0];
  if (!file) { setMessage('chapterMessage', 'Choose a scanned PDF first.'); return; }
  const form = new FormData(); form.append('file', file);
  const lang = {'English':'en-IN','Hindi':'hi-IN','Punjabi':'pa-IN','Bengali':'bn-IN','Gujarati':'gu-IN','Kannada':'kn-IN','Malayalam':'ml-IN','Marathi':'mr-IN','Odia':'od-IN','Tamil':'ta-IN','Telugu':'te-IN'}[languageSelect.value] || 'en-IN';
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
    $('quizResult').classList.remove('hidden'); $('quizScore').textContent = ''; $('quizReport').classList.add('hidden'); quizSubmitted = false;
  } catch (error) { setMessage('quizMessage', error.message); }
  finally { setBusy(button, false); }
});
function updateQuizProgress() {
  const total = activeQuiz.length;
  const answered = document.querySelectorAll('#quizQuestions input[type=radio]:checked').length;
  const percent = total ? Math.round(answered / total * 100) : 0;
  $('quizProgressLabel').textContent = `${answered} of ${total} answered`;
  $('quizProgressPercent').textContent = `${percent}%`;
  $('quizProgressBar').style.width = `${percent}%`;
  $('checkQuiz').disabled = answered === 0 || quizSubmitted;
  $('checkQuiz').textContent = answered === total ? 'Submit my answers ✓' : `Submit answers (${answered}/${total})`;
}
function renderQuiz(questions) {
  $('quizCount').textContent = `${questions.length} questions · choose one answer for each`;
  const container = $('quizQuestions'); container.replaceChildren();
  questions.forEach((item, index) => {
    const card = document.createElement('div'); card.className = 'quiz-question';
    const top = document.createElement('div'); top.className = 'quiz-question-top';
    const number = document.createElement('span'); number.className = 'quiz-number'; number.textContent = `QUESTION ${String(index + 1).padStart(2, '0')}`;
    const points = document.createElement('span'); points.className = 'quiz-points'; points.textContent = '1 point'; top.append(number, points); card.appendChild(top);
    const heading = document.createElement('h4'); heading.textContent = item.question; card.appendChild(heading);
    const options = document.createElement('div'); options.className = 'quiz-options-grid';
    Object.entries(item.options).forEach(([key, value]) => {
      const label = document.createElement('label'); label.className = 'quiz-option';
      const radio = document.createElement('input'); radio.type = 'radio'; radio.name = `question-${index}`; radio.value = key;
      radio.addEventListener('change', updateQuizProgress);
      const letter = document.createElement('b'); letter.className = 'quiz-option-letter'; letter.textContent = key;
      const text = document.createElement('span'); text.textContent = value; label.append(radio, letter, text); options.appendChild(label);
    });
    card.appendChild(options);
    const explanation = document.createElement('p'); explanation.className = 'quiz-explanation hidden'; explanation.dataset.explanation = 'true';
    explanation.textContent = `Correct answer: ${item.answer}. ${item.explanation}`; card.appendChild(explanation); container.appendChild(card);
  });
  updateQuizProgress();
}
$('checkQuiz').addEventListener('click', () => {
  if (!activeQuiz.length || quizSubmitted) return;
  let score = 0; const review = [];
  activeQuiz.forEach((item, index) => {
    const selected = document.querySelector(`input[name="question-${index}"]:checked`);
    const chosen = selected ? selected.value : '';
    const correct = chosen === item.answer;
    if (correct) score++;
    document.querySelectorAll('.quiz-question')[index].querySelector('[data-explanation="true"]').classList.remove('hidden');
    review.push({question:item.question, chosen, answer:item.answer, answerText:item.options[item.answer], explanation:item.explanation, correct});
    document.querySelectorAll(`input[name="question-${index}"]`).forEach(input => { input.disabled = true; });
  });
  quizSubmitted = true;
  updateQuizProgress();
  const percent = Math.round(score / activeQuiz.length * 100);
  const grade = percent >= 90 ? 'A+' : percent >= 80 ? 'A' : percent >= 70 ? 'B' : percent >= 60 ? 'C' : percent >= 40 ? 'D' : 'E';
  $('reportGrade').textContent = grade; $('reportPercent').textContent = `${percent}%`;
  $('reportCorrect').textContent = `${score}/${activeQuiz.length}`; $('reportAccuracy').textContent = `${percent}%`;
  $('reportDate').textContent = `${new Date().toLocaleDateString(undefined,{day:'numeric',month:'short',year:'numeric'})} · ${$('difficulty').value} level`;
  $('reportProgressBar').style.width = `${percent}%`;
  $('reportFeedback').textContent = percent >= 80 ? 'Excellent understanding. You have a strong grasp of this chapter.' : percent >= 60 ? 'Good effort. Review the explanations below to strengthen your understanding.' : 'Keep practising. Revisit the chapter and use the explanations below to improve your recall.';
  const reviewBox = $('reportReview'); reviewBox.replaceChildren();
  review.forEach((item, index) => {
    const row = document.createElement('div'); row.className = 'review-item';
    const mark = document.createElement('div'); mark.className = `review-mark ${item.correct?'correct':'incorrect'}`; mark.textContent = item.correct ? '✓' : '×';
    const copy = document.createElement('div'); copy.className = 'review-copy';
    const question = document.createElement('strong'); question.textContent = `${index+1}. ${item.question}`;
    const detail = document.createElement('span'); detail.textContent = item.correct ? `Your answer: ${item.chosen}. ${item.answerText}. ${item.explanation}` : `Your answer: ${item.chosen || 'Not answered'}. Correct: ${item.answer}. ${item.answerText}. ${item.explanation}`;
    const status = document.createElement('div'); status.className = `review-status ${item.correct?'':'wrong'}`; status.textContent = item.correct ? 'CORRECT' : 'REVIEW';
    copy.append(question, detail); row.append(mark, copy, status); reviewBox.appendChild(row);
  });
  $('quizReport').classList.remove('hidden'); $('quizReport').scrollIntoView({behavior:'smooth',block:'nearest'});
  const history = readQuizHistory(); history.push({date:new Date().toISOString(),score,total:activeQuiz.length,percent}); saveQuizHistory(history.slice(-30)); updateProgressUI();
  $('quizScore').textContent = `You scored ${score} out of ${activeQuiz.length}.`;
});
$('newQuiz').addEventListener('click', () => $('quizButton').click());

// Mayura accepts up to 1,000 characters per request. Split at sentence/word boundaries
// in the browser, then translate sequentially so long passages aren't cut off by server timeouts.
function splitTranslationInput(value, limit = 900) {
  const parts = []; let remaining = value.trim();
  while (remaining.length > limit) {
    const windowText = remaining.slice(0, limit);
    let cut = Math.max(windowText.lastIndexOf('\n\n'), windowText.lastIndexOf('. '), windowText.lastIndexOf('! '), windowText.lastIndexOf('? '), windowText.lastIndexOf('। '));
    if (cut < limit * 0.45) cut = windowText.lastIndexOf(' ');
    if (cut < 1) cut = limit;
    else if ('.!?।'.includes(windowText[cut])) cut += 1;
    const part = remaining.slice(0, cut).trim();
    if (part) parts.push(part);
    remaining = remaining.slice(cut).trimStart();
  }
  if (remaining) parts.push(remaining);
  return parts;
}
$('translateText').addEventListener('input', () => {
  $('translateCharCount').textContent = `${$('translateText').value.length.toLocaleString()} characters`;
});
$('translateButton').addEventListener('click', async () => {
  const text = $('translateText').value.trim(); setMessage('translateMessage');
  $('translateResult').classList.add('hidden'); $('translateResult').textContent = '';
  if (!text) { setMessage('translateMessage', 'Paste some text before translating.'); return; }
  if ($('translateSource').value === $('translateTarget').value) { setMessage('translateMessage', 'Choose two different languages.'); return; }
  const source = $('translateSource').value, target = $('translateTarget').value;
  const mayuraCodes = new Set(['en-IN','hi-IN','bn-IN','gu-IN','kn-IN','ml-IN','mr-IN','od-IN','pa-IN','ta-IN','te-IN']);
  const chunkLimit = mayuraCodes.has(source) && mayuraCodes.has(target) ? 900 : 1800;
  const chunks = splitTranslationInput(text, chunkLimit);
  const translated = [];
  setBusy($('translateButton'), true, 'Translating…');
  $('translateResult').classList.remove('hidden');
  try {
    for (let index = 0; index < chunks.length; index++) {
      setMessage('translateMessage', `Translating section ${index + 1} of ${chunks.length} · ${Math.round((index / chunks.length) * 100)}% complete. Keep this page open.`, 'success');
      const data = await postJSON('/api/translate', {text: chunks[index], source, target});
      translated.push(data.translated_text || '');
      $('translateResult').textContent = translated.join('\n\n');
    }
    setMessage('translateMessage', `Translation complete · ${text.length.toLocaleString()} characters translated across ${chunks.length} section(s).`, 'success');
  } catch (error) {
    setMessage('translateMessage', `${error.message} ${translated.length} of ${chunks.length} sections were completed; the partial translation remains visible.`);
  } finally { setBusy($('translateButton'), false); }
});
$('translateSummary').addEventListener('click', () => {
  const target = $('language').value === 'Punjabi' ? 'pa-IN' : 'hi-IN';
  $('translateText').value = $('summaryText').textContent;
  $('translateSource').value = 'en-IN'; $('translateTarget').value = target; $('translateCharCount').textContent = `${$('translateText').value.length.toLocaleString()} characters`;
  $('translateButton').click(); document.querySelector('#voice').scrollIntoView({behavior: 'smooth'});
});

// Bulbul text-to-speech for supported languages.
$('speakSummary').addEventListener('click', async () => {
  const text = $('summaryText').textContent.trim(); setMessage('voiceMessage');
  setBusy($('speakSummary'), true, 'Creating audio…');
  try {
    const data = await postJSON('/api/speak', {text: text.slice(0, 2500), language: languageSelect.value});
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



$('dictateAudio').addEventListener('change', async (event) => {
  const file = event.target.files?.[0]; if (!file) return;
  $('dictateFileName').textContent = `${file.name} · ${(file.size / 1024 / 1024).toFixed(2)} MB`;
  if (!file.size) { setMessage('dictateMessage', 'This file is empty. Please choose a recording that contains audio.'); event.target.value=''; return; }
  if (file.size >= 95 * 1024 * 1024) { setMessage('dictateMessage', 'Choose a recording smaller than 95 MB.'); event.target.value=''; return; }
  const form = new FormData(); form.append('audio', file, file.name);
  if ($('dictateLanguage').value) form.append('language', $('dictateLanguage').value);
  const label = $('dictateDropzone').querySelector('.upload-button');
  label.textContent = 'Uploading recording…'; label.classList.add('is-busy');
  $('dictateResult').classList.add('hidden'); $('dictateTranslationResult').classList.add('hidden');
  setMessage('dictateMessage', 'Uploading your recording to Sarvam Dictate Jobs. A job is billed when submitted; do not submit the same file again while it is processing.');
  try {
    const createResponse = await fetch('/api/dictate', {method:'POST', body:form});
    const created = await createResponse.json().catch(() => ({}));
    if (!createResponse.ok) throw new Error(created.error || `Dictate upload failed (${createResponse.status}).`);
    const jobId = created.job_id;
    if (!jobId) throw new Error('Sarvam did not return a job ID. Check your Sarvam dashboard before retrying.');
    let result = null;
    for (let attempt = 0; attempt < 360; attempt++) {
      await new Promise(resolve => setTimeout(resolve, 5000));
      setMessage('dictateMessage', `Sarvam is transcribing your recording… ${Math.min(attempt + 1, 360) * 5} seconds elapsed. Please keep this page open.`);
      const statusResponse = await fetch(`/api/dictate/${encodeURIComponent(jobId)}`);
      const status = await statusResponse.json().catch(() => ({}));
      if (!statusResponse.ok) throw new Error(status.error || `Could not read Dictate job (${statusResponse.status}).`);
      if (status.job_state === 'Completed') { result = status; break; }
      if (status.job_state === 'Failed') throw new Error(status.error || 'Sarvam could not transcribe this recording.');
    }
    if (!result) throw new Error('This transcription is taking longer than expected. Your job may still be processing; do not upload it again.');
    const polished = result.text || result.transcript || '';
    if (!polished.trim()) throw new Error('No speech was detected. Try a clearer recording.');
    $('dictateResult').textContent = `Original transcript (${result.language_code || 'language detected'}):\n\n${polished}`;
    $('dictateResult').classList.remove('hidden'); $('readerQuestion').value = polished;

    const target = $('dictateTranslateTarget').value;
    if (target) {
      let source = result.language_code || $('dictateLanguage').value;
      if (source === 'or-IN') source = 'od-IN';
      if (!source) {
        setMessage('dictateMessage', 'Transcript is ready, but Sarvam did not identify the spoken language. Choose the source language in the voice-note language list to translate it.', 'success');
      } else if (source === target) {
        setMessage('dictateMessage', 'Transcript is ready. The selected translation language matches the recording language, so no translation was needed.', 'success');
      } else {
        const mayuraCodes = new Set(['en-IN','hi-IN','bn-IN','gu-IN','kn-IN','ml-IN','mr-IN','od-IN','pa-IN','ta-IN','te-IN']);
        const chunkLimit = mayuraCodes.has(source) && mayuraCodes.has(target) ? 900 : 1800;
        const chunks = splitTranslationInput(polished, chunkLimit); const translated = [];
        for (let index = 0; index < chunks.length; index++) {
          setMessage('dictateMessage', `Transcription complete. Translating section ${index + 1} of ${chunks.length}…`);
          const data = await postJSON('/api/translate', {text: chunks[index], source, target});
          translated.push(data.translated_text || '');
          $('dictateTranslationResult').textContent = `Translation (${target}):\n\n${translated.join('\n\n')}`;
          $('dictateTranslationResult').classList.remove('hidden');
        }
        $('readerQuestion').value = translated.join('\n\n');
        setMessage('dictateMessage', `Transcription and translation complete. Audio duration: ${result.audio_duration_s ? Math.ceil(result.audio_duration_s) + ' seconds' : 'reported by Sarvam'}. Translation uses additional API credits.`, 'success');
      }
    } else {
      setMessage('dictateMessage', `Your transcript is ready and has been added to Ask BookBuddy. Audio duration: ${result.audio_duration_s ? Math.ceil(result.audio_duration_s) + ' seconds' : 'reported by Sarvam'}.`, 'success');
    }
  } catch (error) { setMessage('dictateMessage', error.message); }
  finally { event.target.value = ''; label.textContent = 'Choose audio or video'; label.classList.remove('is-busy'); }
});
const dictateDropzone = $('dictateDropzone');
['dragenter','dragover'].forEach(type => dictateDropzone.addEventListener(type, event => { event.preventDefault(); dictateDropzone.classList.add('drag-over'); }));
['dragleave','drop'].forEach(type => dictateDropzone.addEventListener(type, event => { event.preventDefault(); dictateDropzone.classList.remove('drag-over'); }));
dictateDropzone.addEventListener('drop', event => { const file = event.dataTransfer.files?.[0]; if (!file) return; const transfer = new DataTransfer(); transfer.items.add(file); $('dictateAudio').files = transfer.files; $('dictateAudio').dispatchEvent(new Event('change', {bubbles:true})); });

// Full-document translation: asynchronous provider job, then per-language export.
$('docTranslateButton').addEventListener('click', async () => {
  const file = $('docTranslateFile').files?.[0];
  const targets = [...$('docTargets').selectedOptions].map(o => o.value);
  if (!file) { setMessage('docTranslateMessage','Choose a document first.'); return; }
  if (!targets.length || targets.length > 12) { setMessage('docTranslateMessage','Select between 1 and 12 target languages.'); return; }
  const form = new FormData(); form.append('file',file); form.append('source',$('docSource').value); form.append('targets',targets.join(','));
  setBusy($('docTranslateButton'),true,'Uploading document…');
  $('docTranslateDownloads').replaceChildren();
  try {
    const response = await fetch('/api/document-translation',{method:'POST',body:form});
    const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Document translation could not start.');
    setMessage('docTranslateMessage',`Job ${data.job_id} started. Checking progress…`,'success');
    const exported = new Set();
    for (let attempt=0; attempt<80; attempt++) {
      await new Promise(resolve=>setTimeout(resolve,12000));
      const r = await fetch(`/api/document-translation/${encodeURIComponent(data.job_id)}`);
      const status = await r.json(); if (!r.ok) throw new Error(status.error || 'Could not read translation status.');
      const done = (status.translations || []).filter(t=>t.state==='Completed' && t.target_language_code);
      for (const item of done) {
        const lang=item.target_language_code;
        if (!exported.has(lang)) {
          exported.add(lang);
          await postJSON(`/api/document-translation/${encodeURIComponent(data.job_id)}/export`,{language:lang});
        }
      }
      setMessage('docTranslateMessage',`Translation ${status.progress || 0}% · ${done.length}/${targets.length} language(s) ready…`,'success');
      if (['Completed','PartiallyCompleted','Failed'].includes(status.job_state)) break;
    }
    for (let attempt=0; attempt<30; attempt++) {
      const langs=[...exported];
      if (!langs.length) break;
      const r=await fetch(`/api/document-translation/${encodeURIComponent(data.job_id)}/exports?${langs.map(x=>'lang='+encodeURIComponent(x)).join('&')}`);
      const result=await r.json(); if (!r.ok) throw new Error(result.error || 'Could not fetch translated files.');
      $('docTranslateDownloads').replaceChildren();
      (result.exports || []).forEach(item=>{
        const link=document.createElement('a'); link.href=item.download_url; link.textContent=`Download ${item.filename || item.language}`; link.target='_blank'; link.rel='noopener';
        link.className='text-button'; $('docTranslateDownloads').appendChild(link);
      });
      if ((result.exports || []).length >= exported.size) break;
      await new Promise(resolve=>setTimeout(resolve,8000));
    }
    setMessage('docTranslateMessage','Document translation finished. Download each completed language below.','success');
  } catch(error) { setMessage('docTranslateMessage',error.message); }
  finally { setBusy($('docTranslateButton'),false); }
});

// Sarvam Dubbing: create, upload and start; poll job and expose completed export links.
$('dubButton').addEventListener('click', async () => {
  const file=$('dubFile').files?.[0];
  const targets=[...$('dubTargets').selectedOptions].map(o=>o.value);
  if(!file){setMessage('dubMessage','Choose an audio or video file first.');return;}
  if(!targets.length || targets.length>12){setMessage('dubMessage','Select between 1 and 12 target languages.');return;}
  if(!$('dubRights').checked){setMessage('dubMessage','Please confirm speaker permission before starting.');return;}
  const form=new FormData();form.append('file',file);form.append('source',$('dubSource').value);form.append('targets',targets.join(','));
  setBusy($('dubButton'),true,'Uploading media…');$('dubDownloads').classList.remove('hidden');$('dubDownloads').textContent='';
  try{
    const response=await fetch('/api/dubbing',{method:'POST',body:form});const data=await response.json();
    if(!response.ok)throw new Error(data.error || 'Dubbing job could not start.');
    setMessage('dubMessage',`Dubbing job ${data.job_id} started. This may take several minutes.`,'success');
    for(let i=0;i<80;i++){
      await new Promise(resolve=>setTimeout(resolve,12000));
      const r=await fetch(`/api/dubbing/${encodeURIComponent(data.job_id)}`);const status=await r.json();
      if(!r.ok)throw new Error(status.error || 'Could not check dubbing status.');
      const exports=status.exports || [];
      $('dubDownloads').replaceChildren();
      exports.filter(item=>item.status==='completed' && item.download_url).forEach(item=>{
        const link=document.createElement('a');link.href=item.download_url;link.target='_blank';link.rel='noopener';
        link.className='text-button';link.textContent=`Download ${item.target_language} · ${item.export_type}`;
        $('dubDownloads').appendChild(link);
      });
      const state=String(status.progress?.status || '').toLowerCase();
      if(state==='failed') throw new Error(status.progress?.error_message || 'Dubbing job failed. Check Sarvam Content Studio.');
      if(state==='completed' && exports.length && exports.every(item=>['completed','failed'].includes(item.status))) break;
    }
    setMessage('dubMessage','Dubbing processing finished. Open each completed export link below to download it.','success');
  }catch(error){setMessage('dubMessage',error.message);}
  finally{setBusy($('dubButton'),false);}
});
// In-site reader for provider-supplied HTML/text editions (currently Project Gutenberg).
let currentReaderUrl = '';
function openBookReader(book) {
  currentReaderUrl = book.format_url || book.url;
  $('readerTitle').textContent = book.title || 'Now reading';
  $('readerFrame').src = currentReaderUrl;
  $('readerOpenSource').onclick = () => window.open(currentReaderUrl, '_blank', 'noopener,noreferrer');
  $('readerModal').classList.remove('hidden');
  document.body.classList.add('reader-open');
}
function closeBookReader() {
  $('readerModal').classList.add('hidden'); $('readerFrame').src = 'about:blank';
  document.body.classList.remove('reader-open');
}
$('readerClose').addEventListener('click', closeBookReader);
$('readerModal').addEventListener('click', event => { if (event.target === $('readerModal')) closeBookReader(); });
document.addEventListener('keydown', event => { if (event.key === 'Escape' && !$('readerModal').classList.contains('hidden')) closeBookReader(); });
$('readerLog').addEventListener('click', () => { $('logSession').click(); showToast('Reading session added to your progress.'); });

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
  const open = document.createElement('button'); open.className = 'button button-soft'; open.type = 'button';
  open.textContent = book.format_url ? 'Read in BookBuddy' : (book.is_free_or_borrowable ? 'Open reading source' : 'View catalogue');
  open.addEventListener('click', () => {
    if (book.format_url && /^https:\/\//i.test(book.format_url)) openBookReader(book);
    else window.open(book.url, '_blank', 'noopener,noreferrer');
  });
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
const QUIZ_HISTORY_KEY = 'bookbuddy-quiz-history-v1';
function readQuizHistory() { try { return JSON.parse(localStorage.getItem(QUIZ_HISTORY_KEY) || '[]'); } catch (_) { return []; } }
function saveQuizHistory(items) { localStorage.setItem(QUIZ_HISTORY_KEY, JSON.stringify(items)); }
function dateKey(date) { const d = new Date(date); return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`; }
function updateProgressUI() {
  const data = readProgress(); const mins = data.daily?.[todayKey] || 0; const books = data.booksFinished || 0;
  $('minutesRead').innerHTML = `${mins} <small>min</small>`; $('booksFinished').textContent = books;
  $('goalProgress').textContent = Math.min(mins, 20); $('goalBar').style.width = `${Math.min(mins / 20, 1) * 100}%`;
  const days = Array.from({length:7},(_,i)=>{const d=new Date();d.setHours(0,0,0,0);d.setDate(d.getDate()-(6-i));return d;});
  const weekTotal = days.reduce((sum,d)=>sum+(data.daily?.[dateKey(d)]||0),0); $('weekMinutes').innerHTML = `${weekTotal} <small>min</small>`;
  let streak=0; const cursor=new Date(); cursor.setHours(0,0,0,0);
  if (!(data.daily?.[dateKey(cursor)]>0)) cursor.setDate(cursor.getDate()-1);
  while(data.daily?.[dateKey(cursor)]>0 && streak<366){streak++;cursor.setDate(cursor.getDate()-1);}
  $('readingStreak').innerHTML = `${streak} <small>days</small>`;
  const history=readQuizHistory(); $('quizAverage').textContent = history.length ? `${Math.round(history.reduce((sum,q)=>sum+q.percent,0)/history.length)}%` : '—';
  const chart=$('weeklyChart'); if(chart){chart.replaceChildren(); const max=Math.max(20,...days.map(d=>data.daily?.[dateKey(d)]||0)); days.forEach(d=>{const value=data.daily?.[dateKey(d)]||0;const item=document.createElement('div');item.className=`week-day ${dateKey(d)===todayKey?'today':''}`;const output=document.createElement('output');output.textContent=value;const track=document.createElement('div');track.className='week-bar-track';const bar=document.createElement('div');bar.className='week-bar';bar.style.height=`${Math.max(value?4:0,value/max*100)}%`;track.appendChild(bar);const label=document.createElement('label');label.textContent=d.toLocaleDateString(undefined,{weekday:'short'});item.append(output,track,label);chart.appendChild(item);});}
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
