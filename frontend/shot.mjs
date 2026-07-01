import { chromium } from "playwright";
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1180, height: 1500 }, deviceScaleFactor: 2 });
await p.goto("http://localhost:4174/", { waitUntil: "networkidle" });
await p.waitForTimeout(800);
await p.screenshot({ path: "/tmp/shot_idle.png", fullPage: true });
// simulate a processing state by injecting a job-like UI is complex; just capture idle.
await b.close();
console.log("shot saved");
