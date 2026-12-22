// Two disposable reviewer sessions. No evaluator openings, live chat or provider credentials.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const origin = process.env.RELAY_REVIEW_ORIGIN || "http://127.0.0.1:18818";
const url = new URL(origin);
assert.equal(url.origin, origin);
assert.ok(url.protocol === "https:" || url.hostname === "127.0.0.1");

async function journey(browser, mobile) {
  const width = mobile ? 390 : 1440;
  const context = await browser.newContext({
    viewport: { width, height: mobile ? 844 : 900 },
    hasTouch: mobile, isMobile: mobile, reducedMotion: mobile ? "reduce" : "no-preference",
    serviceWorkers: "block",
  });
  const page = await context.newPage();
  const session = await context.newCDPSession(page);
  const errors = [];
  page.on("pageerror", error => errors.push(error.name));
  await context.route("**/*", route => new URL(route.request().url()).origin === origin
    ? route.continue() : route.abort());
  const button = name => page.getByRole("button", { name, exact: true }).filter({ visible: true }).first();
  const link = name => page.getByRole("link", { name, exact: true }).filter({ visible: true }).first();
  const tab = name => page.getByRole("tab", { name, exact: true }).click();
  const visit = async name => {
    if (mobile) await button("Open navigation menu").click();
    await link(name).click();
  };
  async function scroll(label, selector = "html") {
    await page.waitForTimeout(350);
    const surface = page.locator(selector);
    const layout = await surface.evaluate(el => ({
      overflow: el.scrollHeight - el.clientHeight,
      wide: document.documentElement.scrollWidth - innerWidth,
      outer: document.documentElement.scrollHeight - innerHeight,
      x: Math.round(el.getBoundingClientRect().left + Math.min(el.clientWidth * 0.55, innerWidth / 2)),
    }));
    assert.ok(layout.wide < 2, label + " width");
    if (selector !== "html") assert.ok(layout.outer < 2, label + " nested document");
    if (layout.overflow <= 2) {
      console.log(width, label, "fits");
      return;
    }
    const top = () => surface.evaluate(el => el.scrollTop);
    const reset = () => surface.evaluate(el => el.scrollTo({ top: 0, behavior: "instant" }));
    const x = layout.x, y = Math.floor(page.viewportSize().height * 0.68);
    const moved = async kind => {
      await page.waitForTimeout(400);
      assert.ok(await top() > 0, label + " " + kind);
    };
    await reset();
    if (mobile) {
      const touch = (type, offset) => session.send("Input.dispatchTouchEvent", {
        type, touchPoints: type === "touchEnd" ? [] : [{ x, y: y - offset }]
      });
      await touch("touchStart", 0);
      for (let i = 1; i <= 8; i++) {
        await touch("touchMove", i * 16);
        await page.waitForTimeout(28);
      }
      await touch("touchEnd", 128);
      await moved("touch");
    } else {
      await page.mouse.move(x, y);
      await page.mouse.wheel(0, 260);
      await moved("wheel");
      await reset();
      for (let i = 0; i < 6; i++) await page.mouse.wheel(0, 6);
      await moved("fine wheel");
      await reset();
      if (selector === "html") await page.evaluate(() => document.activeElement.blur());
      else await surface.focus();
      await page.keyboard.press("PageDown");
      await moved("PageDown");
    }
    await reset();
    console.log(width, label, mobile ? "touch" : "wheel, fine wheel, keyboard");
  }
  try {
    page.setDefaultTimeout(12000);
    await page.goto(origin);
    const icon = await page.locator("link[rel=icon]").getAttribute("href");
    assert.ok(icon && icon !== "data:,");
    assert.ok(await page.evaluate(async src => {
      const img = new Image(); img.src = src; await img.decode(); return img.naturalWidth > 0;
    }, icon));
    await scroll("home");
    await page.setViewportSize({ width, height: 360 });
    await page.goto(origin + "/chat");
    await page.locator("input").first().waitFor();
    await scroll("customer sign-in");
    await page.goto(origin + "/login");
    await button("Explore platform").waitFor();
    await page.locator("summary").click();
    await page.locator("#ops-token-input").waitFor();
    await scroll("operator sign-in");
    await page.setViewportSize({ width, height: mobile ? 844 : 900 });
    await button("Explore platform").click();
    await page.locator(".indicators").waitFor();
    await scroll("console");
    await visit("Cases");
    await page.getByText("Showing 1–10 of 20").waitFor();
    await scroll("cases");
    await visit("Customer chat");
    await page.getByRole("heading", { name: "Customer chat" }).waitFor();
    await page.locator("main button").first().waitFor();
    await scroll("chat chooser");
    await link("Return to console").click();
    await visit("Workspace");
    await page.locator("#panel-conversation h2").first().waitFor();
    if (mobile) await tab("Queue");
    await scroll("workspace queue", "#panel-queue");
    await page.locator("#panel-queue a").filter({ hasText: "Shipment 01" }).first().click();
    await button("Open customer chat").click();
    await button("Draft a request to pay online").click();
    const draft = page.locator("#chat-composer");
    assert.ok((await draft.inputValue()).includes("online"));
    await Promise.all([
      page.waitForResponse(r => r.url().includes("/api/frontend/chat/") && r.request().method() === "GET"),
      button("Send message").click()
    ]);
    await draft.fill("yes");
    await button("Send message").click();
    await page.getByText("Your delivery update has been verified.").waitFor();
    await page.setViewportSize({ width, height: 480 });
    await scroll("customer thread");
    await link("Back to investigation workspace").click();
    await page.locator("#panel-conversation").getByText("Verified", {exact:true}).first().waitFor();
    await scroll("investigation", "#panel-conversation");
    if (mobile) await tab("Resolve & Log");
    for (const text of ["Customer confirmed", "Confirmation requested", "Rules", "Verified"]) {
      await page.locator(".audit-trail").getByText(text, {exact:true}).first().waitFor();
    }
    assert.equal(await page.locator(".audit-trail").getByText("LLM-assisted").count(), 0);
    await scroll("decision trail", "#panel-resolution");
    await page.setViewportSize({ width, height: mobile ? 844 : 900 });
    if (mobile) await tab("Chat");
    await button("Open customer chat").click();
    await link("Console").click();
    await page.waitForFunction(() => document.querySelectorAll(".indicators dd")[2]?.textContent === "5");
    assert.deepEqual(errors, []);
  } finally {
    await context.close();
  }
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_EXECUTABLE });
  try {
    for (const mobile of [false, true]) await journey(browser, mobile);
  } finally { await browser.close(); }
})().catch(error => { console.error(error.message.replace(/[0-9a-f-]{36}/gi, "case")); process.exitCode = 1; });
