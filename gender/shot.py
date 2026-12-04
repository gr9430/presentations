"""Screenshot Peeper's SEE screen (runtime tab) from the snapshot — no films are opened."""
import sys, time
from mn import M
url = open(sys.argv[1]).read().split()[0]
m = M(); m.cmd("WebDriver:SetWindowRect", {"width": 1400, "height": 900})
m.cmd("WebDriver:Navigate", {"url": url}); time.sleep(2)
m.js("for (const e of document.querySelectorAll('#films > *')) if (e.textContent.includes('Bay of Blood')) e.click()")
m.js("for (const a of document.querySelectorAll('#steps a')) if (a.textContent.includes('SEE')) a.click()"); time.sleep(2)
m.js("for (const s of document.querySelectorAll('.tabs span')) if (s.dataset.t==='runtime') s.click()"); time.sleep(3)
m.cmd("WebDriver:SetWindowRect", {"width": 1400, "height": 900}); m.shot("peeper.png")
