from concurrent.futures import ThreadPoolExecutor

from .errors import DISAGREES, Fail


def final_code(codes):
    if DISAGREES in codes:
        return DISAGREES
    for code in codes:
        if code:
            return code
    return 0


def attempt(action, item):
    try:
        return action(item), None
    except Fail as fail:
        return None, fail


def each(out, items, action, workers=1):
    with ThreadPoolExecutor(max_workers=workers) as pool:
        outcomes = list(pool.map(lambda item: attempt(action, item), items))
    results, codes = [], []
    for item, (result, fail) in zip(items, outcomes):
        if fail:
            out.note("billit: %s: %s" % (item, fail.message))
            codes.append(fail.code)
        else:
            results.append(result)
    return results, final_code(codes)
