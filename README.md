# Python 3.9 project

## Requirements
- Python **3.9.x**

## Setup (Windows PowerShell)

Create and activate a virtual environment:

```powershell
py -3.9 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

Run the app:

```powershell
python -m app
```

### Loto mode (1..99, every 10 seconds, no repeats)
Default:

```powershell
python -m app
```

Console mode:

```powershell
python -m app --cli
```

Fast demo (every 1 second):

```powershell
python -m app --interval 1
```

Custom range:

```powershell
python -m app --start 1 --end 99 --interval 10
```

## Project layout
- `src/app/`: application package (entry point is `python -m app`)
- `requirements.txt`: runtime dependencies

