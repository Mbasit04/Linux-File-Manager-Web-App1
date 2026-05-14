# Command Executor & File Manager

A powerful web-based command executor and file manager for Windows and Linux systems. Execute shell commands, manage files and folders, and perform system operations all from a modern web interface.

## Features

✨ **File Management**
- Browse directories and files
- Create folders and files
- Delete files and folders
- Rename items
- Upload files

🖥️ **Command Execution**
- Execute Windows CMD or Linux bash commands
- Quick command buttons for common operations
- Real-time command output display
- Support for file operations via commands
- Error handling and status codes

🎨 **Modern UI**
- Clean Bootstrap 5 interface
- Responsive design (desktop & mobile)
- Dark terminal-style output display
- Easy-to-use modals for file creation

## Requirements

- Python 3.7+
- Flask 2.3.3
- Werkzeug 2.3.7

## Installation

### Option 1: Automatic Setup (Windows)
```bash
.\setup.bat
```

### Option 2: Manual Setup
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Option 3: Quick Install (No Virtual Environment)
```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python app.py
```

Then open your browser to: **http://localhost:5000**

## Usage

### File Manager
1. Navigate through directories by clicking on folders
2. Create new folders or files using the buttons
3. Delete files/folders using the trash icon
4. Click "Go Home" to return to your home directory
5. Click "Refresh" to reload the current directory

### Command Executor
1. Type a command in the input field
2. Press Enter or click "Execute"
3. View command output in the dark terminal display
4. Use quick command buttons for common operations

### Supported Commands

**Windows (CMD/PowerShell)**
- `dir` - List directory contents
- `mkdir test` - Create folder
- `del file.txt` - Delete file
- `cd path` - Change directory
- `copy` - Copy files
- `ipconfig` - Network information
- `python script.py` - Run Python scripts
- `pip install package` - Install packages

**Linux/Mac (Bash)**
- `ls` - List directory contents
- `mkdir test` - Create folder
- `rm file.txt` - Delete file
- `cd path` - Change directory
- `cp` - Copy files
- `ifconfig` - Network information
- `python script.py` - Run Python scripts
- `pip install package` - Install packages

## Project Structure

```
command-executor/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── setup.bat             # Windows setup script
├── README.md             # This file
├── templates/
│   └── index.html        # Main web interface
├── static/
│   ├── css/
│   │   └── style.css     # Styles
│   └── js/
│       └── app.js        # JavaScript logic
└── uploads/              # Upload directory
```

## API Endpoints

### File Operations
- `POST /api/list-directory` - List files in directory
- `POST /api/create-folder` - Create new folder
- `POST /api/create-file` - Create new file
- `POST /api/delete` - Delete file/folder
- `POST /api/rename` - Rename item
- `POST /api/change-directory` - Change working directory

### Command Execution
- `POST /api/execute-command` - Execute single command
- `POST /api/execute-commands-batch` - Execute multiple commands
- `GET /api/get-info` - Get system information

## Troubleshooting

### "ModuleNotFoundError: No module named 'flask'"
Activate your virtual environment first:
```bash
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate      # Linux/Mac
```

### Port 5000 Already in Use
Edit `app.py` and change the port:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Commands Not Found
Make sure the command exists in your system PATH
- Windows: Use `dir`, `mkdir`, `del`, etc.
- Linux: Use `ls`, `mkdir`, `rm`, etc.

## Security Notes

⚠️ **Important**: This tool has full command execution capability. Use only in trusted environments. Do not expose to untrusted users on a network.

## License

MIT License - Feel free to use and modify!

## Support

For issues or feature requests, check:
- Python version: `python --version`
- Flask installation: `pip show flask`
- System OS: Check the navbar in the app
