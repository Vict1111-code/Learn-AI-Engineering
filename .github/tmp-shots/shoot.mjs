// SHOTS: lines "name|hash|action" where action is plan, page, examples-run, exercise-run, videos, phone
import { chromium } from "playwright";
import { readFileSync, writeFileSync } from "node:fs";
const base = "http://localhost:4173", out = process.argv[2] || "shots";
const spec = readFileSync(".shots", "utf8").trim().split("\n").map((l) => l.split("|"));
const browser = await chromium.launch();
const log = [];
for (const [name, hash, action] of spec) {
  const phone = action === "phone";
  const p = await browser.newPage({ viewport: phone ? { width: 390, height: 844 } : { width: 1280, height: 900 } });
  p.on("pageerror", (e) => log.push(`${name} pageerror: ${e.message}`));
  await p.goto(`${base}/#${hash}`); await p.waitForLoadState("networkidle"); await p.waitForTimeout(800);
  try {
    if (action === "examples-run" || action === "videos") {
      await p.getByRole("button", { name: new RegExp(action === "videos" ? "^Videos" : "^Examples") }).first().click(); await p.waitForTimeout(600);
    }
    if (action === "examples-run" || action === "lesson-run") {
      const n = await p.getByRole("button", { name: "▶ Run this example" }).count();
      const b = p.getByRole("button", { name: "▶ Run this example" }).nth(n - 1);
      await b.scrollIntoViewIfNeeded(); await b.click();
      const st = p.locator('pre[role="status"]').first(); await st.waitFor({ timeout: 240000 });
      log.push(`${name}: ${n} run buttons; last prints: ${(await st.innerText()).slice(0, 250).replace(/\n/g, " | ")}`);
      await st.scrollIntoViewIfNeeded(); await p.mouse.wheel(0, -300); await p.waitForTimeout(400);
      await p.screenshot({ path: `${out}/${name}.png` });
    } else if (action === "exercise-run") {
      await p.getByRole("button", { name: /^Run tests/ }).first().click();
      await p.getByText(/tests passed/).first().waitFor({ timeout: 240000 }).catch(() => {});
      await p.waitForTimeout(1000);
      log.push(`${name}: ${(await p.getByText(/tests passed/).first().innerText().catch(() => "no result"))}`);
      await p.screenshot({ path: `${out}/${name}.png`, fullPage: true });
    } else await p.screenshot({ path: `${out}/${name}.png`, fullPage: action !== "phone" && action !== "page" });
  } catch (e) { log.push(`${name}: ERROR ${e.message}`); await p.screenshot({ path: `${out}/${name}.png` }); }
  await p.close();
}
await browser.close();
console.log(log.join("\n")); writeFileSync(`${out}/log.txt`, log.join("\n") + "\n");
