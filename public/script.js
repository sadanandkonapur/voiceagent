const talkButton = document.getElementById("talkButton");
const micLabel = document.getElementById("micLabel");
const askButton = document.getElementById("askButton");
const stopButton = document.getElementById("stopButton");
const retryButton = document.getElementById("retryButton");
const questionInput = document.getElementById("questionInput");
const statusBox = document.getElementById("statusBox");
const statusText = document.getElementById("statusText");
const assistantName = document.getElementById("assistantName");
const servicePill = document.getElementById("servicePill");
const errorMessage = document.getElementById("errorMessage");
const conversationLog = document.getElementById("conversationLog");
const greetingText = document.getElementById("greetingText");
const listenHint = document.getElementById("listenHint");
const clearButton = document.getElementById("clearButton");
const suggestions = document.getElementById("suggestions");
const greetingBubble = conversationLog.firstElementChild;
const app = document.querySelector(".app");
const modeButton = document.getElementById("modeButton");

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const newSessionId = () => `browser-${window.crypto?.randomUUID?.() || Date.now()}`;
let sessionId = newSessionId();
let chatNumber = 0; // goes up on every clear, so late answers are dropped
const history = [];
let pendingRequest = null;
let failedQuestion = null;
let questionNumber = 0;

let mic = null;
let listening = false;
let speaking = false;
let speechStarted = false; // true once the current speech has really begun
let busy = false;
// Each new speech gets a number, so an older one knows to stop.
let speechRun = 0;
let micTimer = null;
const MAX_MIC_RETRIES = 2;
let handsFree = false; // keep listening after each answer until stopped
const SILENCE_MS = 1200; // this long a pause means the person has finished
let greeting = "Hi, this is Nora.ai. Ask me anything, and I will explain it.";

function showBanner(element, message) {
    element.textContent = message;
    element.classList.remove("hidden");
}

function hideBanners() {
    errorMessage.classList.add("hidden");
}

function updateStatus(status, type = "ready") {
    statusText.textContent = status;
    statusBox.classList.remove("calling", "error");
    if (type === "calling") statusBox.classList.add("calling");
    if (type === "error") statusBox.classList.add("error");
}

// Glide between the start screen and the chat where the browser supports it.
function changePage(change) {
    if (!document.startViewTransition) {
        change();
        return;
    }
    // Skipped transitions (a hidden tab, or two in a row) still apply the change.
    document.startViewTransition(change).ready.catch(() => {});
}

function addMessage(role, text) {
    const article = document.createElement("article");
    const label = document.createElement("span");
    const body = document.createElement("p");
    article.className = role;
    if (role === "user" && !app.classList.contains("started")) {
        changePage(() => app.classList.add("started"));
    }
    label.textContent = role === "user" ? "You" : "Nora.ai";
    body.textContent = text;
    article.appendChild(label);
    article.appendChild(body);
    conversationLog.appendChild(article);
    conversationLog.scrollTop = conversationLog.scrollHeight;
    return article;
}

const synth = window.speechSynthesis;
const isAndroid = /android/i.test(navigator.userAgent);
const START_MS = 4000; // a voice that has not started by now is not going to
let currentUtterance = null; // kept here, or some browsers drop it before it ends

// Phones only allow speech that begins with a tap. The answer arrives later,
// so a silent utterance inside the first tap unlocks the voice for it.
function unlockSpeech() {
    document.removeEventListener("click", unlockSpeech, true);
    document.removeEventListener("keydown", unlockSpeech, true);
    if (!synth || speechStarted) return; // already allowed to talk
    synth.cancel(); // a greeting the phone blocked may still be waiting
    const silent = new SpeechSynthesisUtterance(" ");
    silent.volume = 0;
    synth.speak(silent);
}

// iPhones can keep the sound quiet after the mic was used, until told otherwise.
function setAudioMode(type) {
    try {
        if (navigator.audioSession) navigator.audioSession.type = type;
    } catch (error) {
        // Not supported here; the browser decides by itself.
    }
}

const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
// Lets one open tab silence the others, so two copies of Nora.ai never talk together.
const otherTabs = window.BroadcastChannel ? new BroadcastChannel("nora-voice") : null;

