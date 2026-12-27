# City Assistant

City Assistant is a Streamlit chat app that answers questions about a city using a Google Gemini powered LangChain agent. It can look up current weather and recent news headlines. Before either tool runs, the app asks you to approve or deny the call.

## Features

- Ask questions about a city's current weather.
- Get up to five recent news results for a city.
- Review and approve or deny each weather or news tool call.
- Clear the current chat from the sidebar.

## Requirements

- Python 3.10 or newer
- API keys for Google Gemini, OpenWeatherMap, and Tavily

## Setup

1. Clone this repository and open its folder:

   ```bash
   git clone https://github.com/vishwanath464/city-assistant-project.git
   cd city-assistant-project
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   On Windows PowerShell:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   On macOS or Linux:

   ```bash
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and add your API keys:

   ```env
   GOOGLE_API_KEY=your_google_gemini_key
   TAVILY_API_KEY=your_tavily_key
   OPENWEATHER_API_KEY=your_openweathermap_key
   ```

   Keep `.env` private. It is excluded by `.gitignore`.

5. Start the app:

   ```bash
   streamlit run weather_and_news_agent_project.py
   ```

## Using the app

Enter a question in the chat box, such as “What is the weather in Pune?” or “What is the latest news in Mumbai?” When the agent requests a tool, review the city and tool name, then choose **Approve** or **Deny**.

## Screenshots

Add screenshots of the app to a `screenshots/` folder in this repository, then embed them here. For example:

```markdown
![City Assistant chat](screenshots/city-assistant-chat.png)
```

<!-- Add screenshot links above when images are available. -->

## Project files

- `weather_and_news_agent_project.py` — Streamlit app and agent tools
- `requirements.txt` — Python dependencies
- `.env.example` — API key names for local configuration
- `.gitignore` — excludes local secrets and generated files
