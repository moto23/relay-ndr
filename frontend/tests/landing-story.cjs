// No reviewer creation or carrier calls. Test the production build on the same origin.
const assert = require("node:assert/strict");
const { chromium } = require("playwright");
const origin = process.env.RELAY_REVIEW_ORIGIN || "http://127.0.0.1:18818";
const url = new URL(origin);
assert.equal(url.origin, origin);
assert.ok(url.protocol === "https:" || url.hostname === "127.0.0.1");

async function exercise(browser, width, reducedMotion) {
  const context = await browser.newContext({
    viewport: { width, height: width < 821 ? 844 : 900 },
    reducedMotion, hasTouch: width < 821, serviceWorkers: "block",
  });
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  const errors = [];
  page.on("pageerror", error => errors.push(error.name));
  await context.route("**/*", route => new URL(route.request().url()).origin === origin
    && route.request().method() === "GET" ? route.continue() : route.abort());
  const button = name => page.getByRole("button", { name, exact: true });
  const go = selector => page.locator(selector).first().evaluate(el =>
    el.scrollIntoView({ block: "center", behavior: "instant" }));
  const fits = async () => {
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    assert.ok(await page.locator(".site-nav .launch").evaluate(el =>
      el.getBoundingClientRect().right <= innerWidth));
  };
  try {
    await page.goto(origin);
    await page.locator(".route-map").waitFor();
    assert.equal(await page.locator("svg.route-map").count(), 1);
    assert.equal(await page.locator("#how-it-works use").count(), 0);
    const initialScripts = await page.evaluate(() => performance.getEntriesByType("resource")
      .filter(entry => entry.name.endsWith(".js")).map(entry => new URL(entry.name).pathname));
    assert.ok(initialScripts.some(path => path.includes("/index-")));
    assert.ok(!initialScripts.some(path => /\/(RecoveryRoutes|motion)-/.test(path)));
    await fits();
    if (reducedMotion === "reduce") {
      assert.equal(await page.locator(".scene-controls:visible").count(), 0);
      assert.equal(await page.locator(".confirmed").evaluate(el => getComputedStyle(el).opacity), "1");
      assert.equal(await page.locator(".scene").evaluateAll(els =>
        els.flatMap(el => el.getAnimations({ subtree: true })).length), 0);
    } else {
      const position = () => page.locator(".route-van").evaluate(el => getComputedStyle(el).transform);
      await button("Pause delivery route").focus();
      await page.keyboard.press("Enter");
      await button("Resume delivery route").waitFor();
      await page.waitForTimeout(120);
      const paused = await position();
      await page.waitForTimeout(350);
      assert.equal(paused, await position());
      await page.keyboard.press("Space");
      await button("Replay delivery route").waitFor();
      assert.notEqual(paused, await position());
      await button("Replay delivery route").click();
      await button("Pause delivery route").waitFor();
      await go(".thread");
      await page.locator('.map-stage[data-playing="false"]').waitFor({ state: "attached" });
      assert.equal(await page.locator(".route-van").evaluate(el =>
        getComputedStyle(el).animationPlayState), "paused");
      await button("Replay example chat").waitFor();
      await button("Replay example chat").click();
      await button("Pause example chat").waitFor();
    }
    if (width === 390) {
      await go(".parcel-art");
      await page.waitForTimeout(250);
      assert.equal(await page.locator(".waybill span").evaluate(el => getComputedStyle(el).opacity), "1");
    }
    await go(".languages");
    for (const [i, lang] of ["en", "hi", "hi-Latn", "ta"].entries()) {
      const select = page.locator(".languages button").nth(i);
      await select.focus();
      await page.keyboard.press("Enter");
      assert.equal(await select.getAttribute("aria-pressed"), "true");
      assert.equal(await page.locator(".thread [lang]").getAttribute("lang"), lang);
      assert.equal(await page.locator(".thread p").count(), 4);
      const reply = page.locator(".thread p").nth(1);
      const morning = await reply.textContent();
      await button("Evening").focus();
      await page.keyboard.press("Space");
      assert.equal(await button("Evening").getAttribute("aria-pressed"), "true");
      const keyword = ["evening", "शाम", "shaam", "மாலை"][i];
      assert.ok((await reply.textContent()).includes(keyword));
      assert.ok((await page.locator(".thread p").nth(2).textContent()).includes(keyword));
      await button("Morning").click();
      assert.equal(await reply.textContent(), morning);
      await fits();
    }
    await go(".capabilities");
    for (const summary of await page.locator(".capabilities summary").all()) {
      await summary.focus();
      await page.keyboard.press("Enter");
      assert.ok(await summary.evaluate(el => el.parentElement.open));
      await fits();
    }
    await page.goto(origin + "/workspace");
    await page.waitForURL(origin + "/login");
    await button("Explore platform").waitFor();
    assert.deepEqual(errors, []);
    console.log(width, reducedMotion, "layout, keyboard, languages and motion passed");
  } finally {
    await context.close();
  }
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_EXECUTABLE });
  try {
    for (const width of [1440, 390, 320, 768, 820, 821, 1024]) {
      await exercise(browser, width, [1440, 390].includes(width) ? "no-preference" : "reduce");
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error.message); process.exitCode = 1; });