// Browsers load their voice list a moment after the page opens.
const voicesReady = new Promise((resolve) => {
    if (!synth || synth.getVoices().length) {
        resolve();
        return;
    }
    synth.addEventListener("voiceschanged", resolve, { once: true });
    setTimeout(resolve, 1500);
});

function voiceScore(voice) {
    let score = 0;
    if (/natural|neural/i.test(voice.name)) score += 100; // Microsoft Edge's human-like voices
    if (/google/i.test(voice.name)) score += 50; // Chrome's online voices
    if (/en[-_]IN/i.test(voice.lang)) score += 10;
    if (/neerja|aria|jenny|sonia|female|zira|samantha/i.test(voice.name)) score += 5;
    return score;
}

function pickVoice() {
    // Android lists voices that are not installed, and those stay silent.
    if (isAndroid) return null;
    const english = synth.getVoices().filter((voice) => /^en([-_]|$)/i.test(voice.lang));
    return english.sort((a, b) => voiceScore(b) - voiceScore(a))[0] || null;
}

// Short pieces sound better, and Chrome can cut off one long piece halfway.
function splitForSpeech(text) {
    // A sentence ends at a mark followed by a space, so "Nora.ai" and "3.5" stay whole.
    const sentences = text.match(/\S[\s\S]*?(?:[.!?]+(?=\s|$)|$)\s*/g) || [text];
    const chunks = [];
    for (const sentence of sentences) {
        const last = chunks.length - 1;
        // The first sentence stays on its own so the voice starts sooner.
        if (last >= 1 && chunks[last].length + sentence.length <= 180) {
            chunks[last] += sentence;
        } else {
            chunks.push(sentence);
        }
    }
    return chunks;
}

// Resolves to "done", "blocked" (needs a tap first) or "failed" (no sound came out).
function sayOnce(text, voice, lang) {
    return new Promise((resolve) => {
        const utterance = new SpeechSynthesisUtterance(text);
        if (voice) utterance.voice = voice;
        utterance.lang = lang;
        utterance.rate = 1.1;
        let started = false;
        const startTimer = setTimeout(() => finish("failed"), START_MS);
        // Some browsers never report the end, so do not wait forever.
        const endTimer = setTimeout(() => finish("done"), START_MS + 5000 + text.length * 100);
        function finish(result) {
            clearTimeout(startTimer);
            clearTimeout(endTimer);
            utterance.onstart = utterance.onend = utterance.onerror = null;
            resolve(result);
        }
        utterance.onstart = () => {
            if (utterance !== currentUtterance) return;
            started = true;
            speechStarted = true;
            showSpeaking(true);
            clearTimeout(startTimer);
        };
        utterance.onend = () => finish("done");
        utterance.onerror = (event) => {
            if (event.error === "not-allowed") finish("blocked");
            else finish(started ? "done" : "failed");
        };
        currentUtterance = utterance;
        synth.speak(utterance);
        synth.resume(); // phones can leave speech paused after a screen lock
    });
}

let useDeviceVoice = false; // set once the preferred voice turns out to be silent

async function sayChunk(text, voice, run) {
    if (useDeviceVoice) return sayOnce(text, null, "en-US");
    const lang = voice ? voice.lang.replace("_", "-") : "en-IN";
    const result = await sayOnce(text, voice, lang);
    if (result !== "failed" || run !== speechRun) return result;
    // The chosen voice made no sound. Try once more with the device's own voice.
    synth.cancel();
    await pause(150);
    if (run !== speechRun) return result;
    const retry = await sayOnce(text, null, "en-US");
    if (retry === "done" && run === speechRun) useDeviceVoice = true;
    return retry;
}

// The mic button shows sound bars while the answer plays; tapping it interrupts.
function showSpeaking(on) {
    app.classList.toggle("speaking", on);
    if (!listening) micLabel.textContent = on ? "Tap to interrupt" : "Tap to talk";
}

function stopSpeaking() {
    showSpeaking(false);
    speechRun += 1;
    speaking = false;
    speechStarted = false;
    currentUtterance = null;
    if (synth) synth.cancel();
    stopButton.classList.add("hidden");
}

