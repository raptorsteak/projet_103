#!/usr/bin/env python3
"""Cyber Launcher : lanceur d'outils de cybersécurité avec documentation.
Lancer :  python3 server.py   puis ouvrir http://localhost:8080
Aucune dépendance (bibliothèque standard uniquement), fonctionne hors ligne.
"""
import json, os, shlex, shutil, stat, subprocess, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST, PORT = "127.0.0.1", 8081
  # écoute uniquement en local (sécurité)


def T(id, name, cat, binary, desc, ex, gui=None, note="", help_args=None):
    return dict(
        id=id,
        name=name,
        cat=cat,
        bin=binary,
        desc=desc,
        ex=ex,
        gui=gui,
        note=note,
        help_args=help_args
    )


TOOLS = [
    # --- Défense ---
    T("fail2ban", "Fail2ban", "Détection / défense", "fail2ban-client",
      "Bannit automatiquement les adresses qui font trop de tentatives de connexion ratées. https://fail2ban.readthedocs.io/en/latest/",
      ["sudo fail2ban-client status", "sudo fail2ban-client status sshd", "sudo fail2ban-client unban 192.168.1.50"],help_args=["-h"]),
    # --- Wi-Fi ---
    T("aircrack", "Aircrack-ng", "Wi-Fi", "aircrack-ng",
      "Suite d'audit Wi-Fi (capture et test de clés WPA). https://www.aircrack-ng.org/doku.php?id=getting_started",
      ["sudo airmon-ng start wlan1", "sudo airodump-ng wlan1mon", "aircrack-ng -w liste.txt capture.cap"],
      note="Nécessite une carte Wi-Fi USB compatible mode monitor.", help_args=["-h"]),
    # --- Chiffrement / réseau ---
    T("gpg", "GnuPG", "Chiffrement", "gpg",
      "Chiffrement et signature de fichiers, gestion de clés.https://www.gnupg.org/documentation/",
      ["gpg --full-generate-key", "gpg -c fichier.txt", "gpg --verify fichier.sig"],help_args=["--help"]),
    T("openssl", "OpenSSL", "Chiffrement", "openssl",
      "Certificats, chiffrement, tests de connexions TLS.",
      ["openssl s_client -connect 192.168.1.10:443", "openssl req -x509 -newkey rsa:2048 -nodes -keyout k.pem -out c.pem -days 365"],help_args=["help"]),
    # --- Pare-feu ---
    T("nftables", "nftables", "Pare-feu", "nft",
      "Filtrage de paquets au niveau du noyau Linux. https://wiki.nftables.org/wiki-nftables/index.php/Main_Page",
      ["sudo nft list ruleset", "sudo nft add rule inet filter input tcp dport 22 accept"], help_args=["--help"]),
        # --- Développement ---
    T("vscode", "Visual Studio Code", "Développement", "code",
      "Éditeur de code multiplateforme. https://code.visualstudio.com/docs",
      ["code .", "code fichier.py", "code --version"],
      gui=["code"]),

    # --- Accès distant ---
    T("putty", "PuTTY", "Accès distant / SSH", "putty",
      "Client SSH graphique permettant de se connecter à des serveurs distants.https://the.earth.li/~sgtatham/putty/0.85/htmldoc/",
      ["putty", "putty -ssh utilisateur@192.168.1.10"],
      gui=["putty"]),
    # --- Trafic ---
    T("wireshark", "Wireshark", "Analyse de trafic", "wireshark",
      "Analyseur de paquets graphique. https://www.wireshark.org/docs/",
      ["Choisir l'interface (eth0), cliquer sur l'aileron pour capturer",
       "Filtre d'affichage : http || dns", "Filtre : ip.addr == 192.168.1.10"],
      gui=["wireshark"], note="Pour capturer sans être root : sudo usermod -aG wireshark $USER puis se reconnecter.")
]
BY_ID = {t["id"]: t for t in TOOLS}



def find_terminal():
    for term in ("lxterminal", "x-terminal-emulator", "xterm"):
        if shutil.which(term):
            return term
    return None


