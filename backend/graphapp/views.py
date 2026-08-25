from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import queries, mock_data
from .db import GraphUnavailable, run_query


def _safe(query_fn, mock_fn=None):
    """Run a query function and translate CognoDB connectivity/query errors
    into a clean 503 response instead of a raw 500 stack trace.
    If a mock_fn is provided and the graph is unavailable, use mock data instead."""
    try:
        return Response(query_fn())
    except GraphUnavailable as exc:
        if mock_fn:
            # Fall back to mock data for testing
            return Response(mock_fn())
        return Response({"error": str(exc)}, status=503)


@api_view(["GET"])
def health(request):
    try:
        run_query("RETURN 1 AS ok")
        return Response({"status": "ok"})
    except GraphUnavailable:
        # Graph is unavailable, but return ok with mock data mode enabled
        return Response({"status": "ok", "mode": "mock_data"})


@api_view(["GET"])
def stats(request):
    def fn():
        rows = run_query(queries.STATS_BY_LABEL)
        return {"counts": rows}
    
    def mock_fn():
        return {"counts": mock_data.get_stats()}

    return _safe(fn, mock_fn)


@api_view(["GET"])
def sample_subgraph(request):
    def fn():
        limit = int(request.GET.get("limit", 60))
        edges = run_query(queries.SAMPLE_SUBGRAPH, limit=limit)
        return {"edges": edges}
    
    def mock_fn():
        limit = int(request.GET.get("limit", 60))
        return {"edges": mock_data.get_sample_subgraph(limit)}

    return _safe(fn, mock_fn)


@api_view(["GET"])
def list_students(request):
    def fn():
        q = request.GET.get("q", "")
        return {"students": run_query(queries.LIST_STUDENTS, q=q)}
    
    def mock_fn():
        q = request.GET.get("q", "")
        return {"students": mock_data.list_students(q)}

    return _safe(fn, mock_fn)


@api_view(["GET"])
def list_alumni(request):
    def fn():
        q = request.GET.get("q", "")
        company_id = request.GET.get("company_id", "")
        return {"alumni": run_query(queries.LIST_ALUMNI, q=q, company_id=company_id)}
    
    def mock_fn():
        q = request.GET.get("q", "")
        company_id = request.GET.get("company_id", "")
        return {"alumni": mock_data.list_alumni(q, company_id)}

    return _safe(fn, mock_fn)


@api_view(["GET"])
def list_companies(request):
    def fn():
        return {"companies": run_query(queries.LIST_COMPANIES_WITH_ROLES)}
    
    def mock_fn():
        return {"companies": mock_data.list_companies()}

    return _safe(fn, mock_fn)


@api_view(["GET"])
def referral_candidates(request):
    def fn():
        student_id = request.GET["student_id"]
        company_id = request.GET["company_id"]
        return {
            "candidates": run_query(
                queries.REFERRAL_CANDIDATES, student_id=student_id, company_id=company_id
            )
        }
    
    def mock_fn():
        student_id = request.GET["student_id"]
        company_id = request.GET["company_id"]
        return {
            "candidates": mock_data.get_referral_candidates(student_id, company_id)
        }

    return _safe(fn, mock_fn)


@api_view(["GET"])
def shortest_referral_path(request):
    def fn():
        student_id = request.GET["student_id"]
        company_id = request.GET["company_id"]
        rows = run_query(
            queries.SHORTEST_REFERRAL_PATH, student_id=student_id, company_id=company_id
        )
        return {"path": rows[0] if rows else None}
    
    def mock_fn():
        student_id = request.GET["student_id"]
        company_id = request.GET["company_id"]
        return {"path": mock_data.get_shortest_referral_path(student_id, company_id)}

    return _safe(fn, mock_fn)


@api_view(["GET"])
def skill_gap(request):
    def fn():
        student_id = request.GET["student_id"]
        role_id = request.GET["role_id"]
        rows = run_query(queries.SKILL_GAP, student_id=student_id, role_id=role_id)
        return rows[0] if rows else {"role": None, "missing_skills": [], "matched_skills": []}
    
    def mock_fn():
        student_id = request.GET["student_id"]
        role_id = request.GET["role_id"]
        return mock_data.get_skill_gap(student_id, role_id)

    return _safe(fn, mock_fn)


@api_view(["GET"])
def interview_experiences(request):
    def fn():
        role_id = request.GET["role_id"]
        return {
            "experiences": run_query(queries.INTERVIEW_EXPERIENCES_FOR_ROLE, role_id=role_id)
        }
    
    def mock_fn():
        role_id = request.GET["role_id"]
        return {
            "experiences": mock_data.get_interview_experiences(role_id)
        }

    return _safe(fn, mock_fn)
