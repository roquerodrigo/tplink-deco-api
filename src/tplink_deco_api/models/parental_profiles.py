"""All HomeShield parental-control profiles and their limits."""

from __future__ import annotations

from dataclasses import dataclass

from .._json import JsonObject, get_int
from .anti_interference import objects
from .parental_profile import ParentalProfile


@dataclass(frozen=True)
class ParentalProfiles:
    """The profiles, and how many profiles and clients per profile the router allows."""

    profiles: tuple[ParentalProfile, ...]
    max_profiles: int
    max_clients_per_profile: int

    @classmethod
    def from_api(cls, data: JsonObject) -> ParentalProfiles:
        """Build ``ParentalProfiles`` from a router payload."""
        return cls(
            profiles=tuple(
                ParentalProfile.from_api(item) for item in objects(data.get("owner_list"))
            ),
            max_profiles=get_int(data, "owner_max_count"),
            max_clients_per_profile=get_int(data, "client_owner_max_count"),
        )
