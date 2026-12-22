// Speech to text, shared by both pages. The recording is turned into words on this device (Whisper base.en via
// transformers.js); only the speech model itself is downloaded. The page passes its own way to show messages.
const TRANSFORMERS = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1";
const ASR_MODEL = "onnx-community/whisper-base.en_timestamped";
const PAUSE = 0.5;   // seconds of silence that starts a new utterance (same as audio_screen.py)
let asrPromise = null, modelMsg = () => {}, setStatus = () => {};
export function onSpeech(model, status) { modelMsg = model; setStatus = status; }

async function decodeTo16k(blob) {
  const buf = await blob.arrayBuffer();
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  const audio = await ctx.decodeAudioData(buf);
  ctx.close();
  const off = new OfflineAudioContext(1, Math.ceil(audio.duration * 16000), 16000);
  const src = off.createBufferSource();
  src.buffer = audio; src.connect(off.destination); src.start();
  return (await off.startRendering()).getChannelData(0);
}

// Download the speech model once (it is cached by the browser afterwards). Started early,
// when the Record tab opens or an audio file is chosen, so it is usually ready by Analyze.
export function loadASR() {
  if (!asrPromise) {
    asrPromise = (async () => {
      modelMsg("Getting the speech model ready (about 80 MB the first time)...");
      const { pipeline, env } = await import(TRANSFORMERS);
      // Serve the model from this site (web/models/, fetched by scripts/fetch_web_model.sh):
      // much faster than the Hugging Face CDN in some browsers, and still works on networks
      // that block huggingface.co. Falls back to Hugging Face if the local copy is missing.
      env.allowLocalModels = true;
      env.localModelPath = new URL("models/", location.href).href;
      // 8-bit weights (~80 MB, the same precision as the laptop app's int8 model). Without an
      // explicit dtype the browser can fetch the ~290 MB full-precision files.
      const files = {};
      const asr = await pipeline("automatic-speech-recognition", ASR_MODEL, {
        dtype: { encoder_model: "q8", decoder_model_merged: "q8" },
        device: "wasm",
        progress_callback: p => {
          if (p.status !== "progress" || !p.total) return;
          files[p.file] = [p.loaded, p.total];
          const [got, all] = Object.values(files).reduce((a, [l, t]) => [a[0] + l, a[1] + t], [0, 0]);
          modelMsg(`Downloading the speech model (first time only): ${Math.round(got / 1e6)} of ${Math.round(all / 1e6)} MB`);
        },
      });
      modelMsg("Speech model ready.");
      return asr;
    })();
    asrPromise.catch(e => { asrPromise = null; modelMsg("Could not load the speech model: " + (e.message || e) + ". Check the internet connection and try again."); });
  }
  return asrPromise;
}

export async function transcribe(blob) {
  const asr = await loadASR();
  setStatus("Transcribing on this device...");
  const out = await asr(await decodeTo16k(blob), { return_timestamps: "word", chunk_length_s: 30, stride_length_s: 5 });
  const utts = []; let cur = [], prevEnd = null;
  for (const c of out.chunks || []) {
    const w = c.text.trim(); if (!w) continue;
    const [s, e] = c.timestamp;
    const gap = prevEnd === null ? 0 : s - prevEnd;
    const endsSentence = cur.length && /[.!?]$/.test(cur[cur.length - 1]);
    if (cur.length && (gap > PAUSE || endsSentence)) { utts.push(cur.join(" ")); cur = []; }
    cur.push(w); prevEnd = e ?? s;
  }
  if (cur.length) utts.push(cur.join(" "));
  return utts.filter(u => /[a-zA-Z]/.test(u));
}

// One button that starts and stops the microphone, then hands over the recording.
export function recordButton(btn, idle, done) {
  let rec = null, chunks = [];
  btn.onclick = async () => {
    if (rec && rec.state !== "inactive") return rec.stop();
    let stream;
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
    catch { return setStatus("Microphone blocked. Allow microphone access and try again."); }
    rec = new MediaRecorder(stream); chunks = [];
    rec.ondataavailable = e => chunks.push(e.data);
    rec.onstop = () => {
      stream.getTracks().forEach(t => t.stop()); btn.classList.remove("rec"); btn.textContent = idle;
      const type = rec.mimeType || "audio/webm"; done(new File([new Blob(chunks, { type })], "recording", { type }));
    };
    rec.start(); btn.classList.add("rec"); btn.textContent = "Stop"; setStatus("Recording. Tap Stop when done.");
  };
}
