# import os, json, itertools, bisect, gc

# from transformers import AutoModelForCausalLM, AutoTokenizer, AutoConfig
# import transformers
# import torch
# from accelerate import Accelerator
# import accelerate
# import time

# model = None
# tokenizer = None
# generator = None
# os.environ["CUDA_VISIBLE_DEVICES"]="0"

# def load_model(model_name, eight_bit=0, device_map="auto"):
#     global model, tokenizer, generator

#     print("Loading "+model_name+"...")

#     if device_map == "zero":
#         device_map = "balanced_low_0"

#     # config
#     gpu_count = torch.cuda.device_count()
#     print('gpu_count', gpu_count)

#     tokenizer = transformers.LLaMATokenizer.from_pretrained(model_name)
#     model = transformers.LLaMAForCausalLM.from_pretrained(
#         model_name,
#         #device_map=device_map,
#         #device_map="auto",
#         torch_dtype=torch.float16,
#         #max_memory = {0: "14GB", 1: "14GB", 2: "14GB", 3: "14GB",4: "14GB",5: "14GB",6: "14GB",7: "14GB"},
#         #load_in_8bit=eight_bit,
#         #from_tf=True,
#         low_cpu_mem_usage=True,
#         load_in_8bit=False,
#         cache_dir="cache"
#     ).cuda()

#     generator = model.generate

# load_model("./pretrained/")

# First_chat = "ChatDoctor: I am ChatDoctor, what medical questions do you have?"
# print(First_chat)
# history = []
# history.append(First_chat)

# def go():
#     invitation = "ChatDoctor: "
#     human_invitation = "Patient: "

#     # input
#     msg = input(human_invitation)
#     print("")

#     history.append(human_invitation + msg)

#     fulltext = "If you are a doctor, please answer the medical questions based on the patient's description. \n\n" + "\n\n".join(history) + "\n\n" + invitation
#     #fulltext = "\n\n".join(history) + "\n\n" + invitation
    
#     #print('SENDING==========')
#     #print(fulltext)
#     #print('==========')

#     generated_text = ""
#     gen_in = tokenizer(fulltext, return_tensors="pt").input_ids.cuda()
#     in_tokens = len(gen_in)
#     with torch.no_grad():
#             generated_ids = generator(
#                 gen_in,
#                 max_new_tokens=200,
#                 use_cache=True,
#                 pad_token_id=tokenizer.eos_token_id,
#                 num_return_sequences=1,
#                 do_sample=True,
#                 repetition_penalty=1.1, # 1.0 means 'off'. unfortunately if we penalize it it will not output Sphynx:
#                 temperature=0.5, # default: 1.0
#                 top_k = 50, # default: 50
#                 top_p = 1.0, # default: 1.0
#                 early_stopping=True,
#             )
#             generated_text = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0] # for some reason, batch_decode returns an array of one element?

#             text_without_prompt = generated_text[len(fulltext):]

#     response = text_without_prompt

#     response = response.split(human_invitation)[0]

#     response.strip()

#     print(invitation + response)

#     print("")

#     history.append(invitation + response)

# while True:
#     go()



# import os, json, itertools, bisect, gc

# # Changement clé : Utiliser Auto* pour la compatibilité
# from transformers import AutoModelForCausalLM, AutoTokenizer, AutoConfig
# import transformers
# import torch
# from accelerate import Accelerator
# import accelerate
# import time

# model = None
# tokenizer = None
# generator = None
# os.environ["CUDA_VISIBLE_DEVICES"]="0" # Laissez cette ligne si vous voulez forcer l'utilisation d'un GPU spécifique

# def load_model(model_name, eight_bit=0, device_map="auto"):
#     global model, tokenizer, generator

#     print("Loading "+model_name+"...")

#     if device_map == "zero":
#         device_map = "balanced_low_0"

#     # config
#     gpu_count = torch.cuda.device_count()
#     print('gpu_count', gpu_count)

#     # *** MODIFICATION MAJEURE ICI : Utilisation de AutoTokenizer ***
#     try:
#         tokenizer = AutoTokenizer.from_pretrained(model_name)
#     except AttributeError:
#         # Tente l'ancien nom de classe si AutoTokenizer échoue (moins probable mais utile pour le diagnostic)
#         # Cependant, pour votre cas, c'est l'erreur que nous essayons de corriger. 
#         # Si vous utilisez un modèle Llama, vous pourriez aussi essayer LlamaTokenizer si AutoTokenizer ne fonctionne pas.
#         # tokenizer = transformers.LlamaTokenizer.from_pretrained(model_name) # Llama avec L minuscule est le nom correct aujourd'hui
#         print("Warning: AutoTokenizer failed. Trying manual LlamaTokenizer.")
#         from transformers import LlamaTokenizer
#         tokenizer = LlamaTokenizer.from_pretrained(model_name)

#     # *** MODIFICATION MAJEURE ICI : Utilisation de AutoModelForCausalLM ***
#     model = AutoModelForCausalLM.from_pretrained(
#         model_name,
#         #device_map=device_map,
#         #device_map="auto", # Décommentez pour laisser HF décider
#         torch_dtype=torch.float16,
#         #max_memory = {0: "14GB", 1: "14GB", 2: "14GB", 3: "14GB",4: "14GB",5: "14GB",6: "14GB",7: "14GB"},
#         #load_in_8bit=eight_bit,
#         low_cpu_mem_usage=True,
#         load_in_8bit=False,
#         cache_dir="cache"
#     )
    
 

import os
import torch
from transformers import LlamaForCausalLM, LlamaTokenizer
import warnings
warnings.filterwarnings('ignore')

model = None
tokenizer = None

