// Run after the production build with Playwright available on the Node module path.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const path = require("node:path");

const hosted = process.env.RELAY_REVIEW_ORIGIN;
const origin = hosted || "http://127.0.0.1:40173";
assert.equal(origin, new URL(origin).origin);
assert.ok(new URL(origin).protocol === "https:" || new URL(origin).hostname === "127.0.0.1");
const id = "77b0562a-b0f9-453a-a894-c304fa168231";
const chatPath = "/api/frontend/chat/" + id;
const dist = path.join(__dirname, "../dist");

async function exercise(browser, supported) {
  const context = await browser.newContext({
    viewport: supported ? { width: 1440, height: 900 } : { width: 390, height: 844 },
    reducedMotion: supported ? "no-preference" : "reduce",
    serviceWorkers: "block",
  });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const posts = [];
  const chat = { id, status: "open", demo: true, history: [{ role: "assistant", text: "Choose a delivery time." }] };
  await context.route("**/*", async route => {
    const request = route.request();
    const url = new URL(request.url());
    if (url.origin !== origin) return route.abort();
    if (url.pathname === chatPath) return route.fulfill({ json: chat });
    if (url.pathname === chatPath + "/messages") {
      assert.equal(request.headers().authorization, "Bearer synthetic-chat-access");
      assert.ok(request.headers()["idempotency-key"]);
      const body = request.postDataJSON();
      posts.push(body);
      chat.status = body.text === "STOP" ? "stopped" : "human";
      chat.history.push({ role: "customer", text: body.text });
      return route.fulfill({ json: { status: chat.status, messages: [] } });
    }
    if (url.pathname.startsWith("/api/")) return route.fulfill({ status: 404, body: "{}" });
    if (hosted) return route.continue();
    const asset = /^\/assets\/[\w.-]+$/.test(url.pathname) ? url.pathname.slice(1) : "index.html";
    return route.fulfill({ path: path.join(dist, asset) });
  });
  await context.addInitScript(supported => {
    window.webkitSpeechRecognition = undefined;
    window.SpeechRecognition = supported ? class {
      start() { window.sessionFixture = this; this.onstart(); }
      stop() { this.onspeechend(); }
      abort() { this.onend(); }
    } : undefined;
    Object.defineProperty(window, "speechSynthesis", { value: {
      getVoices: () => [{ lang: "en-IN", localService: true }],
      speak: utterance => { window.spokenFixture = utterance.text; utterance.onend(); },
      cancel() {},
    } });
    window.SpeechSynthesisUtterance = class { constructor(text) { this.text = text; } };
  }, supported);
  await page.goto(origin + "/chat");
  await page.getByLabel("Case ID", { exact: true }).fill(id);
  await page.getByPlaceholder("Paste your access token").fill("synthetic-chat-access");
  await page.getByRole("button", { name: "Open delivery chat" }).click();
  const button = name => page.getByRole("button", { name, exact: true });
  const draft = page.locator("#chat-composer");
  await button("Voice assistance").click();
  const start = button("Allow microphone and dictate");
  assert.equal(await page.evaluate(() => Boolean(window.sessionFixture)), false);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  if (supported) {
    assert.equal(await page.getByLabel("Speech language").inputValue(), "");
    await page.getByLabel("Speech language").selectOption("Tamil");
    await button("Read latest reply aloud").click();
    assert.equal(await page.evaluate(() => window.spokenFixture), chat.history[0].text);
    for (const [language, locale, transcript] of [
      ["", "en-IN", "Review"], ["English", "en-IN", "YES"], ["Hindi", "hi-IN", "हाँ"],
      ["Hinglish", "hi-IN", "kal subah"], ["Tamil", "ta-IN", "நாளை"],
    ]) {
      await page.getByLabel("Speech language").selectOption(language);
      await draft.fill("Draft");
      await start.click();
      await page.getByText("Listening…", { exact: true }).waitFor();
      assert.equal(await page.getByText("Speech detected").count(), 0);
      await page.evaluate(() => window.sessionFixture.onspeechstart());
      await page.getByText("Speech detected", { exact: true }).waitFor();
      assert.equal(await draft.inputValue(), "Draft");
      assert.equal(await page.evaluate(() => window.sessionFixture.lang), locale);
      await button("Finish listening").click();
      await page.getByText("Processing speech…", { exact: true }).waitFor();
      await page.evaluate(() => window.sessionFixture.onspeechstart());
      await page.getByText("Processing speech…", { exact: true }).waitFor();
      await page.evaluate(text => {
        const result = { results: [{ isFinal: true, 0: { transcript: text } }] };
        window.sessionFixture.onresult(result);
        window.sessionFixture.onresult(result);
        window.sessionFixture.onend();
      }, transcript);
      assert.equal(await draft.inputValue(), "Draft " + transcript);
      assert.equal(posts.length, 0);
    }
    for (const error of ["not-allowed", "no-speech", "network"]) {
      await start.click();
      await page.evaluate(error => window.sessionFixture.onerror({ error }), error);
      await page.getByText(/you can type below|try again or type below/i).waitFor();
      assert.equal(await draft.inputValue(), "Draft நாளை");
    }
    await start.click();
    await button("Voice assistance").click();
    await page.evaluate(() => window.sessionFixture.onresult({ results: [{ isFinal: true, 0: { transcript: "late" } }] }));
    assert.equal(await draft.inputValue(), "Draft நாளை");
    await draft.fill("Please ask a person");
    await button("Send message").click();
    await page.getByText(/paused during human review/).waitFor();
    await button("Voice assistance").click();
    assert.equal(await button("Read latest reply aloud").count(), 0);
  } else {
    await page.getByText(/Voice input unavailable in this browser/).waitFor();
    assert.ok(await start.isDisabled());
    assert.equal(await page.locator(".voice-options").evaluate(el => el.getAnimations().length), 0);
  }
  await draft.fill("STOP");
  await button("Send message").click();
  await page.getByText(/suppressed after opt-out/).waitFor();
  assert.ok(await draft.isDisabled());
  assert.equal(await button("Voice assistance").count(), 0);
  assert.deepEqual(posts, supported ? [{ text: "Please ask a person" }, { text: "STOP" }] : [{ text: "STOP" }]);
  assert.deepEqual(errors, []);
  await context.close();
}

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_EXECUTABLE || undefined,
    args: ["--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE " + new URL(origin).hostname],
  });
  try {
    await exercise(browser, true);
    await exercise(browser, false);
    console.log("Voice chat browser regression passed (desktop and mobile).");
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
