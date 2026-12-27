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

Add screenshots of the app :
<img width="1920" height="1080" alt="Screenshot (1549)" src="https://github.com/user-attachments/assets/b535bdf0-1502-4ccc-ae63-438d3c866497" />
<img width="1920" height="1080" alt="Screenshot (1548)" src="https://github.com/user-attachments/assets/675516ae-9401-425a-8503-2fa8f4c85788" />
<img width="1920" height="1080" alt="Screenshot (1550)" src="https://github.com/user-attachments/assets/ecaab555-eafd-4741-ad25-4f93bb13f02b" />
<img width="1920" height="1080" alt="Screenshot (1552)" src="https://github.com/user-attachments/assets/d38bba51-c7c9-4a58-a93f-27a738cfa090" />
<img width="1920" height="1080" alt="Screenshot (1553)" src="https://github.com/user-attachments/assets/cb957a71-a756-4ff0-9cd8-796fda331024" />
<img width="1920" height="1080" alt="Screenshot (1554)" src="https://github.com/user-attachments/assets/6ef7bd09-12fe-48b2-b73a-99225ac1a597" />






## Project files

- `weather_and_news_agent_project.py` — Streamlit app and agent tools
- `requirements.txt` — Python dependencies
- `.env.example` — API key names for local configuration
- `.gitignore` — excludes local secrets and generated files
