from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

GROQ_KEY = os.environ.get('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', '')

HTML = '''
<html><head><title>JARVIZ</title>
<style>body{background:#000;color:#00ffff;font-family:Arial;text-align:center;padding:20px}
#chat{max-width:500px;margin:auto;text-align:left}
.msg{background:#111;padding:10px;margin:5px;border-radius:10px}
input{width:70%;padding:10px}button{padding:10px;background:#00ffff;border:none}
</style></head>
<body><h1>JARVIZ</h1><div id="chat"></div>
<input id="t" placeholder="Escribe..."><button onclick="enviar()">Enviar</button>
<script>
async function enviar(){
let txt=document.getElementById('t').value;
document.getElementById('chat').innerHTML+='<div class=msg>Tu: '+txt+'</div>';
document.getElementById('t').value='';
let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({msg:txt})});
let d=await r.json();
document.getElementById('chat').innerHTML+='<div class=msg>JARVIZ: '+d.resp+'</div>';
}
</script></body></html>
'''

@app.route('/')
def inicio():
    return HTML

@app.route('/chat', methods=['POST'])
def chat():
    msg = request.json.get('msg', '')
    try:
        r = requests.post('https://api.groq.com/openai/v1/chat/completions',
            headers={'Authorization': 'Bearer ' + GROQ_KEY, 'Content-Type': 'application/json'},
            json={'model': 'llama-3.3-70b-versatile', 'messages': [{'role': 'user', 'content': msg}]}, timeout=20)
        resp = r.json()['choices'][0]['message']['content']
    except Exception as e:
        resp = 'Error: ' + str(e)
    return jsonify({'resp': resp})

if __name__ == '__main__':
    app.run()
