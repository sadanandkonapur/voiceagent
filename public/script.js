const callButton = document.getElementById("callButton");
const endCallButton = document.getElementById("endCallButton");
const customerNumberInput = document.getElementById("customerNumber");
const statusBox = document.getElementById("statusBox");
const statusText = document.getElementById("statusText");
const yourNumberDisplay = document.getElementById("yourNumber");
const assistantName = document.getElementById("assistantName");
const servicePill = document.getElementById("servicePill");
const errorMessage = document.getElementById("errorMessage");
const successMessage = document.getElementById("successMessage");
const webhookHint = document.getElementById("webhookHint");
const callSidDisplay = document.getElementById("callSid");
const callDurationDisplay = document.getElementById("callDuration");
const callStateDisplay = document.getElementById("callState");
const lastUserDisplay = document.getElementById("lastUser");
const lastAiDisplay = document.getElementById("lastAi");
const recentCallsList = document.getElementById("recentCalls");
const dialpad = document.getElementById("dialpad");

let currentCallSid = null;
let callStartTime = null;
let callDurationInterval = null;

function digitsOnly(value) {
    return (value || "").replace(/\D/g, "").slice(-10);
}

function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}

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

async function loadUserInfo() {
    try {
        const response = await fetch("/api/user-info");
        const data = await response.json();
        if (!data.success) throw new Error(data.error || "Could not load agent info");

        assistantName.textContent = data.assistant_name || "Sandy";
        yourNumberDisplay.textContent = data.user_phone_number || "Caller ID not set";

        if (data.twilio_configured) {
            servicePill.textContent = data.webhooks_ready ? "Ready for live calls" : "Local mode";
            servicePill.classList.toggle("warn", !data.webhooks_ready);
        } else {
            servicePill.textContent = "Twilio keys missing";
            servicePill.classList.add("warn");
        }

        webhookHint.textContent = data.webhooks_ready
            ? `Webhook URL: ${data.public_url}`
            : "Two-way conversation needs a public HTTPS URL. Deploy the app, or set PUBLIC_URL / ngrok for local tests.";
    } catch (error) {
        servicePill.textContent = "Service unavailable";
        servicePill.classList.add("warn");
        showBanner(errorMessage, "Could not reach the voice agent service.");
    }
}

async function loadRecentCalls() {
    try {
        const response = await fetch("/api/calls");
        const data = await response.json();
        const calls = data.calls || [];
        if (!calls.length) {
            recentCallsList.innerHTML = '<li class="empty">No calls yet.</li>';
            return;
        }
        recentCallsList.innerHTML = calls.map((call) => `
            <li>
                <span>${call.customer_number || "Unknown"}</span>
                <span>${call.status || "queued"}</span>
            </li>
        `).join("");
    } catch (error) {
        recentCallsList.innerHTML = '<li class="empty">Could not load recent calls.</li>';
    }
}

function startDurationTimer() {
    if (callDurationInterval) clearInterval(callDurationInterval);
    callDurationInterval = setInterval(() => {
        if (!callStartTime) return;
        const elapsed = Math.floor((Date.now() - callStartTime) / 1000);
        callDurationDisplay.textContent = formatTime(elapsed);
    }, 1000);
}

function resetCallState() {
    currentCallSid = null;
    callStartTime = null;
    if (callDurationInterval) clearInterval(callDurationInterval);
    callButton.disabled = false;
    endCallButton.disabled = false;
    endCallButton.classList.add("hidden");
    customerNumberInput.disabled = false;
    callSidDisplay.textContent = "—";
    callDurationDisplay.textContent = "00:00";
    callStateDisplay.textContent = "Idle";
}

async function startCall() {
    hideBanners();
    const customerNumber = digitsOnly(customerNumberInput.value);
    customerNumberInput.value = customerNumber;

    if (customerNumber.length !== 10) {
        updateStatus("Enter a valid number", "error");
        showBanner(errorMessage, "Please enter a 10-digit mobile number.");
        return;
    }

    callButton.disabled = true;
    updateStatus("Initiating call...", "calling");
    callStateDisplay.textContent = "Dialing";

    try {
        const response = await fetch("/api/make-call", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ customer_number: customerNumber }),
        });
        const data = await response.json();

        if (!data.success) {
            updateStatus("Call failed", "error");
            callStateDisplay.textContent = "Failed";
            showBanner(errorMessage, data.error || "Failed to initiate call");
            callButton.disabled = false;
            return;
        }

        currentCallSid = data.call_sid;
        callStartTime = Date.now();
        callSidDisplay.textContent = currentCallSid;
        endCallButton.classList.remove("hidden");
        customerNumberInput.disabled = true;
        startDurationTimer();
        updateStatus("Call in progress...", "calling");
        callStateDisplay.textContent = "Ringing";
        showBanner(successMessage, `Calling +91${customerNumber}`);
        loadRecentCalls();
    } catch (error) {
        updateStatus("Connection error", "error");
        showBanner(errorMessage, "Failed to connect to server. Please try again.");
        callButton.disabled = false;
    }
}

async function endCall() {
    if (!currentCallSid) {
        showBanner(errorMessage, "No active call to end.");
        return;
    }

    endCallButton.disabled = true;
    try {
        const response = await fetch("/api/end-call", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ call_sid: currentCallSid }),
        });
        const data = await response.json();
        if (!data.success) {
            showBanner(errorMessage, data.error || "Failed to end call");
            endCallButton.disabled = false;
            return;
        }
        resetCallState();
        updateStatus("Call ended", "ready");
        showBanner(successMessage, "Call ended successfully");
        loadRecentCalls();
    } catch (error) {
        showBanner(errorMessage, "Failed to end call");
        endCallButton.disabled = false;
    }
}

dialpad.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button || customerNumberInput.disabled) return;
    const digit = button.dataset.digit;
    if (digit === "clear") {
        customerNumberInput.value = "";
        return;
    }
    if (digit === "back") {
        customerNumberInput.value = customerNumberInput.value.slice(0, -1);
        return;
    }
    customerNumberInput.value = digitsOnly(customerNumberInput.value + digit);
});

customerNumberInput.addEventListener("input", () => {
    customerNumberInput.value = digitsOnly(customerNumberInput.value);
});

customerNumberInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !callButton.disabled) startCall();
});

callButton.addEventListener("click", startCall);
endCallButton.addEventListener("click", endCall);

document.addEventListener("DOMContentLoaded", () => {
    loadUserInfo();
    loadRecentCalls();
});

setInterval(async () => {
    if (!currentCallSid) return;
    try {
        const response = await fetch(`/api/call-status/${currentCallSid}`);
        const data = await response.json();
        if (!data.success) return;

        callStateDisplay.textContent = data.status || "in-progress";
        if (data.last_user) lastUserDisplay.textContent = data.last_user;
        if (data.last_ai) lastAiDisplay.textContent = data.last_ai;

        if (["completed", "busy", "failed", "no-answer", "canceled"].includes(data.status)) {
            resetCallState();
            updateStatus("Last call ended", "ready");
            loadRecentCalls();
        }
    } catch (error) {
        console.error("Error checking call status:", error);
    }
}, 2500);
