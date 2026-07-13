#!/bin/bash

set -e

echo "========================================"
echo " LegalAI Development Environment Setup"
echo "========================================"

#########################################
# Check Homebrew
#########################################

if ! command -v brew &>/dev/null
then
    echo "Installing Homebrew..."

    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

brew update

#########################################
# Install VS Code
#########################################

#brew install --cask visual-studio-code

#########################################
# Install Git
#########################################

#brew install git

#########################################
# Install Docker Desktop
#########################################

#brew install --cask docker

#########################################
# Install Ollama
#########################################

#brew install ollama

#########################################
# Install Python
#########################################

#brew install python

#########################################
# Install Node
#########################################

brew install node

#########################################
# Install pnpm
#########################################

npm install -g pnpm

#########################################
# Install uv
#########################################

brew install uv

#########################################
# Install Ruff
#########################################

brew install ruff

#########################################
# Install jq
#########################################

brew install jq

#########################################
# Install Terraform
#########################################

brew tap hashicorp/tap

brew install hashicorp/tap/terraform

#########################################
# Install Google Cloud SDK
#########################################

brew install --cask google-cloud-sdk

#########################################
# Install VS Code CLI
#########################################

echo "Please ensure VS Code command line tool is installed:"
echo "VS Code -> Command Palette -> Shell Command: Install 'code' command"

#########################################
# Wait
#########################################

sleep 3

#########################################
# Install VSCode Extensions
#########################################

extensions=(
ms-python.python
ms-python.vscode-pylance
ms-python.black-formatter
charliermarsh.ruff
ms-azuretools.vscode-docker
GitHub.copilot
eamodio.gitlens
usernamehw.errorlens
christian-kohler.path-intellisense
gruntfuggly.todo-tree
humao.rest-client
rangav.vscode-thunder-client
redhat.vscode-yaml
hashicorp.terraform
ms-toolsai.jupyter
)

for ext in "${extensions[@]}"
do
    code --install-extension $ext --force
done

#########################################
# Install Ollama Models
#########################################

echo ""
echo "Downloading Ollama Models..."

ollama serve >/dev/null 2>&1 &

sleep 5

ollama pull qwen3:8b

#########################################
# Python packages
#########################################

pip3 install \
fastapi \
uvicorn \
sqlalchemy \
langchain \
langgraph \
openai \
qdrant-client \
pydantic \
pytest \
black \
isort \
python-dotenv

#########################################
# Create LegalAI Workspace
#########################################

mkdir -p ~/Projects/LegalAI

cd ~/Projects/LegalAI

mkdir backend
mkdir frontend
mkdir infra
mkdir docs
mkdir tests
mkdir prompts
mkdir rag
mkdir docker
mkdir terraform
mkdir scripts
mkdir notebooks
mkdir data
mkdir vector

touch README.md

touch .env

touch .env.example

#########################################
# Create .clinerules
#########################################

cat > .clinerules <<EOF
You are a Senior Staff Engineer.

Always follow Clean Architecture.

Python 3.13

FastAPI

Pydantic v2

SQLAlchemy

Async APIs only.

LangGraph

LangChain

Qdrant

Postgres

Docker

Terraform

Generate tests.

Never hardcode secrets.

Always update README.

Always explain plan before coding.

Use Ruff formatting.

Prefer async code.

Generate production ready code.

Follow SOLID.

Avoid duplicate code.

Create modular architecture.

Use dependency injection.

Generate docker-compose when required.
EOF

#########################################
# VSCode Settings
#########################################

mkdir -p "$HOME/Library/Application Support/Code/User"

cat > "$HOME/Library/Application Support/Code/User/settings.json" <<EOF
{
    "editor.formatOnSave": true,
    "editor.inlineSuggest.enabled": true,
    "editor.wordWrap": "on",
    "editor.minimap.enabled": false,
    "files.autoSave": "afterDelay",
    "files.autoSaveDelay": 1000,
    "python.analysis.typeCheckingMode": "basic",
    "git.autofetch": true,
    "terminal.integrated.defaultProfile.osx": "zsh"
}
EOF

#########################################
# Finish
#########################################

echo ""
echo "==========================================="
echo "Setup Completed!"
echo "==========================================="
echo ""
echo "Next Steps:"
echo ""
echo "1. Open VS Code"
echo "2. Install Cline extension"
echo "3. Add Gemini API Key"
echo "4. Select Gemini as Provider"
echo "5. Configure Ollama localhost:11434"
echo ""
echo "Happy Coding!"
