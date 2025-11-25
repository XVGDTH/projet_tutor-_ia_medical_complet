# docteur_nova_chat.py → VERSION QUI MARCHE À 100% SUR TON PC
import os
import time
from datetime import datetime
from rich.console import Console
from rich.markdown import Markdown

console = Console()

# Chemin ABSOLU vers ton dossier pretrained (avec les espaces bien gérés)
MODEL_PATH = r"C:\Users\USER\Desktop\Nouveau dossier\pretrained"

print("""
╔══════════════════════════════════════════════════════════╗
║             DOCTEUR NOVA - IA Médicale 2025            ║
║           Le médecin intelligent du Burkina           ║
╚══════════════════════════════════════════════════════════╝
""")
time.sleep(1.5)

console.print("[bold green]Chargement du cerveau médical... (30-60 sec la première fois)[/bold green]")

from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
import torch

# Chargement en mode LOCAL uniquement
tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, local_files_only=True, use_fast=True)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    local_files_only=True,           # ← LIGNE MAGIQUE QUI RÉSOUT TOUT
    device_map="auto",
    torch_dtype=torch.float16,
    quantization_config=BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4"
    )
)

console.print("[bold green]Docteur Nova est prêt ![/bold green]")

def ask_nova(message):
    prompt = f"""Tu es Docteur Nova, un médecin expérimenté, empathique et très intelligent.
Tu parles un français parfait, clair et rassurant.
Tu poses des questions si besoin.
Tu rappelles toujours que tu n'es pas un vrai médecin.

Patient : {message}
Docteur Nova :"""

    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    
    console.print(f"\n[bold blue][Doctor] Docteur Nova réfléchit à votre cas...[/bold blue]")
    time.sleep(1.5)
    
    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=600,
            temperature=0.7,
            do_sample=True,
            top_p=0.9,
            repetition_penalty=1.15
        )
    
    response = tokenizer.decode(output[0], skip_special_tokens=True)
    response = response.split("Docteur Nova :")[-1].strip()
    return response

# === INTERFACE MAGNIFIQUE ===
console.print("\n[bold cyan]Docteur Nova[/bold cyan] [En ligne] Bonjour ! Je suis Docteur Nova,")
console.print("votre assistant médical intelligent. Comment vous sentez-vous aujourd'hui ?")

while True:
    try:
        user_input = console.input("\n[bold yellow][Person] Vous[/bold yellow]: ")
        
        if user_input.lower() in ["quit", "bye", "au revoir", "stop", "merci"]:
            console.print(f"\n[bold cyan]Docteur Nova [{datetime.now().strftime('%H:%M')}]")
            console.print("Prenez soin de vous ! À très bientôt")
            break
            
        if not user_input.strip():
            continue
            
        response = ask_nova(user_input)
        now = datetime.now().strftime("%H:%M:%S")
        console.print(f"\n[bold cyan]Docteur Nova [{now}][/bold cyan]")
        console.print(Markdown(response))
        console.print("\n" + "─" * 70)
        
    except KeyboardInterrupt:
        console.print("\n\nAu revoir ! Portez-vous bien")
        break