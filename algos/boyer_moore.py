def build_shift_table(pattern):
    table = {}
    length = len(pattern)
    
    for index, char in enumerate(pattern[:-1]):
        table[char] = length - index - 1
    return table

def boyer_moore_search(text, pattern):
    shift_table = build_shift_table(pattern)
    m = len(pattern)
    n = len(text)
    i = 0

    while i <= n - m:
        j = m - 1

        while j >= 0 and text[i + j] == pattern[j]:
            j -= 1

        if j < 0:
            return i

        bad_char = text[i + j]
        i += shift_table.get(bad_char, m)
        
    return -1