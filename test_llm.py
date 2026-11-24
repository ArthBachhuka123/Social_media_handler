from dotenv import load_dotenv 
from langchain_groq import ChatGroq 

load_dotenv() 

llm = ChatGroq(model="qwen/qwen3.8-27b")

response = llm.invoke("Write one sentence about ai agents") 

print (response.content) 
