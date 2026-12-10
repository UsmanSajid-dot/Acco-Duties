# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
def linear_search(items, is_match):
    results = []
    for item in items:
        if is_match(item):
            results.append(item)
    return results
