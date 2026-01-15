from .api_client import api_client


class TypeChart:
    """Handles Pokemon type effectiveness calculations."""

    # Cache for type data
    _type_cache: dict[str, dict] = {}

    ALL_TYPES = [
        "normal", "fire", "water", "electric", "grass", "ice",
        "fighting", "poison", "ground", "flying", "psychic", "bug",
        "rock", "ghost", "dragon", "dark", "steel", "fairy"
    ]

    @classmethod
    def get_type_data(cls, type_name: str) -> dict | None:
        """Get type data with caching."""
        if type_name not in cls._type_cache:
            data = api_client.get_type(type_name)
            if data:
                cls._type_cache[type_name] = data
        return cls._type_cache.get(type_name)

    @classmethod
    def get_weaknesses(cls, types: list[str]) -> dict[str, float]:
        """
        Get types that deal super-effective damage to the given types.
        Returns dict of {type_name: effectiveness_multiplier}
        """
        weaknesses = {}

        for pokemon_type in types:
            type_data = cls.get_type_data(pokemon_type)
            if not type_data:
                continue

            for weak_type in type_data["double_damage_from"]:
                weaknesses[weak_type] = weaknesses.get(weak_type, 1.0) * 2.0

            for resist_type in type_data["half_damage_from"]:
                weaknesses[resist_type] = weaknesses.get(resist_type, 1.0) * 0.5

            for immune_type in type_data["no_damage_from"]:
                weaknesses[immune_type] = 0.0

        # Filter to only actual weaknesses (>1x)
        return {k: v for k, v in weaknesses.items() if v > 1.0}

    @classmethod
    def get_resistances(cls, types: list[str]) -> dict[str, float]:
        """
        Get types that deal reduced damage to the given types.
        Returns dict of {type_name: effectiveness_multiplier}
        """
        resistances = {}

        for pokemon_type in types:
            type_data = cls.get_type_data(pokemon_type)
            if not type_data:
                continue

            for resist_type in type_data["half_damage_from"]:
                resistances[resist_type] = resistances.get(resist_type, 1.0) * 0.5

            for immune_type in type_data["no_damage_from"]:
                resistances[immune_type] = 0.0

        # Filter to only actual resistances (<1x)
        return {k: v for k, v in resistances.items() if v < 1.0}

    @classmethod
    def calculate_offensive_score(
        cls, attacker_types: list[str], defender_types: list[str]
    ) -> float:
        """
        Calculate how effective attacker's STAB moves are against defender.
        Higher score = more effective.
        """
        score = 0.0

        for atk_type in attacker_types:
            type_data = cls.get_type_data(atk_type)
            if not type_data:
                continue

            multiplier = 1.0
            for def_type in defender_types:
                if def_type in type_data["double_damage_to"]:
                    multiplier *= 2.0
                elif def_type in type_data["half_damage_to"]:
                    multiplier *= 0.5
                elif def_type in type_data["no_damage_to"]:
                    multiplier *= 0.0

            score = max(score, multiplier)

        return score

    @classmethod
    def calculate_defensive_score(
        cls, defender_types: list[str], attacker_types: list[str]
    ) -> float:
        """
        Calculate how well defender resists attacker's types.
        Lower score = better defense (takes less damage).
        Returns the minimum multiplier (best case resistance).
        """
        worst_multiplier = 1.0

        for atk_type in attacker_types:
            type_data = cls.get_type_data(atk_type)
            if not type_data:
                continue

            multiplier = 1.0
            for def_type in defender_types:
                if def_type in type_data["double_damage_to"]:
                    multiplier *= 2.0
                elif def_type in type_data["half_damage_to"]:
                    multiplier *= 0.5
                elif def_type in type_data["no_damage_to"]:
                    multiplier *= 0.0

            worst_multiplier = max(worst_multiplier, multiplier)

        return worst_multiplier

    @classmethod
    def get_super_effective_types(cls, target_types: list[str]) -> list[str]:
        """Get all types that deal super-effective damage to target types."""
        effective = set()

        for target_type in target_types:
            type_data = cls.get_type_data(target_type)
            if type_data:
                effective.update(type_data["double_damage_from"])

        return list(effective)
