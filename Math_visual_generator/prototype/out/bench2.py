import time
from manim import *
import manimpango
def T(label, f):
    t=time.perf_counter(); f(); print(f"{label:34s} {(time.perf_counter()-t)*1000:8.1f} ms")
T("Text consolas A", lambda: Text("abc 123", font="Consolas"))
T("Text consolas A again", lambda: Text("abc 123", font="Consolas"))
T("Text consolas B", lambda: Text("xyz 987", font="Consolas"))
T("Text cambria", lambda: Text("xyz 9871", font="Cambria"))
T("Text default font", lambda: Text("xyz 98712"))
T("MarkupText cambria", lambda: MarkupText("<i>e</i> 5", font="Cambria"))
T("pango text2svg only", lambda: manimpango.text2svg([manimpango.TextSetting(0,4,"Consolas","NORMAL","NORMAL",0)] if False else None) if False else None)
