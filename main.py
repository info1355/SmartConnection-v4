# -*- coding: utf-8 -*-
import os, ssl, socket, time, threading, urllib.request, urllib.error
from datetime import datetime
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.utils import platform
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
try:
 import arabic_reshaper
 from bidi.algorithm import get_display
 def fa(s): return get_display(arabic_reshaper.reshape(str(s)))
except Exception:
 def fa(s): return str(s)
KV = r"""
<Root>:
 orientation: "vertical"
 padding: "12dp"
 spacing: "8dp"
 canvas.before:
  Color:
   rgba: .055,.075,.12,1
  Rectangle:
   pos: self.pos
   size: self.size
 Label:
  text: root.heading
  font_size: "21sp"
  bold: True
  color: .35,.82,1,1
  size_hint_y: None
  height: "42dp"
 Label:
  text: root.status
  font_size: "15sp"
  color: .95,.95,.98,1
  text_size: self.width,None
  halign: "right"
  size_hint_y: None
  height: "48dp"
 GridLayout:
  cols: 2
  spacing: "6dp"
  size_hint_y: None
  height: "108dp"
  Label:
   text: root.dns
   color: 1,1,1,1
  Label:
   text: root.tls
   color: 1,1,1,1
  Label:
   text: root.http
   color: 1,1,1,1
  Label:
   text: root.openai
   color: 1,1,1,1
 BoxLayout:
  size_hint_y: None
  height: "48dp"
  spacing: "8dp"
  Button:
   text: "شروع بررسی"
   on_release: root.start_check()
  Button:
   text: "پایش مداوم"
   on_release: root.toggle_monitor()
 BoxLayout:
  size_hint_y: None
  height: "44dp"
  spacing: "8dp"
  Button:
   text: "ذخیره گزارش"
   on_release: root.save_report()
  Button:
   text: "پاک‌سازی نمایش"
   on_release: root.clear_log()
 Label:
  text: root.advice
  color: .55,.9,.7,1
  text_size: self.width,None
  halign: "right"
  valign: "top"
  size_hint_y: None
  height: "64dp"
 ScrollView:
  do_scroll_x: False
  Label:
   text: root.log_text
   color: .88,.9,.94,1
   font_size: "13sp"
   text_size: self.width,None
   size_hint_y: None
   height: self.texture_size[1]+dp(16)
   halign: "right"
   valign: "top"
"""
class Root(BoxLayout):
 heading=StringProperty("")
 status=StringProperty("")
 dns=StringProperty("")
 tls=StringProperty("")
 http=StringProperty("")
 openai=StringProperty("")
 advice=StringProperty("")
 log_text=StringProperty("")
 def __init__(self,**kw):
  super().__init__(**kw); self.results=[]; self.monitor_event=None; self.busy=False
  self.heading=fa("دستیار هوشمند اتصال - نسخه ۴")
  self.status=fa("برای بررسی کیفیت ارتباط، شروع بررسی را انتخاب کنید.")
  self.dns=fa("DNS: آماده"); self.tls=fa("TLS: آماده")
  self.http=fa("ChatGPT: آماده"); self.openai=fa("OpenAI: آماده")
  self.advice=fa("این برنامه فقط عیب‌یابی می‌کند و تنظیمات شبکه را تغییر نمی‌دهد.")
  self.log_text=fa("گزارش‌ها در این بخش نمایش داده می‌شوند.")
 def add_log(self,line):
  self.results.append(datetime.now().strftime("%H:%M:%S")+" | "+line)
  self.results=self.results[-150:]; self.log_text=fa("\n".join(self.results[-35:]))
 def start_check(self):
  if self.busy:return
  self.busy=True; self.status=fa("در حال بررسی…")
  threading.Thread(target=self._worker,daemon=True).start()
 def _worker(self):
  r={}; t=time.time()
  try: socket.getaddrinfo("chatgpt.com",443); r["dns"]=("موفق",round((time.time()-t)*1000))
  except Exception as e:r["dns"]=("ناموفق: "+str(e)[:70],None)
  t=time.time()
  try:
   ctx=ssl.create_default_context()
   with socket.create_connection(("chatgpt.com",443),timeout=8) as s:
    with ctx.wrap_socket(s,server_hostname="chatgpt.com"):pass
   r["tls"]=("موفق",round((time.time()-t)*1000))
  except Exception as e:r["tls"]=("ناموفق: "+str(e)[:70],None)
  r["http"]=self._http("https://chatgpt.com/")
  r["openai"]=self._http("https://api.openai.com/v1/models")
  Clock.schedule_once(lambda dt:self._display(r),0)
 def _http(self,url):
  t=time.time(); req=urllib.request.Request(url,headers={"User-Agent":"SmartConnectionAssistant/4.0"})
  try:
   with urllib.request.urlopen(req,timeout=10) as x:return ("پاسخ HTTP "+str(x.status),round((time.time()-t)*1000))
  except urllib.error.HTTPError as e:
   if e.code in (401,403,404,405):return ("سرور پاسخ داد؛ HTTP "+str(e.code),round((time.time()-t)*1000))
   return ("HTTP "+str(e.code),round((time.time()-t)*1000))
  except Exception as e:return ("ناموفق: "+str(e)[:70],None)
 def _display(self,r):
  def f(k,n):
   v,ms=r[k]; return n+": "+v+((" | "+str(ms)+" ms") if ms is not None else "")
  self.dns=fa(f("dns","DNS")); self.tls=fa(f("tls","TLS"))
  self.http=fa(f("http","ChatGPT HTTPS")); self.openai=fa(f("openai","OpenAI API"))
  fails=sum(v[1] is None for v in r.values())
  self.status=fa("بررسی کامل شد؛ "+("اختلال در "+str(fails)+" بخش." if fails else "سرویس‌ها پاسخ‌گو هستند."))
  self.advice=fa("پیشنهاد: اتصال Wi-Fi و داده همراه را جداگانه مقایسه کنید؛ در صورت تداوم اختلال، با پشتیبانی شبکه تماس بگیرید." if fails else "مسیر فعلی پاسخ‌گو است. این آزمون، ورود حساب یا عملکرد کامل برنامه ChatGPT را تضمین نمی‌کند.")
  self.add_log(" | ".join(v[0] for v in r.values())); self.busy=False
 def toggle_monitor(self):
  if self.monitor_event:self.monitor_event.cancel();self.monitor_event=None;self.status=fa("پایش متوقف شد.")
  else:self.monitor_event=Clock.schedule_interval(lambda dt:self.start_check(),60);self.status=fa("پایش فعال؛ هر ۶۰ ثانیه.");self.start_check()
 def save_report(self):
  try:
   p=os.path.join(App.get_running_app().user_data_dir,"connection_report.txt")
   with open(p,"w",encoding="utf-8") as f:f.write("\n".join(self.results) or "No report yet")
   self.status=fa("گزارش ذخیره شد: "+p)
  except Exception as e:self.status=fa("خطا در ذخیره گزارش: "+str(e))
 def clear_log(self):self.results=[];self.log_text=fa("نمایش گزارش پاک شد.")
class SmartConnectionApp(App):
 def build(self):
  Builder.load_string(KV);return Root()
if __name__=="__main__":SmartConnectionApp().run()
