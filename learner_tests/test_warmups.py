"""Learner-written tests for queries/warmups.py.

You write at least 2 tests here. The autograder verifies each test
function contains at least one assertion and is not left as the
placeholder `pytest.fail("Not implemented")`.

A driver fixture (`driver`) is provided via conftest.py — it points at
the same Neo4j instance the autograder uses, with the drill fixtures
already loaded. Run a Cypher string in a session like:

    with driver.session() as session:
        rows = list(session.run(cypher_str, params))

Test ideas:
  - Confirm `q1_list_recipes()` returns exactly the 5 recipe names you
    expect from `recipes_mini.cypher`.
  - Confirm `q2_filter_by_cuisine("Italian")` returns the two Italian
    recipes only — no Chinese or Sichuan recipes.
  - Confirm `q3_subclass_traversal("Chinese")` includes Sichuan recipes
    (via :SUBCLASS_OF) but `q2_filter_by_cuisine("Chinese")` does not.
"""

import pytest

from queries.warmups import q1_list_recipes, q2_filter_by_cuisine, q3_subclass_traversal


def test_q1_list_recipes_returns_all_five(driver):
    """Verify q1_list_recipes returns exactly 5 recipes with expected names."""
    cypher = q1_list_recipes()
    with driver.session() as session:
        rows = [record["name"] for record in session.run(cypher)]
    
    # Verify exactly 5 recipes are returned
    assert len(rows) == 5
    
    # Verify all expected recipe names are present
    expected_names = {
        "Margherita Pizza",
        "Pesto Pasta",
        "Mapo Tofu",
        "Kung Pao Chicken",
        "Ginger Scallion Noodles",
    }
    assert set(rows) == expected_names


def test_q3_traversal_picks_up_subclasses(driver):
    """Verify q3_subclass_traversal includes both direct and subclass cuisines."""
    # q2 (direct cuisine only) should return 2 Italian recipes
    q2_cypher, q2_params = q2_filter_by_cuisine("Chinese")
    with driver.session() as session:
        q2_rows = [record["name"] for record in session.run(q2_cypher, q2_params)]
    
    # q3 (with subclass hierarchy) should return Chinese + Sichuan recipes (1 + 2 = 3)
    q3_cypher, q3_params = q3_subclass_traversal("Chinese")
    with driver.session() as session:
        q3_rows = [record["name"] for record in session.run(q3_cypher, q3_params)]
    
    # q2 returns only direct Chinese recipes: Ginger Scallion Noodles
    assert len(q2_rows) == 1
    assert "Ginger Scallion Noodles" in q2_rows
    
    # q3 returns direct Chinese + Sichuan (which is subclass of Chinese)
    # So: Ginger Scallion Noodles (Chinese) + Mapo Tofu (Sichuan) + Kung Pao Chicken (Sichuan) = 3
    assert len(q3_rows) == 3
    assert "Ginger Scallion Noodles" in q3_rows
    assert "Mapo Tofu" in q3_rows
    assert "Kung Pao Chicken" in q3_rows
