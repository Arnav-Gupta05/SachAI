import vertexai 
from vertexai.generative_models import GenerativeModel
from google.oauth2 import service_account
import os
from dotenv import load_dotenv

from langchain_google_vertexai import ChatVertexAI
from langchain.agents import Tool, AgentExecutor, create_react_agent
from langchain_google_community import GoogleSearchAPIWrapper
from langchain import hub
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from langchain.prompts import PromptTemplate 
# from langchain.agents.react.base import ReActTextWorldAgent

load_dotenv()

SERVICE_ACCOUNT_KEY_FILE=os.getenv("SERVICE_ACCOUNT_KEY_FILE")
project_id=os.getenv("PROJECT_ID")
location=os.getenv("LOCATION")  
MODEL_NAME =os.getenv("MODEL_NAME")

credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_KEY_FILE, scopes=["https://www.googleapis.com/auth/cloud-platform"])

vertexai.init(project=project_id, location=location, credentials=credentials)



# LangChain wrapper for Gemini
llm = ChatVertexAI(
    model="gemini-2.5-pro",
    project=project_id,
    location=location,
    credentials=credentials,   
    # streaming=True,
    # temperature=0,
    # callbacks=[StreamingStdOutCallbackHandler()]
)


prompt="Why is the sky red during sunset?"
response=llm.invoke(prompt)
# Google Custom Search Tool
search = GoogleSearchAPIWrapper(
    google_api_key=os.getenv("GOOGLE_CSE_API_KEY"),
    google_cse_id=os.getenv("GOOGLE_CSE_ID")
)

# Define the tool
tools = [
    Tool(
        name="Search",
        func=search.run,
        description=(
            "Useful for answering questions about current events, "
            "facts, or any topic beyond the model's training data."
        )
    )
]




# --- Create the Agent ---
# Using a pre-built "ReAct" prompt template that is optimized for this.
# prompt = hub.pull("hwchase17/react")

# ---- Custom ReAct Prompt Template ----
react_template = """You are a fact-checking assistant. 
Your job is to determine if a claim, news item, or viral message is real or fake.

You have access to the following tools:
{tools}

The available tool names are: {tool_names}

Use the following reasoning process:
- Think step by step about the claim.
- If needed, call the "Search" tool with a useful query.
- After seeing the tool result, continue reasoning.
- Repeat until you are confident.
- Finally, provide a clear verdict: REAL, FAKE, or PARTIALLY TRUE, and explain briefly.

Format:
Thought: your reasoning
Action: the tool you want to use (must be one of {tool_names})
Action Input: the query to send
Observation: the result from the tool
... (this loop can repeat)
Final Answer: your verified conclusion

Begin!

Question: {input}
{agent_scratchpad}
"""

prompt = PromptTemplate.from_template(react_template)

# Create the agent by combining the LLM, the tools, and the prompt
agent = create_react_agent(llm, tools=tools, prompt=prompt)
# The AgentExecutor is what actually runs the agent and its tools
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True,handle_parsing_errors=True,return_intermediate_steps=True,max_execution_time=150,max_iterations=50)
# User's question
original_question = "URGENT NEWS!! Please share with all family members. The Indian Medical Association has issued a RED ALERT for a new, highly contagious virus spreading through poultry farms in Punjab and Haryana. They are saying it is much worse than bird flu and is transmitted by eating chicken or eggs. Symptoms appear in just 2 hours. Government is trying to suppress the news to avoid panic before the holidays. Please forward this to everyone you care about! Stay safe!! "


# Invoke the agent with the user's question
response = agent_executor.invoke({
    "input": original_question
})

# The final answer is in the 'output' key
print("\n--- Final Answer ---")
print(response['output'])
