from flask import Blueprint, render_template, request, jsonify
from models.pokemon import TeamAnalyzer, Pokemon
from models.api_client import api_client

team_bp = Blueprint("team", __name__)


@team_bp.route("/")
def index():
    """Render the team input form."""
    return render_template("index.html")


@team_bp.route("/counter", methods=["POST"])
def get_counter_team():
    """Process opponent team and return counter suggestions."""
    # Get Pokemon names from form
    pokemon_names = []
    for i in range(1, 7):
        name = request.form.get(f"pokemon{i}", "").strip()
        if name:
            pokemon_names.append(name)

    if not pokemon_names:
        return render_template(
            "index.html",
            error="Please enter at least one Pokemon name."
        )

    # Validate Pokemon names and fetch with evolutions
    valid_names = []
    invalid_names = []
    opponent_team = []

    for name in pokemon_names:
        pokemon = Pokemon.from_api(name, include_evolutions=True)
        if pokemon:
            valid_names.append(name)
            opponent_team.append(pokemon)
        else:
            invalid_names.append(name)

    if invalid_names:
        return render_template(
            "index.html",
            error=f"Invalid Pokemon names: {', '.join(invalid_names)}",
            pokemon_names=pokemon_names
        )

    # Build counter team
    counter_suggestions = TeamAnalyzer.build_counter_team(valid_names)

    if not counter_suggestions:
        return render_template(
            "index.html",
            error="Could not generate counter team. Try different Pokemon.",
            pokemon_names=pokemon_names
        )

    # Fetch evolution chains for counter team
    for suggestion in counter_suggestions:
        suggestion.pokemon.evolution_chain = api_client.get_evolution_chain(
            suggestion.pokemon.name
        )
        # Also ensure cry is loaded
        pokemon_data = api_client.get_pokemon(suggestion.pokemon.name)
        if pokemon_data:
            suggestion.pokemon.cry = pokemon_data.get("cry")

    # Get coverage summary
    coverage = TeamAnalyzer.get_coverage_summary(counter_suggestions, opponent_team)

    return render_template(
        "results.html",
        opponent_team=opponent_team,
        counter_team=counter_suggestions,
        coverage=coverage,
    )


@team_bp.route("/api/pokemon-names")
def get_pokemon_names():
    """API endpoint for autocomplete suggestions with sprites."""
    query = request.args.get("q", "").lower()
    all_pokemon = api_client.get_all_pokemon_with_sprites()

    if query:
        # Fuzzy match: check if query appears anywhere in the name
        matches = [
            p for p in all_pokemon
            if query in p["name"] or p["name"].startswith(query)
        ][:12]
    else:
        matches = all_pokemon[:12]

    return jsonify(matches)


@team_bp.route("/api/pokemon/<name>")
def get_pokemon_details(name):
    """API endpoint for single Pokemon details."""
    pokemon = api_client.get_pokemon(name)
    if pokemon:
        return jsonify(pokemon)
    return jsonify({"error": "Pokemon not found"}), 404
