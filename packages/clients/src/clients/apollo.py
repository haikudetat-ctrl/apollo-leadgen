from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ApolloLead:
    apollo_id: str
    vertical: str
    company_name: str
    contact_name: str
    email: str
    phone: str
    website: str
    city: str
    state: str
    country: str
    employee_count: int
    annual_revenue: float


class ApolloClient:
    """Stub wrapper around Apollo's lead search API.

    Replace search_leads implementation with real Apollo endpoints in production.
    """

    def __init__(self, api_key: str | None) -> None:
        self.api_key = api_key

    def search_leads(self, vertical: str, limit: int = 25) -> list[dict]:
        seed_data = {
            "roofing": [
                ApolloLead(
                    apollo_id="ap_roof_001",
                    vertical="roofing",
                    company_name="Skyline Roofing Co",
                    contact_name="Maya Benson",
                    email="maya@skylineroofing.com",
                    phone="(312) 555-0112",
                    website="https://skylineroofing.com",
                    city="Chicago",
                    state="IL",
                    country="US",
                    employee_count=22,
                    annual_revenue=4_200_000,
                ),
                ApolloLead(
                    apollo_id="ap_roof_002",
                    vertical="roofing",
                    company_name="Peak Guard Roofing",
                    contact_name="Andre Walker",
                    email="andre@gmail.com",
                    phone="(404) 555-0176",
                    website="",
                    city="Atlanta",
                    state="GA",
                    country="US",
                    employee_count=9,
                    annual_revenue=1_250_000,
                ),
            ],
            "restaurants": [
                ApolloLead(
                    apollo_id="ap_rest_001",
                    vertical="restaurants",
                    company_name="Sunset Bistro Group",
                    contact_name="Clara Kim",
                    email="clara@sunsetbistrogroup.com",
                    phone="(305) 555-0132",
                    website="https://sunsetbistrogroup.com",
                    city="Miami",
                    state="FL",
                    country="US",
                    employee_count=58,
                    annual_revenue=12_700_000,
                ),
                ApolloLead(
                    apollo_id="ap_rest_002",
                    vertical="restaurants",
                    company_name="Oak Street Eats",
                    contact_name="Trevor Hale",
                    email="trevor@oakstreeteats.co",
                    phone="",
                    website="https://oakstreeteats.co",
                    city="Denver",
                    state="CO",
                    country="US",
                    employee_count=16,
                    annual_revenue=2_800_000,
                ),
            ],
        }

        leads = seed_data.get(vertical, [])
        return [asdict(lead) for lead in leads[:limit]]
