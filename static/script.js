// Format phone number - just return the digits
function formatPhoneNumber(phoneNumber) {
    // Return just the 10 digits as entered
    return phoneNumber.replace(/\D/g, '');
}

// Validate phone number - accepts 10 digits only
function validatePhoneNumber(phoneNumber) {
    const cleaned = phoneNumber.replace(/\D/g, '');
    // Accept only 10-digit numbers
    return cleaned.length === 10;
}


// Format seconds to MM:SS
function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

// DOM Elements
const callButton = document.getElementById('callButton');
const endCallButton = document.getElementById('endCallButton');
const customerNumberInput = document.getElementById('customerNumber');
const statusBox = document.getElementById('statusBox');
const statusIcon = document.getElementById('statusIcon');
const statusText = document.getElementById('statusText');
const yourNumberDisplay = document.getElementById('yourNumber');
const errorMessage = document.getElementById('errorMessage');
const successMessage = document.getElementById('successMessage');
const callInfo = document.getElementById('callInfo');
const callSidDisplay = document.getElementById('callSid');
const callDurationDisplay = document.getElementById('callDuration');

let currentCallSid = null;
let callStartTime = null;
let callDurationInterval = null;

// Load user's phone number on page load
async function loadUserPhoneNumber() {
    try {
        const response = await fetch('/api/user-info');
        const data = await response.json();
        
        if (data.success) {
            // Display plain text format - no formatting
            yourNumberDisplay.textContent = data.user_phone_number;
        }
    } catch (error) {
        console.error('Error loading user phone number:', error);
    }
}

// Show error message
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
    successMessage.style.display = 'none';
    
    setTimeout(() => {
        errorMessage.style.display = 'none';
    }, 5000);
}

// Show success message
function showSuccess(message) {
    successMessage.textContent = message;
    successMessage.style.display = 'block';
    errorMessage.style.display = 'none';
    
    setTimeout(() => {
        successMessage.style.display = 'none';
    }, 5000);
}

// Update status display
function updateStatus(status, type = 'ready') {
    statusText.textContent = status;
    
    statusBox.classList.remove('calling', 'error');
    
    if (type === 'calling') {
        statusBox.classList.add('calling');
        statusIcon.style.color = 'var(--primary-color)';
    } else if (type === 'error') {
        statusBox.classList.add('error');
        statusIcon.style.color = 'var(--error-color)';
    } else {
        statusIcon.style.color = 'var(--success-color)';
    }
}

// Start call
async function startCall() {
    const customerNumber = customerNumberInput.value.trim();
    
    // Validate input
    if (!customerNumber) {
        showError('Please enter a customer phone number');
        return;
    }
    
    if (!validatePhoneNumber(customerNumber)) {
        showError('Please enter a valid phone number (at least 10 digits)');
        return;
    }
    
    // Disable button and update status
    callButton.disabled = true;
    updateStatus('Initiating call...', 'calling');
    
    try {
        const response = await fetch('/api/make-call', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                customer_number: customerNumber
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentCallSid = data.call_sid;
            callStartTime = Date.now();
            
            // Show call info
            callInfo.style.display = 'block';
            endCallButton.style.display = 'flex';
            callSidDisplay.textContent = currentCallSid;
            
            // Start duration timer
            startDurationTimer();
            
            updateStatus('Call in progress...', 'calling');
            showSuccess(`Call initiated! Call SID: ${currentCallSid}`);
            
            customerNumberInput.disabled = true;
        } else {
            updateStatus('Call failed', 'error');
            showError(data.error || 'Failed to initiate call');
            callButton.disabled = false;
        }
    } catch (error) {
        console.error('Error making call:', error);
        updateStatus('Connection error', 'error');
        showError('Failed to connect to server. Please try again.');
        callButton.disabled = false;
    }
}

// Start call duration timer
function startDurationTimer() {
    if (callDurationInterval) {
        clearInterval(callDurationInterval);
    }
    
    callDurationInterval = setInterval(() => {
        if (callStartTime) {
            const elapsed = Math.floor((Date.now() - callStartTime) / 1000);
            callDurationDisplay.textContent = formatTime(elapsed);
        }
    }, 1000);
}

// End call
async function endCall() {
    if (!currentCallSid) {
        showError('No active call to end');
        return;
    }
    
    endCallButton.disabled = true;
    
    try {
        const response = await fetch('/api/end-call', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                call_sid: currentCallSid
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            resetCallState();
            updateStatus('Call ended', 'ready');
            showSuccess('Call ended successfully');
        } else {
            showError(data.error || 'Failed to end call');
            endCallButton.disabled = false;
        }
    } catch (error) {
        console.error('Error ending call:', error);
        showError('Failed to end call');
        endCallButton.disabled = false;
    }
}

// Reset call state
function resetCallState() {
    currentCallSid = null;
    callStartTime = null;
    
    if (callDurationInterval) {
        clearInterval(callDurationInterval);
    }
    
    callButton.disabled = false;
    endCallButton.disabled = false;
    endCallButton.style.display = 'none';
    callInfo.style.display = 'none';
    
    customerNumberInput.disabled = false;
    customerNumberInput.focus();
    
    callDurationDisplay.textContent = '00:00';
}

// Event listeners
callButton.addEventListener('click', startCall);
endCallButton.addEventListener('click', endCall);

customerNumberInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !callButton.disabled) {
        startCall();
    }
});

customerNumberInput.addEventListener('input', (e) => {
    // Auto-format phone number as user types
    const value = e.target.value;
    if (value) {
        e.target.value = formatPhoneNumber(value);
    }
});

// Load user info on page load
document.addEventListener('DOMContentLoaded', loadUserPhoneNumber);

// Poll for call status
setInterval(async () => {
    if (currentCallSid) {
        try {
            const response = await fetch(`/api/call-status/${currentCallSid}`);
            const data = await response.json();
            
            if (data.success && data.status === 'completed') {
                resetCallState();
                updateStatus('Last call ended', 'ready');
            }
        } catch (error) {
            console.error('Error checking call status:', error);
        }
    }
}, 5000);
