from dataclasses import dataclass
from .api_client import api_client
from .type_chart import TypeChart


@dataclass
class Pokemon:
    """Represents a Pokemon with its data."""
    name: str
    types: list[str]
    stats: dict[str, int]
    sprite: str | None
    cry: str | None = None
    evolution_chain: list[dict] | None = None

    @classmethod
    def from_api(cls, name: str, include_evolutions: bool = False) -> "Pokemon | None":
        """Create Pokemon from API data."""
        data = api_client.get_pokemon(name)
        if not data:
            return None

        evolution_chain = None
        if include_evolutions:
            evolution_chain = api_client.get_evolution_chain(name)

        return cls(
            name=data["name"],
            types=data["types"],
            stats=data["stats"],
            sprite=data["sprite"],
            cry=data.get("cry"),
            evolution_chain=evolution_chain,
        )


@dataclass
class CounterSuggestion:
    """A suggested counter Pokemon with reasoning."""
    pokemon: Pokemon
    offensive_score: float
    defensive_score: float
    counters_pokemon: list[str]  # Names of opponent Pokemon this counters
    reasoning: str


class TeamAnalyzer:
    """Analyzes opponent teams and suggests counter teams."""

    # Strong Pokemon choices by type for counter suggestions
    RECOMMENDED_POKEMON_BY_TYPE = {
        "fire": ["charizard", "arcanine", "blaziken", "infernape", "volcarona"],
        "water": ["gyarados", "swampert", "milotic", "greninja", "dracovish"],
        "grass": ["venusaur", "sceptile", "ferrothorn", "kartana", "rillaboom"],
        "electric": ["jolteon", "magnezone", "electivire", "zeraora", "regieleki"],
        "ice": ["lapras", "mamoswine", "weavile", "glaceon", "kyurem"],
        "fighting": ["machamp", "lucario", "conkeldurr", "blaziken", "urshifu"],
        "poison": ["gengar", "nidoking", "toxapex", "salazzle", "eternatus"],
        "ground": ["garchomp", "excadrill", "landorus", "hippowdon", "swampert"],
        "flying": ["dragonite", "staraptor", "togekiss", "corviknight", "landorus"],
        "psychic": ["alakazam", "gardevoir", "metagross", "espeon", "latios"],
        "bug": ["scizor", "volcarona", "heracross", "pheromosa", "genesect"],
        "rock": ["tyranitar", "aerodactyl", "rhyperior", "terrakion", "archeops"],
        "ghost": ["gengar", "dragapult", "chandelure", "mimikyu", "spectrier"],
        "dragon": ["dragonite", "salamence", "garchomp", "hydreigon", "dragapult"],
        "dark": ["tyranitar", "umbreon", "hydreigon", "grimmsnarl", "darkrai"],
        "steel": ["metagross", "scizor", "ferrothorn", "excadrill", "corviknight"],
        "fairy": ["togekiss", "gardevoir", "clefable", "sylveon", "tapu-lele"],
        "normal": ["snorlax", "blissey", "staraptor", "porygon-z", "regigigas"],
    }

    @classmethod
    def analyze_opponent_team(cls, pokemon_names: list[str]) -> dict:
        """
        Analyze an opponent's team and return weakness/resistance data.
        """
        team = []
        all_types = []
        team_weaknesses = {}

        for name in pokemon_names:
            pokemon = Pokemon.from_api(name)
            if pokemon:
                team.append(pokemon)
                all_types.extend(pokemon.types)

                # Get weaknesses for this Pokemon
                weaknesses = TypeChart.get_weaknesses(pokemon.types)
                for weak_type, mult in weaknesses.items():
                    if weak_type not in team_weaknesses:
                        team_weaknesses[weak_type] = []
                    team_weaknesses[weak_type].append(pokemon.name)

        return {
            "team": team,
            "all_types": list(set(all_types)),
            "weaknesses": team_weaknesses,
        }

    @classmethod
    def score_counter_candidate(
        cls, candidate: Pokemon, opponent_team: list[Pokemon]
    ) -> tuple[float, float, list[str]]:
        """
        Score a counter candidate against opponent team.
        Returns (offensive_score, defensive_score, list of Pokemon it counters)
        """
        offensive_total = 0.0
        defensive_total = 0.0
        counters = []

        opponent_types = []
        for opp in opponent_team:
            opponent_types.extend(opp.types)

            # Check offensive effectiveness
            off_score = TypeChart.calculate_offensive_score(
                candidate.types, opp.types
            )
            if off_score >= 2.0:
                counters.append(opp.name)
                offensive_total += off_score

            # Check defensive effectiveness (lower is better)
            def_score = TypeChart.calculate_defensive_score(
                candidate.types, opp.types
            )
            defensive_total += (1.0 / def_score) if def_score > 0 else 2.0

        return offensive_total, defensive_total, counters

    @classmethod
    def build_counter_team(
        cls, opponent_names: list[str], team_size: int = 6
    ) -> list[CounterSuggestion]:
        """
        Build an optimal counter team for the given opponent team.
        """
        analysis = cls.analyze_opponent_team(opponent_names)
        opponent_team = analysis["team"]

        if not opponent_team:
            return []

        # Get types that are super effective against opponent team
        priority_types = list(analysis["weaknesses"].keys())

        # Collect candidate Pokemon
        candidates = []
        seen_pokemon = set()

        # First, get Pokemon of types that counter opponent weaknesses
        for type_name in priority_types:
            recommended = cls.RECOMMENDED_POKEMON_BY_TYPE.get(type_name, [])
            for poke_name in recommended:
                if poke_name not in seen_pokemon:
                    pokemon = Pokemon.from_api(poke_name)
                    if pokemon:
                        candidates.append(pokemon)
                        seen_pokemon.add(poke_name)

        # Score all candidates
        scored_candidates = []
        for candidate in candidates:
            off_score, def_score, counters = cls.score_counter_candidate(
                candidate, opponent_team
            )
            if counters:  # Only include if it counters at least one opponent
                scored_candidates.append({
                    "pokemon": candidate,
                    "offensive": off_score,
                    "defensive": def_score,
                    "counters": counters,
                    "total_score": off_score + def_score,
                })

        # Sort by total score
        scored_candidates.sort(key=lambda x: x["total_score"], reverse=True)

        # Build team with type diversity
        selected = []
        selected_types = set()

        for candidate in scored_candidates:
            if len(selected) >= team_size:
                break

            pokemon = candidate["pokemon"]

            # Prefer type diversity - skip if we already have both types
            types_overlap = set(pokemon.types) & selected_types
            if len(types_overlap) == len(pokemon.types) and len(selected) >= 3:
                continue

            # Generate reasoning
            counters_str = ", ".join(candidate["counters"])
            reasoning = f"Super effective against: {counters_str}"

            selected.append(CounterSuggestion(
                pokemon=pokemon,
                offensive_score=candidate["offensive"],
                defensive_score=candidate["defensive"],
                counters_pokemon=candidate["counters"],
                reasoning=reasoning,
            ))

            selected_types.update(pokemon.types)

        return selected

    @classmethod
    def get_coverage_summary(
        cls, counter_team: list[CounterSuggestion], opponent_team: list[Pokemon]
    ) -> dict:
        """Generate a coverage summary for the counter team."""
        covered_opponents = set()
        for suggestion in counter_team:
            covered_opponents.update(suggestion.counters_pokemon)

        uncovered = [
            p.name for p in opponent_team if p.name not in covered_opponents
        ]

        team_types = []
        for suggestion in counter_team:
            team_types.extend(suggestion.pokemon.types)

        return {
            "covered_opponents": list(covered_opponents),
            "uncovered_opponents": uncovered,
            "team_types": list(set(team_types)),
            "coverage_percentage": len(covered_opponents) / len(opponent_team) * 100
            if opponent_team else 0,
        }
