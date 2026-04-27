from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from ingestion.loader import load_index

load_dotenv()

PROMPT_TEMPLATE = """You are a helpful technical assistant for ECE engineers.
Use ONLY the context below to answer the question.
If the answer is not in the context, say "I couldn't find that in the uploaded documents."
Always mention the document name and page number when possible.

Context:
{context}

Chat History:
{chat_history}

Question: {question}

Answer:"""

PROMPT = PromptTemplate(
    input_variables=["context", "chat_history", "question"],
    template=PROMPT_TEMPLATE
)

def build_chain(memory):
    # Load our saved FAISS database
    vectorstore = load_index()

    # Using Groq - free and faster than OpenAI!
    # llama-3.1-8b-instant is a great free model
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0
    )

    chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(
            search_kwargs={"k": 4}
        ),
        memory=memory,
        combine_docs_chain_kwargs={"prompt": PROMPT},
        return_source_documents=True
    )
    return chain