// Resolves to false if something else interrupted this speech.
async function speak(text, isGreeting = false) {
    if (!synth) {
        // Browsers inside apps such as WhatsApp or Instagram may have no voice.
        if (!isGreeting) showBanner(errorMessage, "This browser cannot speak. Open this page in Chrome or Safari to hear the answer.");
        return true;
    }
    stopSpeaking();
    const run = speechRun;
    if (otherTabs) otherTabs.postMessage("stop");
    setAudioMode("playback");
    await voicesReady;
    await pause(100); // phones can drop speech that starts right after a cancel
    if (run !== speechRun) return false;

    const voice = pickVoice();
    if (voice) listenHint.title = `Voice: ${voice.name}`;
    speaking = true;
    stopButton.classList.remove("hidden");
    for (const chunk of splitForSpeech(text)) {
        const result = await sayChunk(chunk, voice, run);
        if (run !== speechRun) return false;
        if (result !== "done") {
            synth.cancel();
            // The greeting is expected to be blocked on phones until the first tap.
            if (!isGreeting) showBanner(errorMessage, "Your device did not play the voice. Turn up the media volume, switch off silent mode, and try again.");
            break;
        }
    }
    speaking = false;
    showSpeaking(false);
    stopButton.classList.add("hidden");
    return true;
}

async function loadUserInfo() {
    try {
        const response = await fetch("/api/user-info");
        const data = await response.json();
        if (!data.success) throw new Error(data.error || "Could not load agent info");

        assistantName.textContent = data.assistant_name || "Nora.ai";
        greeting = data.greeting || greeting;
        greetingText.textContent = greeting;
        servicePill.textContent = "Online";
        servicePill.classList.remove("warn");

        if (!SpeechRecognition) {
            setTypingMode(true);
            modeButton.classList.add("hidden");
            showBanner(errorMessage, "This browser cannot listen. Type your question, or open Chrome or Edge to talk.");
        }
    } catch (error) {
        servicePill.textContent = "Service unavailable";
        servicePill.classList.add("warn");
        showBanner(errorMessage, "Could not reach the voice agent service.");
    }
}

async function requestAnswer(question, chat) {
    // A response can be lost after the server has saved it. Reuse the same
    // request ID and context so the retry still represents one question.
    const body = JSON.stringify({
        message: question.text,
        request_id: question.id,
        session_id: sessionId,
        history: history.slice(-14),
    });
    for (let attempt = 0; attempt < 2; attempt++) {
        const controller = new AbortController();
        pendingRequest = controller;
        const timeout = setTimeout(() => controller.abort(), 25000);
        try {
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body,
                signal: controller.signal,
            });
            if (response.ok) return await response.json();
            if (![408, 500, 502, 503, 504].includes(response.status)) {
                const data = await response.json().catch(() => null);
                return { success: false, error: data?.error || "Nora could not process this question." };
            }
        } catch (error) {
            // A dropped connection can fail either fetch or reading the body.
            if (chat !== chatNumber) return;
        } finally {
            clearTimeout(timeout);
            if (pendingRequest === controller) pendingRequest = null;
        }
        if (chat !== chatNumber || attempt === 1) break;
        updateStatus("Reconnecting...", "calling");
        await pause(750);
        if (chat !== chatNumber) return;
    }
    throw new Error("Couldn't load the answer. Check your connection and tap Retry.");
}

