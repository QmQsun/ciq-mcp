"""Business relationship handlers — suppliers, customers, partners, etc."""

import logging

from kfinance.domains.business_relationships.business_relationship_tools import (
    get_business_relationship_from_identifiers,
)

from ciq_mcp._mcp_instance import mcp
from ciq_mcp.utils import call_kfinance_async

logger = logging.getLogger(__name__)


@mcp.tool()
async def ciq_business_relationship(
    identifiers: list[str],
    business_relationship: str,
) -> str:
    """Get current and previous companies with a specified business relationship.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
        business_relationship: Relationship type — "supplier", "customer", "distributor",
            "franchisor", "franchisee", "landlord", "tenant", "licensor", "licensee",
            "creditor", "borrower", "lessor", "lessee", "strategic_alliance",
            "investor_relations_firm", "investor_relations_client", "transfer_agent",
            "transfer_agent_client", "vendor", "client_services".
    """
    return await call_kfinance_async(
        "ciq_business_relationship", "relationships",
        get_business_relationship_from_identifiers,
        cache_key_parts=(*sorted(identifiers), business_relationship),
        identifiers=identifiers,
        business_relationship=business_relationship,
    )