def load_model(model_path):
    """Charge le modèle ChatDoctor depuis un chemin local"""
    global model, tokenizer
    
    print(f"🔄 Chargement du modèle depuis : {model_path}")
    
    # Vérifier que le dossier existe
    if not os.path.exists(model_path):
        print(f"❌ ERREUR : Le dossier {model_path} n'existe pas !")
        print("\n📥 Vous devez télécharger les checkpoints depuis :")
        print("   https://drive.google.com/drive/folders/11-qPzz9ZdHD6pc47wBSOUSU61MaDPyRh")
        print("\n📋 Structure attendue :")
        print("   pretrained/")
        print("   ├── config.json")
        print("   ├── pytorch_model.bin (ou .safetensors)")
        print("   ├── tokenizer.model")
        print("   └── tokenizer_config.json")
        exit(1)
    
    # Vérifier les fichiers critiques
    required_files = ['config.json', 'tokenizer.model']
    missing = [f for f in required_files if not os.path.exists(os.path.join(model_path, f))]
    
    if missing:
        print(f"❌ Fichiers manquants : {missing}")
        print("\n📥 Téléchargez les checkpoints complets depuis Google Drive")
        exit(1)
    
    try:
        # Charger le tokenizer (LLAMA utilise LlamaTokenizer)
        print("⚙️ Chargement du tokenizer...")
        tokenizer = LlamaTokenizer.from_pretrained(
            model_path,
            local_files_only=True
        )
        
        # Charger le modèle
        print("⚙️ Chargement du modèle (cela peut prendre plusieurs minutes)...")
        
        # Détection GPU/CPU
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"🖥️ Device utilisé : {device}")
        
        if device == "cpu":
            print("⚠️ ATTENTION : Pas de GPU détecté !")
            print("   Le modèle fonctionnera TRÈS LENTEMENT sur CPU")
            print("   Chaque réponse peut prendre 5-10 minutes !")
            
            # Charger en float32 pour CPU
            model = LlamaForCausalLM.from_pretrained(
                model_path,
                torch_dtype=torch.float32,
                low_cpu_mem_usage=True,
                local_files_only=True
            )
        else:
            # Charger en float16 pour GPU
            model = LlamaForCausalLM.from_pretrained(
                model_path,
                torch_dtype=torch.float16,
                low_cpu_mem_usage=True,
                load_in_8bit=False,
                local_files_only=True
            )
            model.cuda()
        
        model.eval()
        print("✅ Modèle chargé avec succès !\n")
        
    except Exception as e:
        print(f"❌ ERREUR lors du chargement : {e}")
        print("\n💡 Solutions possibles :")
        print("   1. Vérifiez que les fichiers sont complets")
        print("   2. Réinstallez transformers : pip install transformers --upgrade")
        print("   3. Installez sentencepiece : pip install sentencepiece")
        exit(1)


def generate_response(prompt: str, max_length: int = 200) -> str:
    """Génère une réponse médicale"""
    global model, tokenizer
    
    if model is None or tokenizer is None:
        return "❌ Modèle non chargé !"
    
    # Préparer l'input
    full_prompt = f"If you are a doctor, please answer the medical questions based on the patient's description.\n\n{prompt}\n\nChatDoctor:"
    
    device = model.device
    inputs = tokenizer(full_prompt, return_tensors="pt").to(device)
    
    print("💭 ChatDoctor réfléchit", end="", flush=True)
    
    try:
        with torch.no_grad():
            outputs = model.generate(
                inputs.input_ids,
                max_new_tokens=max_length,
                temperature=0.7,
                top_p=0.9,
                top_k=50,
                repetition_penalty=1.1,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id,
                eos_token_id=tokenizer.eos_token_id
            )
            print("✓")
        
        # Décoder la réponse
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extraire seulement la réponse du bot
        if "ChatDoctor:" in response:
            response = response.split("ChatDoctor:")[-1].strip()
        
        return response
        
    except Exception as e:
        print(f"\n❌ Erreur génération : {e}")
        return "Erreur lors de la génération de la réponse."


def chat_loop():
    """Boucle de conversation"""
    print("="*80)
    print("   🏥 CHATDOCTOR - ASSISTANT MÉDICAL IA")
    print("="*80)
    print("\n💬 ChatDoctor : Je suis ChatDoctor, quelles questions médicales avez-vous ?")
    print("   (Tapez 'quit' pour quitter)\n")
    
    history = []
    
    while True:
        # Input utilisateur
        user_input = input("👤 Patient : ").strip()
        
        if not user_input:
            continue
        
        if user_input.lower() in ['quit', 'exit', 'bye', 'quitter']:
            print("\n🤖 ChatDoctor : Prenez soin de vous ! À bientôt.")
            break
        
        # Ajouter à l'historique
        history.append(f"Patient: {user_input}")
        
        # Construire le prompt avec historique
        conversation = "\n".join(history)
        
        # Générer réponse
        response = generate_response(conversation)
        
        # Afficher
        print(f"\n🤖 ChatDoctor : {response}\n")
        
        # Ajouter à l'historique
        history.append(f"ChatDoctor: {response}")
        
        # Limiter l'historique (éviter dépassement contexte)
        if len(history) > 10:
            history = history[-10:]


# === DÉMARRAGE ===
if __name__ == "__main__":
    # Chemin vers le dossier pretrained
    current_dir = os.path.dirname(os.path.abspath(__file__))
    pretrained_path = os.path.join(current_dir, "pretrained")
    
    print("\n🚀 Démarrage de ChatDoctor...\n")
    
    # Charger le modèle
    load_model(pretrained_path)
    
    # Lancer la conversation
    chat_loop()




