"""Search, filtering, and sorting service for India vaccination catalog."""

from app.data.india_vaccines import AGE_GROUP_ORDER, INDIA_VACCINES, VaccineEntry
from app.schemas.vaccine import (
    VaccineFilterOptions,
    VaccineItem,
    VaccineListResponse,
    VaccineSortOption,
)


def _matches_search(entry: VaccineEntry, query: str) -> bool:
    haystack = " ".join(
        [
            entry["name"],
            entry["short_name"],
            entry["program"],
            entry["recommended_age"],
            entry["summary"],
            " ".join(entry["diseases"]),
            " ".join(entry["age_groups"]),
        ]
    ).lower()
    return query in haystack


class VaccineService:
    """Provides filtered and sorted India government vaccine information."""

    def list_vaccines(
        self,
        search: str | None = None,
        age_group: str | None = None,
        disease: str | None = None,
        program: str | None = None,
        sort_by: VaccineSortOption = "age_asc",
    ) -> VaccineListResponse:
        entries: list[VaccineEntry] = list(INDIA_VACCINES)

        if search and search.strip():
            q = search.strip().lower()
            entries = [e for e in entries if _matches_search(e, q)]

        if age_group and age_group.strip():
            ag = age_group.strip().lower()
            entries = [e for e in entries if any(g.lower() == ag for g in e["age_groups"])]

        if disease and disease.strip():
            d = disease.strip().lower()
            entries = [e for e in entries if any(item.lower() == d for item in e["diseases"])]

        if program and program.strip():
            p = program.strip().lower()
            entries = [e for e in entries if e["program"].lower() == p]

        if sort_by == "age_asc":
            entries.sort(key=lambda e: (e["min_age_months"], e["name"].lower()))
        elif sort_by == "age_desc":
            entries.sort(key=lambda e: (-e["min_age_months"], e["name"].lower()))
        elif sort_by == "name_asc":
            entries.sort(key=lambda e: e["name"].lower())
        elif sort_by == "name_desc":
            entries.sort(key=lambda e: e["name"].lower(), reverse=True)

        all_diseases = sorted(
            {d for item in INDIA_VACCINES for d in item["diseases"]},
            key=str.lower,
        )
        all_programs = sorted({item["program"] for item in INDIA_VACCINES}, key=str.lower)

        return VaccineListResponse(
            items=[VaccineItem(**item) for item in entries],
            total=len(entries),
            total_catalog=len(INDIA_VACCINES),
            filters=VaccineFilterOptions(
                age_groups=AGE_GROUP_ORDER,
                diseases=all_diseases,
                programs=all_programs,
            ),
        )
