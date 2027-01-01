import { chromium } from "playwright";
const base = "http://localhost:4173";
const out = process.argv[2] || "shots";
const browser = await chromium.launch();
const log = [];
async function page(w = 1280, h = 900) { const p = await browser.newPage({ viewport: { width: w, height: h } }); p.on("pageerror", (e) => log.push(`pageerror: ${e.message}`)); return p; }
async function go(p, hash) { await p.goto(`${base}/#${hash}`); await p.waitForLoadState("networkidle"); await p.waitForTimeout(800); }
async function tab(p, name) { await p.getByRole("button", { name: new RegExp(`^${name}`) }).first().click(); await p.waitForTimeout(500); }
async function runFirst(p, label) {
  const btn = p.getByRole("button", { name: "▶ Run this example" }).first();
  await btn.scrollIntoViewIfNeeded();
  await btn.click();
  await p.getByRole("button", { name: "▶ Run this example" }).first().waitFor({ timeout: 240000 });
  const status = p.locator('pre[role="status"]').first();
  await status.waitFor({ timeout: 240000 });
  log.push(`${label}: ${(await status.innerText()).slice(0, 400).replace(/\n/g, " | ")}`);
  await status.scrollIntoViewIfNeeded();
  return status;
}
let p = await page();
await go(p, "/"); await p.screenshot({ path: `${out}/01-dashboard-day-card.png`, fullPage: true });
await go(p, "/module/m0.1"); await p.screenshot({ path: `${out}/02-m0.1-daily-plan.png`, fullPage: true });
await go(p, "/module/m1.2"); await p.screenshot({ path: `${out}/03-m1.2-daily-plan-day1-done.png`, fullPage: true });
await go(p, "/module/m1.2/c01");
const n = await p.getByRole("button", { name: "▶ Run this example" }).count(); log.push(`m1.2 c01 run buttons: ${n}`);
await p.screenshot({ path: `${out}/04-m1.2-lesson-with-run-buttons.png`, fullPage: true });
await runFirst(p, "m1.2 c01 first example");
await p.screenshot({ path: `${out}/05-m1.2-example-after-run.png` });
await p.getByRole("button", { name: "Change it and run" }).first().click(); await p.waitForTimeout(1500);
await p.screenshot({ path: `${out}/06-m1.2-change-it-and-run.png` });
await go(p, "/module/m0.1/c01"); await runFirst(p, "m0.1 c01 first example"); await p.screenshot({ path: `${out}/07-m0.1-lesson-run.png` });
await go(p, "/module/m4.2"); await tab(p, "Examples");
log.push(`m4.2 examples run buttons: ${await p.getByRole("button", { name: "▶ Run this example" }).count()}`);
await runFirst(p, "m4.2 examples first"); await p.screenshot({ path: `${out}/08-m4.2-worked-example-run.png` });
await go(p, "/module/m2.3/c01");
log.push(`m2.3 c01 (PyTorch) run buttons: ${await p.getByRole("button", { name: "▶ Run this example" }).count()}`);
await p.screenshot({ path: `${out}/09-m2.3-pytorch-lesson-no-run-button.png`, fullPage: true });
await go(p, "/module/bc02"); await p.screenshot({ path: `${out}/10-blockchain-bc02-daily-plan-for-comparison.png`, fullPage: true });
const phone = await page(390, 844);
await go(phone, "/module/m1.2"); await phone.screenshot({ path: `${out}/11-phone-m1.2-daily-plan.png`, fullPage: true });
await go(phone, "/module/m1.2/c01"); await phone.screenshot({ path: `${out}/12-phone-m1.2-lesson.png` });
await browser.close();
console.log(log.join("\n"));
import("node:fs").then((fs) => fs.writeFileSync(`${out}/log.txt`, log.join("\n") + "\n"));
