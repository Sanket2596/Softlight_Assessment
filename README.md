# Browser Automation System with AI Integration

A powerful browser automation framework built with Playwright and Python, featuring AI-powered task understanding and execution capabilities.

## 🚀 Features

- **Intelligent Browser Automation**: Automated web navigation using Playwright
- **AI-Powered Task Parsing**: Natural language task interpretation and execution
- **State Management**: Comprehensive page state detection and tracking
- **Screenshot Capture**: Automatic screenshot capture with processing capabilities
- **Task Planning**: Smart execution planning with optimization and retry logic
- **Async/Await Architecture**: Efficient asynchronous operations
- **Comprehensive Testing**: Full test suite with pytest

## 📋 Phase 1 Implementation (Completed)

### Components Implemented

1. **Browser Automation** (`src/browser/`)
   - `navigator.py`: Core browser navigation and interaction
   - `screenshot.py`: Screenshot capture and processing

2. **Task Management** (`src/task/`)
   - `parser.py`: Natural language task parsing
   - `planner.py`: Execution planning and orchestration

3. **State Management** (`src/state/`)
   - `detector.py`: Page state detection and change tracking
   - `capturer.py`: Complete state snapshot capture

4. **Agent System** (`src/agents/`)
   - `agent_b.py`: Main automation agent coordinating all components

5. **Utilities** (`src/utils/`)
   - `logger.py`: Structured logging setup
   - `helpers.py`: Common utility functions

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Git

### Setup Instructions

1. **Clone the repository**
```bash
git clone <repository-url>
cd Softlight_Assessment
```

2. **Create a virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Install Playwright browsers**
```bash
playwright install chromium
```

5. **Configure environment variables** (optional)
```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your API keys if using AI features
# OPENAI_API_KEY=your_key_here
# ANTHROPIC_API_KEY=your_key_here
```

6. **Verify installation**
```bash
python verify_setup.py
```

This will check that everything is installed correctly.

## 🎯 Quick Start

### Basic Usage

```python
import asyncio
from src.agents.agent_b import AgentB

async def main():
    # Create and start the agent
    async with AgentB(headless=False) as agent:
        # Navigate to a website
        await agent.navigate("https://example.com")
        
        # Take a screenshot
        screenshot_path = await agent.take_screenshot()
        
        # Get page information
        info = await agent.get_page_info()
        print(f"Title: {info['title']}")
        print(f"URL: {info['url']}")

asyncio.run(main())
```

### Task Execution

```python
import asyncio
from src.agents.agent_b import AgentB

async def main():
    async with AgentB(headless=False) as agent:
        # Execute a task from natural language
        result = await agent.execute_task(
            "Navigate to https://example.com and take a screenshot"
        )
        print(f"Task Status: {result['status']}")

asyncio.run(main())
```

### Running the Demo

```bash
python demo.py
```

This will demonstrate:
- Basic navigation
- Task execution from natural language
- Multi-step workflows
- Screenshot capture
- State management

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_browser.py

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=src
```

## 📁 Project Structure

```
Softlight_Assessment/
├── src/
│   ├── browser/           # Browser automation
│   │   ├── navigator.py   # Navigation and interaction
│   │   └── screenshot.py  # Screenshot capture
│   ├── task/              # Task management
│   │   ├── parser.py      # Task parsing
│   │   └── planner.py     # Execution planning
│   ├── state/             # State management
│   │   ├── detector.py    # State detection
│   │   └── capturer.py    # State capture
│   ├── agents/            # Agent system
│   │   └── agent_b.py     # Main agent
│   └── utils/             # Utilities
│       ├── logger.py      # Logging
│       └── helpers.py     # Helper functions
├── tests/                 # Test suite
├── config/                # Configuration
├── data/                  # Data directory
│   ├── screenshots/       # Captured screenshots
│   ├── states/            # State snapshots
│   └── workflows/         # Workflow definitions
├── demo.py                # Demo script
├── requirements.txt       # Python dependencies
├── pytest.ini             # Pytest configuration
└── README.md             # This file
```

## 🔧 Configuration

Configuration is managed through `config/settings.py`:

```python
from config import config

# Browser settings
config.browser.headless = False
config.browser.viewport_width = 1280
config.browser.viewport_height = 720

# Screenshot settings
config.screenshot.format = "png"
config.screenshot.save_directory = "data/screenshots"

# AI settings (optional)
config.ai.default_model = "gpt-4o"
```

## 📚 API Documentation

### BrowserNavigator

Main browser automation class:

```python
navigator = BrowserNavigator(headless=False)
await navigator.start()
await navigator.navigate("https://example.com")
await navigator.click("button#submit")
await navigator.fill("input#username", "testuser")
await navigator.close()
```

### AgentB

High-level agent for task execution:

```python
agent = AgentB(headless=False)
await agent.start()
result = await agent.execute_task("Navigate to example.com")
await agent.close()
```

### TaskParser

Parse natural language tasks:

```python
parser = TaskParser()
task = parser.parse("Go to example.com and click login")
tasks = parser.parse_workflow("1. Navigate\n2. Click\n3. Submit")
```

### StateDetector

Detect and track page state:

```python
detector = StateDetector()
state = await detector.capture_state(page)
change = await detector.detect_change(page)
await detector.wait_for_stable_state(page)
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🔮 Next Phases

### Phase 2: AI Integration (Planned)
- Vision model integration (GPT-4V, Claude)
- Advanced UI understanding
- Smart element detection

### Phase 3: Advanced Features (Planned)
- Multi-agent coordination
- Complex workflow execution
- Learning from user interactions

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub.

---

**Built with ❤️ using Playwright and Python**
Softlight Assessment - To Build an autonomous agent that can perform tasks on different applications
