const talkButton = document.getElementById("talkButton");
const micLabel = document.getElementById("micLabel");
const askButton = document.getElementById("askButton");
const stopButton = document.getElementById("stopButton");
const questionInput = document.getElementById("questionInput");
const statusBox = document.getElementById("statusBox");
const statusText = document.getElementById("statusText");
const assistantName = document.getElementById("assistantName");
const servicePill = document.getElementById("servicePill");
const errorMessage = document.getElementById("errorMessage");
const successMessage = document.getElementById("successMessage");
const conversationLog = document.getElementById("conversationLog");
const greetingText = document.getElementById("greetingText");
const listenHint = document.getElementById("listenHint");

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const sessionId = `browser-${Date.now()}`;
const history = [];

let recognition = null;
let listening = false;
let speaking = false;
let greeting = "Hi, this is Nora.ai. Ask me anything, and I will explain it.";

function showBanner(element, message) {
    element.textContent = message;
    element.classList.remove("hidden");
}

function hideBanners() {
    errorMessage.classList.add("hidden");
    successMessage.classList.add("hidden");
}

function updateStatus(status, type = "ready") {
    statusText.textContent = status;
    statusBox.classList.remove("calling", "error");
    if (type === "calling") statusBox.classList.add("calling");
    if (type === "error") statusBox.classList.add("error");
}

function addMessage(role, text) {
    const article = document.createElement("article");
    const label = document.createElement("span");
    const body = document.createElement("p");
    label.textContent = role === "user" ? "You" : "Nora.ai";
    body.textContent = text;
    article.appendChild(label);
    article.appendChild(body);
    conversationLog.appendChild(article);
    conversationLog.scrollTop = conversationLog.scrollHeight;
}

function speak(text) {
    return new Promise((resolve) => {
        if (!window.speechSynthesis) {
            resolve();
            return;
        }
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = "en-IN";
        utterance.rate = 1;
        speaking = true;
        let finished = false;
        const done = () => {
            if (finished) return;
            finished = true;
            speaking = false;
            resolve();
        };
        utterance.onend = done;
        utterance.onerror = done;
        window.speechSynthesis.speak(utterance);
        const timeoutMs = Math.min(20000, Math.max(4000, text.length * 70));
        setTimeout(done, timeoutMs);
    });
}

async function loadUserInfo() {
    try {
        const response = await fetch("/api/user-info");
        const data = await response.json();
        if (!data.success) throw new Error(data.error || "Could not load agent info");

        assistantName.textContent = data.assistant_name || "Nora.ai";
        greeting = data.greeting || greeting;
        greetingText.textContent = greeting;
        servicePill.textContent = "Free browser mode";
        servicePill.classList.remove("warn");

        if (!SpeechRecognition) {
            listenHint.textContent = "This browser cannot listen. Type your question instead. Chrome or Edge can use the mic.";
        }
    } catch (error) {
        servicePill.textContent = "Service unavailable";
        servicePill.classList.add("warn");
        showBanner(errorMessage, "Could not reach the voice agent service.");
    }
}

async function askNora(message) {
    const text = (message || "").trim();
    if (!text) {
        updateStatus("Ask a question first", "error");
        showBanner(errorMessage, "Please say or type a question.");
        return;
    }

    hideBanners();
    addMessage("user", text);
    history.push({ role: "user", content: text });
    questionInput.value = "";
    updateStatus("Explaining...", "calling");
    askButton.disabled = true;
    talkButton.disabled = true;

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message: text,
                history,
                session_id: sessionId,
            }),
        });
        const data = await response.json();
        if (!data.success) {
            throw new Error(data.error || "Could not get an answer");
        }

        addMessage("assistant", data.reply);
        history.push({ role: "assistant", content: data.reply });
        updateStatus(data.ended ? "Conversation ended" : "Speaking the answer...", data.ended ? "ready" : "calling");
        await speak(data.reply);

        if (data.ended) {
            stopListening();
            updateStatus("Ready. Ask me anything.", "ready");
        } else {
            updateStatus("Ready. Ask another question.", "ready");
        }
    } catch (error) {
        updateStatus("Could not answer", "error");
        showBanner(errorMessage, error.message || "Failed to get an explanation.");
    } finally {
        askButton.disabled = false;
        talkButton.disabled = false;
    }
}

function setupRecognition() {
    if (!SpeechRecognition) return null;
    const instance = new SpeechRecognition();
    instance.lang = "en-IN";
    instance.interimResults = false;
    instance.continuous = false;

    instance.onstart = () => {
        listening = true;
        talkButton.classList.add("listening");
        micLabel.textContent = "Listening...";
        stopButton.classList.remove("hidden");
        updateStatus("Listening. Ask your question.", "calling");
    };

    instance.onresult = (event) => {
        const said = event.results[0][0].transcript;
        askNora(said);
    };

    instance.onerror = (event) => {
        listening = false;
        talkButton.classList.remove("listening");
        micLabel.textContent = "Tap to talk";
        if (event.error === "not-allowed") {
            updateStatus("Microphone blocked", "error");
            showBanner(errorMessage, "Please allow microphone access, or type your question.");
        } else if (event.error !== "aborted") {
            updateStatus("Could not hear that", "error");
            showBanner(errorMessage, "I could not hear you. Try again or type the question.");
        }
    };

    instance.onend = () => {
        listening = false;
        talkButton.classList.remove("listening");
        micLabel.textContent = "Tap to talk";
        if (!speaking) stopButton.classList.add("hidden");
    };

    return instance;
}

function startListening() {
    hideBanners();
    if (!recognition) {
        updateStatus("Mic not supported", "error");
        showBanner(errorMessage, "This browser cannot use the microphone. Type your question instead.");
        return;
    }
    if (listening) {
        recognition.stop();
        return;
    }
    try {
        recognition.start();
    } catch (error) {
        updateStatus("Mic is busy", "error");
    }
}

function stopListening() {
    if (recognition && listening) recognition.stop();
    if (window.speechSynthesis) window.speechSynthesis.cancel();
    speaking = false;
    stopButton.classList.add("hidden");
    updateStatus("Stopped. Ask me anything.", "ready");
}

talkButton.addEventListener("click", startListening);
stopButton.addEventListener("click", stopListening);
askButton.addEventListener("click", () => askNora(questionInput.value));
questionInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") askNora(questionInput.value);
});

document.addEventListener("DOMContentLoaded", async () => {
    recognition = setupRecognition();
    await loadUserInfo();
    await speak(greeting);
});
