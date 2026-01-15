import requests
from functools import lru_cache


class PokeAPIClient:
    BASE_URL = "https://pokeapi.co/api/v2"

    def __init__(self):
        self.session = requests.Session()

    @lru_cache(maxsize=500)
    def get_pokemon(self, name: str) -> dict | None:
        """Fetch Pokemon data by name or ID."""
        name = name.lower().strip()
        try:
            response = self.session.get(f"{self.BASE_URL}/pokemon/{name}")
            response.raise_for_status()
            data = response.json()

            # Get cry audio URL
            cry_url = None
            if "cries" in data and data["cries"]:
                cry_url = data["cries"].get("latest") or data["cries"].get("legacy")

            return {
                "id": data["id"],
                "name": data["name"],
                "types": [t["type"]["name"] for t in data["types"]],
                "stats": {s["stat"]["name"]: s["base_stat"] for s in data["stats"]},
                "sprite": data["sprites"]["front_default"],
                "cry": cry_url,
            }
        except requests.RequestException:
            return None

    @lru_cache(maxsize=50)
    def get_type(self, type_name: str) -> dict | None:
        """Fetch type damage relations."""
        type_name = type_name.lower().strip()
        try:
            response = self.session.get(f"{self.BASE_URL}/type/{type_name}")
            response.raise_for_status()
            data = response.json()
            relations = data["damage_relations"]
            return {
                "name": data["name"],
                "double_damage_to": [t["name"] for t in relations["double_damage_to"]],
                "half_damage_to": [t["name"] for t in relations["half_damage_to"]],
                "no_damage_to": [t["name"] for t in relations["no_damage_to"]],
                "double_damage_from": [t["name"] for t in relations["double_damage_from"]],
                "half_damage_from": [t["name"] for t in relations["half_damage_from"]],
                "no_damage_from": [t["name"] for t in relations["no_damage_from"]],
            }
        except requests.RequestException:
            return None

    @lru_cache(maxsize=1)
    def get_all_pokemon_names(self, limit: int = 1000) -> list[str]:
        """Fetch list of all Pokemon names for autocomplete."""
        try:
            response = self.session.get(f"{self.BASE_URL}/pokemon?limit={limit}")
            response.raise_for_status()
            data = response.json()
            return [p["name"] for p in data["results"]]
        except requests.RequestException:
            return []

    def get_pokemon_by_type(self, type_name: str) -> list[str]:
        """Get Pokemon names that have a specific type."""
        type_name = type_name.lower().strip()
        try:
            response = self.session.get(f"{self.BASE_URL}/type/{type_name}")
            response.raise_for_status()
            data = response.json()
            return [p["pokemon"]["name"] for p in data["pokemon"]]
        except requests.RequestException:
            return []

    @lru_cache(maxsize=500)
    def get_evolution_chain(self, pokemon_name: str) -> list[dict] | None:
        """Fetch the complete evolution chain for a Pokemon."""
        pokemon_name = pokemon_name.lower().strip()
        try:
            # First get the species to find evolution chain URL
            species_response = self.session.get(
                f"{self.BASE_URL}/pokemon-species/{pokemon_name}"
            )
            species_response.raise_for_status()
            species_data = species_response.json()

            # Get evolution chain
            chain_url = species_data["evolution_chain"]["url"]
            chain_response = self.session.get(chain_url)
            chain_response.raise_for_status()
            chain_data = chain_response.json()

            # Parse the chain into a flat list
            evolutions = []
            self._parse_evolution_chain(chain_data["chain"], evolutions)
            return evolutions

        except requests.RequestException:
            return None

    def _parse_evolution_chain(self, chain: dict, result: list, stage: int = 1):
        """Recursively parse evolution chain into flat list."""
        name = chain["species"]["name"]

        # Get basic Pokemon data for sprite
        pokemon_data = self.get_pokemon(name)
        sprite = pokemon_data["sprite"] if pokemon_data else None

        result.append({
            "name": name,
            "stage": stage,
            "sprite": sprite,
        })

        # Process all evolutions
        for evolution in chain.get("evolves_to", []):
            self._parse_evolution_chain(evolution, result, stage + 1)

    @lru_cache(maxsize=1)
    def get_all_pokemon_with_sprites(self, limit: int = 1000) -> list[dict]:
        """Fetch list of all Pokemon with basic data for autocomplete."""
        try:
            response = self.session.get(f"{self.BASE_URL}/pokemon?limit={limit}")
            response.raise_for_status()
            data = response.json()

            pokemon_list = []
            for p in data["results"]:
                # Extract ID from URL for sprite
                pokemon_id = p["url"].rstrip("/").split("/")[-1]
                pokemon_list.append({
                    "name": p["name"],
                    "id": int(pokemon_id),
                    "sprite": f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{pokemon_id}.png"
                })
            return pokemon_list
        except requests.RequestException:
            return []


# Singleton instance
api_client = PokeAPIClient()
