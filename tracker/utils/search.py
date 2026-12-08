def linear_search(items, is_match):
    results = []
    for item in items:
        if is_match(item):
            results.append(item)
    return results
