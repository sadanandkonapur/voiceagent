const { test } = require("node:test");
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const vm = require("node:vm");

const script = readFileSync(require.resolve("../public/script.js"), "utf8");

// Run the shipped page script with controllable phone speech events and time.
async function phone(t, userAgent = "Android") {
    t.mock.timers.enable({ apis: ["setTimeout"] });
    async function advance(ms = 0) {
        t.mock.timers.tick(ms);
        await new Promise(setImmediate);
    }
    const elements = {};
    function element() {
        const classes = new Set();
        return {
            value: "",
            children: [],
            classList: {
                add: (name) => classes.add(name),
                remove: (name) => classes.delete(name),
                contains: (name) => classes.has(name),
                toggle: (name, on) => on ? classes.add(name) : classes.delete(name),
            },
            addEventListener(name, fn) { this[name] = fn; },
            appendChild(child) { this.children.push(child); },
            remove() {}, replaceChildren() {}, focus() {},
        };
    }
    const document = {
        ...element(),
        getElementById: (id) => elements[id] = element(),
        querySelector: element,
        createElement: element,
    };
    const requests = [];
    const responses = [];
    const starts = [];
    const synth = {
        getVoices: () => [{ lang: "en-IN", name: "English" }],
        cancel() { this.speaking = false; },
        resume() {},
        speak(utterance) {
            this.speaking = true;
            this.current = utterance;
            utterance.onstart();
        },
        finish(stuck = false) {
            this.speaking = stuck;
            this.current.onend();
        },
    };
    class Recognition {
        start() {
            starts.push(this);
            if (Recognition.busy) throw new Error("Mic busy");
            if (!Recognition.stalled) this.onstart();
        }
        result(transcript) { this.onresult({ results: [[{ transcript }]] }); }
        stop() { this.onend(); }
        abort() { this.onend(); }
    }
    vm.runInNewContext(script, {
        document, navigator: { userAgent, audioSession: {} },
        window: { ...element(), webkitSpeechRecognition: Recognition, speechSynthesis: synth },
        SpeechSynthesisUtterance: class { constructor(text) { this.text = text; } },
        setTimeout, clearTimeout, AbortController,
        async fetch(url, options) {
            if (url === "/api/chat") {
                requests.push(JSON.parse(options.body));
                if (responses.length) return responses.shift()(options);
            }
            const ended = requests.at(-1)?.message === "Goodbye";
            return { ok: true, json: async () => ({ success: true, greeting: "Hi", reply: "Answer.", ended }) };
        },
    });
    document.DOMContentLoaded();
    await advance();
    await advance(100);
    synth.finish();
    await advance();
    elements.talkButton.click();
    async function ask(text, stuck = false) {
        const count = requests.length;
        starts.at(-1).result(text);
        await advance(1200);
        assert.equal(requests.length, count + 1);
        await advance(100);
        assert.equal(synth.speaking, true);
        assert.equal(synth.current.text, "Answer.");
        synth.finish(stuck);
        await advance();
        await advance(500);
    }
    return { starts, requests, responses, elements, Recognition, advance, ask };
}

function loadFailed() { throw new TypeError("Load failed"); }

test("typed iPhone follow-up recovers from Load failed with one chat bubble", async (t) => {
    const { ask, responses, requests, elements, advance } = await phone(t, "iPhone");
    await ask("What color?");
    elements.modeButton.click();
    responses.push(loadFailed);
    elements.questionInput.value = "Blue";
    elements.askButton.click();
    await advance();
    assert.equal(elements.statusText.textContent, "Reconnecting...");
    await advance(750);
    assert.equal(requests.length, 3);
    assert.deepEqual(requests[2], requests[1]);
    assert.deepEqual(requests[2].history.map(m => m.content), ["What color?", "Answer."]);
    assert.equal(elements.conversationLog.children.filter(c => c.className === "user").length, 2);
    assert.equal(elements.askButton.disabled, false);
    assert.equal(elements.retryButton.classList.contains("hidden"), true);
});

test("manual retry after two failures preserves the question and a new draft", async (t) => {
    const { responses, requests, elements, advance } = await phone(t);
    responses.push(loadFailed, () => ({ ok: false, status: 503 }));
    elements.questionInput.value = "First";
    elements.askButton.click();
    await advance();
    await advance(750);
    assert.equal(elements.retryButton.classList.contains("hidden"), false);
    assert.match(elements.errorMessage.textContent, /Retry/);
    elements.questionInput.value = "Unsaved draft";
    elements.retryButton.click();
    await advance();
    assert.deepEqual(requests[2], requests[0]);
    assert.equal(elements.questionInput.value, "Unsaved draft");
    assert.equal(elements.conversationLog.children.filter(c => c.className === "user").length, 1);
});

