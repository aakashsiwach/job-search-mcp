from jobpilot.services import search as search_module


class FakeProvider:
    name = "fake"

    def search(self, **kwargs):
        return []


def test_search_service_returns_provider_results(monkeypatch) -> None:
    monkeypatch.setattr(search_module, "JobSpyProvider", FakeProvider)
    result = search_module.search_jobs("Python Developer")
    assert result.jobs == []
    assert result.failures == []


def test_search_service_reports_provider_failure(monkeypatch) -> None:
    class BrokenProvider:
        name = "broken"

        def search(self, **kwargs):
            raise RuntimeError("upstream unavailable")

    monkeypatch.setattr(search_module, "JobSpyProvider", BrokenProvider)
    result = search_module.search_jobs("Python Developer")
    assert result.jobs == []
    assert result.failures[0].provider == "broken"
    assert "upstream unavailable" in result.failures[0].message
