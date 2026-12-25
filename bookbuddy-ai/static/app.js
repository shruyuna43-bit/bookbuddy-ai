const summarizeForm = document.getElementById('summarize-form');
const summarizeButton = document.getElementById('summarize-button');
const bookText = document.getElementById('book-text');
const fileInput = document.getElementById('book-file');
const charCount = document.getElementById('char-count');
const resultPanel = document.getElementById('result-panel');
const summaryOutput = document.getElementById('summary-output');
const resultTitle = document.getElementById('result-title');
const connectionState = document.getElementById('connection-state');
const connectionHelp = document.getElementById('connection-help');
const testConnectionButton = document.getElementById('test-connection');

bookText.addEventListener('input', () => {
  charCount.textContent = `${bookText.value.length.toLocaleString()} / 18,000`;
});

fileInput.addEventListener('change', () => {
  const file = fileInput.files[0];
  document.getElementById('file-name').textContent = file
    ? `${file.name} · ${(file.size / (1024 * 1024)).toFixed(2)} MB`
    : 'Text-based PDF or .txt · Maximum 10 MB';
});

function setConnectionState(message, isError = false) {
  connectionState.classList.toggle('error', isError);
  connectionState.innerHTML = `<i></i><span>${message}</span>`;
}

testConnectionButton.addEventListener('click', async () => {
  testConnectionButton.disabled = true;
  testConnectionButton.textContent = 'Testing connection…';
  setConnectionState('Contacting Sarvam-105B…');
  connectionHelp.textContent = 'The backend is making a real API request.';
  try {
    const response = await fetch('/api/test-sarvam', { method: 'POST' });
    const data = await response.json();
    if (!response.ok || !data.ok) throw new Error(data.error || 'Connection test failed.');
    setConnectionState('Connected successfully');
    connectionHelp.textContent = data.message || 'Sarvam-105B replied. Your backend is ready.';
  } catch (error) {
    setConnectionState('Connection not ready', true);
    connectionHelp.textContent = error.message || 'Could not reach the backend.';
  } finally {
    testConnectionButton.disabled = false;
    testConnectionButton.innerHTML = 'Test API connection <span>→</span>';
  }
});

summarizeForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const formData = new FormData(summarizeForm);
  if (!bookText.value.trim() && !fileInput.files.length) {
    alert('Paste your chapter text or choose a TXT/PDF file first.');
    return;
  }

  summarizeButton.disabled = true;
  summarizeButton.innerHTML = '<span class="loading-dots">✦</span> Creating your notes…';
  resultPanel.hidden = false;
  resultTitle.textContent = 'Working on your summary…';
  summaryOutput.textContent = 'BookBuddy is reading the text you provided and preparing clear notes.';

  try {
    const response = await fetch('/api/summarize', { method: 'POST', body: formData });
    const data = await response.json();
    if (!response.ok || !data.ok) throw new Error(data.error || 'Summary could not be created.');
    resultTitle.textContent = data.title || 'Chapter summary';
    summaryOutput.textContent = data.summary;
    resultPanel.scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (error) {
    resultTitle.textContent = 'Let’s try that again';
    summaryOutput.textContent = error.message || 'Something went wrong. Check the backend terminal.';
  } finally {
    summarizeButton.disabled = false;
    summarizeButton.innerHTML = '<span>✦</span> Create my summary <b>→</b>';
  }
});

document.getElementById('copy-button').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(`${resultTitle.textContent}\n\n${summaryOutput.textContent}`);
    document.getElementById('copy-button').textContent = 'Copied!';
    setTimeout(() => { document.getElementById('copy-button').textContent = 'Copy notes'; }, 1600);
  } catch {
    document.getElementById('copy-button').textContent = 'Select and copy';
  }
});
