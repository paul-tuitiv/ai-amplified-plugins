#!/usr/bin/env python3
"""Print the one-panel setup form (an HTML fragment) for an app that draws inline HTML widgets.

The form is drawn in the conversation. Its Start setup button hands a one-line answer to the chat
(window.sendPrompt, where the app has it) and always shows the line with a Copy button, because in a
Claude project the line usually lands in the message box unsent: the client then presses Send.

  setup_form.py --spelling ask|uk|us --name "<full name or empty>" --folder ask|skip
                [--folder-name "AI Amplified"] [--cloud "Dropbox"] --rail ask|skip

Only the questions marked "ask" appear. Prints the fragment to stdout; writes nothing.
"""
import argparse
import html
import json

CSS = (".f{font:15px/1.5 system-ui,sans-serif;color:var(--text-primary);padding:4px 2px}"
       ".f .q{font-weight:600;margin:14px 0 4px}"
       ".f label.o{display:block;border:1px solid var(--border);border-radius:8px;padding:7px 10px;margin:4px 0;cursor:pointer}"
       ".f label.o small{color:var(--text-secondary);display:block}"
       ".f input[type=text]{width:100%;box-sizing:border-box;padding:7px 9px;border:1px solid var(--border);border-radius:8px;background:transparent;color:var(--text-primary);font:inherit}"
       ".f .p{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:10px 12px}"
       ".f button{font:inherit;font-weight:600;padding:8px 16px;border-radius:8px;border:1px solid var(--border);background:var(--surface-1);color:var(--text-accent);cursor:pointer;margin-top:14px}"
       ".f code{font-size:13px}.f .err{color:var(--text-danger);font-size:13px}")

JS = r"""(function(){var root=document.currentScript?document.currentScript.parentNode:document;
function q(s){return root.querySelector(s)}function v(n){var x=q('input[name='+n+']:checked');return x?x.value:''}
var ot=q('#ot');root.querySelectorAll('input[name=fold]').forEach(function(x){x.addEventListener('change',function(){if(ot)ot.style.display=v('fold')==='other'?'block':'none'})});
q('#go').addEventListener('click',function(){var parts=[],err='';
if(q('input[name=lang]'))parts.push('English '+v('lang'));
if(q('#nm')){var n=q('#nm').value.trim();if(n.split(/\s+/).length<2)err='Please give your full name for the licence.';parts.push('licence name '+n)}
if(q('input[name=fold]')){var f=v('fold');if(f==='other'){f=ot.value.trim();if(!f)err=err||'Please type where the folder should go.'}
else if(f==='existing'){f='I already have a programme'}parts.push('folder '+f)}
if(q('input[name=rail]'))parts.push('Hyper Task '+(v('rail')==='rail'?'app':'Command Centre only'));
q('#err').textContent=err;if(err)return;
var line='Setup answers: '+parts.join('; ')+'.';q('#line').textContent=line;q('#out').style.display='block';
try{if(typeof window.sendPrompt==='function')window.sendPrompt(line)}catch(e){}});
q('#cp').addEventListener('click',function(){var t=q('#line').textContent,m=q('#cpm');
try{navigator.clipboard.writeText(t).then(function(){m.textContent='Copied. Paste it into the message box and press Send.'},function(){m.textContent='Select the line above, copy it, paste it into the message box and press Send.'})}catch(e){m.textContent='Select the line above, copy it, paste it into the message box and press Send.'}});})();"""


def opt(name, value, label, note, checked=False):
    return (f'<label class="o"><input type="radio" name="{name}" value="{html.escape(value)}"'
            f'{" checked" if checked else ""}> {label} <small>{note}</small></label>')


def build(a):
    us = a.spelling == "us"
    prog = "program" if us else "programme"
    out = [f"<style>{CSS}</style>", '<div class="f">',
           '<div style="font-size:13px;color:var(--text-accent)">tuitiv \u00b7 AI Amplified</div>',
           f'<div style="font-size:22px;font-weight:700;margin:2px 0 8px">Set up your {prog}</div>',
           '<div class="p"><b>Licence terms.</b> AI Amplified is licensed to you for your own use. Setup '
           'stamps the full terms with your name and today\'s date in '
           '<code>Programme Setup/Tuitiv-AI-Amplified-Plugin-Terms.md</code>. Using the '
           f'{prog} means you accept them.</div>']
    n = 0
    if a.spelling == "ask":
        n += 1
        out += [f'<div class="q">{n}. Your English</div>',
                opt("lang", "UK", "UK English", "programme, colour, organise; dates as 21 December", True),
                opt("lang", "US", "US English", "program, color, organize; dates as December 21")]
    n += 1
    out += [f'<div class="q">{n}. Your full name, for the licence</div>',
            f'<input type="text" id="nm" value="{html.escape(a.name)}" placeholder="First and last name">']
    if a.folder == "ask":
        n += 1
        fn = html.escape(a.folder_name)
        out += [f'<div class="q">{n}. Where your {prog} goes</div>',
                opt("fold", f"Documents/{a.folder_name}", f"<code>Documents/{fn}</code>",
                    "Recommended. A new folder in your Documents. You'll get one Allow prompt for "
                    "Documents, and I'll work only inside the new folder.", True)]
        if a.cloud:
            c = html.escape(a.cloud)
            out.append(opt("fold", f"{a.cloud}/{a.folder_name}", f"<code>{c}/{fn}</code>",
                           f"The same, inside {c}, so it's on your other computers too."))
        out += [opt("fold", "other", "Somewhere else", "Type the place, for example Documents/Clients"),
                '<input type="text" id="ot" placeholder="Type the place" style="display:none;margin-top:4px">',
                opt("fold", "existing", f"I already have a {prog}",
                    "On another computer or in a cloud folder. I'll help you find it.")]
    if a.rail == "ask":
        n += 1
        out += [f'<div class="q">{n}. Hyper Task</div>',
                opt("rail", "rail", "The Hyper Task app", "Recommended. A slim rail on the edge of your "
                    "screen with alerts, and the live Command Centre.", True),
                opt("rail", "cc", "Command Centre only", "No app to install. Say \"hello\" and it opens in "
                    "the chat. Email and calendar checks still run. You can add the app later.")]
    out += ['<button id="go">Start setup</button><div id="err" class="err"></div>',
            '<div id="out" style="display:none;margin-top:10px">',
            '<div style="font-size:13px;color:var(--text-secondary);margin-bottom:4px">Now press '
            '<b>Send</b> in the message box. If your answers aren\'t there, press Copy and paste them in.</div>',
            '<div id="line" class="p" style="font:12px/1.5 ui-monospace,Menlo,monospace;user-select:all"></div>',
            '<button id="cp" style="margin-top:6px">Copy</button>',
            '<div id="cpm" style="font-size:13px;color:var(--text-secondary);margin-top:4px"></div></div>',
            '</div>', f"<script>{JS}</script>"]
    return "".join(out)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--spelling", choices=["ask", "uk", "us"], default="ask")
    p.add_argument("--name", default="")
    p.add_argument("--folder", choices=["ask", "skip"], default="ask")
    p.add_argument("--folder-name", default="AI Amplified")
    p.add_argument("--cloud", default="")
    p.add_argument("--rail", choices=["ask", "skip"], default="skip")
    p.add_argument("--json", action="store_true", help="print the show_widget input as JSON")
    a = p.parse_args()
    frag = build(a)
    print(json.dumps({"title": "ai-amplified-setup", "widget_code": frag}) if a.json else frag)


if __name__ == "__main__":
    main()