test("a timed-out request recovers, but clearing during backoff prevents another attempt", async (t) => {
    const { responses, requests, elements, advance } = await phone(t);
    responses.push(({ signal }) => new Promise((_, reject) => {
        signal.addEventListener("abort", () => reject(signal.reason));
    }));
    elements.questionInput.value = "First";
    elements.askButton.click();
    await advance(25000);
    await advance(750);
    assert.equal(requests.length, 2);
    responses.push(loadFailed);
    elements.questionInput.value = "Second";
    elements.askButton.click();
    await advance();
    elements.clearButton.click();
    await advance(5000);
    assert.equal(requests.length, 3);
    assert.equal(elements.statusText.textContent, "Chat cleared. Ask me anything.");
});

test("a rejected question is not automatically retried or added to context", async (t) => {
    const { responses, requests, elements, advance } = await phone(t);
    responses.push(() => ({ ok: false, status: 400, json: async () => ({ error: "Invalid message" }) }));
    elements.questionInput.value = "First";
    elements.askButton.click();
    await advance();
    await advance(1000);
    assert.equal(requests.length, 1);
    assert.equal(elements.errorMessage.textContent, "Invalid message");
    elements.questionInput.value = "Second";
    elements.askButton.click();
    await advance();
    assert.deepEqual(requests[1].history, []);
});

test("three voice questions share the session even if playback stays marked active", async (t) => {
    const { ask, starts, requests } = await phone(t);
    await ask("What is Mars?", true);
    assert.equal(starts.length, 2);
    await ask("How big is it?");
    await ask("Does it have moons?");
    assert.deepEqual(requests.map(r => r.message), ["What is Mars?", "How big is it?", "Does it have moons?"]);
    assert.equal(new Set(requests.map(r => r.session_id)).size, 1);
});

test("a busy mic on restart recovers without another tap", async (t) => {
    const { ask, starts, requests, Recognition, advance } = await phone(t);
    Recognition.busy = true;
    await ask("First");
    Recognition.busy = false;
    await advance(1000);
    assert.equal(starts.length, 3);
    await ask("Second");
    assert.equal(requests.length, 2);
});

test("an empty follow-up session retries, and Stop cancels pending restarts", async (t) => {
    const { ask, starts, advance, elements } = await phone(t);
    await ask("First");
    starts.at(-1).onend();
    await advance(1000);
    assert.equal(starts.length, 3);
    starts.at(-1).onend();
    elements.stopButton.click();
    await advance(5000);
    assert.equal(starts.length, 3);
});

test("an iPhone requiring a tap can resume the same chat", async (t) => {
    const { ask, starts, requests, advance, elements } = await phone(t, "iPhone");
    await ask("First");
    starts[1].onerror({ error: "not-allowed" });
    starts[1].onend();
    await advance(5000);
    assert.equal(starts.length, 2);
    assert.equal(elements.statusText.textContent, "Tap the mic to continue.");
    elements.talkButton.click();
    await ask("Second");
    assert.equal(requests[0].session_id, requests[1].session_id);
});

test("a stalled restart times out and late callbacks cannot close the next mic", async (t) => {
    const { ask, starts, requests, advance, Recognition } = await phone(t);
    Recognition.stalled = true;
    await ask("First");
    Recognition.stalled = false;
    await advance(4000);
    await advance(600);
    assert.equal(starts.length, 3);
    starts[1].onstart();
    starts[1].result("Old question");
    starts[1].onend();
    await ask("Second");
    assert.deepEqual(requests.map(r => r.message), ["First", "Second"]);
});

test("a missing end event still submits the last transcript exactly once", async (t) => {
    const { starts, requests, advance } = await phone(t);
    const mic = starts[0];
    mic.stop = () => {};
    mic.result("How far");
    await advance(1200);
    mic.result("How far is Mars?");
    await advance(1000);
    mic.onend();
    assert.deepEqual(requests.map(r => r.message), ["How far is Mars?"]);
});

test("silence retries are bounded, and a new tap starts listening again", async (t) => {
    const { starts, advance, elements, requests } = await phone(t);
    for (let n = 0; n < 3; n++) {
        starts[n].onerror({ error: "no-speech" });
        starts[n].onend();
        await advance(1000);
    }
    assert.equal(starts.length, 3);
    assert.equal(requests.length, 0);
    elements.talkButton.click();
    assert.equal(starts.length, 4);
});

for (const button of ["clearButton", "modeButton"]) {
    test(button + " cancels a scheduled mic restart", async (t) => {
        const { ask, starts, advance, elements } = await phone(t);
        await ask("First");
        starts[1].onend();
        elements[button].click();
        await advance(5000);
        assert.equal(starts.length, 2);
    });
}

test("goodbye ends hands-free listening", async (t) => {
    const { ask, starts, advance } = await phone(t);
    await ask("Goodbye");
    await advance(5000);
    assert.equal(starts.length, 1);
});