def launch(tool):
    if not shutil.which(tool["bin"]):
        return False, f"{tool['name']} n'est pas installé (sudo apt install ...)."

    env = os.environ.copy()
    env.setdefault("DISPLAY", ":0")

    try:
        # Lancement des applications graphiques
        if tool.get("gui"):
            subprocess.Popen(
                tool["gui"],
                env=env,
                start_new_session=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return True, f"{tool['name']} lancé."

        # Recherche d'un terminal
        term = find_terminal()

        if not term:
            return False, "Aucun terminal trouvé (lxterminal, xterm)."

        # Préparation de la documentation
        lines = [
            f"=== {tool['name']} ===",
            tool["desc"],
            "",
            "Exemples :"
        ] + ["  " + e for e in tool["ex"]]

        if tool.get("note"):
            lines += ["", "Attention : " + tool["note"]]

        # Menu d'aide
        help_args = tool.get("help_args") or []

        lines += [
            "",
            "===================================",
            "         MENU D'AIDE AUTOMATIQUE",
            "===================================",
            ""
        ]

        if help_args:
            lines += [
                "Commande d'aide : " + tool["bin"] + " " + " ".join(help_args),
                ""
            ]

        # Construction sécurisée de la commande
        help_command = ""

        if help_args:
            help_command = (
                shlex.quote(tool["bin"]) + " " +
                " ".join(shlex.quote(arg) for arg in help_args)
            )

        # Création du script Bash
        script = (
            "#!/bin/bash\n"
            "clear\n"
            "printf '%s\\n' " +
            " ".join(shlex.quote(l) for l in lines) +
            "\n"
        )

        if help_command:
            script += help_command + "\n"

        script += "\necho\nexec bash\n"

        # Écriture du fichier temporaire
        fd, path = tempfile.mkstemp(
            suffix=".sh",
            prefix="cyberlauncher-"
        )

        with os.fdopen(fd, "w") as f:
            f.write(script)

        os.chmod(
            path,
            os.stat(path).st_mode | stat.S_IXUSR
        )

        # Ouverture du terminal
        subprocess.Popen(
            [term, "-e", path],
            env=env,
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        return True, f"Terminal ouvert pour {tool['name']}."

    except Exception as e:
        return False, f"Erreur : {e}"



PAGE = r"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cyber Launcher</title>
<style>
:root{--bg:#0e1419;--panel:#161d25;--line:#26323d;--txt:#dbe6ee;--mut:#8497a6;--acc:#2fd37f;--bad:#e5645a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);font:15px/1.5 system-ui,sans-serif;height:100vh;display:flex;flex-direction:column}
header{padding:10px 16px;border-bottom:1px solid var(--line);display:flex;gap:12px;align-items:center}
header h1{font-size:17px;margin:0;color:var(--acc);font-family:monospace}
header input{flex:1;max-width:320px;padding:7px 10px;background:var(--panel);border:1px solid var(--line);border-radius:6px;color:var(--txt)}
main{flex:1;display:flex;min-height:0}
#list{width:310px;overflow:auto;border-right:1px solid var(--line);padding:8px}
.cat{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--mut);margin:14px 6px 4px}
.item{display:flex;justify-content:space-between;align-items:center;padding:8px 10px;border-radius:6px;cursor:pointer}
.item:hover{background:var(--panel)} .item.sel{background:var(--panel);outline:1px solid var(--acc)}
.dot{font-size:11px;padding:1px 7px;border-radius:10px;border:1px solid}
.ok{color:var(--acc)} .ko{color:var(--bad)}
#doc{flex:1;overflow:auto;padding:24px 32px}
#doc h2{margin:0 0 4px;font-size:26px} .tag{color:var(--mut);font-size:13px}
button{background:var(--acc);color:#04170d;border:0;border-radius:6px;padding:9px 18px;font-weight:600;font-size:15px;cursor:pointer;margin:14px 0}
button:disabled{background:var(--line);color:var(--mut);cursor:not-allowed}
h3{font-size:13px;text-transform:uppercase;letter-spacing:.08em;color:var(--mut);margin:22px 0 8px}
code{display:block;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:8px 12px;margin:6px 0;font-family:monospace;font-size:13.5px;cursor:pointer}
code:hover{border-color:var(--acc)}
.warn{background:#2a2112;border:1px solid #6b5420;border-radius:6px;padding:10px 14px;color:#e8c872}
.legal{margin-top:30px;color:var(--mut);font-size:13px}
#msg{min-height:22px;font-size:14px}
@media(max-width:700px){main{flex-direction:column}#list{width:100%;max-height:40vh;border-right:0;border-bottom:1px solid var(--line)}#doc{padding:16px}}
</style></head><body>
<header><h1>&gt;_ Cyber Launcher</h1><input id="q" placeholder="Rechercher un outil..." autocomplete="off"></header>
<main><nav id="list"></nav><section id="doc"><p class="tag">Sélectionnez un outil dans la liste.</p></section></main>
<script>
let tools=[],cur=null;
const $=id=>document.getElementById(id);
function el(tag,cls,txt){const e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e}
async function load(){tools=await (await fetch('/api/tools')).json();renderList();}
function renderList(){
  const q=$('q').value.toLowerCase(),box=$('list');box.replaceChildren();let last='';
  tools.filter(t=>(t.name+t.cat+t.desc).toLowerCase().includes(q)).forEach(t=>{
    if(t.cat!==last){box.append(el('div','cat',t.cat));last=t.cat}
    const d=el('div','item'+(cur&&cur.id===t.id?' sel':''));
    d.append(el('span','',t.name),el('span','dot '+(t.installed?'ok':'ko'),t.installed?'installé':'absent'));
    d.onclick=()=>{cur=t;renderList();renderDoc()};box.append(d)});
}
function renderDoc(){
  const t=cur,d=$('doc');d.replaceChildren();
  d.append(el('h2','',t.name),el('div','tag',t.cat+' · commande : '+t.bin),el('p','',t.desc));
  const b=el('button','',t.gui?'Lancer l\'application':'Ouvrir dans un terminal');b.disabled=!t.installed;
  b.onclick=()=>launch(t);d.append(b,el('div','',''));d.lastChild.id='msg';
  if(!t.installed)d.append(el('p','tag','Non installé. Essayez : sudo apt install '+t.bin));
  d.append(el('h3','','Exemples (cliquer pour copier)'));
  t.ex.forEach(e=>{const c=el('code','',e);c.onclick=()=>{navigator.clipboard&&navigator.clipboard.writeText(e);c.style.borderColor='var(--acc)'};d.append(c)});
  if(t.note){d.append(el('h3','','À savoir'),el('div','warn',t.note))}
  d.append(el('p','legal','À utiliser uniquement sur votre propre réseau de test ou avec une autorisation écrite.'));
}
async function launch(t){
  const m=$('msg');m.textContent='Lancement...';
  try{const r=await fetch('/api/launch',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:t.id})});
  const j=await r.json();m.textContent=j.message;m.className=j.ok?'ok':'ko'}catch(e){m.textContent='Erreur de communication avec le serveur.';m.className='ko'}
}
$('q').oninput=renderList;load();
</script></body></html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _host_ok(self):
        return self.headers.get("Host", "") in (f"localhost:{PORT}", f"127.0.0.1:{PORT}")

    def do_GET(self):
        if not self._host_ok():
            return self._send(403, "{}")
        if self.path == "/":
            self._send(200, PAGE, "text/html")
        elif self.path == "/api/tools":
            out = [dict(t, installed=shutil.which(t["bin"]) is not None) for t in TOOLS]
            self._send(200, json.dumps(out))
        else:
            self._send(404, "{}")

    def do_POST(self):
        if self.path != "/api/launch" or not self._host_ok():
            return self._send(403, "{}")
        origin = self.headers.get("Origin")
        if origin and origin not in (f"http://localhost:{PORT}", f"http://127.0.0.1:{PORT}"):
            return self._send(403, "{}")
        try:
            n = int(self.headers.get("Content-Length", 0))
            tool = BY_ID.get(json.loads(self.rfile.read(n)).get("id"))
        except Exception:
            tool = None
        if not tool:
            return self._send(400, json.dumps(dict(ok=False, message="Outil inconnu.")))
        ok, msg = launch(tool)
        self._send(200, json.dumps(dict(ok=ok, message=msg)))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"Cyber Launcher : http://localhost:{PORT}  (Ctrl+C pour arrêter)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
