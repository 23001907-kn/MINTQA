"""Revision-aware fact evidence indexing. Automated matches are never approvals."""
import hashlib,re
from urllib.parse import quote

_FIELDS={'P50':{'tác giả','tác_giả'}, 'P19':{'nơi sinh','nơi_sinh'}, 'P20':{'nơi mất','nơi_mất'}}


def make_index_entry(fact,page,retrieved_at=None):
    result={'fact_id':fact.fact_id,'statement_id':fact.statement_id,'subject_qid':fact.subject_id,
        'property_pid':fact.relation_id,'object_id_or_literal':fact.object_id or fact.original_object_value,
        'source_url':None,'source_revision_id':None,'source_revision_timestamp':None,'retrieved_at':retrieved_at,
        'evidence_passage':None,'evidence_location':None,'evidence_retrieval_method':'mediawiki_wikitext',
        'evidence_status':'NO_EVIDENCE','source_content_hash':None}
    if not page: return result
    content=page['content']; revision=page.get('revision_id'); title=page['title']
    result.update(source_url='https://vi.wikipedia.org/wiki/'+quote(title.replace(' ','_'))+('?oldid='+str(revision) if revision else ''),
        source_revision_id=revision,source_revision_timestamp=page.get('revision_timestamp'),
        source_content_hash=hashlib.sha256(content.encode('utf8')).hexdigest(),evidence_status='SOURCE_LOCATED')
    for index,line in enumerate(content.splitlines(),1):
        match=re.match(r'^\s*\|\s*([^=]+?)\s*=\s*(.*)$',line)
        if match and match.group(1).strip().casefold() in _FIELDS.get(fact.relation_id,set()) and fact.object_vi.casefold() in match.group(2).casefold():
            result.update(evidence_passage=line,evidence_location=f'wikitext line {index}',evidence_status='RELATION_SUPPORT_CANDIDATE'); return result
    if len(fact.object_vi)>=3:
        for index,line in enumerate(content.splitlines(),1):
            if fact.object_vi.casefold() in line.casefold():
                result.update(evidence_passage=line[:500],evidence_location=f'wikitext line {index}',evidence_status='AMBIGUOUS_EVIDENCE');break
    return result
