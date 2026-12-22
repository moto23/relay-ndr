// Exercise a synthetic reviewer through its normal browser entry point.
const assert = require("node:assert/strict");
const { chromium } = require("playwright");
const origin = process.env.RELAY_REVIEW_ORIGIN || "http://127.0.0.1:8081";
const target = new URL(origin);
assert.equal(origin, target.origin);
assert.ok(target.protocol === "https:" || target.hostname === "127.0.0.1");

async function exercise(browser, width) {
  const options = { viewport: { width, height: 860 }, serviceWorkers: "block" };
  const errors = [];
  // Avoid sending a burst of full navigations from the same hosted client.
  const pace = async () => {
    if (target.protocol === "https:") await new Promise(resolve => setTimeout(resolve, 1600));
  };
  async function open(storageState) {
    const context = await browser.newContext({ ...options, storageState });
    await context.route("**/*", route => new URL(route.request().url()).origin === origin
      ? route.continue() : route.abort());
    const current = await context.newPage();
    current.setDefaultTimeout(15000);
    current.on("pageerror", error => errors.push(error.name));
    return current;
  }
  let page = await open();
  const button = name => page.getByRole("button", { name, exact: true }).filter({ visible: true }).first();
  const wait = text => page.getByText(text, { exact: true }).filter({ visible: true }).first().waitFor();
  const restart = async () => {
    const state = await page.context().storageState();
    const url = page.url();
    assert.equal(state.cookies.length, 1);
    const [cookie] = state.cookies;
    assert.ok(cookie.httpOnly && cookie.secure && cookie.sameSite === "Strict");
    assert.ok(cookie.expires > Date.now() / 1000);
    assert.equal(state.origins.length, 0);
    assert.equal(await page.evaluate(() => document.cookie), "");
    await page.context().close();
    page = await open(state);
    await pace();
    await page.goto(url);
  };

  try {
    // Public storytelling stays scrollable even if session validation is slow.
    let release;
    const gate = new Promise(resolve => { release = resolve; });
    await page.route("**/api/frontend/reviewer", async route => {
      if (route.request().headers()["x-relay-browser"] === "resume") await gate;
      await route.continue();
    });
    await pace();
    await page.goto(origin);
    await page.locator(".route-map").waitFor();
    assert.ok(await page.evaluate(() => document.documentElement.scrollHeight > innerHeight));
    assert.ok(await button("Explore platform").isDisabled());
    release();
    await button("Explore platform").click();
    await page.locator(".indicators").waitFor();
    assert.equal(await page.title(), "RelayNDR | Overview");
    await pace();
    await page.goto(origin + "/cases");
    await wait("Showing 1–10 of 20");
    await button("Next").click();
    await wait("Showing 11–20 of 20");
    await pace();
    await page.reload();
    await wait("Showing 11–20 of 20");
    await page.locator("#filter-brand").fill("No matching brand");
    await button("Apply").click();
    await wait("No cases match those filters");
    await page.locator("#filter-brand").fill("Moss Shuttle Goods");
    await button("Apply").click();
    for (const [key, value] of Object.entries({ status: "open", reason: "COD_NOT_READY", language: "en" })) {
      await page.locator("#filter-" + key).selectOption(value);
    }
    await wait("Showing 1–1 of 1");
    await restart();
    await wait("Showing 1–1 of 1");
    await page.getByRole("link", { name: "Investigate" }).filter({ visible: true }).first().click();
    await button("Open customer chat").click();
    const send = async text => {
      await page.locator("#chat-composer").fill(text);
      await Promise.all([
        page.waitForResponse(r => r.url().endsWith("/messages") && r.ok()),
        button("Send message").click(),
      ]);
      await wait(text);
    };
    await send("Can I pay online instead?");
    await pace();
    await page.reload();
    await wait("Can I pay online instead?");
    await send("आप क्या बोल रहे हो जी मैं सुनता हां");
    await send("मुझे ऑनलाइन पेमेंट चाहिए");
    await send("ha");
    await restart();
    await wait("ha");
    await button("Voice assistance").click();
    await page.locator("option", { hasText: "Follow chat (Hindi)" }).waitFor({ state: "attached" });
    await button("Voice assistance").click();
    await send("हां");
    await wait("Your delivery update has been verified.");
    await page.getByRole("link", { name: "Back to investigation workspace" }).click();
    await page.locator("#panel-conversation h2").first().waitFor();
    const workspace = page.url();
    await pace();
    await page.reload();
    if (width < 1024) await page.getByRole("tab", { name: "Resolve & Log" }).click();
    await page.locator("#panel-resolution summary", { hasText: "Conversation history" }).click();
    const turns = await page.locator('ol[aria-label^="Conversation history"] li').allTextContents();
    assert.ok(turns.some(t => t.includes("Can I pay online instead?")));
    assert.ok(turns.some(t => t.includes("मुझे ऑनलाइन पेमेंट चाहिए")));
    await page.locator(".audit-trail").getByText("Customer confirmed", { exact: true }).first().waitFor();
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    const stranger = await open();
    await pace();
    await stranger.goto(workspace);
    await stranger.waitForURL(origin + "/login");
    await stranger.getByRole("button", { name: "Explore platform" }).waitFor();
    assert.equal(await stranger.locator("#panel-conversation").count(), 0);
    await stranger.context().close();
    if (width < 768) await button("Open navigation menu").click();
    await button("Sign out").click();
    await page.waitForURL(origin + "/");
    assert.equal((await page.context().cookies()).length, 0);
    await pace();
    await page.goto(workspace);
    await page.waitForURL(origin + "/login");
    await page.getByRole("button", { name: "Explore platform" }).waitFor();
    assert.equal(await page.locator("#panel-conversation").count(), 0);
    assert.deepEqual(errors, []);
    console.log(width + "px session, filters, recovery, history, isolation and logout passed");
  } finally {
    await page.context().close();
  }
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_EXECUTABLE,
    args: ["--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE " + target.hostname] });
  try {
    for (const width of [1440, 390]) await exercise(browser, width);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error.message); process.exitCode = 1; });
