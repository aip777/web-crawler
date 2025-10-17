from utils.hashing import hash_content, has_changed


def test_hash():
    h1 = hash_content("test")
    h2 = hash_content("test")
    assert h1 == h2


def test_changed():
    assert has_changed("abc", "def") == True
    assert has_changed("abc", "abc") == False