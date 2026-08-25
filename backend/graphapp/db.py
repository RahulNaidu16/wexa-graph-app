"""
Thin wrapper around the official Neo4j Python driver, pointed at a CognoDB
Cloud instance. CognoDB speaks openCypher over Bolt, so the standard
`neo4j` driver works unmodified -- no custom SDK needed.

Connection details are read from environment variables (see settings.py /
.env.example) and never hard-coded or committed.
"""
from contextlib import contextmanager

from django.conf import settings
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError, ServiceUnavailable

_driver = None


class GraphUnavailable(Exception):
    """Raised whenever CognoDB can't be reached or a query fails."""


def get_driver():
    """Lazily create a single shared driver instance for the process."""
    global _driver
    if _driver is None:
        if not settings.NEO4J_URI or not settings.NEO4J_PASSWORD:
            raise GraphUnavailable(
                "NEO4J_URI / NEO4J_PASSWORD are not set. Copy backend/.env.example "
                "to backend/.env and fill in your CognoDB Cloud instance details."
            )
        try:
            _driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD),
            )
        except Exception as exc:  # driver construction rarely fails, but be safe
            raise GraphUnavailable(f"Could not create CognoDB driver: {exc}") from exc
    return _driver


@contextmanager
def get_session():
    """Yield a Neo4j session, translating connection/query errors into
    GraphUnavailable so views can return a clean 503 instead of a 500."""
    driver = get_driver()
    try:
        with driver.session() as session:
            yield session
    except ServiceUnavailable as exc:
        raise GraphUnavailable(f"CognoDB is unreachable: {exc}") from exc
    except Neo4jError as exc:
        raise GraphUnavailable(f"CognoDB query failed: {exc}") from exc


def run_query(query: str, **params):
    """Run a single parameterised Cypher query and return a list of dict
    records. Never string-concatenate query text with user input -- always
    pass values through `params`, which the driver sends separately from
    the query text."""
    with get_session() as session:
        result = session.run(query, **params)
        return [record.data() for record in result]
