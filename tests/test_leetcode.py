from services.leetcode import clean_content

def test_clean_content_strips_html():
    """Tests to see whether or not clean_content can properly clean HTML tags."""
    assert clean_content("<p>The <b>Elephant</b> is not red.</p>") == "The Elephant is not red."

def test_clean_content_collapses_whitespace():
    """Tests to see whether or not line breaks or extra whitespace is properly trimmed."""
    assert clean_content("\n\n      AIRTIME    \n\n") == "AIRTIME"

def test_clean_content_unescapes_entities():
    """Tests to see whether or not HTML entities correctly parse into their corresponding character."""
    assert clean_content("&lt;hmm&gt;") == "<hmm>"

def test_clean_content_handles_empty():
    """Tests to see whether or not empty content properly returns empty content."""
    assert clean_content("") == ""