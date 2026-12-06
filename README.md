# NOVA AI – Intelligent AI Workspace

## 1. Project Overview

NOVA AI is an AI-powered chatbot application developed using Python, Streamlit, Hugging Face Transformers, and the Qwen 2.5 language model.

It provides an interactive workspace for answering questions, learning technical concepts, generating programming code, and managing conversations.

## 2. Objectives

- Develop an interactive AI chatbot.
- Integrate an open-source language model.
- Provide a professional and user-friendly dashboard.
- Support programming assistance and technical learning.
- Maintain and manage conversation history.
- Allow users to configure response generation settings.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | Frontend and dashboard |
| Hugging Face Transformers | Model integration |
| Qwen 2.5 0.5B Instruct | AI language model |
| PyTorch | Model execution |
| Git and GitHub | Version control |
| Streamlit Community Cloud | Deployment |

## 4. Main Features

### Workspace
- AI-powered conversations
- Quick prompts
- Chat interface
- Workspace dashboard

### Code Studio
- Code generation
- Code explanation
- Debugging assistance
- Multiple programming languages

### Knowledge Hub
- Machine Learning
- Deep Learning
- Natural Language Processing
- Data Structures
- Computer Vision
- Python Programming

### Conversation History
- Save conversations
- Open previous conversations
- Export conversations as TXT
- Delete conversations

### Settings
- Model information
- Maximum response tokens
- Temperature configuration
- Top-p configuration
- Restore default settings

## 5. AI Model

**Model:** Qwen/Qwen2.5-0.5B-Instruct

The application uses the Qwen 2.5 instruction-tuned language model to generate responses based on user prompts.

## 6. Installation and Setup

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI_Chatbot
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure environment variables

Create a local `.env` file with the required model and generation settings. Do not commit this file.

### Step 6: Run the application

```bash
python -m streamlit run app.py
```

## 7. Application Structure

```text
AI_Chatbot/
│
├── app.py
├── config.py
├── requirements.txt
├── .env
├── .gitignore
│
├── chatbot/
│   ├── model_loader.py
│   └── response_generator.py
│
├── utils/
│   └── chat_history.py
│
└── data/
```

## 8. Deployment

The application can be deployed using Streamlit Community Cloud by connecting the GitHub repository and selecting `app.py` as the main application file.

## 9. Future Enhancements

- Voice input and output
- Document-based question answering
- PDF upload and summarization
- More language model options
- Persistent cloud conversation storage
- Improved response streaming
- User authentication

## 10. Conclusion

NOVA AI demonstrates how open-source language models can be integrated into a professional web application. It combines conversational AI, programming assistance, educational support, and conversation management in one workspace.
