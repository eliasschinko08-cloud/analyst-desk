

def test_items_text_lesbar():
    from tools.desk_feed import items_text
    assert items_text("2.02,9.01") == "Quartalszahlen"
    assert items_text("9.01") == "Anlagen (Item 9.01)"
    assert items_text("4.01") == "Item 4.01"
