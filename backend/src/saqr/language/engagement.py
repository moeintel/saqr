"""Source-bound message composition, not authority to invent facts or commitments."""
from collections import Counter
import unicodedata

from saqr.contracts.engagement import NON_COMMITMENT, TurnSelection

VERSION='engagement-source-bound-dialogue-v2'
MAX_CONTEXT_BYTES=128000


def available_positions(plan,turns):
    uses=Counter(t['position_id'] for t in turns if t.get('position_id'))
    return [p for p in plan['positions'] if uses[p['id']]<p.get('max_uses',1)]


def compose(plan,selection,available,slots):
    """The model composes speech acts from current sources and approved material.

    Questions cannot carry invented numbers, concessions or case facts. Exact
    commercial positions come from the buyer; every quoted clause belongs to the
    same supplier thread and is explicitly permitted by the buyer's mandate.
    """
    selection=selection if isinstance(selection,TurnSelection) else TurnSelection.model_validate(selection)
    citations=selection.source_slots
    if len(set(citations))!=len(citations) or any(type(i) is not int or i<0 or i>=len(slots) for i in citations):
        raise ValueError('The model selected duplicate or unknown original source blocks')
    if selection.decision!='send':
        if selection.position_id is not None or selection.draft:
            raise ValueError('A non-send decision cannot carry an outgoing message')
        if selection.decision=='terms_changed' and not citations:
            raise ValueError('A changed-term decision needs original supplier clauses')
        return None
    if slots and not citations:raise ValueError('A response to a supplier reply needs exact original source support')
    positions={p['id']:p for p in available}
    if not selection.draft:
        if selection.position_id not in positions:raise ValueError('The model selected an unapproved or exhausted outgoing position')
        p=positions[selection.position_id]
        return {'position_id':p['id'],'action':p['action'],'subject':p['subject'],'body':p['body']}
    if selection.position_id is not None:raise ValueError('Use the composed parts or one whole position, never contradictory message choices')
    position_parts=[p for p in selection.draft if p.kind=='position']
    questions=[p for p in selection.draft if p.kind=='question']
    if len(position_parts)>1 or len(questions)>4:raise ValueError('Compose at most one approved commercial position and four source-linked questions')
    if not position_parts and not questions:raise ValueError('An outgoing draft needs approved content')
    chosen=None
    paragraphs=[]
    seen=set()
    for part in selection.draft:
        if part.kind=='position':
            chosen=positions.get(part.position_id)
            if chosen is None:raise ValueError('The draft selected an unapproved or exhausted commercial position')
            paragraphs.append(chosen['body'][len(NON_COMMITMENT+'\n\n'):])
            continue
        if (not plan.get('allow_source_questions') or part.topic not in plan.get('question_topics',[])
                or part.source_slot not in citations):raise ValueError('This source question is outside the approved topic or citation scope')
        key=(part.source_slot,part.topic,part.question)
        if key in seen:raise ValueError('A source-linked question was composed twice')
        seen.add(key)
        topic='other stated' if part.topic=='other' else part.topic
        wording={
            'confirm':f'Please confirm the {topic} statement in your reply and specify any conditions or exceptions.',
            'explain':f'Please explain the conditions and exclusions applying to the {topic} statement in your reply.',
            'complete_terms':f'Please provide the complete {topic} terms, including any qualifications or exclusions.',
        }[part.question]
        if plan.get('allow_reply_quotes'):
            clause=slots[part.source_slot]['excerpt']
            if len(clause)>4000 or any(unicodedata.category(c) in {'Cc','Cs'} and c not in '\n\t' or '\u202a'<=c<='\u202e' or '\u2066'<=c<='\u2069' for c in clause):
                raise ValueError('The complete source clause cannot be safely quoted within the approved message bound')
            wording+='\nSupplier statement for clarification:\n'+ '\n'.join('> '+line for line in clause.splitlines())
        paragraphs.append(wording)
    body=NON_COMMITMENT+'\n\n'+'\n\n'.join(paragraphs)
    if len(body)>10000:raise ValueError('The complete composed message exceeds its approved native bound; nothing was truncated')
    return {'position_id':chosen['id'] if chosen else None,'action':chosen['action'] if chosen else 'clarify_terms',
            'subject':chosen['subject'] if chosen else plan.get('question_subject','Clarification request'),'body':body}
