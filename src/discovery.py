"""One-hop, per-seed SPARQL discovery; candidate edges need API verification."""
from src.normalize import valid_qid, valid_pid


def query_for(seed: str, properties: list[str], limit: int, offset: int = 0) -> str:
    if not valid_qid(seed) or not properties or not all(valid_pid(p) for p in properties):
        raise ValueError('invalid identifiers')
    if not 1 <= limit <= 100 or not 0 <= offset <= 1000:
        raise ValueError('query bounds exceeded')
    values = ' '.join('wdt:' + p for p in properties)
    return (f'SELECT ?property ?object WHERE {{ VALUES ?property {{ {values} }} '
            f'wd:{seed} ?property ?object . FILTER(isIRI(?object)) '
            f'FILTER(STRSTARTS(STR(?object), "http://www.wikidata.org/entity/Q")) }} '
            f'ORDER BY ?property ?object LIMIT {limit} OFFSET {offset}')


def parse_results(data: dict) -> list[tuple[str, str]]:
    try:
        rows = data['results']['bindings']
        if not isinstance(rows, list):
            raise ValueError
        results = []
        for row in rows:
            p = row['property']['value'].rsplit('/', 1)[-1]
            q = row['object']['value'].rsplit('/', 1)[-1]
            if not valid_pid(p) or not valid_qid(q):
                raise ValueError
            results.append((p, q))
        return sorted(set(results))
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise ValueError('invalid SPARQL JSON bindings') from exc
