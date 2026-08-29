from graph import _compose_final_output


def test_compose_with_verdicts():
    state = {
        "summary": "The sky is blue due to Rayleigh scattering.",
        "verdicts": [
            {
                "claim": "The sky is blue due to Rayleigh scattering.",
                "verdict": "supported",
                "explanation": "Multiple sources confirm this.",
                "sources": ["https://example.com/physics"],
            }
        ],
    }
    result = _compose_final_output(state)
    assert "Rayleigh scattering" in result["final_output"]
    assert "✅" in result["final_output"]


def test_compose_with_no_verdicts():
    state = {"summary": "Some summary.", "verdicts": []}
    result = _compose_final_output(state)
    assert "No claims were verified" in result["final_output"]
