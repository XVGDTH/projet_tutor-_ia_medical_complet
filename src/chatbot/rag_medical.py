from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from pathlib import Path
import traceback
from dotenv import load_dotenv
import os
load_dotenv()


class MedicalRAG:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        print("Chargement de mes données entrainées")
        try:
            base_dir = Path(__file__).parent.parent.parent
            vectorstore_path = base_dir / "vectorstore"

            embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
            )

            self.vectorstore = FAISS.load_local(
                folder_path=str(vectorstore_path),
                embeddings=embeddings,
                allow_dangerous_deserialization=True
            )
            self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 6})

            # === TA CLÉ GROQ (laisse telle quelle si elle marche déjà) ===
            # Modèle corrigé : llama3.1-70b-versatile est déprécié, on utilise llama3.1-70b-versatile-beta (supporté en 2025)
            self.llm = ChatGroq(
                # model="llama-3.1-70b-versatile-beta",
                model="llama-3.3-70b-versatile",  
                temperature=0.2,
                # groq_api_key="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"
                groq_api_key=os.getenv('GROQ_API_KEY')
                
            )
            

            template = """Tu es un médecin expérimenté, bienveillant et très précis.
Réponds en français clair et rassurant, en te basant UNIQUEMENT sur les documents fournis (PDF et Word médicaux).

Documents pertinents :
{context}

Question du patient : {question}

Réponse professionnelle, complète et rassurante :"""

            prompt = ChatPromptTemplate.from_template(template)

            self.chain = (
                {"context": self.retriever, "question": RunnablePassthrough()}
                | prompt
                | self.llm
                | StrOutputParser()
            )

            print("MediCare AI est PRÊT ! Réponses ultra-rapides et précises activées")
            self._initialized = True

        except Exception as e:
            print(f"ERREUR LORS DU CHARGEMENT des données : {e}")
            traceback.print_exc()
            self.chain = None

    def ask(self, question: str) -> str:
        if not self.chain:
            return "Service médical temporairement indisponible."

        try:
            # Récupère les documents pertinents
            docs = self.retriever.invoke(question)

            # Extraction intelligente des sources (marche avec chemins absolus ou relatifs)
            sources = []
            for doc in docs:
                src = str(doc.metadata.get("source", ""))
                if "documents" in src.lower() or "documents" in src.replace("\\", "/"):
                    filename = Path(src).name
                    if filename not in sources:
                        sources.append(filename)

            # Génère la réponse avec Groq
            answer = self.chain.invoke(question)

            # Ajoute les sources à la fin
            if sources:
                answer += f"\n\nSources : {', '.join(sources)}"

            return answer.strip()

        except Exception as e:
            print("ERREUR PENDANT L'INFÉRENCE  :")
            traceback.print_exc()
            return "Je suis désolé, une erreur technique empêche l'analyse pour le moment. Réessayez dans 5 secondes."


# Instance globale (facultatif mais pratique)
rag_instance = MedicalRAG()