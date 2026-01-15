# Pokemon Counter Team Builder

A Flask-based MVC web application that helps you build the optimal counter team against any Pokemon team. Enter your opponent's Pokemon and get strategic counter suggestions based on type effectiveness!

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

- **Smart Autocomplete**: Start typing a Pokemon name and get instant suggestions with sprites
- **Type-Based Counter Algorithm**: Analyzes opponent team weaknesses and suggests optimal counters
- **Evolution Chains**: View the full evolution line for every Pokemon
- **Pokemon Cries**: Click to hear each Pokemon's cry audio
- **Coverage Analysis**: See your team's type coverage percentage

## Project Structure (MVC Pattern)

```
pokemon_counter/
├── app.py                      # Flask application entry point
├── requirements.txt            # Python dependencies
├── controllers/
│   └── team_controller.py      # Route handlers (Controller)
├── models/
│   ├── api_client.py           # PokeAPI integration
│   ├── type_chart.py           # Type effectiveness calculations
│   └── pokemon.py              # Pokemon data models & counter algorithm
├── views/
│   └── templates/
│       ├── base.html           # Base template
│       ├── index.html          # Team input form (View)
│       └── results.html        # Counter team display (View)
└── static/
    └── style.css               # Styling
```

## Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Internet connection (for PokeAPI calls)

## Installation & Setup

### 1. Clone the Repository

```bash
git clone git@github.com:vrnico/day4-pokemon.git
cd day4-pokemon
```

### 2. Create a Virtual Environment (Recommended)

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `flask` - Web framework
- `requests` - HTTP library for API calls

### 4. Run the Application

```bash
python app.py
```

You should see:
```
Starting Pokemon Counter Team Builder...
Open http://localhost:5000 in your browser
 * Running on http://127.0.0.1:5000
```

### 5. Open in Browser

Navigate to **http://localhost:5000** in your web browser.

## How to Use

1. **Enter Opponent's Team**: Type 1-6 Pokemon names in the input fields
   - Use the autocomplete dropdown to select Pokemon
   - Press Enter or click to select

2. **Submit**: Click "Find Counter Team"

3. **View Results**:
   - See your opponent's team with their types and evolution chains
   - Get 6 suggested counter Pokemon with:
     - Type effectiveness reasoning
     - Base stats
     - Evolution chains
     - Audio cries (click the speaker icon)

## API Reference

This application uses the free [PokeAPI](https://pokeapi.co/) - no API key required!

Endpoints used:
- `/pokemon/{name}` - Pokemon data (types, stats, sprites, cries)
- `/type/{name}` - Type damage relations
- `/pokemon-species/{name}` - Evolution chain references
- `/evolution-chain/{id}` - Full evolution data

## Troubleshooting

**"Module not found" errors:**
- Make sure you activated your virtual environment
- Run `pip install -r requirements.txt` again

**Port 5000 already in use:**
- Stop other Flask apps or change the port in `app.py`
- On Mac, AirPlay might use port 5000 - disable it or change ports

**Slow initial load:**
- First request fetches Pokemon list from API (cached after)
- Subsequent requests are much faster

## Technologies Used

- **Backend**: Python, Flask
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **API**: PokeAPI (REST)
- **Architecture**: Model-View-Controller (MVC)

## License

MIT License - Feel free to use this for learning!

---

Built with Claude Code
