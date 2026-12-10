# GenAI acknowledgement: developed with help from Anthropic's Claude (planning, review, assessing code structure); reviewed, edited and tested by Usman Sajid.
def insertion_sort(items, comes_before):
    result = list(items)
    for i in range(1, len(result)):
        current = result[i]
        j = i - 1
        while j >= 0 and comes_before(current, result[j]):
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result