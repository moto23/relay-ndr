// Exercise a synthetic reviewer through its normal browser entry point.
const assert = require("node:assert/strict");
const { chromium } = require("playwright");
const origin = process.env.RELAY_REVIEW_ORIGIN || "http://127.0.0.1:8081";
const target = new URL(origin);
assert.equal(origin, target.origin);
assert.ok(target.protocol === "https:" || target.hostname === "127.0.0.1");

async function exercise(browser, width) {
  const context = await browser.newContext({ viewport: { width, height: 900 }, serviceWorkers: "block" });
  await context.route("**/*", route => new URL(route.request().url()).origin === origin
    ? route.continue() : route.abort());
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.name));
  const button = name => page.getByRole("button", { name, exact: true });
  const link = name => page.getByRole("link", { name, exact: true });
  async function navigate(name) {
    if (width < 768) await button("Open navigation menu").click();
    await link(name).filter({ visible: true }).first().click();
  }
  async function resolvePanel() {
    if (width < 1024) await page.getByRole("tab", { name: "Resolve & Log" }).click();
  }
  try {
    await page.goto(origin);
    await button("Explore platform").first().click();
    await page.locator(".indicators").waitFor();
    const values = page.locator(".indicators dd");
    assert.equal(await values.nth(0).innerText(), "20");
    assert.equal(await values.nth(2).innerText(), "4");
    assert.match(await values.nth(4).innerText(), /Median/);
    await page.getByText("Evaluation results", {exact: true}).click();
    const results = page.getByRole("table", {name: "Correct outcomes out of 300"});
    await results.waitFor();
    assert.deepEqual(await results.locator("tbody tr").allInnerTexts(), [
      "Evaluator, AI off\t300\t285",
      "Previously, AI off\t257\t242",
      "Fixture classifier\t300\t285",
    ]);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await navigate("Cases");
    await page.getByText("Showing 1–10 of 20").waitFor();
    await button("Next").click();
    await page.getByText("Showing 11–20 of 20").waitFor();
    await button("Previous").click();
    await page.getByText("Showing 1–10 of 20").waitFor();
    await page.getByLabel("Delivery issue").selectOption("COD_NOT_READY");
    await page.getByText("Showing 1–4 of 4").waitFor();
    await page.getByLabel("Language", {exact:true}).selectOption("en");
    await page.getByLabel("Brand", {exact:true}).fill("Moss Shuttle Goods");
    await button("Apply").click();
    await page.getByLabel("Status", {exact:true}).selectOption("open");
    await page.getByText("Showing 1–1 of 1").waitFor();
    await link("Investigate").filter({visible:true}).click();
    await resolvePanel();
    await button("Take over case").click();
    await page.getByRole("dialog").getByRole("button", { name:"Take over case" }).click();
    await page.getByText("Owned by operator since", {exact:false}).waitFor();
    await page.getByLabel("Reply to customer").selectOption({ index: 4 });
    const reply = await page.locator("#operator-reply option:checked").innerText();
    await button("Send reply").click();
    await page.getByText("Reply sent in chat.").waitFor();
    await button("Open customer chat").click();
    await page.getByText("Delivery specialist", {exact:true}).waitFor();
    await page.getByText(reply, {exact:true}).waitFor();
    await page.locator("#chat-composer").fill("I confirm the switch to online payment.");
    await button("Send message").click();
    await page.getByText("I confirm the switch to online payment.", {exact:true}).waitFor();
    await link("Back to investigation workspace").click();
    await resolvePanel();
    await page.locator('input[value="prepaid"]').check();
    await page.getByLabel("Customer explicitly confirmed this resolution.").check();
    await button("Queue manual resolution").click();
    await page.locator(".audit-trail li").filter({hasText:"Verified"}).first().waitFor();
    await navigate("Overview");
    await page.waitForFunction(() => document.querySelectorAll(".indicators dd")[2]?.textContent === "5");
    assert.equal(await values.nth(3).innerText(), "15.0%");
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    assert.deepEqual(errors, []);
    console.log(width + "px reviewer pagination, filters, takeover, chat, verified resolution and metrics passed");
  } finally {
    await context.close();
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
