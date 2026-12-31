def split_text(text: str, size: int, overlap: int) -> list[str]:
    """Cut text into pieces of `size` characters. Neighbours share `overlap` characters."""
    if size <= 0:
        raise ValueError("size must be > 0")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be >= 0 and < size")
    step = size - overlap
    pieces = (text[i : i + size] for i in range(0, len(text), step))
    return [p for p in pieces if p.strip()]
