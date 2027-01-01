import os,sys,time,subprocess,tempfile,urllib.request
from playwright.sync_api import sync_playwright
with tempfile.TemporaryDirectory() as d:
 env={**os.environ,"NPIP_DB":d+"/smoke.db","NPIP_OPERATOR_KEY":"browser-operator-key-demo","NPIP_AUDITOR_KEY":"browser-auditor-key-demo"}
 proc=subprocess.Popen([sys.executable,"-m","uvicorn","app.main:app","--host","127.0.0.1","--port","8017"],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for _ in range(50):
   try: urllib.request.urlopen("http://127.0.0.1:8017/health",timeout=.2);break
   except:time.sleep(.2)
  with sync_playwright() as p:
   b=p.chromium.launch(headless=True,args=["--no-sandbox"])
   page=b.new_page(viewport={"width":1440,"height":1000});errors=[]
   page.on("pageerror",lambda e:errors.append(str(e)))
   page.goto("http://127.0.0.1:8017")
   page.locator('input[name=key]').fill("browser-operator-key-demo")
   page.locator("#loginForm button").click()
   page.locator("#metrics .metric").first.wait_for()
   page.locator("#screenAll").click()
   page.locator("#alert").wait_for(timeout=10000)
   page.wait_for_function("document.getElementById('alert').textContent.includes('غربالگری')",timeout=10000)
   page.screenshot(path="/tmp/npip_dashboard.png",full_page=True)
   page.locator("#openCases").click()
   page.locator("#caseTable .open-case").first.click()
   page.locator("#detailBody .check").first.wait_for()
   page.screenshot(path="/tmp/npip_detail.png",full_page=True)
   page.locator('button[data-view=simulation]').click()
   page.locator("#simulationMetrics .metric").first.wait_for()
   page.locator("#simulationTable .sim-open").first.wait_for()
   page.locator("#simulationSource").select_option("SATE")
   page.locator('#simulationTable[data-source="SATE"] .sim-open[data-id^="SIM-SATE-"]').first.wait_for()
   page.locator("#simulationTable .sim-open").first.click()
   page.locator("#simulationDetail table").wait_for()
   assert page.locator("#adoptCase").count()==0
   page.locator("#simulationSource").select_option("SETAD")
   page.locator('#simulationTable[data-source="SETAD"] .sim-open[data-id^="SIM-SETAD-"]').first.wait_for()
   page.locator("#simulationTable .sim-open").first.click()
   page.locator("#adoptCase").click()
   page.locator("#caseHeader #runScreen").wait_for()
   page.locator("#runScreen").click()
   page.locator("#detailBody .check").first.wait_for()
   page.locator("#logout").click()
   page.locator('input[name=key]').fill("browser-auditor-key-demo");page.locator("#loginForm button").click()
   page.locator("#auditNav").click();page.locator("#auditTable table").wait_for()
   assert not errors,errors
   page.set_viewport_size({"width":390,"height":844});page.locator('button[data-view=overview]').click();page.locator("#metrics .metric").first.wait_for()
   page.screenshot(path="/tmp/npip_mobile.png",full_page=True)
   print("BROWSER SMOKE PASSED: login, dashboard, batch screening, case detail, auditor audit, responsive mobile, simulation filters, research detail, adoption. No page errors.")
   b.close()
 finally:proc.terminate();proc.wait()
