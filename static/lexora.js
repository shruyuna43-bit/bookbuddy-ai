const root = document.getElementById('lexoraAgent');
if (root) {
  const startButton = document.getElementById('lexoraStart');
  const muteButton = document.getElementById('lexoraMute');
  const stopButton = document.getElementById('lexoraStop');
  const status = document.getElementById('lexoraStatus');
  const transcript = document.getElementById('lexoraTranscript');
  let agent = null;
  let muted = false;

  const setStatus = (message) => { status.textContent = message; };
  const addTranscript = (role, content) => {
    const line = document.createElement('p');
    line.className = `lexora-line ${role === 'user' ? 'lexora-user' : 'lexora-bot'}`;
    const who = document.createElement('strong');
    who.textContent = role === 'user' ? 'You: ' : 'Lexora: ';
    line.append(who, document.createTextNode(content || ''));
    transcript.appendChild(line);
    transcript.scrollTop = transcript.scrollHeight;
  };

  if (root.dataset.ready !== 'true') {
    startButton.disabled = true;
    startButton.title = 'Add SARVAM_VOICE_AGENT_API_KEY to the server environment first.';
  }

  startButton.addEventListener('click', async () => {
    startButton.disabled = true;
    setStatus('Connecting to Lexora AI… Please allow microphone access.');
    try {
      const sdk = await import('https://esm.sh/@sarvam/voice-agents-sdk@0.0.42/browser');
      const audioInterface = new sdk.BrowserAudioInterface(16000);
      agent = new sdk.ConversationAgent({
        apiKey: '',
        baseUrl: '/api/sarvam/',
        config: {
          org_id: '01a2a20e-ba6e-7e98-bf5b-aef756e7d378',
          workspace_id: '01a2a20e-ba72-7a99-bb46-b85b70f2736e',
          app_id: root.dataset.agentId,
          user_identifier: `bookbuddy-${crypto.randomUUID()}`,
          user_identifier_type: 'custom',
          interaction_type: sdk.InteractionType.CALL,
          input_sample_rate: 16000,
          output_sample_rate: 16000,
        },
        audioInterface,
        stateCallback: (state) => setStatus(`Lexora status: ${String(state).toLowerCase()}`),
        transcriptCallback: async (message) => {
          const role = String(message.role).toLowerCase().includes('user') ? 'user' : 'bot';
          addTranscript(role, message.content);
        },
        endCallback: async () => {
          agent = null;
          startButton.disabled = root.dataset.ready !== 'true';
          muteButton.disabled = true;
          stopButton.disabled = true;
          muted = false;
          muteButton.textContent = 'Mute microphone';
          setStatus('Session ended. You can start another conversation.');
        },
      });
      await agent.start();
      const connected = await agent.waitForConnect(15);
      if (!connected) throw new Error('Connection timed out. Check that the agent has a committed version in Sarvam Indus.');
      muteButton.disabled = false;
      stopButton.disabled = false;
      setStatus('Connected. Speak naturally to Lexora.');
    } catch (error) {
      try { await agent?.stop(); } catch (_) { /* best-effort cleanup */ }
      agent = null;
      startButton.disabled = root.dataset.ready !== 'true';
      muteButton.disabled = true;
      stopButton.disabled = true;
      setStatus(`Could not start voice session: ${error?.message || 'Unknown error'}`);
    }
  });

  muteButton.addEventListener('click', () => {
    if (!agent) return;
    muted = !muted;
    if (muted) agent.mute(); else agent.unmute();
    muteButton.textContent = muted ? 'Unmute microphone' : 'Mute microphone';
    setStatus(muted ? 'Microphone muted.' : 'Microphone on. You can speak.');
  });

  stopButton.addEventListener('click', async () => {
    stopButton.disabled = true;
    try { await agent?.stop(); } catch (error) { setStatus(`Session ended with a cleanup warning: ${error.message}`); }
    agent = null;
    startButton.disabled = root.dataset.ready !== 'true';
    muteButton.disabled = true;
    muted = false;
    muteButton.textContent = 'Mute microphone';
    setStatus('Session ended. You can start another conversation.');
  });
}
