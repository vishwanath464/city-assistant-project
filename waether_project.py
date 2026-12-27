from dotenv import load_dotenv
load_dotenv()

import os 
import requests

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain_core.messages import HumanMessage,ToolMessage
from tavily  import TavilyClient
from rich import print


#now lets create some tools

#weather tool
@tool
def get_weather(city:str)-> str:
    """ Get current weather of a city """
    API_KEY=os.getenv("OPENWARHER_API_KEY")
    if not  API_KEY:
        return "error: OPENWEATHER_API_KEY is not set in environment variables"
    
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    response=requests.get(url)
    data=response.json()

    print("DEBUG:",data)

    if str(data.get("cod"))!="200":
        return f"error : {data.get('message','could not fetch weather ')}"

    temp =data["main"]["temp"]
    desc=data["weather"][0]["description"]
    return f"weather in {city}:{desc},{temp}°C"

#print(get_weather.invoke("jalna"))

#tavily news tool
@tool
def get_news(city: str) -> str:
    """Get the latest news headlines for a given city."""
    tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    if not os.getenv("TAVILY_API_KEY"):
        return "error: TAVILY_API_KEY is not set in environment variables"

    try:
        response = tavily_client.search(
            query=f"latest news in {city} in english ",
            topic="news",          # focuses on news articles
            search_depth="basic",  # "basic" (1 credit) or "advanced" (2 credits)
            max_results=5,         # number of articles to return
            time_range="week",     # "day", "week", "month", or "year"
        )
    except Exception as e:
        return f"error fetching news: {e}"

    results = response.get("results", [])
    if not results:
        return f"No recent news found for {city}."

    formatted_news = []
    for i, item in enumerate(results, 1):
        title = item.get("title", "No title")
        content = item.get("content", "").strip()
        url = item.get("url", "")
        formatted_news.append(f"{i}. {title}\n   {content}\n   Source: {url}")

    return f"Latest news in {city}:\n\n" + "\n\n".join(formatted_news)


# Quick test
#print(get_news.invoke("pune"))



#loop for llm for toop calling

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
tools = {
    "get_weather": get_weather,
    "get_news": get_news
}

llm_with_tool = llm.bind_tools([get_weather, get_news])

# agent loop - very important
messages = []

print("city intelligence system")
print("type exit to quit")

while True:
    user_input = input("you : ")
    if user_input.lower() == "exit":
        break
    messages.append(HumanMessage(content=user_input))

    while True:
        result = llm_with_tool.invoke(messages)
        messages.append(result)

        # if tool is required
        if result.tool_calls:
            for tool_call in result.tool_calls:
                tool_name = tool_call["name"]

                # human in the loop (note the 'f' before the string)
                confirm = input(f"agent wants to call {tool_name} approve (yes/no): ")

                if confirm.lower() == "no":
                    print("tool call denied and I cannot get the latest information")
                    # still send a ToolMessage so Gemini stays in sync
                    messages.append(ToolMessage(
                        content="Tool call denied by user.",
                        tool_call_id=tool_call["id"]
                    ))
                    continue

                # execute tool
                tool_result = tools[tool_name].invoke(tool_call["args"])

                messages.append(ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tool_call["id"]
                ))
            # loop continues automatically to send ToolMessage(s) back to the LLM
        else:
            print("agent :", result.content)
            break  # exit inner loop and wait for next user input