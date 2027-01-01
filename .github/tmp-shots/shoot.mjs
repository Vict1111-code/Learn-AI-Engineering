import { chromium } from "playwright";
const base = "http://localhost:4173";
const out = process.argv[2] || "shots";
const browser = await chromium.launch();
const log = [];
async function page(w = 1280, h = 900) { const p = await browser.newPage({ viewport: { width: w, height: h } }); p.on("pageerror", (e) => log.push(`pageerror: ${e.message}`)); return p; }
async function go(p, hash) { await p.goto(`${base}/#${hash}`); await p.waitForLoadState("networkidle"); await p.waitForTimeout(800); }
async function tab(p, name) { await p.getByRole("button", { name: new RegExp(`^${name}`) }).first().click(); await p.waitForTimeout(600); }
async function runNth(p, n, label) {
  const btn = p.getByRole("button", { name: "▶ Run this example" }).nth(n);
  await btn.scrollIntoViewIfNeeded(); await btn.click();
  const status = p.locator('pre[role="status"]').first();
  await status.waitFor({ timeout: 240000 });
  log.push(`${label}: ${(await status.innerText()).slice(0, 300).replace(/\n/g, " | ")}`);
  await status.scrollIntoViewIfNeeded(); await p.mouse.wheel(0, -250); await p.waitForTimeout(300);
}
let p = await page();
await go(p, "/module/m1.3"); await p.screenshot({ path: `${out}/01-m1.3-daily-plan.png`, fullPage: true });
await go(p, "/module/m1.3/c03"); await p.screenshot({ path: `${out}/02-m1.3-lesson-in-plain-words.png` });
await go(p, "/module/m1.3"); await tab(p, "Examples");
const n = await p.getByRole("button", { name: "▶ Run this example" }).count(); log.push(`m1.3 examples run buttons: ${n}`);
await runNth(p, n - 1, "m1.3 last example"); await p.screenshot({ path: `${out}/03-m1.3-new-example-run.png` });
await go(p, "/module/m1.3"); await tab(p, "Exercises"); await p.screenshot({ path: `${out}/04-m1.3-eight-exercises.png` });
await go(p, "/module/m0.1/e08-fairest-fixtures"); await p.screenshot({ path: `${out}/05-m0.1-exercise-adapted-from-01edu.png`, fullPage: true });
const runBtn = p.getByRole("button", { name: /^Run tests/ }).first();
if (await runBtn.count()) { await runBtn.click(); await p.waitForTimeout(1000); await p.getByText(/passed|failed|Error/).first().waitFor({ timeout: 240000 }).catch(() => {}); await p.waitForTimeout(1500); await p.screenshot({ path: `${out}/06-m0.1-exercise-starter-tests-run.png`, fullPage: true }); }
await go(p, "/module/m1.3"); await tab(p, "Videos"); await p.screenshot({ path: `${out}/07-m1.3-videos-and-links.png`, fullPage: true });
await go(p, "/module/m0.1/c02"); await p.screenshot({ path: `${out}/08-m0.1-lesson-in-plain-words.png` });
const phone = await page(390, 844);
await go(phone, "/module/m1.3/c03"); await phone.screenshot({ path: `${out}/09-phone-m1.3-lesson.png` });
await browser.close();
console.log(log.join("\n"));
(await import("node:fs")).writeFileSync(`${out}/log.txt`, log.join("\n") + "\n");
