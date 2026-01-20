
def groupBy(_lambda, _list):
    result = dict()
    for item in _list:
        key = _lambda(item)
        if (key in result):
            result[key].append(item)
        else:
            result[key] = [item]
    return result
