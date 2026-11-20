"""Represent article discovery without claiming statement-level verification."""
from urllib.parse import urlparse


def evidence_status(article_url: str | None) -> str:
    if article_url is None:
        return "missing"
    parsed = urlparse(article_url)
    if parsed.scheme != "https" or parsed.hostname != "vi.wikipedia.org":
        raise ValueError("expected an HTTPS Vietnamese Wikipedia URL")
    return "unverified"


def parse_wikipedia_pages(data: dict) -> dict:
    """Read MediaWiki formatversion=2 revision metadata and unrendered source."""
    pages=data.get('query',{}).get('pages')
    if not isinstance(pages,list):
        raise ValueError('invalid MediaWiki response')
    result={}
    for page in pages:
        if page.get('missing') or not page.get('revisions'):
            continue
        rev=page['revisions'][0]
        content=rev.get('slots',{}).get('main',{}).get('content')
        if not isinstance(content,str):
            continue
        result[page['title']]={'title':page['title'], 'page_id':page.get('pageid'),
            'revision_id':rev.get('revid'), 'revision_timestamp':rev.get('timestamp'),
            'canonical_url':page.get('fullurl'), 'content':content}
    return result


def find_ambiguous_mention(content: str, object_label: str) -> dict:
    """Locate an object mention only; it is not evidence of a relation."""
    if len(object_label.strip()) < 3:
        return {'status':'EVIDENCE_NOT_FOUND','passage':None,'location':None}
    for index,line in enumerate(content.splitlines(),1):
        if object_label.casefold() in line.casefold():
            pos=line.casefold().index(object_label.casefold())
            start=max(0,pos-100); end=min(len(line),pos+len(object_label)+100)
            return {'status':'EVIDENCE_AMBIGUOUS','passage':line[start:end], 'location':f'wikitext line {index}, chars {start}-{end}'}
    return {'status':'EVIDENCE_NOT_FOUND','passage':None,'location':None}
