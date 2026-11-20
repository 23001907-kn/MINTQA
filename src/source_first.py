"""Source-native claims: conservative extraction, no implicit entity resolution."""
from html.parser import HTMLParser
import hashlib
import re
from dataclasses import dataclass,asdict


class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.paragraphs=[]; self.hidden=0
    def flush(self):
        text=' '.join(''.join(self.parts).split()); self.parts=[]
        if text: self.paragraphs.append(text)
    def handle_starttag(self,tag,attrs):
        if tag in {'script','style'}: self.hidden+=1
        elif tag in {'br','p','li','div'}: self.flush()
    def handle_data(self,data):
        if not self.hidden:self.parts.append(data)
    def handle_endtag(self,tag):
        if tag in {'script','style'} and self.hidden:self.hidden-=1
        elif tag in {'p','li','div'}:self.flush()


def text_blocks(html):
    parser=Paragraphs();parser.feed(html);parser.flush();return parser.paragraphs


def extract_birth(blocks,subject):
    """Recognize only explicit 'subject, sinh tai object' with uncertainty review."""
    pattern=re.compile(re.escape(subject)+r'\s*\([^)]*\)\s*,\s*sinh\s+t\u1ea1i\s+([^.;]+)',re.IGNORECASE)
    result=[]
    for number,block in enumerate(blocks,1):
        match=pattern.search(block)
        if not match:continue
        before=block[max(0,match.start()-15):match.end()].casefold()
        if any(x in before for x in ('kh\u00f4ng sinh','c\u00f3 th\u1ec3 sinh','t\u01b0\u01a1ng truy\u1ec1n')):continue
        result.append({'subject':subject,'relation':'P19','object_text':match.group(1).strip(),
                       'evidence_passage':match.group(0),'location':f'HTML paragraph {number}','linking':'ENTITY_LINKING_PENDING'})
    return result


def native_id(source_hash,subject,relation,obj):
    payload='\x1f'.join((source_hash,subject,relation,obj)).encode('utf8')
    return 'sourcefact_'+hashlib.sha256(payload).hexdigest()