async function askNora(message, byVoice = false) {
    const text = (message || "").trim();
    if (busy) return; // one question at a time, or two answers play over each other
    if (!text) {
        updateStatus("Ask a question first", "error");
        showBanner(errorMessage, "Please say or type a question.");
        return;
    }

    busy = true;
    const chat = chatNumber;
    if (!byVoice) cancelMic();
    stopSpeaking();
    hideBanners();
    const retry = failedQuestion?.text === text;
    const question = retry ? failedQuestion : { text, id: `${sessionId}-${++questionNumber}` };
    failedQuestion = null;
    retryButton.classList.add("hidden");
    if (!retry) addMessage("user", text);
    if (questionInput.value.trim() === text) questionInput.value = "";
    updateStatus("Explaining...", "calling");
    askButton.disabled = true;
    talkButton.disabled = true;
    const typing = addMessage("assistant", "");
    typing.classList.add("typing");

    let data;
    try {
        data = await requestAnswer(question, chat);
        if (chat !== chatNumber) return; // cleared while waiting
        if (!data?.success || !data.reply) {
            throw new Error(data?.error || "Could not get an answer");
        }
    } catch (error) {
        if (chat !== chatNumber) return;
        handsFree = false;
        failedQuestion = question;
        retryButton.classList.remove("hidden");
        updateStatus("Could not answer", "error");
        showBanner(errorMessage, error.message);
        return;
    } finally {
        typing.remove();
        if (chat === chatNumber) {
            busy = false;
            askButton.disabled = false;
            talkButton.disabled = false;
        }
    }

    addMessage("assistant", data.reply);
    history.push({ role: "user", content: text }, { role: "assistant", content: data.reply });
    updateStatus(data.ended ? "Conversation ended" : "Speaking the answer...", data.ended ? "ready" : "calling");
    if (data.ended) handsFree = false;
    try {
        if (await speak(data.reply)) {
            updateStatus(data.ended ? "Ready. Ask me anything." : "Ready. Ask another question.", "ready");
            if (handsFree) {
                // Playback finished, but some phones leave the speaking flag set.
                if (synth && synth.speaking) synth.cancel();
                setAudioMode("auto");
                scheduleMic();
            }
        }
    } catch (error) {
        if (chat !== chatNumber) return;
        stopSpeaking();
        handsFree = false;
        updateStatus("Could not play the answer", "error");
        showBanner(errorMessage, "You can read the answer in the chat.");
    }
}

// Join the pieces the mic returns into one sentence.
function joinHeard(results) {
    let text = "";
    for (const result of Array.from(results)) {
        const part = result[0].transcript.trim();
        // Some browsers repeat everything said so far in each new piece.
        text = part.toLowerCase().startsWith(text.toLowerCase()) ? part : `${text} ${part}`.trim();
    }
    return text;
}

function releaseMic() {
    clearTimeout(micTimer);
    mic = null;
    listening = false;
    talkButton.classList.remove("listening");
    micLabel.textContent = "Tap to talk";
    if (!speaking) stopButton.classList.add("hidden");
}

function cancelMic() {
    handsFree = false;
    const previous = mic;
    releaseMic(); // ignore any events delivered by abort()
    if (previous) previous.instance.abort();
}

function scheduleMic(attempt = 0) {
    if (!handsFree) return;
    if (attempt > MAX_MIC_RETRIES) {
        handsFree = false;
        updateStatus("Tap to talk when you are ready.");
        return;
    }
    updateStatus("Starting microphone...", "calling");
    stopButton.classList.remove("hidden");
    clearTimeout(micTimer);
    micTimer = setTimeout(() => openMic(attempt, true), attempt ? 600 : 350);
}

function openMic(attempt = 0, automatic = false) {
    if (!handsFree || busy || speaking || mic) return;
    // Give each question its own recognizer. A late end from the previous
    // question must never submit or close the new one.
    const instance = new SpeechRecognition();
    let heard = "";
    let stopping = false;
    mic = { instance, finish };
    instance.lang = "en-IN";
    instance.interimResults = true;
    instance.continuous = !isAndroid;

    function complete() {
        if (mic?.instance !== instance) return;
        releaseMic();
        if (heard) askNora(heard, true);
        else scheduleMic(attempt + 1);
    }

    function timeout() {
        if (mic?.instance !== instance) return;
        complete();
        instance.abort();
    }

    function finish() {
        if (stopping || mic?.instance !== instance) return;
        stopping = true;
        clearTimeout(micTimer);
        // Allow a final transcript, but don't lose the question if end never fires.
        micTimer = setTimeout(timeout, 1000);
        instance.stop();
    }

    instance.onstart = () => {
        if (mic?.instance !== instance || stopping || heard) return;
        clearTimeout(micTimer);
        listening = true;
        talkButton.classList.add("listening");
        micLabel.textContent = "Listening...";
        stopButton.classList.remove("hidden");
        updateStatus("Listening. Speak, then pause.", "calling");
    };

    instance.onresult = (event) => {
        if (mic?.instance !== instance || speaking || busy) return;
        const transcript = joinHeard(event.results);
        if (!transcript) return;
        heard = transcript;
        updateStatus(heard, "calling");
        if (stopping) return;
        clearTimeout(micTimer);
        micTimer = setTimeout(finish, SILENCE_MS);
    };

    instance.onerror = (event) => {
        if (mic?.instance !== instance) return;
        if (["no-speech", "aborted", "audio-capture"].includes(event.error)) {
            complete();
            return;
        }
        releaseMic();
        handsFree = false;
        if (event.error === "not-allowed" || event.error === "service-not-allowed") {
            if (automatic) {
                updateStatus("Tap the mic to continue.");
            } else {
                setTypingMode(true);
                updateStatus("Microphone blocked", "error");
                showBanner(errorMessage, "Please allow microphone access, or type your question.");
            }
        } else {
            updateStatus("Could not hear that", "error");
            showBanner(errorMessage, "I could not hear you. Try again or type the question.");
        }
    };

    instance.onend = complete;
    setAudioMode("auto");
    stopButton.classList.remove("hidden");
    // Don't time out a first tap while the permission dialog is still open.
    if (automatic) micTimer = setTimeout(timeout, START_MS);
    try {
        instance.start();
    } catch (error) {
        if (error.name === "NotAllowedError") instance.onerror({ error: "not-allowed" });
        else complete();
    }
}

