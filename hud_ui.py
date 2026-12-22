HUD_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>v2</title>
<style>
  :root { --primary: #ffae00; --secondary: #ff4500; --glow: rgba(255, 165, 0, 0.55); --bg: #040302; --panel: rgba(14, 11, 8, 0.84); --text: #fff8eb; }
  body.theme-ultron { --primary: #ff2a2a; --secondary: #990000; --glow: rgba(255, 42, 42, 0.55); --bg: #070304; --panel: rgba(18, 8, 10, 0.84); }
  body.theme-jarvis { --primary: #00e5ff; --secondary: #0066ff; --glow: rgba(0, 229, 255, 0.55); --bg: #02060a; --panel: rgba(8, 16, 24, 0.84); }
  body.theme-matrix { --primary: #00ff88; --secondary: #008844; --glow: rgba(0, 255, 136, 0.5); --bg: #020805; --panel: rgba(8, 20, 14, 0.84); }
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Consolas, monospace; user-select: none; }
  body { background: radial-gradient(circle at center, #140d05 0%, var(--bg) 75%); color: var(--text); height: 100vh; overflow: hidden; position: relative; transition: background 0.4s; touch-action: none; }
  body.theme-ultron { background: radial-gradient(circle at center, #180608 0%, var(--bg) 75%); }
  body.theme-jarvis { background: radial-gradient(circle at center, #051522 0%, var(--bg) 75%); }
  body.theme-matrix { background: radial-gradient(circle at center, #051a10 0%, var(--bg) 75%); }
  #sphereCanvas { position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; }
  header { position: relative; z-index: 10; display: flex; justify-content: space-between; align-items: center; padding: 14px 20px; }
  .controls { display: flex; gap: 8px; flex-wrap: wrap; }
  select, button { color-scheme: dark; background: var(--panel); backdrop-filter: blur(8px); color: var(--text); border: 1px solid rgba(255,255,255,0.16); padding: 6px 10px; border-radius: 6px; cursor: pointer; font-size: 0.78rem; transition: 0.2s; }
  select option { background: #111; color: #fff; }
  button:hover, select:hover { border-color: var(--primary); color: var(--primary); box-shadow: 0 0 10px var(--glow); }

  /* Corner Command Popover */
  #cmdDrawer { position: absolute; top: 54px; left: 20px; z-index: 12; width: 250px; background: var(--panel); backdrop-filter: blur(12px); border: 1px solid var(--primary); border-radius: 10px; padding: 10px; display: none; flex-direction: column; gap: 6px; box-shadow: 0 8px 30px rgba(0,0,0,0.85); }
  #cmdDrawer h5 { font-size: 0.68rem; letter-spacing: 1.5px; color: var(--primary); margin: 4px 0; }
  #cmdDrawer button { text-align: left; font-size: 0.76rem; padding: 5px 8px; width: 100%; }
  #reportList { max-height: 120px; overflow-y: auto; display: flex; flex-direction: column; gap: 4px; }

  .sphere-center { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); z-index: 5; width: min(370px, 74vw); max-height: 44vh; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; pointer-events: auto; }
  .sphere-center:focus-visible { outline: 1px solid var(--primary); outline-offset: 10px; border-radius: 24px; }
  #status { font-size: 0.68rem; letter-spacing: 3.5px; color: var(--primary); text-shadow: 0 0 10px var(--glow); margin-bottom: 4px; opacity: 0.95; }
  #gestureHint, #handHint { font-size: 0.62rem; color: rgba(255,255,255,0.52); margin-bottom: 5px; letter-spacing: 0.5px; }
  #coreResponse { user-select: text; background: radial-gradient(circle, rgba(0, 0, 0, 0.54) 0%, transparent 80%); border-radius: 28px; padding: 14px 24px; font-size: 0.88rem; line-height: 1.48; color: var(--text); text-shadow: 0 1px 8px rgba(0, 0, 0, 0.95), 0 0 14px var(--glow); max-height: 34vh; overflow-y: auto; white-space: pre-wrap; scrollbar-width: none; }
  #coreResponse::-webkit-scrollbar { display: none; }
  .badge { display: inline-block; font-size: 0.65rem; padding: 2px 7px; background: var(--primary); color: #000; font-weight: 800; border-radius: 4px; margin-bottom: 6px; }
  .hud-link { color: var(--primary); text-decoration: underline; text-underline-offset: 3px; font-weight: 600; word-break: break-all; cursor: pointer; }
  .hud-link:hover { text-shadow: 0 0 10px var(--glow); opacity: 0.9; }
  #logDrawer { user-select: text; position: absolute; bottom: 76px; left: 50%; transform: translateX(-50%); z-index: 8; width: min(680px, 92vw); max-height: 45vh; background: var(--panel); backdrop-filter: blur(12px); border: 1px solid var(--primary); border-radius: 10px; padding: 14px; overflow-y: auto; display: none; font-size: 0.8rem; color: #cde6ff; white-space: pre-wrap; }
  #handPreview { display: none; position: absolute; right: 16px; bottom: 84px; z-index: 9; width: 144px; aspect-ratio: 4 / 3; overflow: hidden; border: 1px solid var(--primary); border-radius: 8px; background: #000; box-shadow: 0 0 14px var(--glow); }
  #handVideo { width: 100%; height: 100%; object-fit: cover; transform: scaleX(-1); }
  #handStatus { position: absolute; left: 4px; right: 4px; bottom: 4px; padding: 3px 5px; background: rgba(0,0,0,0.72); color: var(--text); font-size: 0.62rem; text-align: center; }
  #cameraConsent, #microphoneConsent { display: none; position: absolute; inset: 0; z-index: 20; align-items: center; justify-content: center; background: rgba(0,0,0,0.72); }
  #cameraConsent, #microphoneConsent { z-index: 22; }
  #cameraConsent > div, #microphoneConsent > div { width: min(360px, 88vw); padding: 20px; border: 1px solid var(--primary); border-radius: 10px; background: var(--panel); box-shadow: 0 0 24px var(--glow); text-align: center; }
  #cameraConsent p, #microphoneConsent p { margin-bottom: 16px; font-size: 0.86rem; line-height: 1.5; }
  #cameraConsent button, #microphoneConsent button { margin: 0 4px; }
  #gestureSettings { display: none; position: absolute; inset: 0; z-index: 20; align-items: center; justify-content: center; padding: 16px; background: rgba(0,0,0,0.78); }
  #gestureSettings > div { width: min(600px, 96vw); max-height: 82vh; overflow-y: auto; padding: 18px; border: 1px solid var(--primary); border-radius: 10px; background: var(--panel); box-shadow: 0 0 24px var(--glow); }
  #gestureSettings h3 { margin-bottom: 8px; color: var(--primary); }
  #gestureSettings p { margin-bottom: 12px; font-size: 0.78rem; line-height: 1.5; opacity: 0.8; }
  #gestureBindings { display: flex; flex-direction: column; gap: 8px; }
  .gesture-binding { display: flex; gap: 8px; }
  .gesture-binding select { min-width: 0; flex: 1; }
  .gesture-binding button { flex: 0 0 auto; }
  #gestureSettingsStatus { min-height: 1.2em; margin: 8px 0; color: var(--primary); }
  .gesture-settings-actions { display: flex; justify-content: space-between; gap: 8px; margin-top: 12px; }
  #conversationHistory { display: none; position: absolute; inset: 0; z-index: 20; align-items: center; justify-content: center; padding: 16px; background: rgba(0,0,0,0.78); }
  #conversationHistory > div { width: min(520px, 96vw); max-height: 82vh; overflow-y: auto; padding: 18px; border: 1px solid var(--primary); border-radius: 10px; background: var(--panel); box-shadow: 0 0 24px var(--glow); }
  #conversationHistory h3 { margin-bottom: 12px; color: var(--primary); }
  #conversationList { display: flex; flex-direction: column; gap: 6px; max-height: 58vh; overflow-y: auto; }
  #conversationList button { width: 100%; text-align: left; }
  #conversationList button.active { border-color: var(--primary); color: var(--primary); }
  #conversationHistoryStatus { min-height: 1.2em; margin: 8px 0; color: var(--primary); }
  .conversation-history-actions { display: flex; justify-content: space-between; gap: 8px; margin-top: 12px; }
  .conversation-message { margin: 10px 0; text-align: left; }
  .conversation-message-label { margin-bottom: 3px; color: var(--primary); font-size: 0.66rem; font-weight: 800; letter-spacing: 1px; }
  .conversation-message-text { user-select: text; }
  .conversation-pending { opacity: 0.7; }
  .custom-gesture-recorder { display: flex; flex-direction: column; gap: 8px; margin: 14px 0; }
  .custom-gesture-recorder label { font-size: 0.75rem; }
  .custom-gesture-recorder input, .custom-gesture-recorder select { width: 100%; padding: 7px; border: 1px solid rgba(255,255,255,0.18); border-radius: 5px; background: var(--panel); color: var(--text); }
  #customGestureRecordingStatus { min-height: 1.2em; font-size: 0.75rem; color: var(--primary); }
  #customGestureList { display: flex; flex-direction: column; gap: 6px; }
  .custom-gesture-item { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .input-dock { position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%); z-index: 10; width: min(680px, 92vw); display: flex; gap: 8px; background: var(--panel); backdrop-filter: blur(10px); padding: 8px 10px; border-radius: 10px; border: 1px solid rgba(255,255,255,0.16); }
  input { user-select: text; flex: 1; background: transparent; border: none; color: var(--text); padding: 6px 8px; font-size: 0.94rem; outline: none; }
  .send-btn { background: var(--primary); color: #000; font-weight: 800; border: none; padding: 6px 16px; border-radius: 6px; }
</style>
</head>
<body>
  <canvas id="sphereCanvas"></canvas>
  <header>
    <button onclick="toggleCmdDrawer()" title="Commands & Reports">⌘ CMD</button>
    <div class="controls">
      <select id="themeSelect" onchange="setTheme(this.value)">
        <option value="">Solar Gold</option>
        <option value="theme-ultron">Ultron Red</option>
        <option value="theme-jarvis">Jarvis Cyan</option>
        <option value="theme-matrix">Matrix Green</option>
      </select>
      <select id="langSelect">
        <option value="en-GB|English">English</option>
        <option value="en-IN|Indian English">EN-IN</option>
        <option value="hi-IN|Hindi">हिन्दी</option>
        <option value="hi-IN|Hinglish">Hinglish</option>
        <option value="es-ES|Spanish">Español</option>
        <option value="fr-FR|French">Français</option>
      </select>
      <button id="ttsToggle" onclick="toggleTTS()">Voice: On</button>
      <button id="handGestureToggle" onclick="toggleHandGestures()" title="Optional camera-based hand controls. Mouse and touch controls work without camera access.">Hand: Off</button>
      <button onclick="openGestureSettings()">Gestures</button>
      <button onclick="openConversationHistory()">Chats</button>
      <button onclick="toggleLogs()">Logs</button>
      <button onclick="sendMsg('/clear')">Clear</button>
    </div>
  </header>

  <div id="cmdDrawer">
    <h5>DIRECTIVES</h5>
    <button onclick="pickCmd('/domain ')">/domain — IP, RDAP & Subdomains</button>
    <button onclick="pickCmd('/web ')">/web — Headers & robots.txt</button>
    <button onclick="pickCmd('/user ')">/user — Fast Handle Scan</button>
    <button onclick="pickCmd('/userdeep ')">/userdeep — 2,500+ Site Scan</button>
    <button onclick="pickCmd('/gh ')">/gh — GitHub Intel</button>
    <button onclick="pickCmd('/email ')">/email — Gravatar OSINT</button>
    <button onclick="pickCmd('/phone ')">/phone — Phone number check</button>
    <button onclick="pickCmd('/search ')">/search — Live Web Search</button>
    <button onclick="pickCmd('/localports')">/localports — Local TCP ports</button>
    <button onclick="pickCmd('/code ')">/code — Vibe Code & Run</button>
    <h5>SAVED REPORTS</h5>
    <div id="reportList">Loading...</div>
  </div>

  <div class="sphere-center" id="orbZone" tabindex="0" aria-label="Interactive orb. Scroll or pinch out or in to zoom and explore chat history; click or press Enter for commands; double-click or press V for voice input.">
    <div id="status">ONLINE</div>
  <div id="gestureHint">Move pointer to tilt • Scroll or pinch to zoom • Zoom in to explore chat dots</div>
  <div id="handHint">Move hand to tilt orb + twist rings • Use Gestures to customize controls</div>
    <div id="coreResponse">FRIDAY systems online. Speak, gesture, or open ⌘ CMD.</div>
  </div>
  <div id="logDrawer">No raw tool logs yet.</div>
  <div id="handPreview">
    <video id="handVideo" autoplay muted playsinline></video>
    <div id="handStatus">Camera off</div>
  </div>
  <div id="cameraConsent" role="dialog" aria-modal="true" aria-labelledby="cameraConsentText">
    <div>
      <p id="cameraConsentText">Hand tracking uses your camera. Allow camera access to enable hand gestures? You can choose Not now and use mouse or touch controls instead.</p>
      <button onclick="startHandGestures()">Allow camera</button>
      <button onclick="closeCameraConsent()">Not now</button>
    </div>
  </div>
  <div class="input-dock">
    <button id="voiceButton" onclick="startVoice()" title="Offline speech input; click again to stop recording">🎤</button>
    <input id="promptInput" type="text" placeholder="Ask or type /command..." onkeydown="if(event.key==='Enter') sendMsg()">
    <button class="send-btn" onclick="sendMsg()">Send</button>
  </div>
  <div id="microphoneConsent" role="dialog" aria-modal="true" aria-labelledby="microphoneConsentText">
    <div>
      <p id="microphoneConsentText">Allow microphone access for offline speech input? Audio is transcribed on this device. The first use downloads the small speech model.</p>
      <button onclick="beginVoiceRecording()">Allow microphone</button>
      <button onclick="closeMicrophoneConsent()">Not now</button>
    </div>
  </div>
  <div id="gestureSettings" role="dialog" aria-modal="true" aria-labelledby="gestureSettingsTitle">
    <div>
      <h3 id="gestureSettingsTitle">CUSTOM GESTURE CONTROLS</h3>
      <p>Map detected gestures to interface actions, or record a custom hand movement with the camera. Custom movements are matched while hand tracking is on. Mappings are saved in this browser; gestures cannot run scans or generated code.</p>
      <div id="gestureBindings"></div>
      <div class="custom-gesture-recorder">
        <h4>RECORD A CUSTOM HAND MOVEMENT</h4>
        <label for="customGestureName">Gesture name</label>
        <input id="customGestureName" maxlength="24" placeholder="e.g. Zigzag">
        <button id="recordCustomGestureButton" type="button" onclick="toggleCustomGestureRecording()">Record with camera</button>
        <div id="customGestureRecordingStatus" role="status">Allow camera access, trace a clear wrist path, then repeat it while Hand is On and pause to trigger.</div>
        <label for="customGestureAction">Action</label>
        <select id="customGestureAction" aria-label="Action for the custom gesture"></select>
        <div>
          <button type="button" onclick="saveCustomGesture()">Save gesture</button>
        </div>
        <div id="customGestureList" aria-label="Saved custom gestures"></div>
      </div>
      <div id="gestureSettingsStatus" role="status"></div>
      <button onclick="addGestureBinding()">＋ Add mapping</button>
      <div class="gesture-settings-actions">
        <button onclick="resetGestureBindings()">Restore defaults</button>
        <button onclick="closeGestureSettings()">Done</button>
      </div>
    </div>
  </div>
  <div id="conversationHistory" role="dialog" aria-modal="true" aria-labelledby="conversationHistoryTitle">
    <div>
      <h3 id="conversationHistoryTitle">CONVERSATIONS</h3>
      <div id="conversationList"></div>
      <div id="conversationHistoryStatus" role="status"></div>
      <div class="conversation-history-actions">
        <button onclick="startNewConversation()">＋ New chat</button>
        <button onclick="closeConversationHistory()">Done</button>
      </div>
    </div>
  </div>
<script>
  let ttsEnabled = true, coreActive = false;
  let speechGeneration = 0, activeSpeechAudio = null, activeSpeechUrl = null;
  const themes = ['', 'theme-ultron', 'theme-jarvis', 'theme-matrix'];
  let orbColors = { primary: '#ffae00', secondary: '#ff4500' };
  const builtinGestureTriggers = [
    ['hand-open', 'Hold open palm'],
    ['hand-fist', 'Hold fist'],
    ['hand-pinch', 'Pinch thumb and index'],
    ['hand-wave-left', 'Wave hand left'],
    ['hand-wave-right', 'Wave hand right'],
    ['tap-orb', 'Tap / click orb'],
    ['double-tap', 'Double-tap / double-click'],
    ['long-press', 'Long-press'],
    ['swipe-left', 'Swipe left'],
    ['swipe-right', 'Swipe right'],
    ['swipe-up', 'Swipe up'],
    ['swipe-down', 'Swipe down'],
    ['pinch-out', 'Touch pinch out'],
    ['pinch-in', 'Touch pinch in']
  ];
  const customGesturesStorageKey = 'v2.customGestures';
  function loadCustomGestures() {
    try {
      const saved = localStorage.getItem(customGesturesStorageKey);
      if (saved === null) return [];
      const parsed = JSON.parse(saved);
      if (!Array.isArray(parsed) || parsed.length > 12 || parsed.some(gesture =>
        !gesture
        || typeof gesture.id !== 'string'
        || !/^custom-[a-zA-Z0-9-]+$/.test(gesture.id)
        || typeof gesture.name !== 'string'
        || !gesture.name.trim()
        || gesture.name.length > 24
        || !Array.isArray(gesture.path)
        || gesture.path.length !== 16
        || gesture.path.some(point =>
          !Array.isArray(point)
          || point.length !== 2
          || point.some(value => !Number.isFinite(value) || value < -1 || value > 1)
        )
      )) throw new Error('Saved custom gestures are invalid.');
      return parsed;
    } catch (error) {
      console.error('Unable to load custom gestures:', error);
      setTimeout(() => {
        const status = document.getElementById('gestureSettingsStatus');
        if (status) status.innerText = 'Could not load custom gestures. Check browser storage permissions.';
      }, 0);
      return [];
    }
  }
  let customGestures = loadCustomGestures();
  const gestureTriggers = [
    ...builtinGestureTriggers,
    ...customGestures.map(gesture => [`custom:${gesture.id}`, gesture.name])
  ];
  const gestureActions = [
    ['commands-toggle', 'Toggle command drawer'],
    ['panels-close', 'Close drawers'],
    ['logs-toggle', 'Toggle logs'],
    ['logs-open', 'Open logs'],
    ['voice', 'Start / stop voice input'],
    ['theme-next', 'Next theme'],
    ['theme-previous', 'Previous theme'],
    ['camera-toggle', 'Enable / disable hand tracking'],
    ['tts-toggle', 'Toggle spoken replies'],
    ['language-next', 'Cycle response language'],
    ['clear-chat', 'Clear chat memory'],
    ['chats-open', 'Open conversation history'],
    ['chat-new', 'Start a new conversation'],
    ['gestures-open', 'Open gesture settings'],
    ['input-focus', 'Focus the message input'],
    ['orb-zoom-in', 'Zoom orb in'],
    ['orb-zoom-out', 'Zoom orb out'],
    ['orb-zoom-reset', 'Reset orb zoom']
  ];
  const defaultGestureBindings = [
    { trigger: 'hand-open', action: 'commands-toggle' },
    { trigger: 'hand-fist', action: 'panels-close' },
    { trigger: 'hand-pinch', action: 'voice' },
    { trigger: 'hand-wave-left', action: 'theme-previous' },
    { trigger: 'hand-wave-right', action: 'theme-next' },
    { trigger: 'tap-orb', action: 'commands-toggle' },
    { trigger: 'double-tap', action: 'voice' },
    { trigger: 'long-press', action: 'voice' },
    { trigger: 'swipe-left', action: 'theme-previous' },
    { trigger: 'swipe-right', action: 'theme-next' },
    { trigger: 'swipe-up', action: 'logs-open' },
    { trigger: 'swipe-down', action: 'panels-close' },
    { trigger: 'pinch-out', action: 'orb-zoom-in' },
    { trigger: 'pinch-in', action: 'orb-zoom-out' }
  ];
  const gestureStorageKey = 'v2.gestureBindings';
  let gestureStorageError = '';
  const statusEl = document.getElementById('status'), coreRespEl = document.getElementById('coreResponse');
  const logDrawer = document.getElementById('logDrawer'), cmdDrawer = document.getElementById('cmdDrawer');
  const inputEl = document.getElementById('promptInput');
  const handVideo = document.getElementById('handVideo');
  const handPreview = document.getElementById('handPreview');
  const handStatus = document.getElementById('handStatus');
  const handButton = document.getElementById('handGestureToggle');
  const cameraConsent = document.getElementById('cameraConsent');
  const microphoneConsent = document.getElementById('microphoneConsent');
  const voiceButton = document.getElementById('voiceButton');
  let voiceStream = null, voiceContext = null, voiceSource = null, voiceProcessor = null;
  let voiceChunks = [], voiceRecording = false, voiceStarting = false, voiceTimer = null;
  let handStream = null, handLandmarker = null, handTracking = false;
  const handTrackingInterval = 1000 / 12;
  let lastHandFrameAt = 0;
  let handOrbActive = false;
  let handCustomPath = [], lastHandCustomPoint = null, lastHandCustomMovementAt = 0;
  let handRingSpin = 0, lastHandX = null;
  let handPoseCandidate = '', handPoseSince = 0, lastHandPoseAction = '';
  let handMotionHistory = [], lastHandSwipeAt = 0;
  let handFrameRequest = null;
  let gestureBindings = loadGestureBindings();
  const customGestureAction = document.getElementById('customGestureAction');
  gestureActions.forEach(([id, label]) => {
    const option = document.createElement('option');
    option.value = id;
    option.textContent = label;
    customGestureAction.appendChild(option);
  });

  function saveCustomGestures() {
    try {
      localStorage.setItem(customGesturesStorageKey, JSON.stringify(customGestures));
      gestureStorageError = '';
      document.getElementById('gestureSettingsStatus').innerText = 'Custom gestures saved on this device.';
      return true;
    } catch (error) {
      console.error('Unable to save custom gestures:', error);
      gestureStorageError = `${error.name}: ${error.message}`;
      document.getElementById('gestureSettingsStatus').innerText = `Could not save custom gestures: ${gestureStorageError}`;
      return false;
    }
  }

  function loadGestureBindings() {
    try {
      const saved = localStorage.getItem(gestureStorageKey);
      if (saved === null) return defaultGestureBindings.map(binding => ({ ...binding }));
      const parsed = JSON.parse(saved);
      if (!Array.isArray(parsed) || parsed.some(binding =>
        !binding || !gestureTriggers.some(([id]) => id === binding.trigger)
        || !gestureActions.some(([id]) => id === binding.action)
      )) throw new Error('Saved gesture mappings are invalid.');
      return parsed;
    } catch (error) {
      console.error('Unable to load custom gesture mappings:', error);
      setTimeout(() => {
        const status = document.getElementById('gestureSettingsStatus');
        if (status) status.innerText = 'Could not load saved mappings. Restore defaults or adjust storage permissions.';
      }, 0);
      return defaultGestureBindings.map(binding => ({ ...binding }));
    }
  }

  function saveGestureBindings() {
    try {
      localStorage.setItem(gestureStorageKey, JSON.stringify(gestureBindings));
      gestureStorageError = '';
      document.getElementById('gestureSettingsStatus').innerText = 'Mappings saved on this device.';
      return true;
    } catch (error) {
      console.error('Unable to save custom gesture mappings:', error);
      gestureStorageError = `${error.name}: ${error.message}`;
      document.getElementById('gestureSettingsStatus').innerText = `Could not save mappings: ${gestureStorageError}`;
      return false;
    }
  }

  function renderGestureBindings() {
    const container = document.getElementById('gestureBindings');
    container.replaceChildren();
    gestureBindings.forEach((binding, index) => {
      const row = document.createElement('div');
      row.className = 'gesture-binding';
      const triggerSelect = document.createElement('select');
      triggerSelect.setAttribute('aria-label', 'Detected gesture');
      gestureTriggers.forEach(([id, label]) => {
        const option = document.createElement('option');
        option.value = id;
        option.textContent = label;
        triggerSelect.appendChild(option);
      });
      triggerSelect.value = binding.trigger;
      triggerSelect.addEventListener('change', () => {
        gestureBindings[index].trigger = triggerSelect.value;
        saveGestureBindings();
      });

      const actionSelect = document.createElement('select');
      actionSelect.setAttribute('aria-label', 'Gesture action');
      gestureActions.forEach(([id, label]) => {
        const option = document.createElement('option');
        option.value = id;
        option.textContent = label;
        actionSelect.appendChild(option);
      });
      actionSelect.value = binding.action;
      actionSelect.addEventListener('change', () => {
        gestureBindings[index].action = actionSelect.value;
        saveGestureBindings();
      });

      const removeButton = document.createElement('button');
      removeButton.type = 'button';
      removeButton.textContent = 'Remove';
      removeButton.setAttribute('aria-label', 'Remove gesture mapping');
      removeButton.addEventListener('click', () => {
        gestureBindings.splice(index, 1);
        saveGestureBindings();
        renderGestureBindings();
      });
      row.append(triggerSelect, actionSelect, removeButton);
      container.appendChild(row);
    });
  }

  function renderCustomGestureList() {
    const list = document.getElementById('customGestureList');
    list.replaceChildren();
    customGestures.forEach(gesture => {
      const row = document.createElement('div');
      row.className = 'custom-gesture-item';
      const name = document.createElement('span');
      name.textContent = gesture.name;
      const removeButton = document.createElement('button');
      removeButton.type = 'button';
      removeButton.textContent = 'Delete';
      removeButton.setAttribute('aria-label', `Delete custom gesture ${gesture.name}`);
      removeButton.addEventListener('click', () => {
        const previousGestures = customGestures;
        const previousBindings = gestureBindings;
        const previousTriggers = [...gestureTriggers];
        customGestures = customGestures.filter(item => item.id !== gesture.id);
        const trigger = `custom:${gesture.id}`;
        const triggerIndex = gestureTriggers.findIndex(([id]) => id === trigger);
        if (triggerIndex !== -1) gestureTriggers.splice(triggerIndex, 1);
        gestureBindings = gestureBindings.filter(binding => binding.trigger !== trigger);
        const customSaved = saveCustomGestures();
        if (!customSaved || !saveGestureBindings()) {
          customGestures = previousGestures;
          gestureBindings = previousBindings;
          gestureTriggers.splice(0, gestureTriggers.length, ...previousTriggers);
          if (customSaved) saveCustomGestures();
          document.getElementById('gestureSettingsStatus').innerText = `Could not delete the gesture: ${gestureStorageError || 'storage is unavailable.'}`;
          return;
        }
        renderCustomGestureList();
        renderGestureBindings();
      });
      row.append(name, removeButton);
      list.appendChild(row);
    });
  }

  function openGestureSettings() {
    renderGestureBindings();
    renderCustomGestureList();
    document.getElementById('gestureSettings').style.display = 'flex';
  }

  function closeGestureSettings() {
    if (customGestureRecording) stopCustomGestureRecording();
    if (pendingCustomGestureRecording) {
      pendingCustomGestureRecording = false;
      customGestureStartedHandTracking = false;
      cameraConsent.style.display = 'none';
    }
    if (customGestureStartedHandTracking) {
      customGestureStartedHandTracking = false;
      stopHandGestures();
    }
    document.getElementById('gestureSettings').style.display = 'none';
  }
  document.getElementById('gestureSettings').addEventListener('click', (event) => {
    if (event.target.id === 'gestureSettings') closeGestureSettings();
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') closeGestureSettings();
  });

  function addGestureBinding() {
    gestureBindings.push({ trigger: gestureTriggers[0][0], action: gestureActions[0][0] });
    saveGestureBindings();
    renderGestureBindings();
    document.querySelector('#gestureBindings .gesture-binding:last-child select').focus();
  }

  function resetGestureBindings() {
    gestureBindings = defaultGestureBindings.map(binding => ({ ...binding }));
    saveGestureBindings();
    renderGestureBindings();
  }

  let customGestureRecording = false;
  let pendingCustomGestureRecording = false;
  let customGestureStartedHandTracking = false;
  let customGestureRecordingPath = [];
  let customGestureRecordedPath = null;
  let customGestureRecordingTimer = null;
  const recordCustomGestureButton = document.getElementById('recordCustomGestureButton');
  const customGestureRecordingStatus = document.getElementById('customGestureRecordingStatus');

  function toggleCustomGestureRecording() {
    if (customGestureRecording) {
      stopCustomGestureRecording();
    } else if (handTracking) {
      startCustomGestureRecording();
    } else {
      pendingCustomGestureRecording = true;
      customGestureStartedHandTracking = true;
      customGestureRecordingStatus.innerText = 'Allow camera access to start recording.';
      cameraConsent.style.display = 'flex';
    }
  }

  function startCustomGestureRecording() {
    pendingCustomGestureRecording = false;
    customGestureRecordedPath = null;
    customGestureRecordingPath = [];
    handCustomPath = [];
    customGestureRecording = true;
    recordCustomGestureButton.innerText = 'Stop recording';
    customGestureRecordingStatus.innerText = 'Recording for up to 10 seconds. Trace a clear wrist path while keeping your hand visible.';
    customGestureRecordingTimer = setTimeout(stopCustomGestureRecording, 10000);
  }

  function stopCustomGestureRecording() {
    if (!customGestureRecording) return;
    customGestureRecording = false;
    if (customGestureRecordingTimer !== null) clearTimeout(customGestureRecordingTimer);
    customGestureRecordingTimer = null;
    recordCustomGestureButton.innerText = 'Record with camera';
    customGestureRecordedPath = normalizeGesturePath(customGestureRecordingPath);
    customGestureRecordingPath = [];
    handCustomPath = [];
    lastHandCustomPoint = null;
    lastHandCustomMovementAt = 0;
    customGestureRecordingStatus.innerText = customGestureRecordedPath
      ? 'Movement recorded. Choose an action and save the gesture.'
      : 'No clear movement recorded. Try again with one visible hand.';
  }

  function recordCustomGesturePoint(points) {
    const point = { x: 1 - points[0].x, y: points[0].y };
    const previous = customGestureRecordingPath[customGestureRecordingPath.length - 1];
    if (!previous || (
      Math.hypot(point.x - previous.x, point.y - previous.y) > 0.015
      && customGestureRecordingPath.length < 128
    )) {
      customGestureRecordingPath.push(point);
    }
  }

  function normalizeGesturePath(points) {
    if (!Array.isArray(points) || points.length < 4) return null;
    const minX = Math.min(...points.map(point => point.x));
    const maxX = Math.max(...points.map(point => point.x));
    const minY = Math.min(...points.map(point => point.y));
    const maxY = Math.max(...points.map(point => point.y));
    const scale = Math.max(maxX - minX, maxY - minY);
    if (scale < 0.02) return null;

    const normalized = points.map(point => ({
      x: (point.x - minX) / scale,
      y: (point.y - minY) / scale
    }));
    const cumulative = [0];
    for (let index = 1; index < normalized.length; index++) {
      const previous = normalized[index - 1];
      const point = normalized[index];
      cumulative.push(cumulative[index - 1] + Math.hypot(point.x - previous.x, point.y - previous.y));
    }
    const total = cumulative[cumulative.length - 1];
    if (total < 0.25) return null;

    const samples = [];
    for (let sample = 0; sample < 16; sample++) {
      const target = total * sample / 15;
      let segment = 1;
      while (segment < cumulative.length - 1 && cumulative[segment] < target) segment++;
      const segmentLength = cumulative[segment] - cumulative[segment - 1];
      const fraction = segmentLength ? (target - cumulative[segment - 1]) / segmentLength : 0;
      const start = normalized[segment - 1];
      const end = normalized[segment];
      samples.push([
        start.x + (end.x - start.x) * fraction,
        start.y + (end.y - start.y) * fraction
      ]);
    }
    return samples;
  }

  function saveCustomGesture() {
    const status = document.getElementById('gestureSettingsStatus');
    const name = document.getElementById('customGestureName').value.trim();
    if (!name || name.length > 24) {
      status.innerText = 'Enter a gesture name between 1 and 24 characters.';
      return;
    }
    if (customGestures.length >= 12) {
      status.innerText = 'Delete a saved custom gesture before adding another (maximum 12).';
      return;
    }
    const path = customGestureRecordedPath;
    if (!path) {
      status.innerText = 'Record a clear hand movement with the camera before saving.';
      return;
    }
    const id = `custom-${globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`}`;
    const gesture = { id, name, path };
    customGestures.push(gesture);
    gestureTriggers.push([`custom:${id}`, name]);
    gestureBindings.push({ trigger: `custom:${id}`, action: customGestureAction.value });
    const customSaved = saveCustomGestures();
    if (!customSaved || !saveGestureBindings()) {
      customGestures.pop();
      gestureTriggers.pop();
      gestureBindings.pop();
      if (customSaved) saveCustomGestures();
      status.innerText = `Could not save the gesture and mapping: ${gestureStorageError || 'storage is unavailable.'}`;
      return;
    }
    renderGestureBindings();
    renderCustomGestureList();
    document.getElementById('customGestureName').value = '';
    customGestureRecordedPath = null;
    customGestureRecordingStatus.innerText = 'Saved. Record another movement or close this panel.';
    if (customGestureStartedHandTracking) {
      customGestureStartedHandTracking = false;
      stopHandGestures();
    }
  }

  function cycleLanguage() {
    const languageSelect = document.getElementById('langSelect');
    languageSelect.selectedIndex = (languageSelect.selectedIndex + 1) % languageSelect.options.length;
  }

  function runGestureAction(action) {
    switch (action) {
      case 'commands-toggle': toggleCmdDrawer(); break;
      case 'panels-close': toggleLogs(false); toggleCmdDrawer(false); break;
      case 'logs-toggle': toggleLogs(); break;
      case 'logs-open': toggleLogs(true); break;
      case 'voice': startVoice(); break;
      case 'theme-next': cycleTheme(1); break;
      case 'theme-previous': cycleTheme(-1); break;
      case 'camera-toggle': toggleHandGestures(); break;
      case 'tts-toggle': toggleTTS(); break;
      case 'language-next': cycleLanguage(); break;
      case 'clear-chat': sendMsg('/clear'); break;
      case 'chats-open': openConversationHistory(); break;
      case 'chat-new': startNewConversation(); break;
      case 'gestures-open': openGestureSettings(); break;
      case 'input-focus': inputEl.focus(); break;
      case 'orb-zoom-in': adjustOrbZoom(0.15); break;
      case 'orb-zoom-out': adjustOrbZoom(-0.15); break;
      case 'orb-zoom-reset': adjustOrbZoom(1); break;
    }
  }

  function matchCustomGesture(points) {
    const samples = normalizeGesturePath(points);
    if (!samples) return null;
    let bestMatch = null;
    let bestDistance = Infinity;
    customGestures.forEach(gesture => {
      const distance = gesturePathDistance(gesture.path, samples);
      if (distance < bestDistance) {
        bestDistance = distance;
        bestMatch = gesture;
      }
    });
    return bestDistance <= 0.24 ? bestMatch : null;
  }

  function gesturePathDistance(reference, candidate) {
    const rows = reference.length;
    const columns = candidate.length;
    let previous = Array(columns + 1).fill(Infinity);
    previous[0] = 0;
    for (let row = 1; row <= rows; row++) {
      const current = Array(columns + 1).fill(Infinity);
      for (let column = 1; column <= columns; column++) {
        const dx = reference[row - 1][0] - candidate[column - 1][0];
        const dy = reference[row - 1][1] - candidate[column - 1][1];
        const cost = dx * dx + dy * dy;
        current[column] = cost + Math.min(
          previous[column],
          current[column - 1],
          previous[column - 1]
        );
      }
      previous = current;
    }
    return Math.sqrt(previous[columns] / (rows + columns));
  }

  function dispatchCustomGesture(points) {
    const match = matchCustomGesture(points);
    if (!match) {
      handStatus.innerText = 'Gesture not recognized — repeat the movement and pause';
      return false;
    }
    dispatchGesture(`custom:${match.id}`);
    orbPulse = 1;
    statusEl.innerText = match.name.toUpperCase();
    handStatus.innerText = `${match.name} recognized`;
    setTimeout(() => { statusEl.innerText = 'ONLINE'; }, 800);
    return true;
  }

  function dispatchGesture(trigger) {
    const actions = gestureBindings
      .filter(binding => binding.trigger === trigger)
      .map(binding => binding.action);
    [...new Set(actions)].forEach(runGestureAction);
  }

  const conversationsStorageKey = 'v2.conversations';
  const activeConversationStorageKey = 'v2.activeConversationId';
  let conversations = [];
  let activeConversationId = '';
  let historyDotCount = 0;
  let historyDotPositions = [];
  let orbZoom = 1;
  let conversationPending = false;
  const historyZoomThreshold = 1.3;

  function updateHistoryDots(messageCount) {
    historyDotCount = messageCount;
    const count = Math.min(messageCount, 100);
    historyDotPositions = Array.from({ length: count }, (_, index) => {
      const angle = index * 2.399963;
      const distance = Math.sqrt((index + 0.5) / count) * 0.38;
      return { x: Math.cos(angle) * distance, y: Math.sin(angle) * distance };
    });
  }

  function loadConversations() {
    try {
      const saved = localStorage.getItem(conversationsStorageKey);
      if (saved === null) return [];
      const parsed = JSON.parse(saved);
      if (!Array.isArray(parsed) || parsed.some(conversation =>
        !conversation
        || typeof conversation.id !== 'string'
        || typeof conversation.title !== 'string'
        || !Array.isArray(conversation.messages)
        || conversation.messages.some(message =>
          !message
          || !['user', 'assistant'].includes(message.role)
          || typeof message.text !== 'string'
        )
      )) throw new Error('Saved conversations are invalid.');
      return parsed;
    } catch (error) {
      console.error('Unable to load saved conversations:', error);
      setTimeout(() => {
        const status = document.getElementById('conversationHistoryStatus');
        if (status) status.innerText = 'Could not load saved conversations. Check browser storage permissions.';
      }, 0);
      return [];
    }
  }

  function saveConversations() {
    try {
      localStorage.setItem(conversationsStorageKey, JSON.stringify(conversations));
      localStorage.setItem(activeConversationStorageKey, activeConversationId);
      document.getElementById('conversationHistoryStatus').innerText = 'Conversations are saved in this browser.';
    } catch (error) {
      console.error('Unable to save conversations:', error);
      document.getElementById('conversationHistoryStatus').innerText = 'Could not save conversations. Check browser storage permissions.';
    }
  }

  function createConversationId() {
    return globalThis.crypto?.randomUUID?.() || `chat-${Date.now()}-${Math.random().toString(36).slice(2)}`;
  }

  function createConversation() {
    const now = new Date().toISOString();
    const conversation = {
      id: createConversationId(),
      title: 'New conversation',
      createdAt: now,
      updatedAt: now,
      messages: []
    };
    conversations.unshift(conversation);
    activeConversationId = conversation.id;
    saveConversations();
    return conversation;
  }

  function activeConversation() {
    return conversations.find(conversation => conversation.id === activeConversationId);
  }

  function initializeConversations() {
    conversations = loadConversations();
    try {
      activeConversationId = localStorage.getItem(activeConversationStorageKey) || '';
    } catch (error) {
      console.error('Unable to load active conversation ID:', error);
    }
    if (!activeConversation()) createConversation();
    renderConversation(activeConversation());
    saveConversations();
  }

  function renderConversation(conversation, pending = false) {
    updateHistoryDots(conversation?.messages.length || 0);
    conversationPending = pending;
    coreRespEl.replaceChildren();
    if (!conversation || conversation.messages.length === 0) {
      coreRespEl.textContent = 'Ready. Start a new conversation.';
    } else if (orbZoom < historyZoomThreshold) {
      coreRespEl.textContent = `${historyDotCount} message${historyDotCount === 1 ? '' : 's'} · zoom in to explore`;
    } else {
      conversation.messages.forEach(message => {
        const item = document.createElement('div');
        item.className = 'conversation-message';
        const label = document.createElement('div');
        label.className = 'conversation-message-label';
        label.textContent = message.role === 'user' ? 'YOU' : (message.badge || 'V2');
        const text = document.createElement('div');
        text.className = 'conversation-message-text';
        text.innerHTML = linkify(message.text);
        item.append(label, text);
        coreRespEl.appendChild(item);
      });
      if (pending) {
        const item = document.createElement('div');
        item.className = 'conversation-message conversation-pending';
        item.textContent = 'Analyzing...';
        coreRespEl.appendChild(item);
      }
    }
    const latestRawData = [...(conversation?.messages || [])].reverse().find(message => message.rawData)?.rawData;
    logDrawer.innerHTML = latestRawData ? linkify(latestRawData) : 'No raw tool logs yet.';
    coreRespEl.scrollTop = coreRespEl.scrollHeight;
  }

  function renderConversationList() {
    const list = document.getElementById('conversationList');
    list.replaceChildren();
    [...conversations].sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt)).forEach(conversation => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = conversation.id === activeConversationId ? 'active' : '';
      const date = new Date(conversation.updatedAt || conversation.createdAt).toLocaleString();
      button.textContent = `${conversation.title || 'New conversation'} · ${date}`;
      button.title = button.textContent;
      button.addEventListener('click', () => {
        activeConversationId = conversation.id;
        saveConversations();
        renderConversation(conversation);
        closeConversationHistory();
      });
      list.appendChild(button);
    });
  }

  function openConversationHistory() {
    renderConversationList();
    document.getElementById('conversationHistory').style.display = 'flex';
  }

  function closeConversationHistory() {
    document.getElementById('conversationHistory').style.display = 'none';
  }

  function startNewConversation() {
    const conversation = createConversation();
    renderConversation(conversation);
    renderConversationList();
    closeConversationHistory();
  }

  document.getElementById('conversationHistory').addEventListener('click', (event) => {
    if (event.target.id === 'conversationHistory') closeConversationHistory();
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') closeConversationHistory();
  });
  initializeConversations();
  playStartupChime();
  setTimeout(() => {
    if (ttsEnabled) speak('Systems online. All assistants and tools are ready.', 'en-GB');
  }, 650);

  function setTheme(cls) {
    document.body.className = cls;
    document.getElementById('themeSelect').value = cls;
    const style = getComputedStyle(document.body);
    orbColors = {
      primary: style.getPropertyValue('--primary').trim(),
      secondary: style.getPropertyValue('--secondary').trim()
    };
  }
  function cycleTheme(dir = 1) {
    const idx = themes.indexOf(document.body.className);
    const next = themes[(idx + dir + themes.length) % themes.length];
    setTheme(next);
  }
  function toggleTTS() {
    ttsEnabled = !ttsEnabled;
    document.getElementById('ttsToggle').innerText = `Voice: ${ttsEnabled ? 'On' : 'Off'}`;
    if (!ttsEnabled) cancelSpeechPlayback();
  }
  function toggleLogs(forceState = null) {
    const show = forceState !== null ? forceState : logDrawer.style.display !== 'block';
    logDrawer.style.display = show ? 'block' : 'none';
  }
  async function toggleCmdDrawer(forceState = null) {
    const show = forceState !== null ? forceState : cmdDrawer.style.display !== 'flex';
    cmdDrawer.style.display = show ? 'flex' : 'none';
    if (show) {
      const res = await fetch('/api/reports');
      const data = await res.json();
      const list = document.getElementById('reportList');
      list.innerHTML = data.reports.length
        ? data.reports.map(f => `<button onclick="openReport('${f}')">${f}</button>`).join('')
        : '<span style="font-size:0.72rem;opacity:0.6;">No saved reports yet.</span>';
    }
  }
  async function openReport(filename) {
    toggleCmdDrawer(false);
    const res = await fetch('/api/reports/' + encodeURIComponent(filename));
    const data = await res.json();
    logDrawer.innerHTML = linkify(data.content);
    toggleLogs(true);
  }
  function pickCmd(prefix) {
    toggleCmdDrawer(false);
    inputEl.value = prefix;
    inputEl.focus();
  }

  const orbZone = document.getElementById('orbZone');
  orbZone.addEventListener('keydown', (e) => {
    if (e.target.closest('a')) return;
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      toggleCmdDrawer();
    } else if (e.key.toLowerCase() === 'v') {
      startVoice();
    }
  });

  function toggleHandGestures() {
    if (handTracking) {
      stopHandGestures();
      return;
    }
    cameraConsent.style.display = 'flex';
  }

  function closeCameraConsent(cancelCustomRecording = true) {
    cameraConsent.style.display = 'none';
    if (cancelCustomRecording && pendingCustomGestureRecording) {
      pendingCustomGestureRecording = false;
      customGestureStartedHandTracking = false;
      customGestureRecordingStatus.innerText = 'Camera permission is needed to record a custom hand movement.';
    }
  }

  async function startHandGestures() {
    closeCameraConsent(false);
    handButton.disabled = true;
    handButton.innerText = 'Hand: Starting...';
    handButton.title = 'Loading hand tracker';
    handStatus.innerText = 'Loading hand tracker';
    handPreview.style.display = 'block';
    try {
      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error('Camera access is unavailable. Use localhost or HTTPS in a supported browser.');
      }

      handStatus.innerText = 'Requesting camera';
      handStream = await navigator.mediaDevices.getUserMedia({
        audio: false,
        video: {
          facingMode: 'user',
          width: { ideal: 640, max: 640 },
          height: { ideal: 480, max: 480 },
          frameRate: { ideal: 12, max: 15 }
        }
      });
      handVideo.srcObject = handStream;
      await handVideo.play();

      const vision = await import('https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.21/vision_bundle.mjs');
      const visionFiles = await vision.FilesetResolver.forVisionTasks(
        'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.21/wasm'
      );
      handLandmarker = await vision.HandLandmarker.createFromOptions(visionFiles, {
        baseOptions: {
          modelAssetPath: 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task'
        },
        runningMode: 'VIDEO',
        numHands: 1,
        minHandDetectionConfidence: 0.6,
        minHandPresenceConfidence: 0.6,
        minTrackingConfidence: 0.5
      });

      handTracking = true;
      handButton.innerText = 'Hand: On';
      handButton.title = 'Click to stop hand tracking';
      handStatus.innerText = 'Show one hand';
      resetHandPose();
      handFrameRequest = requestAnimationFrame(processHandFrame);
      if (pendingCustomGestureRecording) startCustomGestureRecording();
    } catch (error) {
      stopHandGestures();
      const permissionDenied = error.name === 'NotAllowedError' || error.name === 'SecurityError';
      const message = permissionDenied
        ? 'Camera access was denied by the WebView. Check camera permissions, then retry; mouse and touch controls still work.'
        : error.name === 'NotFoundError'
          ? 'No camera was found'
          : `Hand tracking unavailable: ${error.message}`;
      handButton.innerText = 'Hand: Retry';
      handButton.title = message;
      handStatus.innerText = message;
      handPreview.style.display = 'block';
      pendingCustomGestureRecording = false;
      customGestureStartedHandTracking = false;
      customGestureRecordingStatus.innerText = message;
      console.error('Unable to start hand tracking:', error);
    } finally {
      handButton.disabled = false;
    }
  }

  function stopHandGestures() {
    if (customGestureRecording) stopCustomGestureRecording();
    handTracking = false;
    pendingCustomGestureRecording = false;
    customGestureStartedHandTracking = false;
    if (handFrameRequest !== null) cancelAnimationFrame(handFrameRequest);
    handFrameRequest = null;
    if (handStream) handStream.getTracks().forEach(track => track.stop());
    handStream = null;
    handVideo.srcObject = null;
    if (handLandmarker) handLandmarker.close();
    handLandmarker = null;
    handPreview.style.display = 'none';
    handButton.innerText = 'Hand: Off';
    handButton.title = 'Enable camera-based hand gestures';
    handStatus.innerText = 'Camera off';
    resetHandPose();
  }

  function resetHandPose() {
    handPoseCandidate = '';
    handPoseSince = 0;
    lastHandPoseAction = '';
    handMotionHistory = [];
    lastHandSwipeAt = 0;
    handRingSpin = 0;
    lastHandX = null;
    handCustomPath = [];
    lastHandCustomPoint = null;
    lastHandCustomMovementAt = 0;
    clearHandOrbControl();
  }

  function clearHandOrbControl() {
    if (!handOrbActive) return;
    handOrbActive = false;
    targetTiltX = 0;
    targetTiltY = 0;
    cursorX = cx;
    cursorY = cy;
    orbHovered = false;
  }

  function steerOrbWithHand(points) {
    const mirroredX = 1 - points[0].x;
    if (lastHandX !== null) {
      handRingSpin = Math.max(-1.2, Math.min(1.2, handRingSpin + (mirroredX - lastHandX) * 5));
    }
    lastHandX = mirroredX;
    targetTiltY = Math.max(-1, Math.min(1, (mirroredX - 0.5) * 2));
    targetTiltX = Math.max(-1, Math.min(1, (0.5 - points[0].y) * 2));
    cursorX = mirroredX * w;
    cursorY = points[0].y * h;
    orbHovered = true;
    handOrbActive = true;
  }

  function recordHandCustomMovement(points, now) {
    const point = { x: 1 - points[0].x, y: points[0].y };
    if (!lastHandCustomPoint) {
      lastHandCustomPoint = point;
      return;
    }
    if (Math.hypot(point.x - lastHandCustomPoint.x, point.y - lastHandCustomPoint.y) > 0.02) {
      if (handCustomPath.length === 0) handCustomPath.push(lastHandCustomPoint);
      if (handCustomPath.length < 128) handCustomPath.push(point);
      lastHandCustomMovementAt = now;
      lastHandCustomPoint = point;
    }
  }

  function finishHandCustomGesture(now, force = false) {
    if (handCustomPath.length < 4) return;
    if (!force && now - lastHandCustomMovementAt < 650) return;
    dispatchCustomGesture(handCustomPath);
    handCustomPath = [];
    lastHandCustomMovementAt = 0;
  }

  function fingerIsExtended(points, tip, pip) {
    return points[tip].y < points[pip].y - 0.025;
  }

  function classifyHandPose(points) {
    const extended = [
      fingerIsExtended(points, 8, 6),
      fingerIsExtended(points, 12, 10),
      fingerIsExtended(points, 16, 14),
      fingerIsExtended(points, 20, 18)
    ];
    const pinchDistance = Math.hypot(
      points[4].x - points[8].x,
      points[4].y - points[8].y
    );
    if (pinchDistance < 0.07) return 'PINCH';
    if (extended.every(Boolean)) return 'OPEN PALM';
    if (extended.every(value => !value)) return 'FIST';
    return 'Hand detected';
  }

  function processHandFrame() {
    if (!handTracking || !handLandmarker || handVideo.readyState < HTMLMediaElement.HAVE_CURRENT_DATA) {
      if (handTracking) handFrameRequest = requestAnimationFrame(processHandFrame);
      return;
    }

    const now = performance.now();
    if (now - lastHandFrameAt < handTrackingInterval) {
      handFrameRequest = requestAnimationFrame(processHandFrame);
      return;
    }
    lastHandFrameAt = now;

    try {
      const result = handLandmarker.detectForVideo(handVideo, now);
      const points = result.landmarks?.[0];
      if (points) {
        steerOrbWithHand(points);
        if (customGestureRecording) {
          recordCustomGesturePoint(points);
          handStatus.innerText = 'Recording custom hand movement';
        } else {
          recordHandCustomMovement(points, now);
          handleHandPose(points, now);
          finishHandCustomGesture(now);
        }
      }
      else {
        if (!customGestureRecording) finishHandCustomGesture(now, true);
        handStatus.innerText = customGestureRecording ? 'No hand detected — keep one in view' : 'Show one hand';
        resetHandPose();
      }
    } catch (error) {
      console.error('Hand tracking frame failed:', error);
      handStatus.innerText = 'Tracking error — turn Hand off and retry';
      stopHandGestures();
      return;
    }

    if (handTracking) handFrameRequest = requestAnimationFrame(processHandFrame);
  }

  function handleHandPose(points, now) {
    const pose = classifyHandPose(points);
    const wristX = points[0].x;
    handMotionHistory.push({ x: wristX, time: now });
    handMotionHistory = handMotionHistory.filter(point => now - point.time <= 600);

    if (pose === 'OPEN PALM' && handMotionHistory.length > 1 && now - lastHandSwipeAt > 900) {
      const first = handMotionHistory[0];
      const movement = first.x - wristX;
      if (now - first.time > 160 && Math.abs(movement) > 0.22) {
        dispatchGesture(movement > 0 ? 'hand-wave-right' : 'hand-wave-left');
        orbPulse = 1;
        handStatus.innerText = movement > 0 ? 'Wave right' : 'Wave left';
        lastHandSwipeAt = now;
        handMotionHistory = [];
        lastHandPoseAction = 'OPEN PALM';
        handPoseCandidate = 'OPEN PALM';
        handPoseSince = now;
        return;
      }
    }

    if (pose !== handPoseCandidate) {
      handPoseCandidate = pose;
      handPoseSince = now;
      lastHandPoseAction = '';
      handStatus.innerText = pose;
      return;
    }
    if (now - handPoseSince < 550 || lastHandPoseAction === pose) return;

    lastHandPoseAction = pose;
    orbPulse = 1;
    if (pose === 'OPEN PALM') {
      dispatchGesture('hand-open');
      handStatus.innerText = 'Open palm';
    } else if (pose === 'FIST') {
      dispatchGesture('hand-fist');
      handStatus.innerText = 'Fist';
    } else if (pose === 'PINCH') {
      dispatchGesture('hand-pinch');
      handStatus.innerText = 'Pinch';
    }
  }

  // Gesture Engine: mouse drag, touch swipe, long press, double tap, and pinch.
  let gestureStart = null;
  let gesturePointers = new Map();
  let pinchStartDistance = 0;
  let pinchHandled = false;
  let longPressTimer = null;
  let lastTap = { time: 0, x: 0, y: 0 };

  function gestureTargetIsInteractive(target) {
    return target.closest('input, select, button, #logDrawer, #cmdDrawer, #gestureSettings, #conversationHistory');
  }

  function distanceBetweenPointers() {
    const points = [...gesturePointers.values()];
    if (points.length < 2) return 0;
    return Math.hypot(points[0].x - points[1].x, points[0].y - points[1].y);
  }

  function cancelLongPress() {
    if (longPressTimer) {
      clearTimeout(longPressTimer);
      longPressTimer = null;
    }
  }

  document.addEventListener('pointerdown', (e) => {
    if (gestureTargetIsInteractive(e.target)) return;
    try { e.target.setPointerCapture?.(e.pointerId); } catch (_) {}
    gesturePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });

    if (gesturePointers.size === 1) {
      gestureStart = {
        x: e.clientX,
        y: e.clientY,
        time: performance.now(),
        target: e.target
      };
      cancelLongPress();
      longPressTimer = setTimeout(() => {
        if (!gestureStart || gesturePointers.size !== 1) return;
        const dx = gesturePointers.values().next().value.x - gestureStart.x;
        const dy = gesturePointers.values().next().value.y - gestureStart.y;
        if (Math.abs(dx) < 12 && Math.abs(dy) < 12) {
          cancelLongPress();
          dispatchGesture('long-press');
          if ('vibrate' in navigator) navigator.vibrate(35);
        }
      }, 650);
    } else if (gesturePointers.size === 2) {
      gestureStart = null;
      cancelLongPress();
      pinchStartDistance = distanceBetweenPointers();
      pinchHandled = false;
    }
  });

  document.addEventListener('pointermove', (e) => {
    if (!gesturePointers.has(e.pointerId)) return;
    if (e.cancelable) e.preventDefault();
    gesturePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    cancelLongPress();

    if (gesturePointers.size === 2 && pinchStartDistance > 0) {
      const current = distanceBetweenPointers();
      const delta = current - pinchStartDistance;
      if (!pinchHandled && Math.abs(delta) > 55) {
        pinchHandled = true;
        dispatchGesture(delta > 0 ? 'pinch-out' : 'pinch-in');
        if ('vibrate' in navigator) navigator.vibrate(25);
      }
    }
  });

  document.addEventListener('pointerup', (e) => {
    if (!gestureStart && !gesturePointers.has(e.pointerId)) return;
    cancelLongPress();

    if (gesturePointers.size === 1 && gestureStart) {
      const dx = e.clientX - gestureStart.x;
      const dy = e.clientY - gestureStart.y;
      const elapsed = performance.now() - gestureStart.time;
      const absX = Math.abs(dx), absY = Math.abs(dy);
      if (absX > 65 && absX > absY) {
        dispatchGesture(dx > 0 ? 'swipe-right' : 'swipe-left');
        statusEl.innerText = dx > 0 ? 'SWIPE RIGHT' : 'SWIPE LEFT';
        setTimeout(() => statusEl.innerText = 'ONLINE', 650);
      } else if (absY > 65 && absY > absX) {
        dispatchGesture(dy < 0 ? 'swipe-up' : 'swipe-down');
      } else if (elapsed < 450 && Math.max(absX, absY) < 18) {
        const now = performance.now();
        const tapDistance = Math.hypot(e.clientX - lastTap.x, e.clientY - lastTap.y);
        if (now - lastTap.time < 330 && tapDistance < 40) {
          lastTap.time = 0;
          dispatchGesture('double-tap');
        } else {
          lastTap.time = now;
          lastTap.x = e.clientX;
          lastTap.y = e.clientY;
          if (e.target.closest('#orbZone') || e.target === document.body || e.target.id === 'sphereCanvas') {
            dispatchGesture('tap-orb');
          }
        }
      }
    }

    gesturePointers.delete(e.pointerId);
    if (gesturePointers.size === 0) {
      gestureStart = null;
    }
  });

  document.addEventListener('pointercancel', (e) => {
    cancelLongPress();
    gesturePointers.delete(e.pointerId);
    if (gesturePointers.size === 0) {
      gestureStart = null;
    }
  });
  document.addEventListener('contextmenu', (e) => {
    if (!gestureTargetIsInteractive(e.target)) e.preventDefault();
  });

  // TouchEvent fallback for older WebViews without Pointer Events.
  if (!window.PointerEvent) {
    let touchStart = null;
    let touchLongPress = null;
    let touchLastTap = { time: 0, x: 0, y: 0 };
    let touchPinchStartDistance = 0;
    let touchPinchHandled = false;
    document.addEventListener('touchstart', (e) => {
      if (gestureTargetIsInteractive(e.target)) return;
      if (e.touches.length === 2) {
        const a = e.touches[0], b = e.touches[1];
        touchPinchStartDistance = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
        touchPinchHandled = false;
        touchStart = null;
        clearTimeout(touchLongPress);
        return;
      }
      if (e.touches.length !== 1) return;
      const t = e.touches[0];
      touchStart = {
        x: t.clientX,
        y: t.clientY,
        time: performance.now(),
        target: e.target
      };
      clearTimeout(touchLongPress);
      touchLongPress = setTimeout(() => {
        if (touchStart) {
          dispatchGesture('long-press');
          if ('vibrate' in navigator) navigator.vibrate(35);
        }
        touchStart = null;
      }, 650);
    }, { passive: true });
    document.addEventListener('touchmove', (e) => {
      clearTimeout(touchLongPress);
      if (e.touches.length === 2) {
        const a = e.touches[0], b = e.touches[1];
        const distance = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
        const delta = distance - touchPinchStartDistance;
        if (!touchPinchHandled && Math.abs(delta) > 55) {
          touchPinchHandled = true;
          dispatchGesture(delta > 0 ? 'pinch-out' : 'pinch-in');
        }
      }
    }, { passive: true });
    document.addEventListener('touchend', (e) => {
      clearTimeout(touchLongPress);
      if (e.touches.length < 2) {
        touchPinchStartDistance = 0;
        touchPinchHandled = false;
      }
      if (!touchStart) return;
      const t = e.changedTouches[0];
      const dx = t.clientX - touchStart.x;
      const dy = t.clientY - touchStart.y;
      if (Math.abs(dx) > 65 && Math.abs(dx) > Math.abs(dy)) dispatchGesture(dx > 0 ? 'swipe-right' : 'swipe-left');
      else if (Math.abs(dy) > 65 && Math.abs(dy) > Math.abs(dx)) {
        dispatchGesture(dy < 0 ? 'swipe-up' : 'swipe-down');
      } else {
        const now = performance.now();
        const tapDistance = Math.hypot(t.clientX - touchLastTap.x, t.clientY - touchLastTap.y);
        if (now - touchLastTap.time < 330 && tapDistance < 40) {
          touchLastTap.time = 0;
          dispatchGesture('double-tap');
        } else {
          touchLastTap = { time: now, x: t.clientX, y: t.clientY };
          if (touchStart.target.closest('#orbZone') || touchStart.target === document.body || touchStart.target.id === 'sphereCanvas') {
            dispatchGesture('tap-orb');
          }
        }
      }
      touchStart = null;
    }, { passive: true });
  }

  function linkify(text) {
    const esc = String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    return esc.replace(/(https?:\/\/[^\s<>"')\]]+)/g, (url) => {
      const clean = url.replace(/[.,;:!?]+$/, '');
      const trail = url.slice(clean.length);
      return `<a href="${clean}" target="_blank" rel="noopener noreferrer" class="hud-link">${clean}</a>${trail}`;
    });
  }
  function displayInsideSphere(text, badge = null, rawData = null) {
    coreRespEl.innerHTML = '';
    if (badge) {
      const b = document.createElement('div'); b.className = 'badge'; b.innerText = badge;
      coreRespEl.appendChild(b); coreRespEl.appendChild(document.createElement('br'));
    }
    const span = document.createElement('span'); span.innerHTML = linkify(text); coreRespEl.appendChild(span);
    if (rawData) logDrawer.innerHTML = linkify(rawData);
  }
  function cancelSpeechPlayback() {
    speechGeneration++;
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
    if (activeSpeechAudio) {
      activeSpeechAudio.pause();
      activeSpeechAudio.removeAttribute('src');
      activeSpeechAudio.load();
      activeSpeechAudio = null;
    }
    if (activeSpeechUrl) {
      URL.revokeObjectURL(activeSpeechUrl);
      activeSpeechUrl = null;
    }
    coreActive = false;
    statusEl.innerText = 'ONLINE';
  }
  function playStartupChime() {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) return;
    const context = new AudioContextClass();
    const notes = [440, 659.25, 880];
    notes.forEach((frequency, index) => {
      const oscillator = context.createOscillator();
      const gain = context.createGain();
      const start = context.currentTime + index * 0.09;
      oscillator.type = 'sine';
      oscillator.frequency.setValueAtTime(frequency, start);
      gain.gain.setValueAtTime(0.0001, start);
      gain.gain.exponentialRampToValueAtTime(0.055, start + 0.015);
      gain.gain.exponentialRampToValueAtTime(0.0001, start + 0.22);
      oscillator.connect(gain);
      gain.connect(context.destination);
      oscillator.start(start);
      oscillator.stop(start + 0.24);
    });
    setTimeout(() => context.close().catch(() => {}), 700);
  }
  function reportVoiceError(message, generation) {
    if (generation !== speechGeneration) return;
    coreActive = false;
    statusEl.innerText = 'VOICE ERROR';
    statusEl.title = message;
    document.getElementById('ttsToggle').title = message;
    console.error('Agent voice playback failed:', message);
  }
  function speakWithBrowser(text, bcp47, generation, localError = '') {
    if (!('speechSynthesis' in window)) {
      reportVoiceError(`${localError} No browser speech engine is available.`.trim(), generation);
      return;
    }
    const synthesis = window.speechSynthesis;
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = bcp47;
    utter.rate = 1.0;
    utter.pitch = 1.15;
    const locale = bcp47.toLowerCase();
    const localeVoices = synthesis.getVoices().filter(voice =>
      voice.lang.toLowerCase() === locale || voice.lang.toLowerCase().startsWith(`${locale.split('-')[0]}-`)
    );
    const britishName = /female|woman|zira|samantha|victoria|karen|moira|tessa|susan|jenny|aria|jane|sara|heera|veena|lekha/i;
    utter.voice =
      (bcp47 === 'en-GB'
        ? localeVoices.find(voice => /UK|Great Britain|British|English/i.test(`${voice.name} ${voice.lang}`))
        : null) ||
      localeVoices.find(voice => britishName.test(voice.name)) ||
      localeVoices[0] ||
      null;
    utter.onstart = () => {
      if (generation !== speechGeneration) return;
      coreActive = true;
      statusEl.innerText = 'SPEAKING';
    };
    utter.onend = () => {
      if (generation !== speechGeneration) return;
      coreActive = false;
      statusEl.innerText = 'ONLINE';
    };
    utter.onerror = event => reportVoiceError(
      `${localError} Browser speech failed: ${event.error || 'unknown error'}`.trim(),
      generation
    );
    synthesis.speak(utter);
  }
  async function speak(text, bcp47) {
    if (!ttsEnabled) return;
    cancelSpeechPlayback();
    const generation = speechGeneration;
    const spokenOnly = text.split("\n\nFound Links:")[0].replace(/https?:\/\/\S+/g, '').replace(/[*#`]/g, '').trim();
    if (!spokenOnly) return;
    coreActive = true;
    statusEl.innerText = 'VOICE LOADING';
    try {
      const response = await fetch('/api/speak', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: spokenOnly, language: bcp47 })
      });
      if (!response.ok) {
        let detail = 'Local speech synthesis failed.';
        try {
          const error = await response.json();
          detail = error.detail || detail;
        } catch (_) {}
        throw new Error(detail);
      }
      if (generation !== speechGeneration) return;
      activeSpeechUrl = URL.createObjectURL(await response.blob());
      const audio = new Audio(activeSpeechUrl);
      activeSpeechAudio = audio;
      audio.preload = 'auto';
      audio.volume = 1;
      audio.onplay = () => {
        if (generation !== speechGeneration) return;
        coreActive = true;
        statusEl.innerText = 'SPEAKING';
        statusEl.title = '';
        document.getElementById('ttsToggle').title = '';
      };
      audio.onended = () => {
        if (generation !== speechGeneration) return;
        coreActive = false;
        statusEl.innerText = 'ONLINE';
        cancelSpeechPlayback();
      };
      audio.onerror = () => {
        if (generation !== speechGeneration) return;
        const mediaError = audio.error;
        activeSpeechAudio = null;
        if (activeSpeechUrl) {
          URL.revokeObjectURL(activeSpeechUrl);
          activeSpeechUrl = null;
        }
        speakWithBrowser(
          spokenOnly,
          bcp47,
          generation,
          `Local audio playback failed (media error ${mediaError?.code || 'unknown'}).`
        );
      };
      try {
        await audio.play();
      } catch (error) {
        if (generation !== speechGeneration) return;
        activeSpeechAudio = null;
        if (activeSpeechUrl) {
          URL.revokeObjectURL(activeSpeechUrl);
          activeSpeechUrl = null;
        }
        speakWithBrowser(spokenOnly, bcp47, generation, `Local audio playback failed (${error.name || 'playback error'}).`);
      }
    } catch (error) {
      if (generation !== speechGeneration) return;
      coreActive = false;
      speakWithBrowser(spokenOnly, bcp47, generation, error.message);
    }
  }
  function startVoice() {
    if (voiceRecording) {
      stopVoiceRecording();
      return;
    }
    if (voiceStarting) return;
    microphoneConsent.style.display = 'flex';
  }
  function closeMicrophoneConsent() {
    microphoneConsent.style.display = 'none';
  }
  async function beginVoiceRecording() {
    closeMicrophoneConsent();
    voiceStarting = true;
    voiceButton.disabled = true;
    statusEl.innerText = 'REQUESTING MIC';
    try {
      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error('Microphone access is unavailable in this runtime.');
      }

      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (!AudioContextClass) {
        throw new Error('Audio recording is unavailable in this browser.');
      }
      voiceContext = new AudioContextClass();

      const microphoneRequest = navigator.mediaDevices.getUserMedia({
        audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true }
      });
      try {
        const [stream] = await Promise.all([microphoneRequest, voiceContext.resume()]);
        voiceStream = stream;
      } catch (error) {
        microphoneRequest.then(stream => stream.getTracks().forEach(track => track.stop()), () => {});
        throw error;
      }

      const source = voiceContext.createMediaStreamSource(voiceStream);
      const processor = voiceContext.createScriptProcessor(4096, 1, 1);
      processor.onaudioprocess = (event) => {
        if (!voiceRecording) return;
        voiceChunks.push(new Float32Array(event.inputBuffer.getChannelData(0)));
        event.outputBuffer.getChannelData(0).fill(0);
      };
      source.connect(processor);
      processor.connect(voiceContext.destination);
      voiceSource = source;
      voiceProcessor = processor;
      voiceChunks = [];
      voiceRecording = true;
      voiceStarting = false;
      voiceButton.disabled = false;
      voiceButton.innerText = 'Stop';
      voiceButton.title = 'Stop recording and transcribe on this device';
      statusEl.innerText = 'LISTENING';
      voiceTimer = setTimeout(stopVoiceRecording, 20000);
    } catch (error) {
      voiceStarting = false;
      voiceRecording = false;
      await releaseVoiceInput();
      voiceButton.disabled = false;
      voiceButton.innerText = '🎤';
      voiceButton.title = error.message;
      statusEl.innerText = 'MIC ERROR';
      displayInsideSphere(`Microphone unavailable: ${error.message}`);
    }
  }
  function resampleMono(samples, inputRate, outputRate) {
    const outputLength = Math.floor(samples.length * outputRate / inputRate);
    const output = new Float32Array(outputLength);
    for (let i = 0; i < outputLength; i++) {
      const position = i * inputRate / outputRate;
      const left = Math.floor(position);
      const right = Math.min(left + 1, samples.length - 1);
      const fraction = position - left;
      output[i] = samples[left] * (1 - fraction) + samples[right] * fraction;
    }
    return output;
  }
  function encodeWav(samples, sampleRate) {
    const dataSize = samples.length * 2;
    const buffer = new ArrayBuffer(44 + dataSize);
    const view = new DataView(buffer);
    const writeText = (offset, text) => {
      for (let i = 0; i < text.length; i++) view.setUint8(offset + i, text.charCodeAt(i));
    };
    writeText(0, 'RIFF');
    view.setUint32(4, 36 + dataSize, true);
    writeText(8, 'WAVE');
    writeText(12, 'fmt ');
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, 1, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true);
    view.setUint16(32, 2, true);
    view.setUint16(34, 16, true);
    writeText(36, 'data');
    view.setUint32(40, dataSize, true);
    for (let i = 0; i < samples.length; i++) {
      const sample = Math.max(-1, Math.min(1, samples[i]));
      view.setInt16(44 + i * 2, sample < 0 ? sample * 32768 : sample * 32767, true);
    }
    return new Blob([buffer], { type: 'audio/wav' });
  }
  async function releaseVoiceInput() {
    if (voiceTimer !== null) clearTimeout(voiceTimer);
    voiceTimer = null;
    if (voiceProcessor) {
      voiceProcessor.onaudioprocess = null;
      voiceProcessor.disconnect();
    }
    if (voiceSource) voiceSource.disconnect();
    if (voiceStream) voiceStream.getTracks().forEach(track => track.stop());
    if (voiceContext && voiceContext.state !== 'closed') await voiceContext.close();
    voiceProcessor = null;
    voiceSource = null;
    voiceStream = null;
    voiceContext = null;
  }
  async function stopVoiceRecording() {
    if (!voiceRecording) return;
    voiceRecording = false;
    voiceButton.disabled = true;
    voiceButton.innerText = '...';
    statusEl.innerText = 'TRANSCRIBING';

    const sampleRate = voiceContext.sampleRate;
    const capturedChunks = voiceChunks;
    voiceChunks = [];
    try {
      const sampleCount = capturedChunks.reduce((total, chunk) => total + chunk.length, 0);
      const captured = new Float32Array(sampleCount);
      let offset = 0;
      for (const chunk of capturedChunks) {
        captured.set(chunk, offset);
        offset += chunk.length;
      }
      if (captured.length === 0) throw new Error('No audio was captured.');

      const samples = resampleMono(captured, sampleRate, 16000).slice(0, 20 * 16000);
      const wav = encodeWav(samples, 16000);
      await releaseVoiceInput();

      const [language] = document.getElementById('langSelect').value.split('|');
      const response = await fetch(`/api/transcribe?language=${encodeURIComponent(language)}`, {
        method: 'POST',
        headers: { 'Content-Type': 'audio/wav' },
        body: wav
      });
      let result;
      try {
        result = await response.json();
      } catch (_) {
        throw new Error(`Offline transcription failed (HTTP ${response.status}).`);
      }
      if (!response.ok) throw new Error(result.detail || 'Offline transcription failed.');
      if (!result.text) {
        statusEl.innerText = 'ONLINE';
        displayInsideSphere('No speech detected. Try again or type your message.');
      } else {
        sendMsg(result.text);
      }
    } catch (error) {
      statusEl.innerText = 'VOICE ERROR';
      displayInsideSphere(`Offline transcription failed: ${error.message}`);
    } finally {
      await releaseVoiceInput();
      voiceButton.disabled = false;
      voiceButton.innerText = '🎤';
      voiceButton.title = 'Offline speech input; click again to stop recording';
    }
  }
  async function sendMsg(overrideText = null) {
    const text = (overrideText || inputEl.value).trim();
    if (!text) return; inputEl.value = '';
    const conversation = activeConversation();
    if (!conversation) {
      displayInsideSphere('Unable to find the active conversation. Open Chats and start a new one.');
      return;
    }
    conversation.messages.push({ role: 'user', text });
    if (conversation.title === 'New conversation') {
      conversation.title = text.length > 48 ? `${text.slice(0, 45)}...` : text;
    }
    conversation.updatedAt = new Date().toISOString();
    saveConversations();
    renderConversation(conversation, true);
    const [bcp47, langName] = document.getElementById('langSelect').value.split('|');
    coreActive = true; statusEl.innerText = 'PROCESSING';
    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, language: langName, conversation_id: conversation.id })
      });
      let data;
      try {
        data = await res.json();
      } catch (_) {
        throw new Error(`Agent request failed (HTTP ${res.status}).`);
      }
      if (!res.ok) throw new Error(data.detail || `Agent request failed (HTTP ${res.status}).`);
      coreActive = false; statusEl.innerText = 'ONLINE';
      conversation.messages.push({
        role: 'assistant',
        text: data.reply,
        badge: data.tool_used
      });
      conversation.updatedAt = new Date().toISOString();
      saveConversations();
      if (activeConversationId === conversation.id) {
        renderConversation(conversation);
        logDrawer.innerHTML = data.raw_data ? linkify(data.raw_data) : 'No raw tool logs yet.';
        speak(data.reply, bcp47);
      }
    } catch (err) {
      coreActive = false;
      statusEl.innerText = 'OFFLINE';
      conversation.messages.push({ role: 'assistant', text: 'Error connecting to backend.' });
      conversation.updatedAt = new Date().toISOString();
      saveConversations();
      if (activeConversationId === conversation.id) renderConversation(conversation);
    }
  }
  const canvas = document.getElementById('sphereCanvas'), ctx = canvas.getContext('2d');
  let w, h, cx, cy, t = 0;
  let cursorX = 0, cursorY = 0;
  let targetTiltX = 0, targetTiltY = 0, tiltX = 0, tiltY = 0;
  let orbPulse = 0, orbHovered = false;
  function adjustOrbZoom(amount) {
    const wasHistoryZoomed = orbZoom >= historyZoomThreshold;
    orbZoom = amount === 1 ? 1 : Math.max(0.65, Math.min(1.8, orbZoom + amount));
    if (historyDotCount && wasHistoryZoomed !== (orbZoom >= historyZoomThreshold)) {
      renderConversation(activeConversation(), conversationPending);
    }
  }
  document.addEventListener('wheel', (event) => {
    if (event.target !== canvas && !event.target.closest('#orbZone')) return;
    if (event.target.closest('#coreResponse') && orbZoom >= historyZoomThreshold) return;
    event.preventDefault();
    adjustOrbZoom(event.deltaY < 0 ? 0.1 : -0.1);
  }, { passive: false });
  function resize() { w = canvas.width = window.innerWidth; h = canvas.height = window.innerHeight; cx = w / 2; cy = h / 2; }
  window.addEventListener('resize', resize); resize();
  cursorX = cx; cursorY = cy;

  document.addEventListener('pointermove', (e) => {
    cursorX = e.clientX;
    cursorY = e.clientY;
    targetTiltY = Math.max(-1, Math.min(1, (e.clientX - cx) / Math.max(cx, 1)));
    targetTiltX = Math.max(-1, Math.min(1, (cy - e.clientY) / Math.max(cy, 1)));
    orbHovered = Math.hypot(e.clientX - cx, e.clientY - cy) < Math.min(w, h) * 0.36;
  });
  document.addEventListener('pointerdown', (e) => {
    if (Math.hypot(e.clientX - cx, e.clientY - cy) < Math.min(w, h) * 0.36) orbPulse = 1;
  });
  window.addEventListener('blur', () => {
    targetTiltX = 0;
    targetTiltY = 0;
    orbHovered = false;
  });

  const particles = Array.from({ length: 65 }, () => ({
    angle: Math.random() * Math.PI * 2, radius: 90 + Math.random() * 140,
    speed: (Math.random() - 0.5) * 0.015, size: 1 + Math.random() * 2.2
  }));

  function drawRing(rx, ry, rotX, rotY, rotZ, lw, alpha, c) {
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rotZ); ctx.beginPath();
    for (let i = 0; i <= 100; i++) {
      const a = (i / 100) * Math.PI * 2;
      const x = Math.cos(a) * rx * Math.cos(rotY);
      const y = Math.sin(a) * ry * Math.cos(rotX) + Math.cos(a) * rx * Math.sin(rotX) * 0.35;
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    }
    ctx.strokeStyle = c.primary; ctx.globalAlpha = alpha; ctx.lineWidth = lw;
    ctx.shadowColor = c.secondary; ctx.shadowBlur = 22; ctx.stroke(); ctx.restore();
  }

  function animate() {
    ctx.clearRect(0, 0, w, h);
    const c = orbColors;
    const spd = coreActive ? 2.6 : 1.0; t += 0.014 * spd;
    tiltX += (targetTiltX - tiltX) * 0.055;
    tiltY += (targetTiltY - tiltY) * 0.055;
    handRingSpin *= handOrbActive ? 0.992 : 0.96;
    orbPulse = Math.max(0, orbPulse - 0.025);
    const r = Math.min(w, h) * 0.34 * orbZoom;
    const pulse = (coreActive ? Math.sin(t * 4) * 10 : Math.sin(t * 1.5) * 4) + orbPulse * 18 + (orbHovered ? 2 : 0);

    const grad = ctx.createRadialGradient(cx, cy, 4, cx, cy, r * 0.55 + pulse);
    grad.addColorStop(0, c.primary); grad.addColorStop(0.35, c.secondary); grad.addColorStop(1, 'transparent');
    ctx.fillStyle = grad; ctx.globalAlpha = coreActive ? 0.55 : (orbHovered ? 0.44 : 0.32) + orbPulse * 0.12;
    ctx.beginPath(); ctx.arc(cx, cy, r * 0.55 + pulse, 0, Math.PI * 2); ctx.fill();

    drawRing(r + pulse, r * 0.92, t * 0.9 + tiltX * 0.65, t * 0.5 + tiltY * 0.65, 0.4 + handRingSpin, 3.2 + orbPulse, 0.9, c);
    drawRing(r * 0.96, r + pulse, -t * 0.7 + tiltY * 0.55, t * 0.8 + tiltX * 0.55, -0.6 - handRingSpin * 0.75, 2.8, 0.85, c);
    drawRing(r * 1.04, r * 0.88, t * 0.6 + tiltX * 0.45, -t * 0.9 + tiltY * 0.45, 1.2 + handRingSpin * 0.5, 2.2, 0.75, c);
    drawRing(r * 0.78, r * 0.78, -t * 1.1 + tiltY * 0.35, -t * 0.4 + tiltX * 0.35, 0.1 - handRingSpin, 1.5, 0.5, c);
    drawRing(r * 1.18, r * 0.68, t * 0.45 - tiltX * 0.35, t * 0.72 + tiltY * 0.3, -1.05 + handRingSpin * 0.35, 1.8, 0.62, c);
    drawRing(r * 0.66, r * 1.16, -t * 0.58 + tiltY * 0.4, t * 0.32 - tiltX * 0.3, 0.82 - handRingSpin * 0.4, 1.7, 0.58, c);
    drawRing(r * 1.28, r * 0.96, t * 0.28 + tiltX * 0.25, -t * 0.38 + tiltY * 0.25, 0.22 + handRingSpin * 0.25, 1.3, 0.42, c);
    drawRing(r * 0.58, r * 0.58, -t * 0.82 - tiltY * 0.25, t * 0.64 + tiltX * 0.2, -0.38 - handRingSpin * 0.3, 1.2, 0.38, c);

    ctx.fillStyle = c.primary;
    ctx.shadowColor = c.secondary;
    ctx.shadowBlur = 7;
    for (let i = 0; i < historyDotPositions.length; i++) {
      const dot = historyDotPositions[i];
      const x = cx + dot.x * r;
      const y = cy + dot.y * r;
      ctx.globalAlpha = 0.42 + (i % 3) * 0.16;
      ctx.beginPath();
      ctx.arc(x, y, 1.15 + orbZoom * 0.2, 0, Math.PI * 2);
      ctx.fill();
    }

    particles.forEach(p => {
      p.angle += p.speed * spd;
      const baseX = cx + Math.cos(p.angle) * (p.radius * (r / 180));
      const baseY = cy + Math.sin(p.angle) * (p.radius * 0.55) + Math.sin(t + p.angle) * 14;
      const pull = orbHovered ? 0.08 : 0;
      const px = baseX + (cursorX - baseX) * pull;
      const py = baseY + (cursorY - baseY) * pull;
      ctx.fillStyle = c.primary; ctx.shadowColor = c.secondary; ctx.shadowBlur = 10;
      ctx.globalAlpha = 0.4 + Math.abs(Math.sin(t + p.angle)) * 0.6 + (orbHovered ? 0.12 : 0);
      ctx.beginPath(); ctx.arc(px, py, p.size, 0, Math.PI * 2); ctx.fill();
    });
    ctx.globalAlpha = 1;
    ctx.shadowBlur = 0;
    requestAnimationFrame(animate);
  }
  animate();
</script>
</body>
</html>
"""
