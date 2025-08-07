# 🔍 AI Research Assistant

A powerful, AI-powered research assistant that helps you gather, analyze, and compile comprehensive research reports on any topic. Built with CrewAI and Streamlit, this tool leverages multiple AI agents to conduct web research, analyze findings, and generate professional reports with human-in-the-loop feedback.

## ✨ Features

- **Automated Web Research**: Uses Serper API to find relevant information from across the web
- **Multi-Agent System**: Different AI agents handle research, analysis, and reporting
- **Interactive Interface**: Beautiful Streamlit-based chat interface for easy interaction
- **Human-in-the-Loop**: Review and provide feedback on research findings before finalizing
- **Markdown Reports**: Download professional, well-formatted research reports
- **State Management**: Maintains conversation context throughout the research process

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- [Poetry](https://python-poetry.org/) (recommended) or pip
- [Serper API Key](https://serper.dev/) (free tier available)
- [Google API Key](https://ai.google.dev/) (for Gemini model)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/research-assistant.git
   cd research-assistant
   ```

2. Set up the environment:
   ```bash
   # Using Poetry (recommended)
   poetry install
   
   # Or using pip
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Create a `.env` file in the project root with your API keys:
   ```env
   SERPER_API_KEY=your_serper_api_key
   GEMINI_API_KEY=your_gemini_api_key
   ```

### Running the Application

```bash
# Using Poetry
poetry run streamlit run src/automated_reporter/app.py

# Or using pip
streamlit run src/automated_reporter/app.py
```

Then open your browser to `http://localhost:8501` to access the application.

## 🤖 How It Works

The application uses a multi-agent system with the following components:

1. **Web Researcher**: Conducts initial web research using Serper API
2. **Research Analyst**: Analyzes findings and identifies key insights
3. **Report Writer**: Compiles the final report based on research and feedback

## 🛠️ Configuration

You can customize the behavior of the agents by modifying the configuration files in `src/automated_reporter/config/`:

- `agents.yaml`: Define agent roles, goals, and backstories
- `tasks.yaml`: Configure research and analysis tasks

## 🌐 Deployment

### Heroku

1. Install the [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli)
2. Login to Heroku: `heroku login`
3. Create a new app: `heroku create your-app-name`
4. Deploy: `git push heroku main`

### Other Platforms

The application includes a `Procfile` for easy deployment to platforms like:
- Render
- Railway
- Fly.io

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [CrewAI](https://www.crewai.com/) - For the multi-agent framework
- [Streamlit](https://streamlit.io/) - For the web interface
- [Serper](https://serper.dev/) - For the search API
- [Google Gemini](https://ai.google.dev/) - For the AI model

## 📬 Contact

For questions or feedback, please open an issue on the GitHub repository.