function startListening() {
    hideBanners();
    if (!SpeechRecognition) {
        updateStatus("Mic not supported", "error");
        showBanner(errorMessage, "This browser cannot use the microphone. Type your question instead.");
        return;
    }
    if (mic) {
        if (listening) mic.finish();
        else stopListening();
        return;
    }
    clearTimeout(micTimer);
    stopSpeaking(); // otherwise the mic hears Nora.ai's own voice
    handsFree = true;
    openMic();
}

function stopListening() {
    cancelMic();
    stopSpeaking();
    updateStatus("Stopped. Ask me anything.", "ready");
}

// Talking is the default; the text box is for people who choose to type.
function setTypingMode(typing) {
    app.classList.toggle("typing-mode", typing);
    modeButton.textContent = typing ? "Talk instead" : "Type instead";
    if (typing) {
        cancelMic();
        updateStatus("Ready. Ask me anything.", "ready");
        questionInput.focus();
    }
}

function clearChat() {
    chatNumber += 1;
    pendingRequest?.abort();
    failedQuestion = null;
    retryButton.classList.add("hidden");
    stopListening();
    // Ask the server to forget this chat too.
    fetch("/api/clear", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId }),
    }).catch(() => {});
    sessionId = newSessionId();
    history.length = 0;
    busy = false;
    askButton.disabled = false;
    talkButton.disabled = false;
    conversationLog.replaceChildren(greetingBubble);
    changePage(() => {
        // A new question may have been asked before the page changed.
        if (!busy) app.classList.remove("started");
    });
    questionInput.value = "";
    hideBanners();
    updateStatus("Chat cleared. Ask me anything.", "ready");
}

// Keep the newest message in view when the controls grow or the keyboard opens.
if (window.ResizeObserver) {
    new ResizeObserver(() => {
        conversationLog.scrollTop = conversationLog.scrollHeight;
    }).observe(conversationLog);
}

// Nora's eyes follow the pointer.
const robot = document.getElementById("robot");
document.addEventListener("pointermove", (event) => {
    const box = robot.getBoundingClientRect();
    const look = (distance) => Math.max(-1, Math.min(1, distance / 400)).toFixed(2);
    robot.style.setProperty("--look-x", look(event.clientX - (box.left + box.width / 2)));
    robot.style.setProperty("--look-y", look(event.clientY - (box.top + box.height * 0.35)));
});

clearButton.addEventListener("click", clearChat);
retryButton.addEventListener("click", () => {
    if (failedQuestion) askNora(failedQuestion.text);
});
modeButton.addEventListener("click", () => setTypingMode(!app.classList.contains("typing-mode")));
suggestions.addEventListener("click", (event) => {
    if (event.target.tagName === "BUTTON") askNora(event.target.textContent);
});
if (otherTabs) otherTabs.onmessage = stopListening;
window.addEventListener("pagehide", stopListening);
document.addEventListener("click", unlockSpeech, true);
document.addEventListener("keydown", unlockSpeech, true);
talkButton.addEventListener("click", startListening);
stopButton.addEventListener("click", stopListening);
askButton.addEventListener("click", () => askNora(questionInput.value));
questionInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") askNora(questionInput.value);
});

document.addEventListener("DOMContentLoaded", async () => {
    const run = speechRun;
    await loadUserInfo();
    if (run === speechRun) await speak(greeting, true);
});
