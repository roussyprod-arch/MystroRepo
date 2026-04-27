from groq_orchestrator.normalization import normalize_response


def test_normalize_response_strings():
    assert normalize_response("plain text") == "plain text"


def test_normalize_response_dict_with_response():
    data = {"response": "ok"}
    assert normalize_response(data) == "ok"


def test_normalize_response_dict_with_text():
    data = {"text": "hello"}
    assert normalize_response(data) == "hello"


def test_normalize_response_dict_generic():
    data = {"foo": 1, "bar": 2}
    s = normalize_response(data)
    assert isinstance(s, str)
